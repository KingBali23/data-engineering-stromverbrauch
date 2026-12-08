"""Abschliessende Transformation fuer die Phase Serving (Teil 2).

Liest die gepruefte Viertelstunden-Datenbank aus Teil 1 (nur lesend), ergaenzt
Feiertage und Tagesarten, berechnet die Kennzahl und schreibt die
Serving-Datenbank in einem Zug neu. Der Aufbau ist idempotent: gleiche
Eingaben ergeben gleiche Fachdaten. Die fertige Datei wird erst nach allen
Pruefungen an den Zielpfad verschoben, laufende Leser sehen nie einen
halbfertigen Stand.

Aufruf:  python -m teil2.build_serving
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import time

from teil2 import config
from teil2.kennzahl import day_type, expected_values
from teil2.referenzdaten import holiday_shares, sha256

SCHEMA = config.ROOT / "teil2/sql/serving_schema.sql"


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_only(path: Path) -> sqlite3.Connection:
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Datenbank fehlt: {path}")
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def read_core(core_db: Path) -> tuple[list[dict], list[tuple], dict]:
    """Tageswerte, Stundenwerte und Herkunft aus der Datenbank von Teil 1 lesen."""
    connection = read_only(core_db)
    try:
        days = [dict(row) for row in connection.execute("""
            SELECT m.date, CAST(substr(m.date,1,4) AS INTEGER) AS year, c.month, c.weekday,
                   COUNT(*) AS intervals, COUNT(*)*0.25 AS hours,
                   SUM(m.end_use_kwh)/1000.0 AS end_use_mwh, MAX(m.end_use_mw) AS peak_mw
            FROM measurement m JOIN calendar_day c ON c.date=m.date
            GROUP BY m.date ORDER BY m.date""")]
        hours = connection.execute("""
            SELECT date, hour, COUNT(*), SUM(end_use_kwh)/1000.0
            FROM measurement GROUP BY date, hour ORDER BY date, hour""").fetchall()
        source = connection.execute("SELECT sha256, title, url, retrieved_at_utc FROM source_file").fetchall()
    finally:
        connection.close()
    return days, [tuple(row) for row in hours], {"source_files": [dict(row) for row in source]}


def build(core_db: Path = config.CORE_DB, destination: Path = config.SERVING_DB,
          holiday_threshold: float = config.HOLIDAY_THRESHOLD, allow_missing_holidays: bool = False) -> dict:
    """Serving-Tabellen vollstaendig neu aufbauen.

    allow_missing_holidays ist nur fuer den Volumentest mit synthetischen Jahren gedacht.
    Sonst bricht der Aufbau ab, wenn fuer ein Jahr der Messdaten keine Feiertage vorliegen:
    Alle Tage dieses Jahres bekaemen still den Feiertagsanteil 0 (Review B-04).
    """
    started = time.perf_counter()
    core_db, destination = Path(core_db), Path(destination)
    if core_db.resolve() == destination.resolve():
        raise ValueError("Quelle und Ziel muessen verschiedene Dateien sein.")
    core_hash = file_hash(core_db)
    days, hours, origin = read_core(core_db)
    shares = holiday_shares()
    missing = sorted({day["year"] for day in days} - {int(key[:4]) for key in shares})
    if missing and not allow_missing_holidays:
        raise ValueError(f"Die Feiertagstabelle enthaelt keine Eintraege fuer {missing}. "
                         "python -m teil2.referenzdaten --erzeugen <alle Jahre> ausfuehren.")

    for day in days:
        # Periodenleistung = Energie / tatsaechliche Dauer (23-, 24- und 25-Stunden-Tage).
        day["mean_mw"] = day["end_use_mwh"] / day["hours"]
        holiday = shares.get(day["date"])
        day["holiday_name"] = holiday["name"] if holiday else None
        day["holiday_share"] = holiday["share"] if holiday else 0.0
        day["day_type"] = day_type(day["weekday"], day["holiday_share"], holiday_threshold)
    days = expected_values(days)

    destination.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(prefix="serving_", suffix=".build", dir=destination.parent, delete=False)
    temporary = Path(handle.name)
    handle.close()
    try:
        out = sqlite3.connect(temporary)
        try:
            out.executescript(SCHEMA.read_text(encoding="utf-8"))
            out.executemany(
                "INSERT INTO serving_day VALUES (:date,:year,:month,:weekday,:intervals,:hours,:end_use_mwh,"
                ":mean_mw,:peak_mw,:holiday_name,:holiday_share,:day_type,:expected_mw,:comparable_days,"
                ":deviation_pct,:energy_gap_gwh)", days)
            out.executemany("INSERT INTO serving_day_hour VALUES (?,?,?,?)", hours)
            metadata = {
                "contract_version": config.CONTRACT_VERSION,
                "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "core_db_sha256": core_hash,
                "source_files": json.dumps(origin["source_files"], ensure_ascii=False),
                "holidays_csv_sha256": sha256(config.HOLIDAYS_CSV),
                "population_csv_sha256": sha256(config.POPULATION_CSV),
                "holiday_threshold": str(holiday_threshold),
                "window_days": str(config.WINDOW_DAYS),
                "min_comparable_days": str(config.MIN_COMPARABLE),
                "first_date": days[0]["date"], "last_date": days[-1]["date"],
                "days": str(len(days)), "intervals": str(sum(d["intervals"] for d in days)),
                "end_use_mwh": repr(sum(d["end_use_mwh"] for d in days)),
                "definitions": "mean_mw = end_use_mwh / hours; expected_mw = Median der Tage gleicher Tagesart "
                               "innerhalb +/- window_days; deviation_pct = (mean_mw - expected_mw) / expected_mw * 100",
            }
            out.executemany("INSERT INTO serving_metadata VALUES (?,?)", metadata.items())
            out.commit()
            # Pruefungen vor der Freigabe: Integritaet und Erhalt von Energie und Intervallen.
            if out.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Integritaetspruefung der Serving-Datenbank fehlgeschlagen.")
            day_energy, day_intervals = out.execute("SELECT SUM(end_use_mwh), SUM(intervals) FROM serving_day").fetchone()
            hour_energy, hour_intervals = out.execute("SELECT SUM(end_use_mwh), SUM(intervals) FROM serving_day_hour").fetchone()
            if day_intervals != hour_intervals or abs(day_energy - hour_energy) > 1e-3:
                raise ValueError("Tages- und Stundentabelle stimmen nicht ueberein.")
        finally:
            out.close()
        if file_hash(core_db) != core_hash:
            raise ValueError("Die Quelldatenbank hat sich waehrend des Aufbaus geaendert.")
        temporary.chmod(0o644)          # tempfile legt die Datei nur fuer den Besitzer lesbar an
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    counts: dict[str, int] = {}
    for day in days:
        counts[day["day_type"]] = counts.get(day["day_type"], 0) + 1
    return {"days": len(days), "day_types": counts, "serving_bytes": destination.stat().st_size,
            "core_db_sha256": core_hash, "seconds": round(time.perf_counter() - started, 3)}


def check_current(core_db: Path = config.CORE_DB, serving_db: Path = config.SERVING_DB) -> dict:
    """Vertragspruefung beim Start des Dashboards.

    Version, Quelldatenbank, Referenzdaten und Festlegungen muessen zu dem Stand passen,
    aus dem die Serving-Tabellen gebaut wurden (Referenzdaten und Festlegungen: Review B-05).
    """
    connection = read_only(serving_db)
    try:
        metadata = dict(connection.execute("SELECT key, value FROM serving_metadata").fetchall())
    finally:
        connection.close()
    if metadata.get("contract_version") != config.CONTRACT_VERSION:
        raise ValueError("Serving-Datenbank hat eine andere Vertragsversion. python -m teil2.build_serving ausfuehren.")
    if Path(core_db).is_file() and metadata.get("core_db_sha256") != file_hash(core_db):
        raise ValueError("Serving-Datenbank ist aelter als die Quelldatenbank. python -m teil2.build_serving ausfuehren.")
    expected = {"holidays_csv_sha256": sha256(config.HOLIDAYS_CSV), "population_csv_sha256": sha256(config.POPULATION_CSV),
                "holiday_threshold": str(config.HOLIDAY_THRESHOLD), "window_days": str(config.WINDOW_DAYS),
                "min_comparable_days": str(config.MIN_COMPARABLE)}
    changed = [key for key, value in expected.items() if metadata.get(key) != value]
    if changed:
        raise ValueError(f"Serving-Datenbank passt nicht zu Referenzdaten oder Festlegungen ({', '.join(changed)}). "
                         "python -m teil2.build_serving ausfuehren.")
    return metadata


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, ensure_ascii=False))

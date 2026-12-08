"""Speichertest: Reicht SQLite, wenn mehrere Jahre hinzukommen? (F3, Feedback-Frage 3)

Vorgehen
1. Anforderungen des Dashboards als sechs typische Abfragen festhalten (teil2/queries.py).
2. Datenbestand auf 1, 5, 10 und 18 Jahre vergroessern. 18 Jahre entsprechen allen
   Jahresdateien, die Swissgrid heute anbietet (2009 bis 2026).
3. Jede Abfrage in zwei Varianten messen: aus den Serving-Tabellen und direkt
   aus den Viertelstunden.
4. Mit einer vorab festgelegten Regel entscheiden: p95 <= 100 ms je Abfrage.

WICHTIG: Die zusaetzlichen Jahre sind ein VOLUMENTEST MIT SYNTHETISCHEN DATEN.
Zeitachse und Kalender jedes Jahres sind echt (Europe/Zurich, inklusive
Zeitumstellungen). Die Messwerte sind die Werte von 2024 in gleicher Reihenfolge.
Sie taugen fuer Laufzeit und Dateigroesse, nicht fuer fachliche Aussagen.
Die Testdatenbanken entstehen in einem temporaeren Ordner und werden geloescht.

Aufruf:  python -m teil2.benchmark_speicher          (ca. 1 bis 3 Minuten)
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
from statistics import median
import tempfile
import time
from zoneinfo import ZoneInfo

from teil2 import config, queries
from teil2.build_serving import build, read_only
from teil2.kennzahl import day_type, expected_values, windows
from teil2.statistik import percentile

ZURICH = ZoneInfo("Europe/Zurich")
SCALES = {1: (2024, 2024), 5: (2022, 2026), 10: (2017, 2026), 18: (2009, 2026)}
REPETITIONS = 30
WARMUPS = 3
GITHUB_FILE_LIMIT_MB = 100  # GitHub blockiert einzelne Dateien ueber 100 MiB (GitHub Docs, "About large files on GitHub")
SEASONS = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Frühling", 4: "Frühling", 5: "Frühling",
           6: "Sommer", 7: "Sommer", 8: "Sommer", 9: "Herbst", 10: "Herbst", 11: "Herbst"}


def template_values(core_db: Path) -> list[tuple]:
    connection = read_only(core_db)
    try:
        return [tuple(row) for row in connection.execute(
            "SELECT end_use_kwh, total_use_kwh, production_kwh, iqr_flag FROM measurement ORDER BY interval_start_utc")]
    finally:
        connection.close()


def synthetic_core(path: Path, first_year: int, last_year: int, values: list[tuple]) -> int:
    """Datenbank im Schema von Teil 1 mit echter Zeitachse je Jahr und wiederholten Werten."""
    connection = sqlite3.connect(path)
    try:
        connection.executescript((config.ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
        total = 0
        for year in range(first_year, last_year + 1):
            source = hashlib.sha256(f"synthetisch-{year}".encode()).hexdigest()
            connection.execute("INSERT INTO source_file VALUES (?,?,?,?,?,?)",
                               (source, f"SYNTHETISCH {year} (Werte von 2024)", "kein Download", "synthetisch", 1, year))
            start = datetime(year, 1, 1, tzinfo=ZURICH).astimezone(timezone.utc)
            end = datetime(year + 1, 1, 1, tzinfo=ZURICH).astimezone(timezone.utc)
            rows, days, position, current = [], {}, 0, start
            while current < end:
                local = current.astimezone(ZURICH)
                local_end = (current + timedelta(minutes=15)).astimezone(ZURICH)
                day = local.strftime("%Y-%m-%d")
                if day not in days:
                    iso = local.isocalendar()
                    days[day] = (day, local.month, local.weekday(), int(local.weekday() >= 5),
                                 f"{iso.year}-W{iso.week:02d}", SEASONS[local.month])
                end_use, total_use, production, iqr = values[position % len(values)]
                rows.append((current.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             (current + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             local.isoformat(), local_end.strftime("%d.%m.%Y %H:%M"), day, local.hour, position + 3,
                             end_use, total_use, production, end_use * 4 / 1000, total_use * 4 / 1000, iqr, source))
                position += 1
                current += timedelta(minutes=15)
            connection.executemany("INSERT INTO calendar_day VALUES (?,?,?,?,?,?)", days.values())
            connection.executemany("INSERT INTO measurement VALUES (" + ",".join("?" * 14) + ")", rows)
            total += len(rows)
        connection.commit()
        connection.execute("ANALYZE")
        connection.commit()
    finally:
        connection.close()
    return total


def direct(core_db: Path, name: str, start: str, end: str) -> list[dict]:
    connection = read_only(core_db)
    try:
        return [dict(row) for row in connection.execute(queries.DIRECT_SQL[name], (start, end))]
    finally:
        connection.close()


def direct_windows(core_db: Path, start: str, end: str) -> list[dict]:
    """A4 ohne Serving-Tabellen: Tageswerte berechnen, dann Kennzahl und Fenster in Python."""
    connection = read_only(core_db)
    try:
        days = [dict(row) for row in connection.execute("""
            SELECT m.date, c.weekday, COUNT(*)*0.25 AS hours, SUM(m.end_use_kwh)/1000.0 AS end_use_mwh
            FROM measurement m JOIN calendar_day c ON c.date=m.date
            WHERE m.date BETWEEN ? AND ? GROUP BY m.date ORDER BY m.date""", (start, end))]
    finally:
        connection.close()
    for day in days:
        day["mean_mw"] = day["end_use_mwh"] / day["hours"]
        day["day_type"] = day_type(day["weekday"], 0.0)
        day["holiday_name"], day["holiday_share"] = None, 0.0
    return windows(expected_values(days))


def measure(core_db: Path, serving_db: Path, first: str, last: str) -> tuple[list[dict], list[dict]]:
    """Alle Abfragen messen. Jede Messung oeffnet wie die Web-App eine neue Verbindung."""
    one_year = ("2024-01-01", "2024-12-31")
    cases = [
        ("A1 Tagesverlauf (gesamter Bestand)", lambda: queries.daily(first, last, serving_db=serving_db),
         lambda: direct(core_db, "A1 Tagesverlauf", first, last)),
        ("A1 Tagesverlauf (ein Jahr)", lambda: queries.daily(*one_year, serving_db=serving_db),
         lambda: direct(core_db, "A1 Tagesverlauf", *one_year)),
        ("A2 Zeitraumkennzahlen (gesamter Bestand)", lambda: queries.summary(first, last, serving_db=serving_db),
         lambda: direct(core_db, "A2 Zeitraumkennzahlen", first, last)),
        ("A3 Stundenprofil (gesamter Bestand)", lambda: queries.hourly_profile(first, last, serving_db=serving_db),
         lambda: direct(core_db, "A3 Stundenprofil", first, last)),
        ("A4 Auffällige Zeitfenster (gesamter Bestand)", lambda: queries.flagged_windows(first, last, serving_db=serving_db),
         lambda: direct_windows(core_db, first, last)),
        ("A5 Viertelstunden eines Tages", lambda: queries.day_detail("2024-04-21", core_db, serving_db), None),
        ("A6 Monatswerte (gesamter Bestand)", lambda: queries.monthly(first, last, serving_db=serving_db),
         lambda: direct(core_db, "A6 Monatswerte", first, last)),
    ]
    runs, summary = [], []
    for name, serving_call, direct_call in cases:
        variants = [("Serving-Tabellen", serving_call)] + ([("Direkt aus Viertelstunden", direct_call)] if direct_call else [])
        samples = {label: [] for label, _ in variants}
        for _ in range(WARMUPS):
            for _, call in variants:
                call()
        for repetition in range(REPETITIONS):
            order = variants if repetition % 2 == 0 else variants[::-1]   # Reihenfolge abwechseln
            for label, call in order:
                tick = time.perf_counter_ns()
                call()
                elapsed = (time.perf_counter_ns() - tick) / 1e6
                samples[label].append(elapsed)
                runs.append({"query": name, "variant": label, "repetition": repetition + 1, "ms": round(elapsed, 4)})
        for label, values in samples.items():
            p95 = percentile(values, .95)
            summary.append({"query": name, "variant": label, "median_ms": median(values), "p95_ms": p95,
                            "max_ms": max(values), "runs_over_slo": sum(v > config.SLO_MS for v in values),
                            "runs": len(values), "meets_slo": p95 <= config.SLO_MS})
    return runs, summary


def run() -> dict:
    values = template_values(config.CORE_DB)
    scales, all_runs = [], []
    with tempfile.TemporaryDirectory(prefix="speichertest_") as folder:
        for years, (first_year, last_year) in SCALES.items():
            core = Path(folder) / f"core_{years}.sqlite"
            serving = Path(folder) / f"serving_{years}.sqlite"
            tick = time.perf_counter()
            intervals = synthetic_core(core, first_year, last_year, values)
            generate_seconds = time.perf_counter() - tick
            build_seconds = []
            for _ in range(3):                          # kompletter Neuaufbau der Serving-Tabellen
                tick = time.perf_counter()
                built = build(core, serving, allow_missing_holidays=True)   # synthetische Jahre haben keine Feiertage
                build_seconds.append(time.perf_counter() - tick)
            runs, summary = measure(core, serving, f"{first_year}-01-01", f"{last_year}-12-31")
            for row in runs:
                row["years"] = years
            all_runs.extend(runs)
            core_mb = core.stat().st_size / 2 ** 20
            scales.append({
                "years": years, "range": f"{first_year}-{last_year}", "intervals": intervals, "days": built["days"],
                "core_db_mib": core_mb, "serving_db_mib": serving.stat().st_size / 2 ** 20,
                "core_db_exceeds_github_limit": core_mb > GITHUB_FILE_LIMIT_MB,
                "serving_rebuild_median_s": median(build_seconds),
                "synthetic_generation_s": generate_seconds, "queries": summary})
            print(f"{years:>2} Jahre: {intervals:,} Intervalle, Kern-DB {core_mb:.0f} MiB, "
                  f"Neuaufbau Serving {median(build_seconds):.2f} s")
    largest = scales[-1]
    serving_ok = all(q["meets_slo"] for q in largest["queries"] if q["variant"] == "Serving-Tabellen")
    direct_fail = [q["query"] for q in largest["queries"] if q["variant"] != "Serving-Tabellen" and not q["meets_slo"]]
    report = {
        "warning": "Volumentest mit synthetischen Daten: echte Zeitachsen, Messwerte von 2024 wiederholt. "
                   "Keine fachliche Aussage ueber andere Jahre.",
        "environment": {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                        "os": platform.platform(), "machine": platform.machine()},
        "design": {"repetitions": REPETITIONS, "warmups": WARMUPS, "order": "abwechselnd",
                   "connection": "neue Nur-Lese-Verbindung je Aufruf, warmer Dateisystem-Cache",
                   "scope": "SQL, Lesen der Zeilen und Python-Aufbereitung; ohne HTTP, JSON und Browser",
                   "slo_ms": config.SLO_MS, "decision_rule": "p95 <= SLO je typischer Abfrage beim groessten Bestand",
                   "github_file_limit_mib": GITHUB_FILE_LIMIT_MB},
        "scales": scales,
        "decision": {"years": largest["years"], "serving_tables_meet_slo": serving_ok,
                     "direct_queries_over_slo": direct_fail},
    }
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    (config.RESULTS / "speichertest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (config.RESULTS / "speichertest_messungen.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["years", "query", "variant", "repetition", "ms"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_runs)
    return report


if __name__ == "__main__":
    result = run()
    print(json.dumps(result["decision"], indent=2, ensure_ascii=False))

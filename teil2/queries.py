"""Typische Abfragen des Dashboards (Feedback-Frage 3).

Diese sechs Abfragen sind zugleich die Schnittstelle der Web-Anwendung und der
Massstab im Speichertest (teil2/benchmark_speicher.py):

  A1 daily            Tagesverlauf mit Erwartungswert        (Ansicht Jahresverlauf)
  A2 summary/compare  Kennzahlen eines Zeitraums, Vergleich  (Ansicht Zeitraeume)
  A3 hourly_profile   Stundenprofil je Tagesart              (Ansicht Tagesprofile)
  A4 flagged_windows  Auffaellige Zeitfenster                (Startansicht)
  A5 day_detail       Viertelstunden eines Tages             (Detail zu einem Fenster)
  A6 monthly          Monatswerte je Jahr                    (Mehrjahresvergleich)

A1 bis A4 und A6 lesen nur die Serving-Tabellen. A5 liest die Viertelstunden
aus der Datenbank von Teil 1 ueber den Index (date, hour).
Alle Datumsgrenzen sind lokale Kalendertage (Europe/Zurich), beide eingeschlossen.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3

from teil2 import config
from teil2.build_serving import read_only
from teil2.kennzahl import windows

DAY_TYPE_FILTER = ("Alle",) + config.DAY_TYPES


def validate_period(start: str, end: str) -> tuple[str, str]:
    """ISO-Daten pruefen. Ungueltige Eingaben fuehren zu ValueError (HTTP 400 in der App)."""
    try:
        first, last = date.fromisoformat(start), date.fromisoformat(end)
    except (TypeError, ValueError):
        raise ValueError("Datum im Format JJJJ-MM-TT angeben.") from None
    if first > last:
        raise ValueError("Das Startdatum muss vor oder auf dem Enddatum liegen.")
    return first.isoformat(), last.isoformat()


def _rows(db: Path, sql: str, parameters: tuple = ()) -> list[dict]:
    connection = read_only(db)
    try:
        return [dict(row) for row in connection.execute(sql, parameters)]
    finally:
        connection.close()


def metadata(serving_db: Path = config.SERVING_DB) -> dict:
    return {row["key"]: row["value"] for row in _rows(serving_db, "SELECT key, value FROM serving_metadata")}


def daily(start: str, end: str, day_type: str = "Alle", serving_db: Path = config.SERVING_DB) -> list[dict]:
    """A1: ein Datensatz je Tag, optional auf eine Tagesart gefiltert."""
    start, end = validate_period(start, end)
    if day_type not in DAY_TYPE_FILTER:
        raise ValueError("Tagesart muss Alle, Werktag, Samstag oder Sonn-/Feiertag sein.")
    condition, parameters = ("", (start, end)) if day_type == "Alle" else (" AND day_type=?", (start, end, day_type))
    return _rows(serving_db, f"SELECT * FROM serving_day WHERE date BETWEEN ? AND ?{condition} ORDER BY date", parameters)


def summary(start: str, end: str, day_type: str = "Alle", serving_db: Path = config.SERVING_DB) -> dict:
    """A2: Energie, Dauer, mittlere Leistung und Spitze eines Zeitraums.

    Die mittlere Leistung ist Energie durch tatsaechliche Stunden. Tagesmittel
    werden nie ungewichtet gemittelt (23- und 25-Stunden-Tage).
    """
    start, end = validate_period(start, end)
    if day_type not in DAY_TYPE_FILTER:
        raise ValueError("Tagesart muss Alle, Werktag, Samstag oder Sonn-/Feiertag sein.")
    condition, parameters = ("", (start, end)) if day_type == "Alle" else (" AND day_type=?", (start, end, day_type))
    row = _rows(serving_db, f"""
        SELECT COUNT(*) AS days, COALESCE(SUM(hours),0) AS hours,
               COALESCE(SUM(end_use_mwh),0)/1000.0 AS energy_gwh,
               SUM(end_use_mwh)/SUM(hours) AS mean_mw, MAX(peak_mw) AS peak_mw,
               SUM(energy_gap_gwh) AS energy_gap_gwh
        FROM serving_day WHERE date BETWEEN ? AND ?{condition}""", parameters)[0]
    row.update(start=start, end=end, day_type=day_type)
    return row


def compare(start_a: str, end_a: str, start_b: str, end_b: str, day_type: str = "Alle",
            serving_db: Path = config.SERVING_DB) -> dict:
    """A2: zwei Zeitraeume; Differenz der mittleren Leistung B minus A."""
    a = summary(start_a, end_a, day_type, serving_db)
    b = summary(start_b, end_b, day_type, serving_db)
    if a["mean_mw"] is None or b["mean_mw"] is None:
        difference = relative = None
    else:
        difference = b["mean_mw"] - a["mean_mw"]
        relative = difference / a["mean_mw"] * 100
    return {"a": a, "b": b, "difference_mw": difference, "difference_pct": relative}


def hourly_profile(start: str, end: str, serving_db: Path = config.SERVING_DB) -> list[dict]:
    """A3: mittlere Leistung je lokaler Uhrstunde und Tagesart.

    Gewichtet nach Messintervallen: Energie der Stunde durch ihre Dauer. Die
    doppelte Herbststunde zaehlt mit acht Intervallen, die fehlende
    Fruehlingsstunde fehlt auch hier.
    """
    start, end = validate_period(start, end)
    return _rows(serving_db, """
        SELECT d.day_type, h.hour, COUNT(*) AS days, SUM(h.intervals) AS intervals,
               SUM(h.end_use_mwh)/(SUM(h.intervals)*0.25) AS mean_mw
        FROM serving_day_hour h JOIN serving_day d ON d.date=h.date
        WHERE h.date BETWEEN ? AND ?
        GROUP BY d.day_type, h.hour ORDER BY d.day_type, h.hour""", (start, end))


def flagged_windows(start: str, end: str, threshold_pct: float = config.FLAG_THRESHOLD_PCT,
                    serving_db: Path = config.SERVING_DB) -> list[dict]:
    """A4: auffaellige Zeitfenster, groesste Energiedifferenz zuerst."""
    return windows(daily(start, end, serving_db=serving_db), threshold_pct)


def day_detail(day: str, core_db: Path = config.CORE_DB, serving_db: Path = config.SERVING_DB) -> dict:
    """A5: Viertelstunden eines Tages samt Herkunft und Vergleichsprofil.

    Das Vergleichsprofil ist der Median der Stundenleistungen der vergleichbaren
    Tage (gleiche Tagesart, +/- window_days), also dieselbe Logik wie der
    Erwartungswert der Kennzahl.
    """
    day, _ = validate_period(day, day)
    info = _rows(serving_db, "SELECT * FROM serving_day WHERE date=?", (day,))
    if not info:
        return {"day": None, "quarter_hours": [], "expected_profile": []}
    quarter_hours = _rows(core_db, """
        SELECT interval_start_local, hour, end_use_mw, source_row, iqr_flag
        FROM measurement WHERE date=? ORDER BY interval_start_utc""", (day,))
    window = int(metadata(serving_db).get("window_days", config.WINDOW_DAYS))
    expected = _rows(serving_db, """
        SELECT hour, COUNT(*) AS days, GROUP_CONCAT(mw) AS values_mw FROM (
            SELECT h.hour, h.end_use_mwh/(h.intervals*0.25) AS mw
            FROM serving_day_hour h JOIN serving_day d ON d.date=h.date
            WHERE d.day_type=? AND d.date<>? AND ABS(julianday(d.date)-julianday(?))<=?)
        GROUP BY hour ORDER BY hour""", (info[0]["day_type"], day, day, window))
    profile = []
    for row in expected:
        values = sorted(float(v) for v in row["values_mw"].split(","))
        middle = len(values) // 2
        median = values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2
        profile.append({"hour": row["hour"], "days": row["days"], "expected_mw": median})
    return {"day": info[0], "quarter_hours": quarter_hours, "expected_profile": profile}


def monthly(start: str, end: str, serving_db: Path = config.SERVING_DB) -> list[dict]:
    """A6: Monatswerte je Jahr, Grundlage fuer Vergleiche ueber mehrere Jahre."""
    start, end = validate_period(start, end)
    return _rows(serving_db, """
        SELECT year, month, COUNT(*) AS days, SUM(end_use_mwh)/1000.0 AS energy_gwh,
               SUM(end_use_mwh)/SUM(hours) AS mean_mw, MAX(peak_mw) AS peak_mw
        FROM serving_day WHERE date BETWEEN ? AND ? GROUP BY year, month ORDER BY year, month""", (start, end))


# Dieselben Auswertungen direkt aus den Viertelstunden. Sie dienen im
# Speichertest als Vergleichsvariante "ohne Serving-Tabellen".
DIRECT_SQL = {
    "A1 Tagesverlauf": """
        SELECT m.date, COUNT(*)*0.25 AS hours, SUM(m.end_use_kwh)/1000.0 AS end_use_mwh,
               SUM(m.end_use_kwh)/1000.0/(COUNT(*)*0.25) AS mean_mw, MAX(m.end_use_mw) AS peak_mw
        FROM measurement m WHERE m.date BETWEEN ? AND ? GROUP BY m.date ORDER BY m.date""",
    "A2 Zeitraumkennzahlen": """
        SELECT COUNT(DISTINCT date) AS days, COUNT(*)*0.25 AS hours, SUM(end_use_kwh)/1e6 AS energy_gwh,
               SUM(end_use_kwh)/1000.0/(COUNT(*)*0.25) AS mean_mw, MAX(end_use_mw) AS peak_mw
        FROM measurement WHERE date BETWEEN ? AND ?""",
    "A3 Stundenprofil": """
        SELECT c.is_weekend, m.hour, COUNT(*) AS intervals, AVG(m.end_use_mw) AS mean_mw
        FROM measurement m JOIN calendar_day c ON c.date=m.date
        WHERE m.date BETWEEN ? AND ? GROUP BY c.is_weekend, m.hour ORDER BY c.is_weekend, m.hour""",
    "A6 Monatswerte": """
        SELECT substr(date,1,7) AS month, SUM(end_use_kwh)/1e6 AS energy_gwh,
               SUM(end_use_kwh)/1000.0/(COUNT(*)*0.25) AS mean_mw, MAX(end_use_mw) AS peak_mw
        FROM measurement WHERE date BETWEEN ? AND ? GROUP BY substr(date,1,7) ORDER BY 1""",
}

"""Handprobe: Zahlen fuer einen Tag so ausgeben, dass man sie selbst nachrechnen kann.

Aufruf aus dem Projektordner:
    python reviews/nachrechnung/handprobe.py 2024-04-21
    python reviews/nachrechnung/handprobe.py 2024-03-29

Das Skript rechnet NICHT fuer euch. Es listet nur die Tage, die in die Rechnung eingehen.
Median, Mittelwert und Prozent bestimmt ihr selbst (Taschenrechner oder Excel) und
vergleicht das Ergebnis mit dem Dashboard beziehungsweise mit feiertage_paare.csv.
Liest nur aus teil2/data/serving.sqlite. KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from datetime import date, timedelta
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[2]
DATABASE = ROOT / "teil2/data/serving.sqlite"
WEEKDAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def main(day: str) -> None:
    current = date.fromisoformat(day)
    connection = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = {row["date"]: row for row in connection.execute("SELECT * FROM serving_day")}
    finally:
        connection.close()
    if day not in rows:
        raise SystemExit(f"{day} liegt nicht im Datenbestand.")
    this = rows[day]
    print(f"\n{WEEKDAYS[this['weekday']]} {day}: Tagesart {this['day_type']}, mittlere Leistung {this['mean_mw']:.1f} MW, "
          f"Feiertagsanteil {this['holiday_share'] * 100:.1f} % {this['holiday_name'] or ''}")

    print("\n1) KENNZAHL: Tage gleicher Tagesart innerhalb von 28 Tagen davor und danach, ohne den Tag selbst")
    values = []
    for offset in range(-28, 29):
        other = rows.get((current + timedelta(days=offset)).isoformat())
        if offset and other and other["day_type"] == this["day_type"]:
            values.append((other["mean_mw"], other["date"], WEEKDAYS[other["weekday"]]))
    for position, (value, other_day, weekday) in enumerate(sorted(values), start=1):
        print(f"   {position:2d}. {value:8.1f} MW   {weekday} {other_day}")
    print(f"   Anzahl: {len(values)}. Aufgabe: Median bestimmen (mittlerer Wert der sortierten Liste, bei gerader Anzahl")
    print("   das Mittel der beiden mittleren). Dann (Leistung des Tages - Median) / Median * 100 rechnen.")
    print("   Vergleich: Dashboard, Ansicht 'Auffaellige Zeitfenster' oder 'Jahresverlauf', Wert beim Ueberfahren des Tages.")

    if this["weekday"] < 5:
        print("\n2) HYPOTHESENTEST: gleicher Wochentag eine und zwei Wochen davor und danach, nur Tage ohne kantonalen Feiertag")
        for offset in (-14, -7, 7, 14):
            other = rows.get((current + timedelta(days=offset)).isoformat())
            if other is None:
                print(f"   {(current + timedelta(days=offset)).isoformat()}: ausserhalb der Daten, zaehlt nicht")
            elif other["holiday_share"] > 0:
                print(f"   {other['date']}: {other['mean_mw']:8.1f} MW, aber Feiertag in mindestens einem Kanton "
                      f"({other['holiday_name']}), zaehlt nicht")
            else:
                print(f"   {other['date']}: {other['mean_mw']:8.1f} MW   zaehlt")
        print("   Aufgabe: Mittelwert der Tage, die zaehlen. Dann Leistung des Tages minus Mittelwert (MW) und in Prozent.")
        print("   Vergleich: teil2/results/feiertage_paare.csv, Spalten reference_mw, difference_mw, difference_pct.")
    print()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2024-04-21")

"""Zentrale Pfade und fachliche Festlegungen fuer Teil 2.

Alle Schwellenwerte stehen bewusst an einer Stelle, damit sie im Kolloquium
erklaert und fuer Sensitivitaetspruefungen veraendert werden koennen.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE_DB = ROOT / "data/processed/electricity.sqlite"      # Ergebnis von Teil 1 (Viertelstunden)
SERVING_DB = ROOT / "teil2/data/serving.sqlite"            # Ergebnis von Teil 2 (fuer das Dashboard)
REFERENCE = ROOT / "data/reference"
HOLIDAYS_CSV = REFERENCE / "feiertage_ch_2024.csv"
POPULATION_CSV = REFERENCE / "bevoelkerung_kantone_2023.csv"
RESULTS = ROOT / "teil2/results"
FIGURES = RESULTS / "figures"

CONTRACT_VERSION = "1.0"

# Ab diesem Bevoelkerungsanteil mit gesetzlichem Feiertag zaehlt ein Tag als Feiertag.
HOLIDAY_THRESHOLD = 0.5
# Vergleichbare Tage: gleiche Tagesart innerhalb von +/- 28 Kalendertagen (vier Wochen).
WINDOW_DAYS = 28
# Ohne mindestens vier vergleichbare Tage wird kein Erwartungswert ausgewiesen.
MIN_COMPARABLE = 4
# Standard-Schwelle der Kennzahl: Abweichung vom Erwartungswert in Prozent.
FLAG_THRESHOLD_PCT = 10.0
# Antwortzeit-Ziel je Abfrage auf dem Server. 0,1 s gilt als Grenze, bis zu der
# eine Reaktion als unmittelbar empfunden wird (Nielsen, 1993, Kap. 5).
SLO_MS = 100.0

DAY_TYPES = ("Werktag", "Samstag", "Sonn-/Feiertag")

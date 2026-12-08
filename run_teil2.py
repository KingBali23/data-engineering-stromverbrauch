"""Teil 2 in einem Zug: Serving-Tabellen, Auswertungen, optional Speichertest, Abbildungen.

    python run_teil2.py                 # ohne Speichertest (Sekunden)
    python run_teil2.py --speichertest  # mit Speichertest (einige Minuten)

Voraussetzung: data/processed/electricity.sqlite aus Teil 1 (python run_all.py).
"""
import argparse
import json

from teil2 import analyse, build_serving

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("--speichertest", action="store_true", help="Speichertest mit 1, 5, 10 und 18 Jahren ausfuehren")
arguments = parser.parse_args()

print("1/4 Serving-Tabellen:", json.dumps(build_serving.build(), ensure_ascii=False))
report = analyse.run()
test = report["feiertage"]["hypothesis"]
print(f"2/4 Auswertung: {len(report['kennzahl']['windows_at_default'])} Zeitfenster; Feiertage n={test['n']}, "
      f"{test['mean_difference_pct']:.1f} %, p={test['p_one_sided']:.4f}")
if arguments.speichertest:
    from teil2 import benchmark_speicher
    print("3/4 Speichertest:", json.dumps(benchmark_speicher.run()["decision"], ensure_ascii=False))
else:
    print("3/4 Speichertest uebersprungen (Ergebnisse des letzten Laufs bleiben erhalten)")
try:
    from teil2 import abbildungen
    abbildungen.run()
except ModuleNotFoundError as missing:
    print(f"4/4 Abbildungen uebersprungen: {missing}. pip install -r requirements.txt")

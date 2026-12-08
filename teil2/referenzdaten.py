"""Zusaetzliche Daten fuer die Feiertagsbehandlung (Feedback-Frage 2).

Zwei Referenztabellen liegen als CSV unter data/reference:
- feiertage_ch_2024.csv: Feiertage je Kanton. Erzeugt mit dem Paket
  python-holidays (Version in data/reference/manifest.json), siehe
  https://github.com/vacanza/holidays (MIT-Lizenz).
- bevoelkerung_kantone_2023.csv: staendige Wohnbevoelkerung am 31.12.2023.
  Quelle: BFS (2024), Medienmitteilung "Bestand und Entwicklung der Bevoelkerung
  der Schweiz im Jahr 2023: definitive Ergebnisse", Tabelle T2.

Zur Laufzeit werden nur die CSV gelesen (Standardbibliothek). Das Paket
holidays braucht nur, wer die Feiertagstabelle neu erzeugen will:
    python -m teil2.referenzdaten --erzeugen 2024
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from teil2.config import HOLIDAYS_CSV, POPULATION_CSV, REFERENCE


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_population(path: Path = POPULATION_CSV) -> dict[str, int]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        population = {row["kanton"]: int(row["staendige_wohnbevoelkerung"]) for row in csv.DictReader(handle)}
    if len(population) != 26:
        raise ValueError("Die Bevoelkerungstabelle muss genau 26 Kantone enthalten.")
    return population


def load_holidays(path: Path = HOLIDAYS_CSV) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def holiday_shares(category: str = "public", holidays_path: Path = HOLIDAYS_CSV,
                   population_path: Path = POPULATION_CSV) -> dict[str, dict]:
    """Je Datum: Anteil der Bevoelkerung, deren Wohnkanton einen Feiertag hat.

    Rueckgabe: {"2024-08-01": {"share": 1.0, "name": "Nationalfeiertag", "cantons": 26}}.
    Die Zielreihe ist eine Summe fuer den Regelblock. Swissgrid weist den Verbrauch nur
    fuer 11 Kantone einzeln aus, fuer die uebrigen 15 in 7 Gruppen. Die Bevoelkerung ist deshalb
    ein Ersatzgewicht fuer den unbekannten Verbrauchsanteil der Kantone.
    """
    population = load_population(population_path)
    total = sum(population.values())
    result: dict[str, dict] = {}
    seen: set[tuple[str, str]] = set()
    for row in load_holidays(holidays_path):
        if row["category"] != category:
            continue
        key = (row["date"], row["canton"])
        if key in seen:            # derselbe Kanton zaehlt pro Datum nur einmal
            continue
        seen.add(key)
        entry = result.setdefault(row["date"], {"share": 0.0, "name": row["name"], "cantons": 0})
        entry["share"] += population[row["canton"]] / total
        entry["cantons"] += 1
    for entry in result.values():
        entry["share"] = round(entry["share"], 6)
    return result


def generate(years: list[int], destination: Path = HOLIDAYS_CSV) -> dict:
    """Feiertagstabelle aus python-holidays neu erzeugen (nur bei Bedarf)."""
    import holidays  # bewusst lokaler Import: keine Laufzeitabhaengigkeit des Dashboards

    population = load_population()
    rows = []
    for canton in sorted(population):
        for category in holidays.CH.supported_categories:
            calendar = holidays.CH(years=years, subdiv=canton, categories=(category,), language="de")
            for day, name in sorted(calendar.items()):
                rows.append({"date": day.isoformat(), "canton": canton, "name": name, "category": category})
    rows.sort(key=lambda r: (r["date"], r["canton"], r["category"]))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["date", "canton", "name", "category"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    manifest = {
        "feiertage": {"datei": destination.name, "sha256": sha256(destination), "zeilen": len(rows),
                      "jahre": years, "quelle": "python-holidays", "version": holidays.__version__,
                      "url": "https://github.com/vacanza/holidays",
                      "hinweis": "Kategorien wie im Paket: public, optional, half_day, de_facto. "
                                 "Ausgewertet wird nur public. Stadt Zuerich ist nicht enthalten."},
        "bevoelkerung": {"datei": POPULATION_CSV.name, "sha256": sha256(POPULATION_CSV),
                         "stichtag": "2023-12-31", "summe": sum(population.values()),
                         "quelle": "Bundesamt fuer Statistik (BFS), Medienmitteilung vom 22.08.2024, Tabelle T2",
                         "url": "https://dam-api.bfs.admin.ch/hub/api/dam/assets/32174452/master"},
    }
    (REFERENCE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--erzeugen", nargs="+", type=int, metavar="JAHR",
                        help="Feiertagstabelle fuer diese Jahre neu erzeugen (braucht das Paket holidays)")
    args = parser.parse_args()
    if args.erzeugen:
        print(json.dumps(generate(args.erzeugen), indent=2, ensure_ascii=False))
    for day, entry in sorted(holiday_shares().items()):
        print(f"{day}  {entry['share']:6.1%}  {entry['cantons']:2d} Kantone  {entry['name']}")


if __name__ == "__main__":
    main()

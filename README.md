# Stromverbrauch im Regelblock Schweiz 2024

**Data Engineering HS26, ZHAW. Projektarbeit Gruppe 8:** Erik Rutzer, Kashif Ahmed, Hebert Ordonez Rangel

Dieser Stand ist der **Zwischenstand von Teil 2** (8. Dezember 2026, nach der Review-Runde der Gruppe, siehe `reviews/ZUSAMMENFUEHRUNG.md`). Teil 1 liegt unverändert im Branch `abgabe-teil1` und ist in `docs/README_TEIL1.md` beschrieben.

| Termin | Was |
|---|---|
| Di, 8. Dezember 2026, 23:59 | Zwischenstand und Folien auf GitHub |
| Mi, 16. Dezember 2026, 19:12 bis 19:35 | Kolloquium Teil 2, Gruppe 8 (Termin von der Gruppe am 8.12. bestätigt) |
| Mi, 13. Januar 2027, 23:59 | Schlussabgabe Teil 2 (wird bewertet) |

## Worum es in Teil 2 geht

Eine Energieanalyse-Abteilung soll Zeitfenster finden, die eine vertiefte Untersuchung lohnen. Das Dashboard zeigt dafür je Tag die **Abweichung vom Erwartungswert** vergleichbarer Tage. Drei Fragen aus dem Feedback zu Teil 1 bestimmen die Arbeit:

| Frage | Ergebnis im Zwischenstand |
|---|---|
| F1 Welche Kennzahl zeigt die Zeitfenster? | Abweichung vom Median vergleichbarer Tage. 2024: 11 Zeitfenster bei einer Schwelle von 10 %. |
| F2 Was ändert die separate Behandlung von Feiertagen? | Acht Mo–Fr-Feiertage liegen im Mittel 18,1 % unter vergleichbaren Werktagen (p = 0,0039). Ohne Behandlung sind 6 der 10 grössten Abweichungen Feiertage. |
| F3 Reicht SQLite für mehrere Jahre? | Bis 10 Jahre erfüllen mit Serving-Tabellen alle 6 Abfragen das Ziel von 100 ms. Bei 18 Jahren sind es 5 von 6: Das Stundenprofil verfehlt es (p95 126 ms im Referenzlauf, je nach Lauf 91 bis 181 ms). Eine gemessene Abhilfe ist noch nicht umgesetzt. Der Test nutzt synthetische Zusatzjahre. |

Der vollständige Bericht steht in `docs/PROJEKTBERICHT_TEIL2.md`.

## Aufteilung in der Gruppe

Der Zwischenstand ist gemeinsam entstanden. Jedes Mitglied verantwortet eine Forschungsfrage, vertritt sie im Kolloquium und führt sie bis zur Schlussabgabe weiter (festgelegt am 8.12.2026).

| | Erik Rutzer | Hebert Ordonez Rangel | Kashif Ahmed |
|---|---|---|---|
| Schwerpunkt | F1 Kennzahl und Nutzen des Dashboards | F2 Feiertage und Hypothesentest | F3 Speicher, Dashboard, Docker |
| Kolloquium am 16.12. | Folien 1 bis 5 | Folien 6 bis 8 | Folien 9 bis 12 mit Demo |
| Bis 13.1. | Kennzahl mit der Ausreisser-Markierung aus Teil 1 vergleichen, Anwendungsfall schärfen | Feiertagstabelle korrigieren, mit dem Regionalverbrauch gegenrechnen, Test mit weiteren echten Jahren | Stundentabelle anpassen und neu messen, Antwortzeit über HTTP, Docker auf einem eigenen Rechner |

## Start

Python 3.12 oder neuer. Den ganzen Ordner entpacken und im Terminal in diesen Ordner wechseln.

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-teil2.txt
.\.venv\Scripts\python.exe -m unittest discover -s teil2/tests -t . -v
.\.venv\Scripts\python.exe run_teil2.py
.\.venv\Scripts\python.exe -m teil2.app
```

**macOS und Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-teil2.txt
.venv/bin/python -m unittest discover -s teil2/tests -t . -v
.venv/bin/python run_teil2.py
.venv/bin/python -m teil2.app
```

Danach im Browser **http://localhost:5000** öffnen. Beenden mit Strg+C.

Unter macOS belegt oft der AirPlay-Empfänger den Port 5000. Dann mit `PORT=5001 .venv/bin/python -m teil2.app` starten und http://localhost:5001 öffnen. Für Docker in `docker-compose.yml` die Zeile `"5000:5000"` auf `"5001:5000"` ändern.

- `run_teil2.py` baut die Serving-Tabellen und rechnet die Auswertungen neu (Sekunden). Mit `--speichertest` läuft zusätzlich der Speichertest (einige Minuten). Er überschreibt `teil2/results/speichertest.json`. Die Laufzeiten schwanken zwischen Läufen und Rechnern: jede Ergebnisdatei aufbewahren und den schlechtesten p95 berichten.
- Die Abbildungen brauchen zusätzlich matplotlib: `pip install -r requirements.txt`.
- Die Pipeline von Teil 1 muss nicht neu laufen. Die geprüfte Datenbank `data/processed/electricity.sqlite` liegt bei.

**Mit Docker** (Docker Desktop muss laufen)

```bash
docker compose up --build
```

Danach ebenfalls http://localhost:5000. Der Build erzeugt die Serving-Tabellen im Image neu und führt die Tests aus. Am 8.12. auf einem Rechner von GitHub (GitHub Actions, Ubuntu) mit dem offiziellen Image `python:3.12-slim` gebaut und gestartet: 27 Tests im Build bestanden, Healthcheck `healthy`, `/health` meldet ok, Stoppen in 0,5 s. Der Lauf ist unter https://github.com/KingBali23/data-engineering-stromverbrauch/actions/runs/48048705680 einsehbar, die Prüfdatei liegt im Branch `ci-docker-test`. **Auf einem Rechner der Gruppe mit Docker wurde der Build noch nicht ausgeführt** (siehe `AUFGABEN.md`, A3).

## Was liegt wo

| Pfad | Inhalt |
|---|---|
| `teil2/referenzdaten.py`, `data/reference/` | Feiertage je Kanton, Bevölkerung je Kanton, Feiertagsanteil |
| `teil2/kennzahl.py` | Tagesart, Erwartungswert, Abweichung, Zeitfenster |
| `teil2/build_serving.py`, `teil2/sql/serving_schema.sql` | Aufbau und Vertrag der Serving-Datenbank |
| `teil2/queries.py` | Die sechs typischen Abfragen des Dashboards |
| `teil2/app.py`, `teil2/web/` | Flask-Anwendung und Oberfläche |
| `teil2/analyse.py`, `teil2/statistik.py` | Auswertung F1 und F2, exakter Permutationstest |
| `teil2/benchmark_speicher.py` | Speichertest F3 |
| `teil2/abbildungen.py`, `teil2/results/` | Abbildungen und alle Ergebniszahlen |
| `teil2/tests/` | 27 Tests für Teil 2 (ohne Flask: 24 Tests, 2 übersprungene Einträge) |
| `reviews/` | Drei Reviews vom 8.12., Zusammenführung mit Nachprüfung und den Entscheiden der Gruppe, Skripte zum Nachrechnen |
| `.gitattributes` | Feste Zeilenenden für CSV, JSON und SQL, damit Prüfsummen unter Windows gleich bleiben |
| `Dockerfile`, `docker-compose.yml`, `requirements-teil2.txt` | Deployment-Umgebung |
| `docs/PROJEKTBERICHT_TEIL2.md`, `docs/QUELLEN_TEIL2.md` | Bericht und Quellen |
| `presentation/` | Folien Teil 2 (PPTX, PDF), Stichworte, Folien Teil 1 |
| `AUFGABEN.md` | Wer macht was bis wann |
| `PRUEFANLEITUNG.md` | Schritt für Schritt: Stand ins Repository bringen, auf dem eigenen Rechner prüfen, Ergebnis eintragen |
| `REVIEW_README.md` | Auftrag für das Review durch die KI-Modelle der Gruppe |
| `KI_NUTZUNG.md` | Offenlegung der KI-Unterstützung |
| `src/`, `sql/`, `tests/`, `notebooks/`, `results/`, `docs/PROJEKTBERICHT.md` | Teil 1, unverändert |

## Stand: umgesetzt, offen, geplant

| Bereich | Stand |
|---|---|
| Serving-Tabellen mit Vertrag und Prüfsummen | umgesetzt, getestet. Seit dem 8.12. prüft der Start auch Referenztabellen und Festlegungen, und ein Jahr ohne Feiertagsdaten bricht den Aufbau ab |
| Feiertagsanteil und Tagesarten | umgesetzt. Feiertagstabelle noch nicht amtlich gegengeprüft, zwei Abweichungen bekannt (1. Mai im Aargau, Karfreitag in Graubünden) |
| Kennzahl und Zeitfenster | umgesetzt, getestet |
| Hypothesentest Feiertage | umgesetzt für 2024, mit drei Gegenrechnungen zur Robustheit |
| Speichertest | umgesetzt mit synthetischen Zusatzjahren, auf einer Maschine |
| Dashboard mit fünf Ansichten | umgesetzt. Am 8.12. Fehler behoben: Diagramme blieben nach einer geänderten Auswahl leer. Danach alle Ansichten mit mehrfachem Neuzeichnen im Browser geprüft (Linux, Chrome). Tests, Neulauf und Start am 8.12. auch unter Windows 11 mit Python 3.14.5 ausgeführt |
| Docker-Container | am 8.12. auf GitHub mit dem offiziellen Image gebaut, gestartet und geprüft; auf einem Rechner der Gruppe noch offen |
| Start unter Windows und macOS | nicht geprüft |
| Weitere echte Jahre von Swissgrid | geplant, Entscheidung nach dem Kolloquium |
| Mehrjahresansicht im Dashboard | geplant (Abfrage A6 ist vorhanden) |
| Prüfung und eigene Beiträge der Gruppenmitglieder | offen, siehe `AUFGABEN.md` und `KI_NUTZUNG.md` |

## Abgabe des Zwischenstands

1. Neuen Branch vom Arbeitsstand anlegen, zum Beispiel `abgabe-teil2-zwischenstand`. Der Branch `abgabe-teil1` bleibt unverändert.
2. Inhalt dieses Ordners committen und pushen. Die grösste Datei ist die Swissgrid-Rohdatei mit 24 MB und liegt unter der GitHub-Grenze von 100 MiB.
3. Prüfen, dass **MariaPelli** und **vp-82** Zugriff auf das Repository haben.
4. Den direkten Link zum Branch auf Moodle hinterlegen. Für Teil 2 war am 5. Dezember noch kein eigenes Abgabefeld sichtbar: bei der Abgabe nachsehen oder nachfragen. Die genauen Schritte stehen in `PRUEFANLEITUNG.md`, Teil 0.

```bash
git switch -c abgabe-teil2-zwischenstand
git add .
git commit -m "Projektarbeit Teil 2: Zwischenstand"
git push -u origin abgabe-teil2-zwischenstand
```

Datenquelle und Rechte: Die Rohdaten stammen von der Swissgrid AG, die Rechte bleiben bei der Quelle. Quellen: `docs/QUELLEN.md` und `docs/QUELLEN_TEIL2.md`.

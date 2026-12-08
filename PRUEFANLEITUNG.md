# Prüfanleitung für die Gruppe

So prüft jedes Mitglied den Zwischenstand von Teil 2 auf dem eigenen Rechner. Die Anleitung deckt die Aufgaben A1, A3, A4, A6 und A10 aus `AUFGABEN.md` ab.

| Teil | Wer | Dauer |
|---|---|---|
| 0 Stand ins Repository bringen | eine Person | 15 Minuten |
| 1 Tests, Neulauf, Dashboard | alle drei | 20 Minuten |
| 2 Eine Zahl von Hand nachrechnen | alle drei, je eine andere | 15 Minuten |
| 3 Docker | Kashif | 20 Minuten |
| 4 Speichertest | Kashif | 15 Minuten |
| 5 Ergebnis eintragen | alle drei | 10 Minuten |

Geht etwas schief: Befehl und vollständige Fehlermeldung kopieren und notieren. Ein Fehler ist auch ein Prüfergebnis und gehört in Teil 5.

## 0. Stand ins Repository bringen (eine Person)

Voraussetzung: Git ist installiert, das Repository der Gruppe ist geklont.

1. Im geklonten Ordner einen neuen Branch anlegen. Der Branch `abgabe-teil1` bleibt unberührt.

   ```bash
   git switch -c abgabe-teil2-zwischenstand
   ```

2. Das ZIP entpacken. Den **Inhalt** des Ordners `data-engineering-stromverbrauch-teil2-zwischenstand` in den geklonten Ordner kopieren und vorhandene Dateien ersetzen.

   **Wichtig:** Drei Dateien beginnen mit einem Punkt und sind im Dateimanager oft unsichtbar: `.gitattributes`, `.gitignore`, `.dockerignore`. Sie müssen mit.
   - Windows-Explorer: Ansicht → Einblenden → Ausgeblendete Elemente.
   - macOS Finder: Befehl + Umschalt + Punkt.

3. Prüfen, dass `.gitattributes` dabei ist, dann committen und pushen.

   ```bash
   git add .
   git status                       # .gitattributes muss in der Liste stehen
   git commit -m "Projektarbeit Teil 2: Zwischenstand nach Review-Runde"
   git push -u origin abgabe-teil2-zwischenstand
   git ls-files .gitattributes      # muss ".gitattributes" ausgeben
   ```

   Zeigt `git status` viele Dateien aus Teil 1 als geändert, die ihr nicht angefasst habt: nicht committen, sondern erst nachfragen.

4. Auf GitHub prüfen: Der Branch ist sichtbar, **MariaPelli** und **vp-82** haben Zugriff, die Folien liegen als PPTX und PDF unter `presentation/`. Den Link zum Branch in einem privaten Browserfenster öffnen lassen (zweite Person).

**Wozu `.gitattributes`?** Die Datei sagt Git, dass es die Zeilenenden von CSV-, JSON- und SQL-Dateien nicht verändern darf. Ohne sie wandelt Git unter Windows die Zeilenenden beim Herunterladen um. Der Inhalt sieht gleich aus, aber die Prüfsumme der Feiertagstabelle ist dann eine andere als die, mit der die Serving-Tabellen gebaut wurden. Das Dashboard würde «veraltet» melden und ein Test würde fehlschlagen. Ihr müsst die Datei nie bearbeiten. Sie muss nur im ersten Commit dabei sein.

## 1. Tests, Neulauf, Dashboard (alle drei)

Voraussetzung: Python 3.12 oder neuer. Prüfen mit `python --version` (Windows: `py --version`).

Die anderen zwei holen den Branch:

```bash
git fetch
git switch abgabe-teil2-zwischenstand
```

**Windows (PowerShell), im Projektordner**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-teil2.txt
.\.venv\Scripts\python.exe -m unittest discover -s teil2/tests -t . -v
.\.venv\Scripts\python.exe run_teil2.py
.\.venv\Scripts\python.exe -m teil2.app
```

**macOS und Linux, im Projektordner**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-teil2.txt
.venv/bin/python -m unittest discover -s teil2/tests -t . -v
.venv/bin/python run_teil2.py
.venv/bin/python -m teil2.app
```

Unter macOS ist Port 5000 oft belegt (AirPlay-Empfänger). Dann die letzte Zeile ersetzen durch `PORT=5001 .venv/bin/python -m teil2.app` und im Browser http://localhost:5001 öffnen.

### Was ihr sehen müsst

| Schritt | Erwartet |
|---|---|
| Tests | Letzte Zeilen: `Ran 27 tests in …` und `OK` |
| `run_teil2.py` | `2/4 Auswertung: 11 Zeitfenster; Feiertage n=8, -18.1 %, p=0.0039`. Die Zeile `4/4 Abbildungen uebersprungen: No module named 'matplotlib'. pip install -r requirements.txt` ist in Ordnung |
| Start der Anwendung | Eine Zeile mit `Running on http://127.0.0.1:5000`. Das Terminal bleibt offen, beenden mit Strg+C |

### Dashboard im Browser: http://localhost:5000

Jede Zeile abhaken. Das Dashboard schreibt Zahlen mit Dezimalpunkt («13.6 %»), Bericht und Folien mit Komma.

| Nr. | Tun | Erwartet |
|---|---|---|
| 1 | Startseite ansehen | Kacheln: 11 Zeitfenster, 29 auffällige Tage, grösstes Fenster +13.6 % (09.01. bis 14.01.2024, 135 GWh), Median der absoluten Abweichung 2.6 % |
| 2 | Regler «Schwelle» auf 15 ziehen | 4 Zeitfenster, 10 auffällige Tage. **Das Balkendiagramm bleibt sichtbar** (das war der Fehler vom 8.12.) |
| 3 | Regler zurück auf 10 | wieder 11 Zeitfenster, Diagramm sichtbar |
| 4 | In der Tabelle die Zeile 20.04.2024 bis 24.04.2024 anklicken | Darunter erscheint ein Liniendiagramm mit den Viertelstunden. Text: So, 21.04.2024, 5'682 MW, erwartet 4'829 MW aus 11 vergleichbaren Tagen, +17.7 % |
| 5 | Im Feld «Tag im Fenster» einen anderen Tag wählen | Diagramm zeichnet neu und bleibt sichtbar |
| 6 | Ansicht «Jahresverlauf», Tagesart auf «Samstag» stellen | Diagramm zeichnet neu, erste Kachel nennt 52 Tage |
| 7 | Ansicht «Zeiträume vergleichen» | Zwei Zeiträume mit Kennzahlen, keine Fehlermeldung |
| 8 | Ansicht «Tagesprofile» | Drei Linien. Tabelle: Werktag 254 Tage, Samstag 52, Sonn-/Feiertag 60 |
| 9 | Ansicht «Daten und Qualität» | Vertragsprüfung «passt», Vertragsversion 1.0, 366 Tage, 35'136 Viertelstunden, drei Prüfsummen |
| 10 | http://localhost:5000/health öffnen | `"status":"ok"` |
| 11 | Fusszeile am unteren Rand | «Letzte Abfrage … ms auf dem Server», Wert deutlich unter 100 |

### Aufräumen nach dem Prüfen

`run_teil2.py` schreibt `teil2/data/serving.sqlite` neu (anderer Zeitstempel). Die Tests allein ändern keine Projektdatei. Unter einer anderen Python-Version können sich in `teil2/results/auswertung.json` die letzten Nachkommastellen ändern. Beides nicht committen:

```bash
git status
git restore teil2/data teil2/results
```

## 2. Eine Zahl von Hand nachrechnen (alle drei)

Damit jede Person ihren Teil im Kolloquium erklären kann. Das Skript `handprobe.py` listet nur die Tage, die in die Rechnung eingehen. Rechnen müsst ihr selbst.

```bash
.venv/bin/python reviews/nachrechnung/handprobe.py 2024-04-21          # macOS, Linux
.\.venv\Scripts\python.exe reviews\nachrechnung\handprobe.py 2024-04-21  # Windows
```

| Wer | Tag | Aufgabe | Kontrolle |
|---|---|---|---|
| Erik (Kennzahl) | `2024-04-21` und `2024-01-01` | Abschnitt 1 der Ausgabe: Median der gelisteten Tage bestimmen, dann (Leistung − Median) / Median × 100 | 21.04.: Median 4'828,8 MW, +17,7 %. 01.01.: Median 6'665,1 MW aus 4 Tagen, −14,0 % |
| Hebert (Hypothesentest) | `2024-03-29` und `2024-01-01` | Abschnitt 2 der Ausgabe: Mittelwert der Tage, die zählen. Differenz in MW und in Prozent | Karfreitag: 6'077,7 MW, −726 MW, −12,0 %. Neujahr: 7'966,0 MW aus nur 2 Tagen, −2'233 MW, −28,0 %. Gleiche Werte in `teil2/results/feiertage_paare.csv` |
| Kashif (Abfragen) | 31.03.2024 und 27.10.2024 | Ohne Skript: im Dashboard unter «Zeiträume vergleichen» bei Zeitraum A zuerst «Bis» auf den 31.03. und dann «Von» auf den 31.03. stellen, bei Zeitraum B ebenso den 27.10. (in der anderen Reihenfolge erscheint kurz der Hinweis «Startdatum muss vor dem Enddatum liegen»). Zeile «Dauer (Stunden)» lesen. Dann mittlere Leistung selbst rechnen: Energie in GWh × 1000 / Stunden | 23 und 25 Stunden (Zeitumstellung). Der eigene Wert trifft die Zeile «Mittlere Leistung (MW)» auf 1 bis 2 MW genau, weil die Energie nur mit einer Nachkommastelle angezeigt wird (4'875 und 4'950 MW) |

Zusatz für Hebert: den Test in zwei Sätzen erklären können. Acht Differenzen, alle negativ. Wäre es Zufall, wäre jedes Vorzeichen wie ein Münzwurf: 2⁸ = 256 Möglichkeiten, nur eine ist so extrem, also p = 1/256.

## 3. Docker (Kashif)

Stand 8.12.: Der Build ist auf GitHub mit dem offiziellen Image bereits durchgelaufen (Branch `ci-docker-test`, Datei `.github/workflows/docker-pruefen.yml`). Offen ist nur noch der Lauf auf einem eigenen Rechner.

Voraussetzung: Docker Desktop ist installiert und gestartet.

```bash
docker compose up --build
```

| Prüfen | Erwartet |
|---|---|
| Build | Läuft ohne Fehler durch, danach startet gunicorn. Die 27 Tests laufen im Build mit; schlägt einer fehl, bricht der Build ab. Sichtbar wird die Zeile `Ran 27 tests` mit `docker compose build --progress=plain` |
| http://localhost:5000 und `/health` | Dashboard wie in Teil 1, `"status":"ok"` |
| Zweites Terminal: `docker compose ps` | Status `healthy` (nach etwa 30 Sekunden) |
| Erstes Terminal: Strg+C | Container stoppt in etwa einer Sekunde, nicht erst nach zehn |
| Aufräumen | `docker compose down` |

Unter macOS bei belegtem Port in `docker-compose.yml` die Zeile `"5000:5000"` auf `"5001:5000"` ändern.

Läuft alles: In README, Bericht Abschnitt 7 und auf Folie 11 den Satz zum Docker-Build durch Rechner und Datum ersetzen. Der Titel von Folie 11 darf dann wieder «lokal und im Container» heissen. Läuft es nicht: Fehlermeldung notieren, der heutige Wortlaut bleibt richtig.

## 4. Speichertest (Kashif)

Erst nach dem Commit aus Teil 0 ausführen. Der Lauf überschreibt die Referenzwerte, auf denen Bericht und Folien beruhen.

```bash
.venv/bin/python -m pip install -r requirements.txt     # matplotlib für die Abbildung
.venv/bin/python run_teil2.py --speichertest            # einige Minuten
```

Unter Windows steht in beiden Zeilen `.\.venv\Scripts\python.exe` statt `.venv/bin/python`.

Danach die eigene Ergebnisdatei unter neuem Namen sichern und die Referenz wiederherstellen:

```bash
cp teil2/results/speichertest.json teil2/results/speichertest_kashif.json                        # Windows: copy statt cp
cp teil2/results/speichertest_messungen.csv teil2/results/speichertest_messungen_kashif.csv      # Windows: copy statt cp
git restore teil2/data teil2/results
git add teil2/results/speichertest_kashif.json teil2/results/speichertest_messungen_kashif.csv
```

`git restore` verwirft alles Übrige, was der Lauf unter `teil2/results/` geschrieben hat. Deshalb zuerst beide Dateien kopieren.

Notieren: Rechner, Prozessor, Betriebssystem, Python-Version und aus der Datei für 18 Jahre der p95 von A3 mit Serving-Tabellen. Die Zeiten schwanken stark zwischen Rechnern, bisher zwischen 91 und 181 ms. Ob eure Zahl die Referenz in Bericht und Folien ersetzt, entscheidet ihr nach dem Kolloquium zusammen mit Befund 12.

## 5. Ergebnis eintragen (alle drei)

Jede Person füllt ihre Zeile in der Tabelle am Schluss von `KI_NUTZUNG.md` aus. Nur eintragen, was wirklich gemacht wurde. Vorlage zum Ausfüllen:

```text
Selbst ausgeführt und geprüft:
  Rechner und System: …            (z. B. Windows 11, Python 3.13.1)
  Datum: …
  Tests: 27 bestanden / Fehler: …
  run_teil2.py: 11 Zeitfenster, n = 8, p = 0,0039 gesehen: ja / nein
  Dashboard: Prüfpunkte 1 bis 11 erfüllt / Abweichung bei Nr. …
  Von Hand nachgerechnet: … (Tag, eigener Wert, Wert im Projekt)
  Nur Kashif: Docker-Build … , Speichertest A3 bei 18 Jahren p95 … ms
Eigene Änderungen und Entscheidungen:
  … (z. B. Entscheide vom 8.12. zu den Review-Befunden, eigene Formulierungen in Folien und Bericht)
Weitere KI-Nutzung:
  Review vom 8.12. mit … (Modell), Schwerpunkt …, … Befunde, davon … übernommen
```

Danach in `AUFGABEN.md` den Status der erledigten Aufgaben nachführen und beides committen und pushen.

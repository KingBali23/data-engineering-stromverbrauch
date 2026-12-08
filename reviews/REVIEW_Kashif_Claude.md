# Review Schwerpunkt B: Technik, Speicher und Deployment

Kashif Ahmed · Modell: Claude (Anthropic, Fable 5.2) · 8. Dezember 2026 · geprüft: ZIP `data-engineering-stromverbrauch-teil2-zwischenstand` (Stand 5.12.2026), gearbeitet nur auf Kopien, keine Projektdatei geändert.

Zur Unabhängigkeit: Dieses Review stammt aus derselben Modellfamilie wie der Ersteller, blinde Flecken können sich decken. Meine Laufzeiten entstanden in einer Linux-Umgebung desselben Typs wie der Referenzlauf (Python 3.13.18, SQLite 3.53.1, 2 Kerne). Sie ersetzen Aufgabe A4 nicht.

## 1. Urteil in fünf Sätzen

1. Für den 8.12. ist der Stand mit einer kleinen Korrektur abgabereif: 28 Tests bestehen, `run_teil2.py` erzeugt `auswertung.json` und beide CSV byte-identisch neu, und alle Speichertest-Zahlen in README, Bericht und Folien stimmen mit `speichertest.json` überein.
2. Vortragsreif für den 16.12. ist der Teil von Kashif noch nicht, weil die Demo an einem Fehler der Oberfläche scheitert und die Kernaussage zu F3 nicht hält.
3. Am dringendsten ist B-01: Jedes Diagramm verschwindet, sobald es ein zweites Mal gezeichnet wird, also genau bei Schritt 3 des Demo-Drehbuchs (Schwelle auf 15 %), und die Korrektur kostet fünf Minuten.
4. Danach kommt B-02: «SQLite reicht» und «an der Grenze» widersprechen der eigenen Regel (p95 ≤ 100 ms, gemessen 126 ms) und sind nicht stabil (meine zwei Läufe: 91 und 94 ms), der Wortlaut auf Folie 10, in README und Bericht muss deshalb vor der heutigen Abgabe angepasst werden.
5. Drittens B-03: Das unveränderte Dockerfile baut und startet bei mir fehlerfrei, aber nur auf einem Ersatz-Basisimage, also heute A3 auf Docker Desktop ausführen, `exec` ergänzen (sonst dauert das Stoppen 10 Sekunden) und bis dahin den Titel von Folie 11 entschärfen.

## 2. Befunde

| Nr. | Schwere | Befund | Aufwand | Frist |
|---|---|---|---|---|
| B-01 | kritisch | Diagramme verschwinden beim zweiten Zeichnen | 10 Min. | vor 8.12. |
| B-02 | wichtig | Aussage zu F3 widerspricht der eigenen Regel und hängt vom Lauf ab | 30 Min. | vor 8.12. |
| B-03 | wichtig | Docker: Stoppen dauert 10 s, `/app` beschreibbar, Folie 11 sagt «läuft im Container» | 10 Min. plus A3 | vor 8.12. |
| B-04 | wichtig | Jahr ohne Feiertagsdaten wird ohne Fehlermeldung gebaut | 10 Min. | vor 13.1., zwingend vor C2 |
| B-05 | wichtig | Vertragsprüfung erkennt geänderte Referenzdaten und Festlegungen nicht | 15 Min. | vor 16.12. |
| B-06 | wichtig | A3 über 18 Jahre: kleinste Abhilfe gemessen (76 ms auf 15 ms) | 45 Min. | vor 16.12. oder als C3 |
| B-07 | wichtig | Gleichzeitige Zugriffe und HTTP fehlen in Anforderung und Messung | 30 Min. Text, 1 bis 2 Std. Messung | Text vor 16.12., Messung vor 13.1. |
| B-08 | klein | «Alle fünf direkten Abfragen über 100 ms» gilt nur ohne passenden Index | 10 Min. | vor 16.12. |
| B-09 | klein | Feiertagsnamen und Metadaten gelangen unmaskiert ins HTML | 10 Min. | vor 16.12. |
| B-10 | klein | Übertragbarkeit: Zeilenenden, `py -3.12`, Port 5000 | 15 Min. | `.gitattributes` vor dem ersten Push |
| B-11 | klein | Sammelpunkt Kleinigkeiten | je 5 Min. | vor 13.1. |

Alle Korrekturen aus Anhang A habe ich zusammen auf eine frische Kopie angewendet: 20 bestehende und 5 neue Tests bestehen, `feiertage_paare.csv` und `feiertage_anteil.csv` bleiben identisch, `auswertung.json` ändert sich nur im Feld `contract_version`, und das Image baut und startet.

### B-01 (kritisch) Diagramme verschwinden beim zweiten Zeichnen

- **Fundstelle:** `teil2/web/static/app.js:75`, `:113`, `:134`, `:163`. Betroffen: Demo-Drehbuch Schritt 3 (`presentation/STICHWORTE_TEIL2.md:56`), `README.md:93` («umgesetzt, im Browser geprüft»), `KI_NUTZUNG.md:56` («Sichtprüfung aller fünf Ansichten»).
- **Beleg (ausgeführt, Chrome ohne Oberfläche):** Nach dem Laden hat `#f-chart` 366 Balken. Nach Schwelle 15 %, nach Tabwechsel und zurück, nach neuem Datum: 0 SVG-Elemente, leere Fläche. Gleiches Verhalten im Jahresverlauf (Tagesart wechseln), in den Tagesprofilen (Datum ändern) und im Detail (anderen Tag wählen). Kacheln und Tabellen stimmen weiter, im Browser erscheint kein Fehler.
- **Ursache:** Vor `Plotly.react` steht jeweils `el("…").innerHTML = ""`. Plotly merkt sich das Diagramm am Element und aktualisiert beim zweiten Aufruf nur noch Knoten, die gerade gelöscht wurden.
- **Korrektur:** An den vier Stellen `Plotly.purge("<id>");` vor das Leeren setzen, zum Beispiel Zeile 75: `Plotly.purge("f-chart"); el("f-chart").innerHTML = "";`. Geprüft: Danach zeichnen alle vier Diagramme in allen zehn getesteten Zuständen.
- **Gegenprobe für die Gruppe:** In jeder Ansicht zweimal etwas ändern. Das Diagramm muss stehen bleiben. Diese Probe gehört in A1 und B3.

### B-02 (wichtig) Aussage zu F3 widerspricht der eigenen Regel und hängt vom Lauf ab

- **Fundstelle:** `README.md:21`, `docs/PROJEKTBERICHT_TEIL2.md:15` und `:174`, Folie 10 (Titel und Kachel «126 ms … an der Grenze»), `presentation/STICHWORTE_TEIL2.md:21` und `:46`, `docs/ANFORDERUNGSABGLEICH_TEIL2.md:27`.
- **Beleg 1 (gelesen):** `speichertest.json` meldet `decision.serving_tables_meet_slo: false`. A3 bei 18 Jahren: Median 124,1 ms, p95 126,1 ms, 20 von 30 Läufen über 100 ms. Nach der Regel aus Bericht Abschnitt 2 ist das ein «verfehlt», kein «an der Grenze».
- **Beleg 2 (ausgeführt):** Die 30 Einzelwerte des Referenzlaufs in `speichertest_messungen.csv` liegen auf zwei Stufen: 10 Werte bei 76 bis 93 ms, 20 Werte bei 120 bis 131 ms. In meinen Läufen liegen 29 von 30 Werten zwischen 72 und 97 ms. Die Abfrage selbst braucht rund 76 ms, die zweite Stufe ist ein Zustand der Maschine.

| A3, Serving-Tabellen, 18 Jahre | Median | p95 | Läufe über 100 ms | Regel |
|---|---|---|---|---|
| Referenzlauf 5.12. | 124,1 ms | 126,1 ms | 20 von 30 | verfehlt |
| Mein Lauf 1 (8.12.) | 77,1 ms | 91,0 ms | 1 von 30 | erfüllt |
| Mein Lauf 2 (8.12.) | 76,4 ms | 93,8 ms | 1 von 30 | erfüllt |

- **Korrektur, Wortlaut ohne Codeänderung:**
  - `README.md:21`: «Mit Serving-Tabellen erfüllen bis 10 Jahre alle sechs Abfragen das Ziel von 100 ms. Bei 18 Jahren erfüllen es fünf. Das Stundenprofil liegt je nach Lauf bei 91 bis 126 ms (p95) und erfüllt die Regel nicht verlässlich.»
  - Folie 10, Titel: «SQLite reicht bis 10 Jahre sicher, bei 18 Jahren verfehlt das Stundenprofil das Ziel in einem von drei Läufen». Kachel: «91 bis 126 ms · Stundenprofil über 18 Jahre, drei Läufe».
  - Bericht `:15` und `:174` sinngemäss. Falls B-06 umgesetzt und selbst gemessen ist, darf der alte Titel bleiben.
- **Korrektur, Messung:** Den Speichertest dreimal laufen lassen, jede Ergebnisdatei aufbewahren (heute überschreibt jeder Lauf die vorige) und im Bericht den schlechtesten p95 nennen.
- **Bei A4 mitziehen** (mehr Stellen als in `AUFGABEN.md` genannt): `README.md:21`, Bericht `:15`, `:158` (Umgebung), `:162` bis `:177`, `:183`, Folie 10 samt Abbildung `05_speichertest.png` (braucht matplotlib aus `requirements.txt`), Folie 14, `STICHWORTE_TEIL2.md:46`, `ANFORDERUNGSABGLEICH_TEIL2.md:27`, `REVIEW_README.md:72`.

### B-03 (wichtig) Docker: Build läuft, drei Nachbesserungen

- **Ausgeführt:** Unverändertes `Dockerfile` und `docker-compose.yml`. Build 10 von 10 Schritten, Build-Kontext 18 MB, 20 Tests im Image bestanden, `docker compose up`: `/health` meldet ok, Healthcheck «healthy», Prozesse laufen als `dashboard`, gunicorn 27.0.1 unter Python 3.12.3.
- **Einschränkung:** Docker Hub war aus meiner Umgebung nicht erreichbar. Als `python:3.12-slim` diente ein lokal gebautes Ersatzimage (Ubuntu 24.04, Python 3.12.3, Pakete aus vorab geladenen Wheels). Nicht geprüft sind das offizielle Image, `pip install` aus dem Netz während des Builds und Docker Desktop. A3 bleibt nötig.
- **(a) Stoppen dauert 10 s.** `Dockerfile:27`: `sh -c` bleibt Prozess 1 und reicht das Stoppsignal nicht an gunicorn weiter. Gemessen: `docker compose stop` 10,2 s, Exit-Code 137. Korrektur: `"exec gunicorn --bind …"`. Gemessen danach: 0,5 s, Exit-Code 0. Auf dem offiziellen Image bitte bei A3 gegenprüfen.
- **(b) `/app` ist für die Anwendung beschreibbar.** `Dockerfile:23`: `chown -R dashboard /app` gibt dem Benutzer Schreibrecht auf Code und Datenbanken (`touch /app/x` gelingt) und kopiert alles in eine zweite Schicht (18,6 MB). Korrektur: `chown` streichen, `useradd --create-home dashboard` behalten. Geprüft: Anwendung läuft, `touch` wird verweigert. gunicorn schreibt nur nach `/tmp` und in `~/.gunicorn/gunicorn.ctl`, deshalb braucht der Benutzer sein Home-Verzeichnis.
- **(c) Folie 11 behauptet mehr als belegt.** Titel «Das Dashboard läuft als Flask-Anwendung lokal und im Container», `STICHWORTE_TEIL2.md:22` «Läuft lokal und im Container». Bis A3 auf einem Rechner der Gruppe gelaufen ist: «Das Dashboard läuft lokal als Flask-Anwendung, der Container ist vorbereitet». Nach A3: Titel lassen, den Satz «Der Docker-Build ist noch nicht ausgeführt» durch Rechner und Datum ersetzen. Gleiches gilt für Bericht `:200` und `:202`.

### B-04 (wichtig) Jahr ohne Feiertagsdaten wird ohne Fehlermeldung gebaut

- **Fundstelle:** `teil2/build_serving.py:79` bis `:82`. Fehlt ein Datum in der Feiertagstabelle, gilt `holiday_share = 0.0`.
- **Beleg (ausgeführt):** Synthetische Kern-Datenbank 2009 bis 2026, `build()` läuft ohne Meldung durch. 2025: 261 Werktage, 52 Sonn-/Feiertage, kein Tag mit Feiertagsanteil. 2024 daneben: 254 und 60. Jeder Feiertag ausserhalb 2024 wäre ein Werktag und stünde in der Liste der auffälligen Tage. Das ist der Fehler, den F2 beheben soll.
- **Korrektur:** Anhang A, `build_serving.py` (Abbruch mit `ValueError`, für den Speichertest abschaltbar). Der Test in Anhang B schlägt am heutigen Stand fehl und besteht danach.

### B-05 (wichtig) Vertragsprüfung erkennt geänderte Referenzdaten und Festlegungen nicht

- **Fundstelle:** `teil2/build_serving.py:145` bis `:148`. Geprüft werden nur `contract_version` und `core_db_sha256`. `README.md:88` nennt «Vertrag und Prüfsummen: umgesetzt, getestet», Bericht `:182` nennt die Prüfung als Schutz vor veralteten Tabellen.
- **Beleg (ausgeführt):** Serving-Tabellen bauen, danach `WINDOW_DAYS = 21` setzen: `check_current` meldet keinen Fehler. Die Prüfsummen der beiden CSV und die drei Festlegungen stehen in `serving_metadata`, werden aber nie verglichen. Fehlt die Kern-Datenbank, besteht die Prüfung ebenfalls (`:147`). Eine leere Serving-Datei beendet den Start mit `sqlite3.OperationalError` (`teil2/app.py:35` fängt den Fall nicht).
- **Folge heute:** Korrigiert Hebert bei A5 die Feiertagstabelle, zeigt das Dashboard weiter die alten Tagesarten und meldet «passt».
- **Korrektur:** Anhang A, `build_serving.py` und `app.py`. Zusammen mit `.gitattributes` aus B-10 einführen, sonst weicht die Prüfsumme der CSV unter Windows ab. Bis dahin gilt: nach jeder Änderung unter `data/reference/` oder in `teil2/config.py` `python run_teil2.py` ausführen. `data/reference/manifest.json` wird von keinem Code verglichen und muss nach einer Korrektur von Hand nachgeführt werden.

### B-06 (wichtig) A3 über 18 Jahre: kleinste Abhilfe

- **Ursache (ausgeführt, `EXPLAIN QUERY PLAN`):** `queries.py:104` bis `:109` liest rund 158'000 Stundenzeilen, schlägt für jede den Tag nach und sortiert alles für `GROUP BY` in einem temporären B-Baum. SQLite stösst hier nicht an eine Grenze, die Abfrage ist ungünstig gebaut.
- **Gemessen** (18 Jahre synthetisch, 30 Messungen je Variante nach 3 Aufwärmläufen, neue Verbindung je Aufruf, Ergebnis mit heute verglichen):

| Variante | Änderung | Median | p95 | Ergebnis gleich |
|---|---|---|---|---|
| heute | | 76 ms | 82 ms | |
| nur SQL: `FROM serving_day d CROSS JOIN serving_day_hour h` | 1 Zeile | 59 ms | 68 ms | ja |
| `day_type` als Spalte in `serving_day_hour`, ohne Join | Schema, Aufbau, Abfrage | 57 ms | 61 bis 67 ms | ja |
| dazu Index `(day_type, hour, date, intervals, end_use_mwh)` und `INDEXED BY` | plus 2 Zeilen | **15 ms** | **15 bis 22 ms** | ja |
| Monatstabelle je Tagesart und Stunde (15'552 Zeilen), nur ganze Monate | neue Tabelle, Randtage zusätzlich | 2 ms | 3 ms | ja |

- **Empfehlung:** Die vierte Zeile. Sie ist die kleinste Änderung mit Abstand zum Ziel auch im langsamen Zustand der Maschine (Faktor 1,6). Die ersten beiden Varianten reichen dafür nicht. Die Monatstabelle (C3) ist schneller, braucht aber eine eigene Behandlung der Randtage bei freien Datumsgrenzen.
- **Preis:** Die Abfrage über ein Jahr braucht 6,4 statt 3,6 ms. Die Serving-Datenbank wächst von 0,35 auf 0,8 MiB (ein Jahr) und von 5,8 auf 13,6 MiB (18 Jahre). Der Neuaufbau über 18 Jahre dauert 1,1 statt 0,95 s.
- **Korrektur:** Anhang A (`serving_schema.sql`, `build_serving.py`, `queries.py`, `config.py`). Danach `python run_teil2.py`, Tests, Speichertest neu, Datenwörterbuch ergänzen.

### B-07 (wichtig) Gleichzeitige Zugriffe und HTTP fehlen in Anforderung und Messung

- **Fundstelle:** Bericht `:139` («wenige … gleichzeitig»), `:228` (Grenze 6), `teil2/web/static/app.js:200` (Standardzeitraum ist der gesamte Bestand), `teil2/queries.py:60` (`SELECT *`), `Dockerfile:27` (zwei synchrone Worker).
- **Beleg (ausgeführt):** gunicorn mit 2 Workern auf der synthetischen 18-Jahres-Datenbank, Aufrufe über HTTP. Client und Server liefen auf derselben Maschine mit 2 Kernen, die Werte zeigen die Grössenordnung.

| Aufruf über 18 Jahre | Serverzeit (Median) | HTTP einzeln (Median) | Antwortgrösse | HTTP p95 bei 4 gleichzeitig | bei 8 gleichzeitig |
|---|---|---|---|---|---|
| A1 `/api/daily` | 17 ms | 48 ms | 2,2 MiB | 104 ms | 167 ms |
| A3 `/api/profile` | 77 ms | 78 ms | 6 KiB | 137 ms | 187 ms |
| A4 `/api/windows` | 20 ms | 24 ms | 229 KiB | 76 ms | 128 ms |
| A2 `/api/summary` | 1 ms | 2 ms | unter 1 KiB | 54 ms | 127 ms |

- **Deutung:** Die Serverzeit je Abfrage bleibt unter Last gleich, SQLite ist nicht der Engpass. Die Wartezeit entsteht vor den zwei Workern, bei A1 zusätzlich durch 2,2 MiB JSON. Eine Ansicht löst ein bis zwei Aufrufe aus, drei Personen erzeugen also schnell vier gleichzeitige.
- **Korrektur:** In Bericht 5.1 «wenige» beziffern (Vorschlag: bis drei Personen gleichzeitig) und festhalten, dass die 100 ms nur den Datenbankanteil betreffen. Vor dem 13.1. eine kleine Lastmessung ergänzen. Mit der Mehrjahresansicht (C5) den Standardzeitraum der Ansichten auf das letzte Jahr setzen und für A1 nur die Spalten liefern, die das Diagramm braucht. Die beiden letzten Punkte sind Vorschläge, nicht gemessen.

### B-08 (klein) «Alle fünf direkten Abfragen über 100 ms» gilt nur ohne passenden Index

- **Fundstelle:** Bericht `:15`, `STICHWORTE_TEIL2.md:46` und `:86`. Der Index `idx_measurement_date_hour(date, hour)` aus `sql/schema.sql` deckt die Abfragen nicht ab, jede Indexzeile führt zu einem Sprung in die Tabelle.
- **Beleg (ausgeführt, 18 Jahre, Median):**

| Direkt aus Viertelstunden | wie gemessen | mit Index `(date, hour, end_use_kwh, end_use_mw)` |
|---|---|---|
| A1 Tagesverlauf | 112 ms | 63 ms |
| A2 Zeitraumkennzahlen | 103 ms | 53 ms |
| A3 Stundenprofil | 247 ms | 197 ms |
| A4 Auffällige Zeitfenster | 201 ms | 139 ms |
| A6 Monatswerte | 225 ms | 175 ms |

  Die Kern-Datenbank wächst dabei von 223,5 auf 246,9 MiB. A2 direkt liegt schon ohne Index an der Regel (meine Läufe: Median 99,5 und 104,8 ms).
- **Zur Gleichwertigkeit (ausgeführt für 2024):** A1, A2 und A6 liefern dieselben Werte wie die Serving-Varianten. A1 direkt liefert aber 5 statt 16 Spalten und keinen Erwartungswert, A3 direkt 48 statt 72 Zeilen, A4 direkt 13 Fenster mit 36 Tagen statt 11 mit 29. Bericht `:171` nennt A3 und A4, A1 fehlt dort. Der Schluss «materialisieren» hält trotzdem, weil die direkte Variante eher zu günstig gemessen ist.
- **Korrektur, Wortlaut:** «Direkt aus den Viertelstunden überschreiten bei 18 Jahren A3, A4 und A6 das Ziel deutlich, auch mit einem zusätzlichen abdeckenden Index (140 bis 200 ms). A1 und A2 lägen mit diesem Index darunter, rechnen direkt aber weder Erwartungswert noch Kennzahl.»
- **Nebenbefund:** `benchmark_speicher.py:89` führt `ANALYZE` aus, die echte Kern-Datenbank hat keine Statistik. A3 direkt bekommt dadurch im Test einen anderen Abfrageplan als im Projekt.

### B-09 (klein) Daten gelangen unmaskiert ins HTML

- **Fundstelle:** `teil2/web/static/app.js:83` (Feiertagsnamen), `:184` (Metadaten), `:198` (Vertragsversion, Erstellzeit).
- **Beleg (ausgeführt):** In einer Kopie der Feiertagstabelle den Namen «Neujahrstag» durch `<img src=x onerror="window.__xss=1">Neujahrstag` ersetzt, neu gebaut, Startansicht geladen: Das Element steht in der Tabelle, das Skript wurde ausgeführt. URL-Parameter gelangen dagegen nirgends ins HTML, Fehlermeldungen laufen über `textContent`.
- **Gewicht:** Die Daten stammen aus eigenen Dateien, das Risiko ist klein. Es wächst mit C2, wenn Feiertagstabellen für weitere Jahre erzeugt werden.
- **Korrektur:** Anhang A, Funktion `esc` und zwei Aufrufe. Zeile 198 analog.

### B-10 (klein) Übertragbarkeit (gelesen, nicht ausgeführt)

- **Zeilenenden.** Es gibt keine `.gitattributes`. Git für Windows wandelt mit der üblichen Einstellung `core.autocrlf=true` beim Auschecken LF in CRLF. `referenzdaten.py:28` bildet die Prüfsumme über die Bytes, die Prüfsumme der Feiertagstabelle weicht dann von `manifest.json` ab. Mit B-05 würde das Dashboard «veraltet» melden. Korrektur vor dem ersten Push: Datei `.gitattributes` mit den Zeilen `*.csv text eol=lf`, `*.json text eol=lf`, `*.sql text eol=lf`, `*.sqlite binary`, `*.xlsx binary`.
- **`README.md:32`.** `py -3.12` scheitert, wenn nur Python 3.13 installiert ist, obwohl das README «3.12 oder neuer» zulässt. Korrektur: `py -3 -m venv .venv`.
- **Port 5000 unter macOS.** Dort belegt in der Standardeinstellung der AirPlay-Empfänger den Port. Ausweg: `PORT=5001 python -m teil2.app` (`app.py:115` liest die Variable) und in `docker-compose.yml` `"5001:5000"`. Wichtig für den Demo-Rechner (B3).
- **Neuaufbau unter Windows.** `build_serving.py:128` ersetzt die Datei. Hält eine laufende Anfrage sie offen, bricht der Aufbau mit `PermissionError` ab, die alte Datei bleibt gültig.
- **In Ordnung:** Alle Dateizugriffe unter `teil2/` nennen `encoding="utf-8"`, `tzdata` ist für `zoneinfo` angegeben, gunicorn ist unter Windows ausgenommen, Datenbankpfade laufen über `as_uri()`.

### B-11 (klein) Kleinigkeiten

- `teil2/app.py:11` verweist auf `README_TEIL2.md`. Die Datei gibt es nicht, gemeint ist `README.md`.
- `teil2/data/serving.sqlite` liegt im Repository und ändert sich bei jedem Lauf (`built_at_utc`). Entweder in `.gitignore` aufnehmen oder bewusst einchecken.
- `requirements-teil2.txt` legt nur Flask, gunicorn und tzdata fest. Werkzeug 3.1.9, Jinja2 3.1.6, click 8.5.1, MarkupSafe 3.0.4, itsdangerous 2.2.0 und blinker 1.9.0 kamen bei mir ohne Festlegung dazu. Für die Schlussabgabe `pip freeze` ablegen.
- Bericht `:15` und `:184`, `AUFGABEN.md` C4: «ab etwa acht Jahren». Genau sind 8 Jahre 99,9 MiB (knapp darunter) und 9 Jahre 112 MiB. GitHub warnt bereits ab 50 MiB, also ab 5 Jahren (62 MiB).
- Die synthetischen Jahre legen die Werte von 2024 auf verschobene Wochentage. Die Kennzahl findet darin 48 bis 64 Fenster je Jahr statt 10 bis 14 (2018 und 2024 beginnen beide an einem Montag). A4 ist damit eher zu ungünstig gemessen. Die synthetische Datenbank darf nie im Dashboard gezeigt werden.
- `app.js:18`: Antwortet der Server ohne JSON (404, 500), erscheint ein Parserfehler statt eines Hinweises. Nach einem Eingabefehler bleibt der alte Inhalt unter der Meldung stehen.
- `kennzahl.py:90`: Die «mittlere Abweichung» eines Fensters ist das ungewichtete Mittel der Tagesprozente. 2024 ohne Wirkung.
- Das Dashboard zeigt Zahlen nach `de-CH` mit Dezimalpunkt («13.6 %»), Bericht und Folien mit Komma. Für die Demo wissen.

## 3. Abgleich der Kernzahlen

| Grösse | Erwartet | Mein Wert | Urteil |
|---|---|---|---|
| Tage, Viertelstunden, Endverbrauch | 366, 35'136, 53'369'088,86 MWh | 366, 35'136, 53'369'088,86 MWh (eigenes SQL auf `electricity.sqlite`). Zelle C14 der Swissgrid-Datei: 53'369'088,8645 | stimmt |
| Tagesarten | 254, 52, 60 | 254, 52, 60 | stimmt |
| Zeitfenster bei 10 % | 11 Fenster, 29 Tage | 11, 29 (Neulauf und Dashboard) | stimmt |
| Grösstes Fenster | 09.01. bis 14.01., +13,6 %, +134,6 GWh | +13,57 %, +134,6 GWh | stimmt |
| Erwartungswert 21.04. und 01.01. | nicht vorgegeben | ohne Projektcode nachgerechnet: 4'828,8 MW aus 11 Tagen (+17,7 %) und 6'665,1 MW aus 4 Tagen (−14,0 %), gleich wie `serving_day` | stimmt |
| Feiertagstest | n = 8, −1'207 MW, −18,1 %, p = 0,0039 | 8, −1'207,1 MW, −18,06 %, alle acht negativ, p = 1/256 (aus der CSV nachgerechnet) | stimmt |
| Acht Feiertage einzeln | Bericht 4.2, Folie 13 | alle acht Zeilen gleich wie `feiertage_paare.csv` | stimmt |
| Gewöhnliche Werktage | n = 242, −7,5 bis +7,8 % | 242, −7,48 bis +7,76 % (Neulauf identisch, nicht unabhängig nachgerechnet) | stimmt |
| Feiertagsanteil und Differenz | ρ = −0,87, n = 20 | −0,870, 20 (Neulauf identisch) | stimmt |
| Top 10 der Abweichungen | 6 ohne, 0 mit | 6, 0 | stimmt |
| Speichertest 18 Jahre, p95, Serving | A1 27, A2 2, A3 126, A4 34, A5 2, A6 4 ms | Datei: 27,5 / 2,0 / 126,1 / 33,8 / 1,9 / 3,9. Mein Lauf 1: 18 / 2 / 91 / 27 / 1 / 3. Lauf 2: 19 / 2 / 94 / 23 / 1 / 4 | Zahlen stimmen mit der Datei. A3 ist nicht reproduzierbar über 100 ms (B-02) |
| Dateigrössen und Neuaufbau | 223,5 MiB, 5,8 MiB, 1,3 s | 223,5 MiB, 5,75 MiB, 0,9 und 1,0 s | stimmt, Zeit schwankt |
| Tests | 20 und 8 | 20 und 8 bestanden, 20 auch im Image unter Python 3.12 | stimmt |

## 4. Antworten auf die Prüfpunkte

### 4.1 Prüfpunkte für alle Schwerpunkte, aus Sicht B

1. **Zahlen.** Keine Abweichung zwischen `teil2/results/` und README, Bericht Abschnitt 5 oder den Folien 3, 6 bis 10, 13 und 14. Einzige Unschärfe: «ab etwa acht Jahren» (B-11).
2. **Trägt die Antwort die Feedback-Frage?** F1 und F2: ja, soweit ich das technisch beurteile. Die Antwort auf «Wirkung auf das Werktagsprofil» nennt auch den kleinen Befund (−0,44 %). F3: Die sechs Abfragen und die Tabelle der Anforderungen beantworten die Frage erkennbar. Es fehlen eine Zahl für gleichzeitige Zugriffe (B-07), die Aktualisierung im laufenden Betrieb (Rückfrage 4) und die Richtigkeit über mehrere Jahre (B-04). Die Schlussfolgerung passt nicht zur eigenen Regel (B-02).
3. **Begründet F3 eine Entscheidung?** Ja: materialisieren, vollständiger Neuaufbau, SQLite bleibt. Schwach ist der Schritt von «Regel bei 18 Jahren verfehlt» zu «SQLite bleibt». Vorschlag, mit vorhandenem Code prüfbar: «Die Regel ist bis 10 Jahre erfüllt. Bei 18 Jahren verfehlt sie nur A3, und zwar wegen eines Sortierschritts über 158'000 Stundenzeilen. Mit einem Index in Gruppierreihenfolge sinkt A3 auf 15 ms. Die Entscheidung heisst deshalb: SQLite bleibt, die Serving-Tabelle bekommt einen Index.»
4. **Geplantes als geplant bezeichnet?** Meistens ja. Ausnahmen: Titel von Folie 11 und `STICHWORTE_TEIL2.md:22` (B-03), Titel von Folie 10 (B-02), `README.md:88` «Prüfsummen … getestet» (B-05), `README.md:93` «im Browser geprüft» (B-01).

### 4.2 Aufbau der Serving-Tabellen

- **Idempotent:** ja. Neulauf ergibt dieselben 366 und 8'783 Zeilen, nur `built_at_utc` ändert sich.
- **Atomar:** ja unter Linux (temporäre Datei, Prüfungen, `replace`). Unter Windows siehe B-10.
- **Fehlende Feiertagstabelle:** `FileNotFoundError` vor dem Anlegen der temporären Datei, keine Reste.
- **Jahr ohne Feiertagsdaten:** stiller Fehler (B-04).
- **Zwei gleichzeitige Aufbauten:** zweimal acht Aufbauten parallel auf dasselbe Ziel, beide ohne Fehler, keine Reste, `integrity_check` ok.
- **`check_current`:** prüft zu wenig (B-05).

### 4.3 Abfragen

- **Parametrisiert:** ja, überall. Die zwei f-Strings (`queries.py:60` und `:73`) fügen nur feste Textbausteine ein. Zwei Einschleusversuche über `day_type` und `start` endeten mit HTTP 400.
- **Gewichtung nach Dauer:** korrekt in A1, A2, A3, A6 und im Vergleichsprofil von A5. Die doppelte Herbststunde zählt mit 8 Intervallen, der 31.03. hat 23 Stunden und 92 Intervalle. Einzige ungewichtete Grösse: B-11, `kennzahl.py:90`.
- **Gleichwertigkeit direkt und Serving:** Werte gleich, Umfang ungleich (B-08).

### 4.4 Speichertest

- **Messaufbau:** fair in sich. Reihenfolge wechselt, drei Aufwärmläufe, neue Verbindung je Aufruf wie in der Anwendung, warmer Cache ist benannt. Schwächen: ein einziger Lauf, 30 Werte (p95 liegt zwischen dem dritt- und dem zweitgrössten), keine gleichzeitigen Aufrufe, kein HTTP (B-07), Maschinenzustand schlägt durch (B-02).
- **Synthetische Jahre:** für Zeilenzahl und Dateigrösse plausibel, beide hängen nur von der Zahl der Intervalle ab. Zwei Eigenheiten: keine Feiertage ausser 2024 (B-04) und verschobene Wochentage (B-11).
- **Regel p95 ≤ 100 ms:** mit Nielsen begründet, gemessen wird aber nur der Anteil auf dem Server. «Vorab festgelegt» lässt sich nicht belegen: Das ZIP hat keine Versionsgeschichte, und der Bericht nennt selbst einen früheren, nicht gespeicherten Lauf. Mit dem ersten Commit steht `config.py` künftig nachweisbar vor jedem Lauf.
- **A3:** Abhilfe gemessen (B-06).
- **Fehlende Anforderungen:** gleichzeitige Zugriffe (B-07) und Aktualisierung im Betrieb (Rückfrage 4).

### 4.5 Web-Anwendung

- **Ausgeführt:** 33 Aufrufe gegen alle Endpunkte, darunter leere Auswahl, vertauschte Daten, fehlende Parameter, `threshold=nan`, `inf` und leer, Pfade ausserhalb von `/static`. Ungültige Eingaben ergeben HTTP 400 mit deutscher Meldung, eine leere Auswahl ergibt 200 mit leerem Ergebnis, kein Aufruf endete mit 500.
- **Oberfläche:** alle fünf Ansichten in Chrome geladen. Zahlen stimmen mit `queries.py` überein (11 Fenster, 29 Tage, +13,6 %, 135 GWh, 53'369 GWh, 8'784 Stunden, 254/52/60 Tage). Leere Auswahl und vertauschte Daten zeigen verständliche Hinweise.
- **Fehler:** B-01 (kritisch) und B-09.

### 4.6 Docker

- **Build:** läuft, mit der Einschränkung aus B-03.
- **Build-Kontext:** vollständig. `.dockerignore` schliesst nichts aus, was Aufbau, Tests oder Anwendung brauchen.
- **Testschritt im Image:** läuft, 20 Tests in 0,6 s.
- **Schreibrechte:** vorhanden, wo gunicorn sie braucht, und darüber hinaus auf ganz `/app` (B-03 b).
- **Versionen:** gunicorn 27.0.1 verlangt Python ab 3.10 und lief unter 3.12.3 und 3.13.18. Flask 3.1.3, gunicorn 27.0.1 und plotly.js 4.1.1 entsprechen `QUELLEN_TEIL2.md`.
- **Healthcheck:** funktioniert, `${PORT}` wird zur Laufzeit ersetzt.

### 4.7 Tests

Durch keinen Test gedeckt sind: alle Zahlen aus `analyse.py`, der Speichertest und seine Vergleichsabfragen, das Verhalten bei mehreren Jahren, der Fall «Vertrag verletzt» in der Anwendung (`/health` mit 503) und die gesamte Oberfläche. Die drei Tests, die am meisten fehlen (Code in Anhang B, ausgeführt):

1. **Kernzahlen:** 11 Fenster und 29 Tage, grösstes Fenster, n = 8, p = 1/256, 242 Werktage. Schützt vor stillen Änderungen an `kennzahl.py`, `analyse.py` oder den Referenzdaten.
2. **Vertrag und Mehrjahr:** geänderte Festlegung wird erkannt, Jahr ohne Feiertage wird abgelehnt. Beide Tests schlagen am heutigen Stand fehl und zeigen B-04 und B-05.
3. **Grundlagen des Speichertests:** direkte und Serving-Abfragen liefern für 2024 dieselben Werte, synthetische Jahre haben 35'040 und 35'136 Intervalle sowie 92 und 100 an den Umstelltagen.

Dazu die Handprobe aus B-01. Ein automatischer Browsertest bräuchte ein neues Werkzeug und ist für diese Arbeit nicht nötig.

### 4.8 Übertragbarkeit

Nicht ausgeführt. Aus dem Code gelesen: B-10. Ich habe keine Stelle gefunden, die unter Windows sicher scheitert.

### 4.9 Bekannte Schwachstellen mit Bezug zu B

| Nr. | Gewicht | Kleinste sinnvolle Abhilfe |
|---|---|---|
| 4 Synthetische Jahre, eine Maschine | mittel. Der Befund zur Dateigrösse ist davon unabhängig, die Laufzeiten nicht | A4 auf einem zweiten Rechner, drei Läufe, schlechtesten p95 berichten |
| 5 A3 verfehlt 100 ms | mittel, weil die Folie das Gegenteil sagt. Technisch klein | Wortlaut heute (B-02), Index bis 16.12. oder 13.1. (B-06) |
| 6 Docker-Build nicht ausgeführt | nach meinem Lauf klein | A3 auf Docker Desktop, `exec` ergänzen (B-03) |

## 5. Fünf Rückfragen fürs Kolloquium

1. **«Ihre Regel verlangt p95 ≤ 100 ms, A3 liegt bei 126 ms. Warum sagen Sie trotzdem, SQLite reiche?»**
   Bis 10 Jahre ist die Regel überall erfüllt. Bei 18 Jahren verfehlt sie nur das Stundenprofil, je nach Lauf mit 91 bis 126 ms. Der Grund ist ein Sortierschritt über 158'000 Stundenzeilen. Mit einem passenden Index sind es 15 ms. Wir ändern also die Serving-Tabelle, nicht die Datenbank.
2. **«Hatte die direkte Variante einen fairen Index?»**
   Im Referenzlauf nur den Index aus Teil 1. Mit einem abdeckenden Index fallen Tagesverlauf und Zeitraumkennzahlen unter 100 ms, Stundenprofil, Zeitfenster und Monatswerte bleiben bei 140 bis 200 ms. Ausserdem rechnet die direkte Tagesabfrage keinen Erwartungswert.
3. **«Was passiert, wenn mehrere Personen gleichzeitig arbeiten?»**
   SQLite lässt beliebig viele Lesende zu, die Zeit je Abfrage bleibt gleich. Eng wird es vor den zwei gunicorn-Workern: Bei vier gleichzeitigen Aufrufen über 18 Jahre lagen die Antworten über HTTP bei 100 bis 140 ms. Die Abhilfe wären mehr Worker, kein Datenbankserver.
4. **«Wie kommt ein neuer Monat oder eine korrigierte Datei ins laufende Dashboard?»**
   Als Batch: Pipeline aus Teil 1, dann Neuaufbau der Serving-Tabellen in rund einer Sekunde. Die Datei wird in einem Schritt ersetzt, lokal sieht die nächste Anfrage den neuen Stand. Im Container stecken die Daten im Image, dort bauen wir das Image neu. Die Vertragsprüfung läuft nur beim Start.
5. **«Nielsen meint die Wahrnehmung am Bildschirm. Warum messen Sie 100 ms auf dem Server?»**
   Weil die Frage der Datenbank gilt. Die 100 ms sind unser Budget für den Datenbankanteil. HTTP und JSON kommen dazu: Der Tagesverlauf über 18 Jahre braucht 17 ms auf dem Server und 48 ms bis zum Client, bei 2,2 MiB Antwort. Für mehrere Jahre würden wir deshalb standardmässig nur das letzte Jahr laden.

## 6. Geprüft und nicht geprüft

**Ausgeführt** (Linux x86_64, 2 Kerne, Python 3.13.18 lokal und 3.12.3 im Image, SQLite 3.53.1, Docker Engine 29.10.1, Compose 5.8.1):

- `pip install -r requirements-teil2.txt`, `python -m unittest discover -s teil2/tests -t . -v` (20 bestanden), mit `requirements.txt` auch `-s tests` (8 bestanden)
- `python run_teil2.py` mit Vergleich gegen eine Sicherung von `teil2/results/` und `serving.sqlite`
- `python run_teil2.py --speichertest` zweimal, je rund 1,5 Minuten
- eigene Messungen auf einer synthetischen 18-Jahres-Datenbank: fünf Varianten von A3, direkte Abfragen mit und ohne abdeckenden Index, HTTP mit gunicorn einzeln und mit 2, 4 und 8 gleichzeitigen Clients
- `python -m teil2.app` mit 33 Aufrufen, fünf Ansichten in Chrome ohne Oberfläche (1280 × 900 und 1024 × 768)
- `docker build` und `docker compose up` mit unverändertem Dockerfile auf einem Ersatz-Basisimage, Variante mit `exec` und ohne `chown`
- Robustheit: fehlende Feiertagstabelle, Jahr ohne Feiertage, geänderte Festlegung, fehlende Kern-Datenbank, leere Serving-Datei, zwei parallele Aufbauten, präparierter Feiertagsname
- unabhängige Nachrechnung: Summen, Umstelltage, drei Erwartungswerte, Feiertagspaare, Zelle C14 der Swissgrid-Datei
- `teil2/abbildungen.py` (fünf Abbildungen entstehen)
- alle Korrekturen aus Anhang A zusammen auf einer frischen Kopie, inklusive Tests, Image-Build und Start

**Gelesen:** `README.md`, `docs/PROJEKTBERICHT_TEIL2.md`, `docs/ANFORDERUNGSABGLEICH_TEIL2.md`, `docs/QUELLEN_TEIL2.md`, `docs/DATENWOERTERBUCH.md`, `KI_NUTZUNG.md`, `AUFGABEN.md`, `REVIEW_README.md`, alle Dateien unter `teil2/` ausser `abbildungen.py` (nur Kopf) und `style.css`, `sql/schema.sql`, `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `.gitignore`, beide `requirements`-Dateien, `run_teil2.py`, `run_all.py`, `data/reference/README.md` und `manifest.json`, `presentation/STICHWORTE_TEIL2.md`, Folientext und Notizen aller 16 Folien aus der PPTX, Folien 9 bis 11 und 14 als Bild.

**Nicht geprüft:**

- Windows, macOS und Docker Desktop
- das offizielle Image `python:3.12-slim` und `pip install` aus dem Netz während des Builds
- Laufzeiten auf einer unabhängigen Maschine und mit echten weiteren Jahren
- `run_all.py`, das Notebook und der Code von Teil 1 (`src/`), `docs/PROJEKTBERICHT.md`
- Swissgrid-Seite, BFS-Tabelle, Feiertagsliste, Kursfolien, Feedback-Mail
- Inhalte der Schwerpunkte A und C über die Kernzahlen hinaus, Lesbarkeit der übrigen Folien, Gleichheit von PDF und PPTX (nur Seitenzahl 16)

## Anhang A: Korrekturen als Änderung

Nach dem Anwenden zuerst `python run_teil2.py` ausführen (neue Vertragsversion), dann die Tests.

**`teil2/web/static/app.js`** (B-01, B-09)

```js
// neu nach Zeile 10 (const el = ...):
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// Zeile 75:   el("f-chart").innerHTML = "";
Plotly.purge("f-chart"); el("f-chart").innerHTML = "";
// Zeile 113:  el("f-detail-chart").innerHTML = "";
Plotly.purge("f-detail-chart"); el("f-detail-chart").innerHTML = "";
// Zeile 134:  el("v-chart").innerHTML = "";
Plotly.purge("v-chart"); el("v-chart").innerHTML = "";
// Zeile 163:  el("p-chart").innerHTML = "";
Plotly.purge("p-chart"); el("p-chart").innerHTML = "";

// Zeile 83:   <td>${f.holidays.join(", ") || "–"}</td>
<td>${esc(f.holidays.join(", ")) || "–"}</td>
// Zeile 184:  `<tr><th>${z[0]}</th><td class="umbruch">${z[1]}</td></tr>`
`<tr><th>${esc(z[0])}</th><td class="umbruch">${esc(z[1])}</td></tr>`
```

**`Dockerfile`** (B-03)

```diff
-RUN useradd --create-home dashboard && chown -R dashboard /app
+RUN useradd --create-home dashboard
-CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT} --workers 2 'teil2.app:create_app()'"]
+CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT} --workers 2 'teil2.app:create_app()'"]
```

**`teil2/build_serving.py`** (B-04, B-05, B-06)

```diff
 def build(core_db: Path = config.CORE_DB, destination: Path = config.SERVING_DB,
-          holiday_threshold: float = config.HOLIDAY_THRESHOLD) -> dict:
+          holiday_threshold: float = config.HOLIDAY_THRESHOLD, allow_missing_holidays: bool = False) -> dict:
@@
     shares = holiday_shares()
+    missing = sorted({day["year"] for day in days} - {int(key[:4]) for key in shares})
+    if missing and not allow_missing_holidays:
+        raise ValueError(f"Die Feiertagstabelle enthaelt keine Eintraege fuer {missing}. "
+                         "python -m teil2.referenzdaten --erzeugen <alle Jahre> ausfuehren.")
@@
-            out.executemany("INSERT INTO serving_day_hour VALUES (?,?,?,?)", hours)
+            type_by_date = {d["date"]: d["day_type"] for d in days}
+            out.executemany("INSERT INTO serving_day_hour VALUES (?,?,?,?,?)", [(*row, type_by_date[row[0]]) for row in hours])
@@ in check_current, vor "return metadata":
+    expected = {"holidays_csv_sha256": sha256(config.HOLIDAYS_CSV), "population_csv_sha256": sha256(config.POPULATION_CSV),
+                "holiday_threshold": str(config.HOLIDAY_THRESHOLD), "window_days": str(config.WINDOW_DAYS),
+                "min_comparable_days": str(config.MIN_COMPARABLE)}
+    changed = [key for key, value in expected.items() if metadata.get(key) != value]
+    if changed:
+        raise ValueError(f"Serving-Datenbank passt nicht zu Referenzdaten oder Festlegungen ({', '.join(changed)}). "
+                         "python -m teil2.build_serving ausfuehren.")
```

**`teil2/benchmark_speicher.py`** Zeile 175 (B-04)

```diff
-                built = build(core, serving)
+                built = build(core, serving, allow_missing_holidays=True)
```

**`teil2/app.py`** (B-05)

```diff
 import os
+import sqlite3
@@
-    except (ValueError, FileNotFoundError) as problem:
+    except (ValueError, FileNotFoundError, sqlite3.Error) as problem:
```

**`teil2/sql/serving_schema.sql`**, **`teil2/queries.py`**, **`teil2/config.py`** (B-06)

```diff
  end_use_mwh REAL NOT NULL CHECK(end_use_mwh>=0),
+ day_type TEXT NOT NULL,                                        -- Kopie aus serving_day: Stundenprofil ohne Join
  PRIMARY KEY(date, hour)
 ) WITHOUT ROWID;
+-- In Gruppierreihenfolge und abdeckend: A3 ueber viele Jahre ohne Sortierschritt.
+CREATE INDEX idx_serving_hour_type ON serving_day_hour(day_type, hour, date, intervals, end_use_mwh);
```

```diff
-        SELECT d.day_type, h.hour, COUNT(*) AS days, SUM(h.intervals) AS intervals,
-               SUM(h.end_use_mwh)/(SUM(h.intervals)*0.25) AS mean_mw
-        FROM serving_day_hour h JOIN serving_day d ON d.date=h.date
-        WHERE h.date BETWEEN ? AND ?
-        GROUP BY d.day_type, h.hour ORDER BY d.day_type, h.hour""", (start, end))
+        SELECT day_type, hour, COUNT(*) AS days, SUM(intervals) AS intervals,
+               SUM(end_use_mwh)/(SUM(intervals)*0.25) AS mean_mw
+        FROM serving_day_hour INDEXED BY idx_serving_hour_type
+        WHERE date BETWEEN ? AND ?
+        GROUP BY day_type, hour ORDER BY day_type, hour""", (start, end))
```

```diff
-CONTRACT_VERSION = "1.0"
+CONTRACT_VERSION = "1.1"
```

## Anhang B: Drei fehlende Tests

Ablage als `teil2/tests/test_review_kashif.py`. Am heutigen Stand bestehen drei der fünf Tests, die zwei in `VertragUndMehrjahrTest` schlagen fehl. Mit Anhang A bestehen alle.

```python
"""Drei fehlende Tests (Vorschlag aus dem Review Schwerpunkt B)."""
from pathlib import Path
import tempfile
import unittest

from teil2 import analyse, config, queries
from teil2.benchmark_speicher import direct, direct_windows, synthetic_core, template_values
from teil2.build_serving import build, check_current, read_only

YEAR = ("2024-01-01", "2024-12-31")


class KernzahlenTest(unittest.TestCase):
    """1. Die Zahlen aus Bericht und Folien entstehen wirklich aus Daten und Code (analyse.py war ungetestet)."""

    def test_report_numbers(self):
        check_current()                                   # analyse.py liest die Standard-Serving-Datenbank
        days = queries.daily(*YEAR)
        kennzahl = analyse.kennzahl_auswertung(days)
        found = kennzahl["windows_at_default"]
        self.assertEqual((len(found), sum(w["days"] for w in found)), (11, 29))
        self.assertEqual((found[0]["start"], found[0]["end"]), ("2024-01-09", "2024-01-14"))
        self.assertAlmostEqual(found[0]["energy_gap_gwh"], 134.6, delta=0.05)
        self.assertEqual(kennzahl["without_holiday_handling"]["top10_holidays"], 6)
        self.assertEqual(kennzahl["with_holiday_handling"]["top10_holidays"], 0)
        test = analyse.feiertags_auswertung(days)[0]
        self.assertEqual(test["hypothesis"]["n"], 8)
        self.assertEqual(test["hypothesis"]["p_one_sided"], 1 / 256)
        self.assertAlmostEqual(test["hypothesis"]["mean_difference"], -1207.1, delta=0.05)
        self.assertEqual(test["ordinary_weekdays_same_construction"]["n"], 242)


class VertragUndMehrjahrTest(unittest.TestCase):
    """2. Veraltete Serving-Tabellen und Jahre ohne Feiertagsdaten muessen auffallen."""

    def test_changed_rules_are_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "serving.sqlite"
            build(destination=database)
            check_current(serving_db=database)
            original = config.WINDOW_DAYS
            config.WINDOW_DAYS = 21                       # Festlegung geaendert, Tabellen nicht neu gebaut
            try:
                with self.assertRaises(ValueError):
                    check_current(serving_db=database)
            finally:
                config.WINDOW_DAYS = original

    def test_year_without_holiday_data_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            core = Path(folder) / "core.sqlite"
            synthetic_core(core, 2024, 2025, template_values(config.CORE_DB))
            with self.assertRaises(ValueError):
                build(core, Path(folder) / "serving.sqlite")


class SpeichertestGrundlagenTest(unittest.TestCase):
    """3. Der Speichertest vergleicht, was er zu vergleichen vorgibt."""

    def test_direct_and_serving_agree(self):
        serving, plain = queries.daily(*YEAR), direct(config.CORE_DB, "A1 Tagesverlauf", *YEAR)
        self.assertEqual(len(serving), len(plain))
        for a, b in zip(serving, plain):
            self.assertAlmostEqual(a["mean_mw"], b["mean_mw"], places=6)
        total, plain_total = queries.summary(*YEAR), direct(config.CORE_DB, "A2 Zeitraumkennzahlen", *YEAR)[0]
        self.assertAlmostEqual(total["energy_gwh"], plain_total["energy_gwh"], places=6)
        for a, b in zip(queries.monthly(*YEAR), direct(config.CORE_DB, "A6 Monatswerte", *YEAR)):
            self.assertAlmostEqual(a["energy_gwh"], b["energy_gwh"], places=6)
        # Bekannter Unterschied, hier festgehalten: A4 direkt kennt keine Feiertage.
        self.assertEqual(len(direct_windows(config.CORE_DB, *YEAR)), 13)

    def test_synthetic_years_have_real_time_axis(self):
        with tempfile.TemporaryDirectory() as folder:
            core = Path(folder) / "core.sqlite"
            self.assertEqual(synthetic_core(core, 2023, 2024, template_values(config.CORE_DB)), 35040 + 35136)
            connection = read_only(core)
            try:
                odd = dict(connection.execute("SELECT date, COUNT(*) FROM measurement GROUP BY date HAVING COUNT(*)<>96"))
            finally:
                connection.close()
            self.assertEqual(odd, {"2023-03-26": 92, "2023-10-29": 100, "2024-03-31": 92, "2024-10-27": 100})


if __name__ == "__main__":
    unittest.main()
```

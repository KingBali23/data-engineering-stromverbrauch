# Offenlegung der KI-Unterstützung

## Verwendetes Hilfsmittel

OpenAI ChatGPT, Arbeitssitzung vom 20. Oktober 2026.

## Umfang

ChatGPT unterstützte die Interpretation der bereitgestellten Moodle-Anforderungen,
die Auswahl und Eingrenzung des Themas, die Recherche der Datenquelle, die
Operationalisierung der Forschungsfragen, die Implementierung der Python-Pipeline
und des SQL-Schemas, die statistische Analyse, die Dokumentation und die Erstellung
der Präsentation samt vorgeschlagenen Sprechernotizen.

Code und Texte wurden in dieser Sitzung von ChatGPT erstellt. Die Daten stammen
aus der unveränderten Swissgrid-Datei. Berechnete Ergebnisse wurden durch Ausführung
des Codes erzeugt. ChatGPT wurde nicht als Quelle für empirische Befunde verwendet.

## Prüfungen und Verantwortung

Automatisierte Prüfungen umfassen Jahresvollständigkeit, UTC-Eindeutigkeit,
Zeitumstellungen, Summenabgleich, Datenbankintegrität und Notebook-Ausführung.
Diese technischen Prüfungen ersetzen keine fachliche Eigenprüfung der Gruppe.
Eine bereits erfolgte unabhängige Prüfung durch Erik Rutzer, Kashif Ahmed oder
Hebert Ordonez Rangel wird nicht behauptet.

Die Gruppe wählte das Thema Stromverbrauch und bestätigte ihre Zusammensetzung
sowie das Fehlen zusätzlicher Kleinklassenvorgaben. Individuelle fachliche Beiträge,
Änderungen und die eigene Prüfung sind von den betreffenden Personen wahrheitsgetreu
zu dokumentieren. Dieses Dokument enthält keine Eigenständigkeitserklärung, nach
der die Arbeit ohne KI-Unterstützung entstanden wäre.

---

# Teil 2 (Zwischenstand vom 5. Dezember 2026)

## Verwendete Hilfsmittel

- OpenAI ChatGPT, Arbeitssitzung vom 29. November 2026: erste Grundlage für Teil 2 (Auswertungsfunktionen, Laufzeitvergleich View gegen gespeicherte Tageswerte, Übergabedokument). Diese Grundlage ist im vorliegenden Stand aufgegangen und nicht mehr als eigener Code enthalten.
- Anthropic Claude, Arbeitssitzung vom 5. Dezember 2026.

## Umfang der Sitzung vom 5. Dezember 2026

Claude erhielt die Abgabe von Teil 1, die Grundlage vom 29. November, die Kursunterlagen, die Moodle-Ankündigung vom 24. November und das schriftliche Feedback vom 4. Dezember. Auf dieser Basis erstellte Claude:

- die Ausrichtung der Forschungsfragen F1 bis F3 an den drei Feedback-Fragen,
- den gesamten Code unter `teil2/` (Referenzdaten, Kennzahl, Aufbau der Serving-Tabellen, Abfragen, Statistik, Auswertung, Speichertest, Abbildungen, Web-Anwendung, Tests), `run_teil2.py`, `Dockerfile` und `docker-compose.yml`,
- die Referenztabellen unter `data/reference/` (Feiertage aus python-holidays, Bevölkerungszahlen aus der BFS-Medienmitteilung übertragen),
- die Texte `README.md`, `docs/PROJEKTBERICHT_TEIL2.md`, `docs/QUELLEN_TEIL2.md`, `AUFGABEN.md`, `REVIEW_README.md`, die Ergänzung des Datenwörterbuchs und dieses Dokuments,
- die Folien `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` samt Stichworten.

Die Ergebnisse in `teil2/results/` entstanden durch Ausführung dieses Codes in der Arbeitsumgebung von Claude (Linux, Python 3.13.18). Claude ist keine Quelle für empirische Befunde.

## Was geprüft wurde und was nicht

In der Sitzung ausgeführt: 28 automatische Tests, Aufbau der Serving-Tabellen, Auswertung, Speichertest, Start der Anwendung mit Flask und mit gunicorn, Sichtprüfung aller fünf Ansichten in einem Browser ohne Bedienoberfläche.

Nicht ausgeführt: Docker-Build und Start des Containers, Start unter Windows oder macOS, erneuter Lauf der Pipeline von Teil 1 (`run_all.py`) und des Notebooks, Abgleich der Feiertagstabelle mit einer amtlichen Liste.

## Review-Runde vom 8. Dezember 2026

Nach `REVIEW_README.md` entstanden drei Reviews mit drei Modellen. Die Berichte liegen unverändert unter `reviews/`.

| Schwerpunkt | Mitglied | Modell | Selbst ausgeführt laut Bericht |
|---|---|---|---|
| A Fachlichkeit und Statistik | Hebert Ordonez Rangel | ChatGPT (OpenAI) | Tests ohne Flask, Tests von Teil 1, `run_teil2.py`, eigene Nachrechnungen |
| B Technik, Speicher, Deployment | Kashif Ahmed | Claude (Anthropic, Fable 5.2) | alle Tests, Speichertest zweimal, Dashboard in Chrome, Docker-Build auf einem Ersatz-Basisimage |
| C Auftrag, Raster, Vortrag | Erik Rutzer | Gemini (Google) | Tests ohne Flask, Tests von Teil 1, `run_teil2.py`, Auswertung der Folien mit python-pptx |

Das Review zu Schwerpunkt B stammt aus derselben Modellfamilie wie der Ersteller des Zwischenstands. Blinde Flecken können sich decken.

Danach führte Claude (Anthropic, Fable 5.2) in derselben Sitzung, in der der Zwischenstand entstand, die Befunde zusammen (`reviews/ZUSAMMENFUEHRUNG.md`):

- **Nachgerechnet:** jeder Befund mit Zahl oder Verhalten, an Code und Daten. Skripte: `reviews/nachrechnung/`. Die Aussage zum 1. Mai im Aargau wurde am Merkblatt des Kantons geprüft, die Aussage zum Karfreitag in Graubünden nicht.
- **Geändert (eindeutige Fehler):** `teil2/web/static/app.js` (Diagramme blieben nach geänderter Auswahl leer; Maskierung von Text im HTML; Fehlermeldung ohne JSON), `teil2/build_serving.py` und `teil2/app.py` (Jahr ohne Feiertagsdaten bricht ab; Vertragsprüfung umfasst Referenztabellen und Festlegungen; leere Datei wird gemeldet), `Dockerfile` (`exec`, kein Schreibrecht auf `/app`), `.gitattributes`, sowie falsche oder zu starke Aussagen in README, Bericht, Stichworten und Folien.
- **Ergänzt:** `teil2/analyse.py` (`robustheit`: Test ohne Jahresrand und mit Blöcken, Vergleich mit reinen Sonntagen, Breite des Vergleichsfensters), `teil2/tests/test_review.py` (7 Tests, 5 davon nach dem Vorschlag aus Review B).
- **Nicht geändert, nur vorgeschlagen:** alle Punkte, die eine Abwägung der Gruppe brauchen. Die Gruppe hat am 8.12. alle 24 Befunde entschieden und die Entscheide im Chat mitgeteilt; Claude hat sie in die Spalte «Entscheid der Gruppe» eingetragen.

Auf Wunsch der Gruppe prüften am 8.12. zusätzlich drei unabhängige Claude-Agenten das fertige Paket (Technik, Dashboard, Übereinstimmung von Zahlen und Texten). Ihre Ergebnisse und die daraus folgenden Korrekturen stehen in `reviews/ZUSAMMENFUEHRUNG.md`, Abschnitt 8.

In dieser Sitzung ausgeführt: 35 Tests, `run_teil2.py` (alte Ergebnisse unverändert, neuer Abschnitt `robustheit`), alle fünf Ansichten des Dashboards mit mehrfachem Neuzeichnen in Chrome ohne Bedienoberfläche, Nachmessung des Stundenprofils über 18 synthetische Jahre. Nicht ausgeführt: Docker-Build, Start unter Windows oder macOS, erneuter Lauf des ganzen Speichertests.

## Nachträge vom 8. Dezember 2026, Nachmittag

- **Docker-Build auf GitHub:** Claude legte im Repository den Branch `ci-docker-test` mit einer Prüfdatei für GitHub Actions an und wertete den Lauf aus (https://github.com/KingBali23/data-engineering-stromverbrauch/actions/runs/48048705680). Der Build mit dem offiziellen Image und alle Prüfschritte waren erfolgreich. In der Arbeitsumgebung von Claude selbst war das Basis-Image nicht abrufbar.
- **Lauf unter Windows:** Auf dem Laptop von Erik Rutzer führte eine lokale Claude-Code-Sitzung Teil 1 der Prüfanleitung aus und berichtete das Ergebnis (siehe Tabelle unten). Sie hat keine Projektdatei geändert und nichts committet.
- **Push:** Den Abgabe-Branch `abgabe-teil2-zwischenstand` hat Claude auf Wunsch der Gruppe selbst angelegt und gepusht.

## Verantwortung der Gruppe

Über die Review-Runde hinaus wird in diesem Dokument keine fachliche Prüfung durch Erik Rutzer, Kashif Ahmed oder Hebert Ordonez Rangel behauptet. Was jede Person an ihrem Review selbst nachvollzogen hat, trägt sie unten ein. Die geplanten Prüfungen stehen in `AUFGABEN.md`. Vor der Schlussabgabe ergänzt jedes Mitglied hier wahrheitsgemäss, was es selbst ausgeführt, geprüft, geändert und entschieden hat. Dazu gehören auch Reviews mit weiteren KI-Modellen nach `REVIEW_README.md`: Modell, Datum, übernommene und verworfene Befunde.

| Mitglied | Selbst ausgeführt und geprüft | Eigene Änderungen und Entscheidungen | Weitere KI-Nutzung |
|---|---|---|---|
| Erik Rutzer | Am 8.12.2026 auf dem eigenen Laptop (Windows 11 Pro, Build 26300, Python 3.14.5) Teil 1 der Prüfanleitung ausführen lassen: 27 Tests bestanden, `run_teil2.py` meldet 11 Zeitfenster, n = 8, −18,1 %, p = 0,0039, `/health` meldet ok. Ausgeführt hat die Befehle eine lokale Claude-Code-Sitzung in VS Code. Prüfpunkte im Browser von Hand: offen | Review-Runde organisiert und die drei Berichte zusammengetragen. Am 8.12. die Entscheide der Gruppe zu allen 24 Befunden mitgeteilt, unter anderem: Feiertagstabelle bis 13.1. korrigieren, Stundentabelle nach dem Kolloquium anpassen (Variante B), Folien unverändert lassen und in eigenen Worten vortragen, Zusatzrechnungen und Schärfung von F1 nach dem Kolloquium. Abschlussprüfung durch Agenten, Docker-Lauf auf GitHub und Push veranlasst | Review Schwerpunkt C mit Gemini am 8.12.; Claude für Zwischenstand, Zusammenführung und Abschlussprüfung; lokale Claude-Code-Sitzung für den Lauf unter Windows |
| Kashif Ahmed | Eigener Lauf auf dem eigenen Rechner: offen | An den Entscheiden der Gruppe vom 8.12. zu den 24 Befunden beteiligt (im Team besprochen, mitgeteilt von Erik Rutzer). Zuständig für die Umsetzung von Befund 12 und den Docker-Build auf einem eigenen Rechner nach dem Kolloquium | Review Schwerpunkt B mit Claude am 8.12. (`reviews/REVIEW_Kashif_Claude.md`) |
| Hebert Ordonez Rangel | Eigener Lauf auf dem eigenen Rechner: offen | An den Entscheiden der Gruppe vom 8.12. zu den 24 Befunden beteiligt (im Team besprochen, mitgeteilt von Erik Rutzer). Zuständig für die Korrektur der Feiertagstabelle bis 13.1. | Review Schwerpunkt A mit ChatGPT am 8.12. (`reviews/REVIEW_Hebert_ChatGPT.md`) |

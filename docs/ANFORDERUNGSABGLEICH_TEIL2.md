# Abgleich mit den Anforderungen für Teil 2

Quellen: Organisationsfolien HS26 (PDF-S. 4, 6, 8), Bewertungsraster Blatt `LN2_Gruppe X`, Moodle-Ankündigung vom 24.11.2026, Feedback vom 4.12.2026. Dieses Dokument vergibt keine Punkte. Der Status beschreibt den Zwischenstand vom 8. Dezember 2026, nach der Review-Runde.

## Inhalte von Teil 2

| Anforderung | Nachweis | Status |
|---|---|---|
| Feedback aus Teil 1 berücksichtigt | Bericht Abschnitt 1 (Tabelle mit den drei Fragen), Folie 2 | umgesetzt. Feedback aus dem zweiten Kolloquium folgt |
| Finaler Lebenszyklus mit allen Phasen und Unterströmungen | Bericht Abschnitt 6, Folie 5 | umgesetzt |
| Abschliessende Datenanalyse und Bereinigung | Bericht Abschnitte 3 und 4, `teil2/kennzahl.py`, `teil2/analyse.py`. Feiertage und Extremtage werden markiert, nicht gelöscht | umgesetzt für 2024 |
| Hypothesentest | Bericht 4.2, `teil2/statistik.py`, `teil2/results/feiertage_paare.csv`, Folie 7 | umgesetzt, n = 8 |
| Abschliessende Transformation für Serving | `teil2/build_serving.py`, `teil2/sql/serving_schema.sql`, Datenwörterbuch | umgesetzt, getestet |
| Serving Option A: Deployment-Umgebung | `teil2/app.py`, `Dockerfile`, `docker-compose.yml`, Bericht Abschnitt 7, Folie 11 | Anwendung läuft lokal (Linux, Windows 11). Docker-Build am 8.12. auf GitHub mit dem offiziellen Image geprüft, auf einem Rechner der Gruppe offen. |
| Beantwortung der Forschungsfragen | Bericht Kurzfassung und Abschnitte 3 bis 5 | F1 und F2 für 2024 beantwortet, F3 mit synthetischen Zusatzjahren |
| Forschungsfragen begründen eine Gestaltung des Lebenszyklus (24.11.) | Bericht Abschnitt 2 (Tabelle), 4.3 und 5.4 | umgesetzt |
| Kommentierter Code, Daten, Präsentationsdateien im Abgabe-Branch | Repository, `presentation/` | Branch noch anzulegen (`AUFGABEN.md`, A11) |
| Quellenverweise im Code | Kopfkommentare der Fachmodule unter `teil2/`, von `Dockerfile` und `serving_schema.sql`; `docs/QUELLEN_TEIL2.md` | umgesetzt. `style.css` und `run_teil2.py` nutzen keine fremde Vorlage und haben keinen Quellenverweis. Seitenzahlen noch gegenzuprüfen |
| Jedes Mitglied präsentiert einen eigenen Teil | `presentation/STICHWORTE_TEIL2.md` | Vorschlag, noch nicht geprobt |

## Neun Kriterien

| Kriterium | Worauf sich die Arbeit stützt | Offene Flanke |
|---|---|---|
| Kohärenz | Feedback-Frage, Forschungsfrage, Entscheidung und Ansicht im Dashboard hängen je Frage zusammen | Die Fragen aus Teil 1 laufen nur noch als Ansichten mit |
| Vollständigkeit | Alle Inhalte der Tabelle oben haben einen Nachweis | Docker-Build, zweiter Rechner, weitere Jahre |
| Skalierbarkeit | Speichertest bis 18 Jahre, Grenze der Dateigrösse benannt | Synthetische Jahre, A3 verfehlt bei 18 Jahren das Ziel, keine gleichzeitigen Zugriffe gemessen |
| Fachlichkeit | Dauer-gewichtete Leistung, kantonale Feiertage, exakter Test, Trade-offs mit Kursbezug | Bevölkerung als Gewicht, Jahresränder |
| Funktionalität | 35 Tests, Dashboard im Browser geprüft (Fehler beim Neuzeichnen am 8.12. behoben) | Ausgeführt unter Linux und Windows 11, nicht unter macOS |
| Objektivität | Regeln an einer Stelle in `config.py` festgelegt (ohne Präregistrierung), Gegenrechnungen zur Robustheit, Grenzen in Abschnitt 8, Befund «Jahresprofil kaum betroffen» offen berichtet | Explorative Sichtung vor dem Test |
| Originalität | Feiertagsanteil nach Bevölkerung, Kennzahl mit Zeitfenstern nach Energiedifferenz | Keine neue Methode beansprucht |
| Signifikanz | Effekt 18 %, während 90 % der gewöhnlichen Werktage zwischen −7,5 und +7,8 % liegen; p = 0,0039, ohne Jahresrand p = 0,031 | Ein Jahr, benachbarte Feiertage |
| Eigenständigkeit | KI-Nutzung offengelegt, Quellen angegeben | Eigene Prüfung und Beiträge der Mitglieder stehen noch aus (`KI_NUTZUNG.md`) |

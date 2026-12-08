# Aufgaben bis zum Kolloquium und zur Schlussabgabe

Gruppe 8: Erik Rutzer, Kashif Ahmed, Hebert Ordonez Rangel. Stand 8. Dezember 2026, nach der Review-Runde und den Entscheiden der Gruppe.

Die Zuteilung ist ein Vorschlag. Sie folgt der Aufteilung von Teil 1: Erik Konzept, Kashif Speicher und Technik, Hebert Auswertung. Tauscht, wenn es für euch anders besser passt. Tragt bei jeder erledigten Aufgabe Datum und Kürzel ein.

| Termin | Was |
|---|---|
| **Di, 8.12.2026, 23:59** | Zwischenstand und Folien im Abgabe-Branch, Link auf Moodle |
| **Mi, 16.12.2026, 19:12 bis 19:27** | Präsentation, danach Diskussion bis 19:35 (Moodle, Woche 14, vierter Slot) |
| **Mi, 13.1.2027, 23:59** | Schlussabgabe Teil 2 inklusive Folien |

**Termin bestätigt (Gruppe, 8.12.):** Das Kolloquium Teil 2 findet am Mittwoch, 16.12.2026, statt.

## Phase A: bis Dienstag, 8. Dezember, 23:59

| Nr. | Aufgabe | Wer | Erledigt wenn | Status |
|---|---|---|---|---|
| A1 | ZIP entpacken, Befehle aus `README.md` auf dem eigenen Rechner ausführen: Tests, `run_teil2.py`, Dashboard im Browser | alle drei | 27 Tests grün, Dashboard zeigt 11 Zeitfenster und zeichnet nach geänderter Schwelle neu, Betriebssystem und Python-Version in `KI_NUTZUNG.md` eingetragen | Erik: erledigt am 8.12. (Windows 11, Python 3.14.5), Prüfpunkte im Browser noch offen. Kashif, Hebert: offen |
| A2 | Review mit dem eigenen KI-Modell nach `REVIEW_README.md`, Schwerpunkt laut Tabelle dort | alle drei | Datei `reviews/REVIEW_<Name>_<Modell>.md` liegt im Ordner | drei Dateien vom 8.12. liegen vor |
| A3 | Docker Desktop starten, `docker compose up --build` ausführen, http://localhost:5000 öffnen | Kashif | Container läuft, `/health` meldet ok. Fehler behoben oder als Befund notiert. Satz «Build nicht ausgeführt» in README, Bericht und Folie 11 angepasst | auf GitHub am 8.12. erledigt (offizielles Image, alle Prüfschritte bestanden). Auf dem eigenen Rechner offen, nach dem Kolloquium |
| A4 | Speichertest auf dem eigenen Rechner laufen lassen: `python run_teil2.py --speichertest` | Kashif | Eigene Zahlen ersetzen die Referenzwerte in Bericht 5.3, Folie 10 und Folie 14. Rechner und Datum stehen dabei | offen |
| A5 | Feiertagstabelle stichprobenweise gegen die Feiertagsliste des SECO prüfen (zweite Quelle: Liste des Bundesamts für Justiz) (mindestens die acht Feiertage über 50 % und den 1. Mai) | Hebert | Abweichungen in `data/reference/README.md` notiert, bei Änderungen Auswertung neu gerechnet | offen |
| A6 | Hypothesentest von Hand nachvollziehen: `teil2/results/feiertage_paare.csv` öffnen, zwei Differenzen nachrechnen, den Test in zwei Sätzen erklären können | Hebert | Notiz in den Stichworten zu Folie 7 | offen |
| A7 | Aussage «Swissgrid bietet keine Tages- oder Stundenauswertungen» auf der Swissgrid-Seite gegenprüfen | Erik | Bestätigt oder Folie 4 und Bericht 3.3 korrigiert | erledigt am 8.12. durch Claude über einen Webabruf: Die Seite bietet nur Dateien. Folie 4 und Bericht 3.3 angepasst, Abgrenzung zum Energiedashboard des BFE ergänzt |
| A8 | Anwendungsfall und Kennzahl in eigenen Worten formulieren, Folien 2 bis 5 anpassen | Erik | Folien klingen nach euch, nicht nach KI | offen |
| A9 | Befunde aus den drei Reviews zusammenführen (Tabelle in `reviews/ZUSAMMENFUEHRUNG.md`), Kritisches sofort beheben | alle, Leitung Erik | Jeder Befund hat einen Entscheid: behoben, bis 13.1., verworfen mit Grund | erledigt am 8.12.: alle 24 Befunde entschieden |
| A10 | `KI_NUTZUNG.md`: Tabelle am Ende wahrheitsgemäss ausfüllen | alle drei | Je Person steht, was sie selbst ausgeführt, geprüft und geändert hat | offen |
| A11 | Abgabe: Branch `abgabe-teil2-zwischenstand` anlegen und pushen, Zugriff für MariaPelli und vp-82 prüfen, Link auf Moodle hinterlegen | eine Person, eine zweite prüft den Link im privaten Fenster | Link öffnet den Branch, Folien als PPTX und PDF sind drin | offen |

Wenn die Zeit bis Dienstag nicht für alles reicht: A1, A2, A9 und A11 sind Pflicht. A3 bis A7 dürfen offen bleiben, solange der Stand in README und Folien ehrlich als offen bezeichnet ist. **Entscheid der Gruppe vom 8.12.:** A3 (Docker) und A4 (Speichertest) folgen nach dem Kolloquium. Bei A4 sichert Kashif zuerst die eigene Ergebnisdatei; ob sie die Referenzwerte ersetzt, wird zusammen mit Befund 12 entschieden.

### Aus der Review-Runde vom 8. Dezember

Die drei Reviews sind in `reviews/ZUSAMMENFUEHRUNG.md` zusammengeführt. Die Gruppe hat am 8.12. alle 24 Befunde entschieden. Die behobenen Befunde sind übernommen. Was daraus noch zu tun ist (Nummern wie in der Zusammenführung): Wie ihr den Stand auf dem eigenen Rechner prüft, steht in `PRUEFANLEITUNG.md`.

| Nr. | Thema | Wer | Entscheid der Gruppe vom 8.12. |
|---|---|---|---|
| 5 | Feiertagstabelle korrigieren (1. Mai im Aargau, Karfreitag in Graubünden) | Hebert | **entschieden am 8.12.:** bis 13.1., zusammen mit A5 |
| 4 | Feiertagsanteil zum Vergleich mit den regionalen Verbrauchsreihen von Swissgrid gewichten | Hebert | bis 13.1., für das Kolloquium nicht nötig |
| 9 | Eigene Beiträge in `KI_NUTZUNG.md` nachführen | alle drei | belegter Stand am 8.12. eingetragen, Folie 16 angepasst. Offen bis zum Kolloquium: eigene Läufe von Kashif und Hebert, Prüfpunkte im Browser von Hand |
| 12 | Stundentabelle um Tagesart und Index ergänzen, damit A3 bei 18 Jahren unter 100 ms bleibt, danach Speichertest neu (C3) | Kashif | nach dem Kolloquium, bis 13.1. |
| 13 | Antwortzeit über HTTP mit gleichzeitigen Zugriffen messen | Kashif | bis 13.1., für das Kolloquium nicht nötig |
| 14 | Swissgrid-Seite prüfen (A7) | Erik | erledigt am 8.12. durch Claude, Vorbehalt auf Folie 4 ersetzt |
| 15 | Vortrag: Dauer, Demo und Dichte der Folien | alle drei | **entschieden am 8.12.:** Folien bleiben unverändert. Dauer und Demo bei den Proben prüfen (B2), Stichworte nur als Anregung |
| 17 | Anwendungsfall: fachliche Handlung statt Klick im Dashboard formulieren | Erik | nach dem Kolloquium, bis 13.1. |
| 18 | F1 schärfen, zum Beispiel als Vergleich mit dem Ausreisser-Flag aus Teil 1 | Erik | nach dem Kolloquium, bis 13.1. |
| 22 | `pip freeze` ablegen, übrige Kleinigkeiten als bekannte Grenze führen | Kashif | bis 13.1. |
| 23 | Termin des Kolloquiums und Abgabefeld auf Moodle | Erik | **geklärt am 8.12.:** Kolloquium am 16.12.2026. Abgabefeld bei der Abgabe prüfen |

## Phase B: bis Mittwoch, 16. Dezember

| Nr. | Aufgabe | Wer | Erledigt wenn | Status |
|---|---|---|---|---|
| B1 | Eigenen Teil frei sprechen üben, nur mit Stichworten (`presentation/STICHWORTE_TEIL2.md`) | alle drei | Jede Person hält ihre fünf Minuten zweimal ohne Ablesen | offen |
| B2 | Gemeinsame Probe mit Stoppuhr, inklusive Übergaben und Demo | alle drei | Zwei Durchläufe zwischen 14 und 15 Minuten | offen |
| B3 | Demo vorbereiten: Rechner, auf dem das Dashboard läuft, Beamer-Auflösung, Ersatz-Bildschirmfotos unter `presentation/abbildungen/` | Kashif | Demo läuft in unter zwei Minuten durch, Ersatz liegt bereit | offen |
| B4 | Rollen tauschen: Jede Person erklärt einer anderen einen fremden Teil in zwei Minuten | alle drei | Jede Person kann Kennzahl, Test und Speichertest erklären | offen |
| B5 | Rückfragen aus den Stichworten gegenseitig abfragen | alle drei | Jede Frage hat eine Antwort in eigenen Worten | offen |
| B6 | Während der Diskussion mitschreiben: Antworten auf unsere drei Fragen und alle Hinweise | Person, die gerade nicht spricht | Notiz im Repository unter `docs/` | offen |

## Phase C: bis Mittwoch, 13. Januar 2027

| Nr. | Aufgabe | Wer | Erledigt wenn | Status |
|---|---|---|---|---|
| C1 | Mündliches und schriftliches Feedback aus dem zweiten Kolloquium einarbeiten, je Punkt festhalten, was daraus wurde | alle | Tabelle «Feedback und Umsetzung» im Bericht | offen |
| C2 | Entscheid: weitere echte Jahre laden? Wenn ja: Jahresimport in `src/pipeline.py` parametrisieren, 2022, 2023 und 2025 laden, Feiertagstabelle für diese Jahre erzeugen, Test über alle Feiertage wiederholen | Hebert und Kashif | Hypothesentest mit mehr als acht Paaren, Jahresränder mit beidseitigem Fenster | offen |
| C3 | Stundenprofil über lange Zeiträume entlasten (Monatstabelle je Tagesart und Stunde oder Tagesart in `serving_day_hour`), danach neu messen | Kashif | A3 bei 18 Jahren unter 100 ms oder begründet, warum nicht nötig | offen |
| C4 | Ablage ab neun Jahren (8 Jahre: 99,9 MiB): Viertelstunden-Datenbank nicht mehr ins Repository, sondern aus Rohdateien aufbauen. Vorgehen in README beschreiben | Kashif | Keine Datei über 100 MiB im Repository | offen |
| C5 | Mehrjahresansicht im Dashboard (Abfrage A6), nur falls C2 umgesetzt ist | Erik | Ansicht vorhanden und getestet | offen |
| C6 | Deployment gemäss Antwort der Dozierenden: Container auf zweitem Rechner prüfen oder zusätzlich von aussen erreichbare Variante | Kashif | Start auf einem zweiten Rechner dokumentiert | offen |
| C7 | Bericht, Folien, Datenwörterbuch und `KI_NUTZUNG.md` auf den Schlussstand bringen. Alle Zahlen gegen `teil2/results/` prüfen | alle | Keine Zahl im Text ohne Entsprechung in den Ergebnisdateien | offen |
| C8 | Schlussabgabe: Branch `abgabe-teil2-final`, Link auf Moodle | eine Person, eine zweite prüft | Link öffnet den Branch | offen |

## Was bewusst nicht geplant ist

- Wetterdaten und eine Erklärung der Ursachen. Die Kennzahl zeigt, wann etwas abweicht. Die Ursache wäre ein eigenes Projekt.
- Ein Datenbankserver. Die Messung in Abschnitt 5 des Berichts gibt dafür keinen Anlass.
- Echtzeitdaten. Der Anwendungsfall ist rückblickend.

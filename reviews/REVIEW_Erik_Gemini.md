# Review Teil 2 (Zwischenstand) – Schwerpunkt C: Auftrag, Raster und Vortrag

**Prüfendes Mitglied:** Erik Rutzer | **Modell:** Gemini | **Datum:** 8. Dezember 2026 | **Basis:** `data-engineering-stromverbrauch-teil2-zwischenstand.zip` (Stand 5.12.2026)

## 1. Urteil in fünf Sätzen

Der Zwischenstand ist rechnerisch konsistent und fachlich klar an den drei Feedback-Fragen ausgerichtet, aber in der jetzigen Form **noch nicht abgabereif** für heute Abend (8.12.) und **noch nicht vortragsreif** für das Kolloquium am 16.12. Am dringendsten fehlt die belegte Eigenleistung der Gruppe: `KI_NUTZUNG.md` und Folie 16 enthalten noch leere Felder bzw. Platzhalter, alle Aufgaben in `AUFGABEN.md` stehen auf `offen`, und der Abgabe-Branch existiert noch nicht. Zweitens widersprechen die Überschriften von Folie 10 und Folie 11 den eigenen Fakten: `speichertest.json` meldet bei 18 Jahren ausdrücklich `serving_tables_meet_slo: false` (A3 = 126 ms), trotzdem titelt Folie 10 pauschal «SQLite reicht», und Folie 11 titelt im Indikativ «läuft im Container», obwohl der Docker-Build noch nie ausgeführt wurde. Drittens sind Folien und Zeitplan für 15 Minuten überladen: 15:00 Minuten ohne Puffer, zwei Sprecherwechsel, eine 6-Schritte-Demo in 1:45 Minuten und Textfolien mit über 100 Wörtern bis hinunter zu 11 pt gefährden den souveränen Auftritt. Wenn die Gruppe heute die Pflichtpunkte (A1, A2, A7, A9–A11 sowie die Korrektur der Folien 4, 10, 11 und 16) abschliesst und bis zum 16.12. Folien entschlackt, Anwendungsfall und F1 schärft sowie mit Stoppuhr probt, ist der Stand sehr gut verteidigbar.

---

## 2. Befunde (nach Auswirkung sortiert)

### Befund 1: Fehlende Eigenleistungs- und Prüfungsnachweise vor Abgabe

* **Schwere:** kritisch
* **Fundstelle:** `KI_NUTZUNG.md` (Zeilen 64–68), `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 16), `AUFGABEN.md` (Zeilen 17–29)
* **Beleg:** Die Verantwortungstabelle in `KI_NUTZUNG.md` (Zeilen 66–68) ist komplett leer. Auf Folie 16 steht als Platzhalter «Noch einzutragen: was Erik Rutzer, Kashif Ahmed und Hebert Ordonez Rangel selbst ausgeführt, geprüft, geändert und entschieden haben...». In `AUFGABEN.md` sind alle Pflichtaufgaben A1–A11 noch `offen`. Ohne echte, belegte Prüfung und Abgabe-Branch drohen beim Kriterium *Eigenständigkeit* und in der Diskussion erhebliche Probleme.
* **Konkrete Korrektur:** Heute die Pflichtaufgaben A1, A2, A9, A10 und A11 real durchführen. In `KI_NUTZUNG.md:66-68` je Person Betriebssystem, Python-Version, ausgeführte Befehle, geprüfte Dateien/Zahlen und übernommene/verworfene Review-Befunde eintragen. Auf Folie 16 den Platzhaltersatz durch drei konkrete Stichpunkte pro Gruppenmitglied ersetzen.
* **Aufwand:** 60–90 Minuten (Gruppe gemeinsam)
* **Frist:** vor 8.12.

### Befund 2: Widerspruch zwischen Folienüberschriften (Folie 10 & 11) und eigenem Daten-/Projektstand

* **Schwere:** kritisch
* **Fundstelle:** `teil2/results/speichertest.json` (`decision.serving_tables_meet_slo`), `docs/PROJEKTBERICHT_TEIL2.md` (Zeilen 41, 166, 181), `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 10, Folie 11), `presentation/STICHWORTE_TEIL2.md` (Zeile 22)
* **Beleg:**
1. Die vorab definierte Regel für F3 lautet wörtlich «p95 ≤ 100 ms **jeder** typischen Abfrage» (`PROJEKTBERICHT_TEIL2.md:41`, `speichertest.json` → `design.decision_rule`). Bei 18 Jahren ergibt `speichertest.json` folgerichtig `"serving_tables_meet_slo": false` (A3 = 126,10 ms). Trotzdem titelt Folie 10 pauschal «SQLite reicht, wenn das Dashboard aus Serving-Tabellen liest» und `PROJEKTBERICHT_TEIL2.md:181` urteilt «Die Antwortzeiten sind mit Serving-Tabellen für den Anwendungsfall ausreichend.»
2. Folie 11 titelt im Indikativ «Das Dashboard **läuft** als Flask-Anwendung lokal **und im Container**» (ebenso `STICHWORTE_TEIL2.md:22`), obwohl unten klein steht «Der Docker-Build ist noch nicht ausgeführt.»


* **Konkrete Korrektur:**
* Folie 10 Titel ändern zu: `SQLite reicht mit Serving-Tabellen bis 10 Jahre – bei 18 Jahren ist A3 knapp darüber`
* `PROJEKTBERICHT_TEIL2.md:181` präzisieren zu: `1. **SQLite bleibt unter Vorbehalt für A3.** Bis 10 Jahre erfüllen alle sechs Abfragen das 100-ms-Ziel; bei 18 Jahren verfehlt A3 die Regel (p95 126 ms, `serving_tables_meet_slo: false`) und wird bis zur Schlussabgabe über eine Monatstabelle entlastet.`
* Folie 11 Titel ändern zu: `Das Dashboard läuft lokal mit Flask; das Docker-Setup ist vorbereitet` (erst nach bestandener Aufgabe A3 auf «läuft lokal und im Container» ändern) und `STICHWORTE_TEIL2.md:22` angleichen.


* **Aufwand:** 15 Minuten
* **Frist:** vor 8.12.

### Befund 3: Ungeprüfte Swissgrid-Aussage steht auf Folie 4 ohne Vorbehalt als Tatsache

* **Schwere:** wichtig
* **Fundstelle:** `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 4), `docs/PROJEKTBERICHT_TEIL2.md` (Zeilen 75–83)
* **Beleg:** Bericht 3.3 (Zeile 83) markiert die Aussage «Auf der Seite haben wir keine Tages- oder Stundenauswertungen der Energieübersicht gefunden» korrekt als **«Von der Gruppe gegenzuprüfen»**. Auf Folie 4 fehlt dieser Vorbehalt vollständig – die Gegenüberstellung steht dort mit «Stand 5.12.2026» als gesicherte Tatsache. Zudem bleibt auf Folie 4 unerwähnt, welche weiteren Blätter/Aggregierungen die Swissgrid-Datei oder Webseite ggf. bereitstellt (z. B. Monatswerte).
* **Konkrete Korrektur:** Aufgabe A7 heute durchführen: `[https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html](https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html)` sowie alle Arbeitsblätter von `EnergieUebersichtCH-2024.xlsx` selbst prüfen und das Prüfergebnis festhalten. Falls heute nicht erledigt, auf Folie 4 die Fusszeile ergänzen um `(Webseite noch gegenzuprüfen)`.
* **Aufwand:** 20 Minuten
* **Frist:** vor 8.12.

### Befund 4: Zeitbudget fürs Kolloquium ohne Puffer, Demo zu lang, mehrere Folien überladen und zu klein gesetzt

* **Schwere:** wichtig
* **Fundstelle:** `presentation/STICHWORTE_TEIL2.md` (Zeilen 10–26, 52–60), `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folien 2, 4, 5, 9, 11, 12, 16)
* **Beleg:** Die PPTX-Auswertung zeigt:
* Zeitplan summiert auf exakt `15:00` Minuten bei zwei Übergaben. Für Folie 11 inkl. 6-Schritte-Demo sind nur `1:45` Minuten angesetzt, obwohl das Demo-Drehbuch selbst «höchstens zwei Minuten» verlangt – zuzüglich Architektur-Erklärung.
* Hohe Wort-/Objektdichte und kleine Schriften: Folie 2 (**129 Wörter, 30 Shapes, ab 12 pt**), Folie 4 (**95 Wörter, 30 Shapes, ab 11 pt**), Folie 5 (**106 Wörter, 41 Shapes, ab 11 pt**), Folie 9 (**114 Wörter, 7×3-Tabelle in 13–14 pt**), Folie 12 (**103 Wörter**), Anhang Folie 16 (**ab 8,0 pt**).


* **Konkrete Korrektur:** Zielzeit im Ablaufplan auf **13:30–14:00 Minuten** kürzen (1–1,5 min Puffer für Übergaben). Demo auf 3 Klicks (Startansicht → Detailfenster 20.–24.04. mit Quellzeile → Schwellen-Regler) in 60–75 s straffen. Folien 2, 4, 5, 9 und 12 auf Mindestschriftgrösse 14 pt und max. 60–75 Wörter reduzieren (konkrete Ersatzformulierungen siehe Abschnitt 4).
* **Aufwand:** 60–90 Minuten
* **Frist:** vor 16.12.

### Befund 5: Lückenhafte Quellenverweise im Code, fehlender Eintrag «Fisher (1935)» und toter Dateiverweis `README_TEIL2.md`

* **Schwere:** wichtig
* **Fundstelle:** `teil2/app.py` (Zeile 11), `teil2/statistik.py` (Zeile 3), `docs/QUELLEN_TEIL2.md`, `docs/ANFORDERUNGSABGLEICH_TEIL2.md` (Zeile 18), `teil2/abbildungen.py`, `teil2/config.py`, `run_teil2.py`, `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 15)
* **Beleg:**
1. `teil2/app.py:11` schreibt `Start Docker: siehe README_TEIL2.md` – diese Datei existiert im Repository nicht (korrekt: `README.md`).
2. `teil2/statistik.py:3` zitiert `(Fisher, 1935; Good, 2005, Kap. 3)`, aber **Fisher (1935)** fehlt im Literaturverzeichnis `docs/QUELLEN_TEIL2.md`.
3. `docs/ANFORDERUNGSABGLEICH_TEIL2.md:18` behauptet «Kopfkommentare **aller** Dateien unter `teil2/`», doch `teil2/abbildungen.py`, `teil2/config.py`, `teil2/web/static/style.css` und `run_teil2.py` enthalten keine Quellenangaben (nur Verweis auf `KI_NUTZUNG.md`).
4. Folie 15 («Anhang: Quellen») führt wesentliche Software-/Methodenquellen aus `QUELLEN_TEIL2.md` nicht auf (z. B. `Phipson & Smyth, 2010`, `Flask`, `Gunicorn`, `Plotly.js`, Kursbeispiel `python_docker_example`).


* **Konkrete Korrektur:**
* `teil2/app.py:11`: `README_TEIL2.md` → `README.md`.
* `docs/QUELLEN_TEIL2.md` unter «Methoden» ergänzen: `Fisher, R. A. (1935). The design of experiments. Oliver & Boyd.` (oder Verweis in `teil2/statistik.py:3` auf `Good, 2005, Kap. 3` beschränken).
* In `teil2/config.py` (Nielsen 1993 für 100 ms; BFS/holidays) und `teil2/abbildungen.py` (matplotlib, Farbpalette) knappe Quellenkommentare ergänzen, bzw. `ANFORDERUNGSABGLEICH_TEIL2.md:18` auf «Kopfkommentare der Fachmodule unter `teil2/`» präzisieren.


* **Aufwand:** 20 Minuten
* **Frist:** `app.py:11` und `Fisher (1935)` vor 8.12.; Rest vor 13.1.

### Befund 6: Anwendungsfall-Handlung bleibt eine UI-Aktion statt einer fachlichen Entscheidung

* **Schwere:** wichtig
* **Fundstelle:** `docs/PROJEKTBERICHT_TEIL2.md` (Zeile 33), `README.md` (Zeile 15), `presentation/STICHWORTE_TEIL2.md` (Zeile 32)
* **Beleg:** `PROJEKTBERICHT_TEIL2.md:33` formuliert: «Die ausgelöste Handlung ist die Auswahl eines Zeitfensters und der Blick in dessen Viertelstunden». Das beschreibt lediglich einen Klick im Dashboard, nicht aber die konkrete Folgeentscheidung der Organisation (Kursfolien Serving, PDF-S. 9: «Welche Aktion werden diese Daten auslösen?»). Auch bleibt unklar, in welchem institutionellen Kontext die «fiktive Energieanalyse-Abteilung» arbeitet (Energieversorger, Marktbeobachtung, Prognosequalität).
* **Konkrete Korrektur:** In `PROJEKTBERICHT_TEIL2.md:33` den Absatz konkretisieren: *«Eine Energieanalyse-Abteilung (z. B. eines Schweizer Energieversorgers oder einer energiewirtschaftlichen Marktbeobachtung) prüft im Monats- und Jahresrückblick, in welchen Zeiträumen die Schweizer Gesamtnachfrage deutlich vom kalender- und saisonüblichen Niveau abwich. Die ausgelöste Handlung ist die Priorisierung weniger, nach Energiedifferenz gereihter Zeitfenster für nachgelagerte Ursachenanalysen (z. B. Abgleich mit MeteoSwiss-Temperaturen, Strompreisen oder Prognoseabweichungen), statt 366 Tage manuell zu sichten.»*
* **Aufwand:** 20 Minuten
* **Frist:** vor 8.12. (Bericht) bzw. vor 16.12. (Vortrag)

### Befund 7: F1 als Lebenszyklus-Begründung schwächer als F2/F3; generische Begründung in Abschnitt 6

* **Schwere:** wichtig
* **Fundstelle:** `docs/PROJEKTBERICHT_TEIL2.md` (Zeile 39, Zeile 193), `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 2)
* **Beleg:** F2 und F3 prüfen je eine klare Alternative für die Pipeline (mit/ohne Feiertagsbehandlung; Serving-Tabellen vs. Direktabfrage). F1 ist dagegen nur als Entwurfsfrage ohne Vergleichsbasis formuliert, obwohl Teil 1 bereits ein globales Ausreisser-Flag (`iqr_flag` in `electricity.sqlite`) enthielt. Zudem steht in Abschnitt 6 (`PROJEKTBERICHT_TEIL2.md:193`) als Begründung für die Phase *Transformation* lediglich «F1 und F2» statt einer Begründung aus dem Anwendungsfall.
* **Konkrete Korrektur:**
* F1 schärfen (mit vorhandenen Daten prüfbar): *«Welche Kennzahl grenzt ungewöhnliche Lastphasen zuverlässiger von Saison- und Wochenzyklus ab als ein globales Ausreissermass (wie das 1,5-IQR-Flag aus Teil 1), und welche voraggregierten Serving-Tabellen benötigt sie?»*
* `PROJEKTBERICHT_TEIL2.md:193` Spalte «Begründung aus dem Anwendungsfall» ersetzen durch: `Ermöglicht faire Tagesvergleiche ohne Feiertags-Fehlalarme und liefert fertige Erwartungswerte statt manueller Nachrechnung.`


* **Aufwand:** 25 Minuten (Text), optional 45 Minuten für kurzen Vergleich mit `iqr_flag` bis 13.1.
* **Frist:** Formulierung vor 16.12.; `iqr_flag`-Vergleich vor 13.1.

### Befund 8: Ungenauigkeiten bei «28 Tests im Container», «2,8 % neben Sonn-/Feiertagsprofil» und fehlender Kennwertbezeichnung bei A1 (1 Jahr)

* **Schwere:** klein
* **Fundstelle:** `docs/PROJEKTBERICHT_TEIL2.md` (Zeilen 128, 175, 202), `Dockerfile` (Zeile 21), `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Folie 5)
* **Beleg:**
1. `PROJEKTBERICHT_TEIL2.md:202` nennt «28 automatische Tests ... Tests laufen beim Bau des Containers». Im `Dockerfile:21` laufen aber nur die **20 Tests** von Teil 2 (`teil2/tests`); die 8 Tests aus Teil 1 liegen nicht im Container und brauchen `requirements.txt`.
2. `PROJEKTBERICHT_TEIL2.md:128` schreibt «liegt im Mittel 2,8 Prozent neben dem Sonn-/Feiertagsprofil». Eigene Nachrechnung an `auswertung.json` ergibt **2,77 %** als mittlere *absolute* Abweichung (**+2,58 %** mit Vorzeichen). Ausserdem enthält `sonn_feiertag_mw` die 8 Feiertage bereits selbst (teilweise Zirkularität).
3. `PROJEKTBERICHT_TEIL2.md:175` nennt «A1 für ein Jahr: 2 ms bei 18 Jahren» direkt nach einem Satz über den Median von A3, ohne anzugeben, dass `1,75 ms ≈ 2 ms` das **p95** ist (Median: `1,21 ms`).


* **Konkrete Korrektur:** Die drei Stellen sprachlich präzisieren (z. B. «20 Serving-Tests laufen beim Bau des Containers», «mittlere absolute Abweichung 2,8 % gegenüber dem Sonn-/Feiertagsprofil, in dem die 8 Feiertage enthalten sind», «p95: 2 ms»).
* **Aufwand:** 15 Minuten
* **Frist:** vor 13.1. (Punkt 1 vor 16.12. für Folie 5)

### Befund 9: Offener Terminkonflikt (9.12. vs. 16.12.) und ungeklärtes Moodle-Abgabefeld

* **Schwere:** klein (organisatorisch aber potenziell kritisch, falls der 9.12. gilt!)
* **Fundstelle:** `AUFGABEN.md` (Zeile 13), `README.md` (Zeile 105), `PROJEKTBERICHT_TEIL2.md` (Zeile 5), `Folie 1`
* **Beleg:** Alle Dokumente nennen den 16.12., während `AUFGABEN.md:13` auf den Widerspruch zur Mail vom 4.12. («nächste Woche») hinweist und `README.md:105` vermerkt, dass am 5.12. noch kein eigenes Abgabefeld für Teil 2 sichtbar war.
* **Konkrete Korrektur:** Sofort heute auf Moodle prüfen und bei den Dozierenden rückbestätigen lassen.
* **Aufwand:** 10 Minuten
* **Frist:** vor 8.12. (sofort)

### Einordnung der 9 bekannten Schwachstellen (aus `REVIEW_README.md`)

| Nr. | Bekannte Schwachstelle | Gewicht | Kleinste sinnvolle Abhilfe |
| --- | --- | --- | --- |
| 1 | Nur ein Jahr (8 Feiertage, einseitige Jahresränder) | **Hoch** (für F2 und Signifikanz) | Am 16.12. Frage 2/3 stellen; für 13.1. mind. 2–3 weitere echte Swissgrid-Jahre (z. B. 2022, 2023, 2025) laden |
| 2 | Feiertage aus `python-holidays`, nicht amtlich gegengeprüft; keine Brückentage | **Mittel** | Stichprobe A5 gegen Liste des Bundesamts für Justiz (8 Hauptfeiertage + 1. Mai + Aargau) vor 16.12., Abweichungen in `data/reference/README.md` dokumentieren |
| 3 | Bevölkerung statt kantonalem Verbrauch als Gewicht | **Gering bis mittel** | Transparent als begründete Proxy-Grösse verteidigen (keine kantonalen Swissgrid-Daten verfügbar) |
| 4 | Speichertest synthetisch, 1 Maschine, schwankende Zeiten | **Mittel** | Vor 16.12. eigenen Lauf durch Kashif (A4) mit Hardwaredaten dokumentieren; reale Jahre bis 13.1. nachziehen |
| 5 | A3 verfehlt 100 ms bei 18 Jahren (126 ms) | **Hoch** (bricht eigene SLO-Regel) | Folie 10 ehrlich formulieren (Befund 2); bis 13.1. Monatstabelle je `(year, month, day_type, hour)` ergänzen und neu messen |
| 6 | Docker-Build nicht ausgeführt, kein Windows-/macOS-Test | **Hoch** (Kriterium Funktionalität / Option A) | A1 (alle drei OS) heute, A3 (Docker-Build) durch Kashif vor 16.12. ausführen und Ergebnis dokumentieren |
| 7 | Swissgrid-Aussage aus maschineller Zusammenfassung | **Mittel** | Heute durch Erik (A7) live prüfen (Befund 3) |
| 8 | Kursfolien-Seitenzahlen aus PDF-Export vom 1.12. | **Gering** | Stichprobenabgleich gegen Moodle-Original vor 13.1., Exportdatum wie bisher sauber angeben |
| 9 | Kolloquiumstermin (9.12. vs. 16.12.) unbestätigt | **Sofort klären** | Heute klären (Befund 9) |

---

## 3. Abgleich der Kernzahlen

Alle Zahlen wurden gegen `data/raw/EnergieUebersichtCH-2024.xlsx`, `teil2/data/serving.sqlite`, `teil2/results/auswertung.json`, `feiertage_paare.csv`, `feiertage_anteil.csv` (jeweils vor und nach eigenem Lauf von `run_teil2.py`) sowie `teil2/results/speichertest.json` (Referenzlauf, ohne erneuten Benchmark) abgeglichen. Nach `run_teil2.py` traten gegenüber dem gespeicherten Stand lediglich Gleitkomma-Differenzen im Bereich $\le 10^{-12}$ auf (inhaltlich identisch).

| Grösse | Erwarteter Wert (`REVIEW_README.md`) | Mein Wert | Urteil |
| --- | --- | --- | --- |
| Tage, Viertelstunden, Endverbrauch | 366, 35'136, 53'369'088,86 MWh | `366`, `35'136`, `53'369'088,864516 MWh` (`Uebersicht!C14` und `serving_day`) | **Bestätigt** |
| Tagesarten | 254 Werktage, 52 Samstage, 60 Sonn-/Feiertage | `254` Werktage, `52` Samstage, `60` Sonn-/Feiertage (`serving_day`) | **Bestätigt** |
| Zeitfenster bei 10 % | 11 Fenster, 29 Tage | `11` Fenster, `29` Tage (`auswertung.json`) | **Bestätigt** |
| Grösstes Fenster | 09.01. bis 14.01.2024, +13,6 %, +134,6 GWh | `2024-01-09` bis `2024-01-14`, `+13,57 %`, `+134,58 GWh` (Bericht/Folie 3 runden auf `+135 GWh`) | **Bestätigt** (Rundung `+134,6` vs. `+135` einheitlich halten) |
| Feiertagstest | n = 8, −1'207 MW, −18,1 %, p = 1/256 = 0,0039 | `n = 8`, `−1'207,08 MW`, `−18,06 %`, `p = 0,00390625` (1/256) | **Bestätigt** |
| Gewöhnliche Werktage | n = 242, 5. bis 95. Perzentil −7,5 bis +7,8 % | `n = 242`, `p05 = −7,48 %`, `p95 = +7,76 %` (Median `−0,14 %`) | **Bestätigt** |
| Feiertagsanteil und Differenz | Spearman ρ = −0,87, n = 20 | `ρ = −0,8701`, `n = 20`, `p ≈ 0,00001` | **Bestätigt** |
| Top 10 der Abweichungen | 6 Feiertage ohne, 0 mit Feiertagsbehandlung | `6` Feiertage ohne (36 auffällige Tage, 8 Feiertage), `0` mit (29 auffällige Tage, 1 Feiertag: Neujahr) | **Bestätigt** |
| Speichertest 18 Jahre, p95 | A1 27, A2 2, A3 126, A4 34, A5 2, A6 4 ms | Aus `speichertest.json`: A1 `27,48`, A2 `2,01`, A3 `126,10`, A4 `33,82`, A5 `1,95`, A6 `3,90 ms`; `serving_tables_meet_slo = false` | **Aus Datei bestätigt** (Benchmark gemäss Schwerpunkt C nicht neu ausgeführt; Folie 10 widerspricht `false`) |

**Zusatzprüfung allgemeine Prüfpunkte (2–4 aus `REVIEW_README.md`):**

* **Tragen die Antworten die Feedback-Fragen?**
* *Frage 1 (Nutzen / Kennzahl / Mehrwert Swissgrid):* **Grundsätzlich ja** – die Kennzahl ist klar definiert, nachvollziehbar und direkt im Dashboard verankert. Schwachstellen: Die ausgelöste Fachhandlung bleibt zu vage (Befund 6), und der Mehrwert gegenüber Swissgrid ist noch ungeprüft (Befund 3).
* *Frage 2 (Forschungsfragen / Feiertage):* **Stark beantwortet** – die ehrliche Differenzierung («kaum Einfluss aufs Jahresprofil −0,44 %, aber entscheidend für die Kennzahl 6/10 → 0/10») zeigt analytische Reife. Offene Flanke bleibt n = 8 (1 Jahr).
* *Frage 3 (Speicherwahl / typische Abfragen):* **Methodisch gut angelegt**, aber durch das Verfehlen der 100-ms-Regel bei A3 (18 Jahre) widerspricht die eigene Schlussfolgerung auf Folie 10 der aufgestellten Regel (Befund 2). Zudem fehlen gleichzeitige Zugriffe und Update-Verhalten im Messdesign.


* **Begründet jede Forschungsfrage eine Entscheidung im Lebenszyklus?** F2 (Transformation) und F3 (Storage/Serving) begründen konkrete Architekturentscheidungen überzeugend; F1 ist bislang nur eine Entwurfsfrage ohne Alternativenvergleich (Befund 7).
* **Ist Geplantes als geplant bezeichnet?** Im `README.md` und `PROJEKTBERICHT_TEIL2.md` vorbildlich transparent; auf **Folie 4, Folie 10 und Folie 11** jedoch nicht konsequent (Befunde 2 und 3).

---

## 4. Antworten auf die Prüfpunkte von Schwerpunkt C

### 4.1 Anforderungsmatrix

#### Anforderungen Teil 2 (Organisationsfolien PDF-S. 6, Hinweise 24.11. & Feedback 4.12.)

| Anforderung | Beleg (Pfad, Abschnitt, Folie) | Status |
| --- | --- | --- |
| Feedback aus Teil 1 berücksichtigt (3 Fragen vom 4.12.) | `docs/PROJEKTBERICHT_TEIL2.md` Abschn. 1–5; Folie 2, 3–4, 6–8, 9–10 | **erfüllt** (mit offenen Prüfungen A3, A5, A7) |
| Finaler Lebenszyklus (5 Phasen + 6 Unterströmungen) | `docs/PROJEKTBERICHT_TEIL2.md` Abschn. 6; Folie 5 | **teilweise** (Begründung bei Transformation & Unterströmungen knapp; 28-Tests-Aussage für Container ungenau) |
| Abschliessende Datenanalyse & Bereinigung | `docs/PROJEKTBERICHT_TEIL2.md` Abschn. 3–4; `teil2/kennzahl.py`, `teil2/analyse.py` | **erfüllt** (für 2024; Feiertage/Extremtage markiert statt gelöscht) |
| Hypothesentest | `docs/PROJEKTBERICHT_TEIL2.md` Abschn. 4.2; `teil2/statistik.py`, `teil2/results/feiertage_paare.csv`; Folie 7, 13 | **erfüllt** (für 2024, n = 8; Mehrjahresprüfung offen) |
| Abschliessende Transformation für Serving | `teil2/build_serving.py`, `teil2/sql/serving_schema.sql`, `docs/DATENWOERTERBUCH.md` | **erfüllt** |
| Serving Option A: Deployment-Umgebung | `teil2/app.py`, `teil2/web/`, `Dockerfile`, `docker-compose.yml`; Bericht Abschn. 7; Folie 11 | **teilweise** (Code/Dockerfile fertig, aber Docker-Build nicht ausgeführt, nicht unter Win/macOS geprüft) |
| Beantwortung der Forschungsfragen (mit Lebenszyklus-Begründung) | `docs/PROJEKTBERICHT_TEIL2.md` Abschn. 2–5; Folie 2–10 | **teilweise** (F1 schwach begründet; F3-Fazit widerspricht SLO-Ergebnis bei A3) |
| Kommentierter Code, Daten, Folien im Abgabe-Branch | Gesamtes Repository, `presentation/` | **offen** (Branch `abgabe-teil2-zwischenstand` noch nicht erstellt/gepusht, A11) |
| Quellenverweise im Code (Organisationsfolien PDF-S. 8) | Kopfkommentare in `teil2/*.py`, `Dockerfile`, `serving_schema.sql`; `docs/QUELLEN_TEIL2.md` | **teilweise** (`abbildungen.py`, `config.py`, `run_teil2.py` ohne Quellen; `Fisher, 1935` fehlt in `QUELLEN_TEIL2.md`; toter Link `README_TEIL2.md` in `app.py`) |
| Jedes Mitglied präsentiert eigenen Teil | `presentation/STICHWORTE_TEIL2.md` (Erik/Hebert/Kashif à 5 min) | **offen** (Entwurf steht, noch nicht geprobt, B1–B5) |

#### Bewertungsraster (neun Kriterien – ohne Punkte, ohne Note)

| Kriterium | Beleg (Pfad, Abschnitt, Folie) | Status | Begründung / Hauptlücke |
| --- | --- | --- | --- |
| **Kohärenz** | Bericht Abschn. 1–6; Folien 2–12 | **teilweise** | Roter Faden Feedback → F1–F3 → Dashboard ist stark; Bruch bei F3 (Regel vs. Folie 10) und bei F1-Begründung |
| **Vollständigkeit** | `docs/ANFORDERUNGSABGLEICH_TEIL2.md`; gesamter Stand | **teilweise** | Alle Bausteine angelegt, aber Docker-Build, Windows/macOS-Lauf, amtlicher Feiertagsabgleich, Swissgrid-Gegenprüfung und Branch offen |
| **Skalierbarkeit** | Bericht Abschn. 5; `teil2/benchmark_speicher.py`, `speichertest.json`; Folie 9–10, 14 | **teilweise** | Gutes 1–18-Jahres-Design und ehrliche GitHub-100-MiB-Grenze; A3 > 100 ms bei 18 Jahren, synthetische Jahre, keine Parallelität gemessen |
| **Fachlichkeit** | Bericht Abschn. 3–5; `teil2/kennzahl.py`, `statistik.py`, `queries.py`; Folie 3, 6–8 | **erfüllt** (mit Grenzen) | Dauer-gewichtete Leistung, kantonale Feiertagsgewichtung, exakter Test und Trade-offs sind fachlich sauber; Proxy Bevölkerung & Zirkularität bei 2,8 % beachten |
| **Funktionalität** | `teil2/tests/test_teil2.py`, `tests/test_project.py`, `run_teil2.py`, `teil2/app.py` | **teilweise** | 17/17 + 8/8 Tests im Review bestanden, `run_teil2.py` reproduzierbar; Flask-Webtests, Browser-UI unter Win/macOS und Docker-Build noch offen |
| **Objektivität** | Bericht Abschn. 2, 4.3, 8; `KI_NUTZUNG.md`; Folie 8, 12 | **teilweise** | Sehr ehrlich im Bericht (Abschn. 8, −0,44 %-Befund, keine Präregistrierung); Folien 4, 10 und 11 überzeichnen dagegen leicht |
| **Originalität** | `teil2/referenzdaten.py` (bevölkerungsgewichteter Feiertagsanteil), `teil2/kennzahl.py` (Energiedifferenz-Zeitfenster) | **erfüllt** | Zweckmässige, eigenständige Operationalisierung für die föderale Schweiz ohne unnötigen Methoden-Ballast |
| **Signifikanz** | `teil2/results/auswertung.json`, `feiertage_paare.csv`; Bericht 4.2–4.3; Folie 7–8 | **teilweise** | Effekt ist inhaltlich gross (−18,1 % vs. ±7,5 % Normalstreuung, p = 0,0039), aber nur auf n = 8 (ein Jahr) gestützt |
| **Eigenständigkeit** | `KI_NUTZUNG.md`, `AUFGABEN.md`, Folie 16 | **offen** | Transparenz vorbildlich, aber bisher **keine** dokumentierte Eigenleistung der drei Studierenden im Zwischenstand |

### 4.2 Lebenszyklus (Bericht Abschnitt 6, Folie 5)

* **Fünf Phasen:** Alle fünf Phasen (*Generation, Ingestion, Storage, Transformation, Serving*) sind konkret mit Teil 1 und den Ergänzungen aus Teil 2 beschrieben und nicht bloss aufgezählt. Die Begründungen aus dem Anwendungsfall sind für *Generation*, *Ingestion*, *Storage* und *Serving* nachvollziehbar. Bei **Transformation** (`PROJEKTBERICHT_TEIL2.md:193`) steht jedoch nur «F1 und F2» – hier fehlt die konkrete Rückbindung an den Anwendungsfall (Befund 7).
* **Sechs Unterströmungen:** Alle sechs Unterströmungen (*Security, Data Management, DataOps, Datenarchitektur, Orchestrierung, Software Engineering*) sind mit konkreten Projektartefakten belegt (z. B. Nur-Lese-Zugriff, `serving_metadata`-Vertrag, `/health`, Modulaufteilung) statt leerer Schlagwörter. Zwei Schwächen bleiben:
1. Im Bericht fehlt bei den Unterströmungen die explizite Begründung aus dem Anwendungsfall (z. B. *warum* kein Scheduler nötig ist oder *wann* Authentifizierung zwingend wird).
2. Die Angabe «28 Tests ... Tests laufen beim Bau des Containers» ist ungenau (im Container laufen nur die 20 Tests aus Teil 2, Befund 8). Auf Folie 5 ist die Darstellung mit 41 Shapes und 11 pt zu voll für einen 70-Sekunden-Überblick.



### 4.3 Anwendungsfall

* **Wer braucht welche Daten wofür?** Das *Wofür* (Zeitfenster mit aussergewöhnlichem Verbrauch identifizieren, um vertiefte Analysen zu priorisieren) ist gut verständlich.
* **Welche Handlung wird ausgelöst?** Schwachpunkt: Bericht Abschnitt 2 (Zeile 33) nennt als «ausgelöste Handlung» lediglich «die Auswahl eines Zeitfensters und der Blick in dessen Viertelstunden». Das ist eine Bedienung des Dashboards, keine Geschäfts- oder Analyseentscheidung.
* **Wirkt die «fiktive Energieanalyse-Abteilung» konkret genug?** Für ein Hochschulprojekt ist eine fiktive Abteilung zulässig, solange ihre Rolle, ihr Arbeitsrhythmus und der nächste Arbeitsschritt greifbar sind. Die Formulierung gewinnt sofort an Überzeugungskraft, wenn Erik sie im Vortrag klar verortet (z. B. Energieanalyseteam eines Schweizer Energieversorgers oder einer Marktanalyse-Stelle im Monats-/Jahresrückblick, das aus 366 Tagen die Top-5-Zeitfenster nach GWh-Abweichung auswählt, um gezielt Wetterdaten, Preise oder Prognosefehler nachzurecherchieren – vgl. Befund 6).

### 4.4 Mehrwert gegenüber Swissgrid (Bericht 3.3, Folie 4)

* **Prüfstatus:** Ein Live-Abruf von `swissgrid.ch` war in dieser Prüfumgebung nicht möglich; geprüft wurden die Struktur der Gegenüberstellung in Bericht 3.3 und Folie 4 sowie das Arbeitsblatt `Uebersicht` der beiliegenden Datei `EnergieUebersichtCH-2024.xlsx`.
* **Fairness der Gegenüberstellung:**
* *Stark und unstrittig:* Die Punkte «Zeitumstellung korrekt über UTC», «Feiertagsanteil / Tagesart», «Erwartungswert & Rangliste der Zeitfenster» sowie «SHA-256-Prüfsumme + Quellzeilen-Rückverfolgbarkeit» sind echte, gut belegte Mehrwerte der Pipeline.
* *Angreifbar:* Die linke Spalte reduziert Swissgrid auf «Jahresenergie und höchste Leistung» und «keine Tages- oder Stundenauswertungen» – ohne zu klären, ob die Swissgrid-Exceldatei oder die Webseite Monatswerte, interaktive Grafiken oder andere Kennzahlen bietet. Da diese Aussage bisher nur auf einer KI-Zusammenfassung beruht und auf Folie 4 **ohne Hinweis** als Fakt steht, ist sie ein Einfallstor für Rückfragen. Eriks Aufgabe A7 heute vor der Abgabe ist daher Pflicht (Befund 3).



### 4.5 Folien (Zeitplan, Dichte, Lesbarkeit und konkrete Ersatzformulierungen)

* **Realismus von 12 Hauptfolien in 15 Minuten (3 × 5 Minuten):** Grundsätzlich machbar, aber im aktuellen Ablauf (`STICHWORTE_TEIL2.md:10–26`) auf exakt **15:00 Minuten ohne Puffer** gerechnet. Kritisch ist Kashifs Teil: 4 Folien (9–12) plus Live-Demo mit 6 Schritten in 5:00 Minuten (davon nur 1:45 min für Folie 11 + Demo). Realistisch sind 11–12 Folien nur, wenn die Textfolien drastisch entschlackt werden und die Demo auf max. 60–75 Sekunden (3 Klicks) gekürzt wird.
* **Beamer-Lesbarkeit:** Die PPTX-Inspektion zeigt Schriftgrössen bis hinunter zu **11 pt** (Folien 4 und 5) und **12 pt** (Folien 2, 3, 7, 8, 10) sowie **8 pt** im Anhang (Folie 16). In einem Seminarraum sind auf Hauptfolien mindestens **14 pt** nötig. Die Diagramme auf den Folien 3, 6, 7, 8 und 10 sind als visuelle Anker sehr gut gewählt, aber einige Folien kombinieren Diagramm + Kennzahlenkacheln + lange Textblöcke (besonders Folien 2, 3, 5, 9, 12).
* **Fehlende Aussagen:**
* Auf **Folie 3** fehlt in der Unterzeile ein kurzer Hinweis, wer die Kennzahl nutzt und welche Folgehandlung sie auslöst.
* Auf **Folie 10** fehlt die ehrliche Kennzeichnung, dass A3 die eigene 100-ms-Regel bei 18 Jahren verfehlt (`serving_tables_meet_slo: false`).
* Auf **Folie 12** fehlt bei «Grenzen» die explizite Nennung der eigenen 100-ms-Grenze bei A3 bzw. der 100-MiB-GitHub-Grenze (steht nur auf Folie 10).



#### Konkrete Ersatzformulierungen für zu ändernde Folien

* **Folie 2 (aktuell 129 Wörter, 30 Shapes, ab 12 pt → auf 3 kompakte Zeilen / Tabelle reduzieren, ≥ 14 pt):**
* Titel beibehalten: `Drei Fragen aus dem Feedback bestimmen Teil 2`
* Ersatztext (3 Zeilen statt 3 überladener Boxen):
* `F1 Nutzen & Kennzahl → Welche Kennzahl markiert relevante Zeitfenster? → Entscheid Serving: Tabellen & Ansichten`
* `F2 Feiertage → Was ändert eine separate Feiertagsbehandlung? → Entscheid Transformation: Kalender & Tagesart`
* `F3 Speicherwahl → Reicht SQLite bei bis zu 18 Jahren? → Entscheid Storage/Serving: Materialisieren vs. Direktabfrage`


* Fusszeile (1 Zeile, 13–14 pt): `Teil-1-Fragen (Wochentag, Tageszeit, Saison) bleiben als Ansichten, begründen aber keinen Pipelineschritt.`


* **Folie 3 (Ergänzung Anwendungsfall):**
* Untertitel ergänzen: `Anwendungsfall: Energieanalyse priorisiert im Rückblick wenige Zeitfenster für Ursachenanalysen.` (Restliche Kacheln/Grafik beibehalten, Schrift ≥ 14 pt).


* **Folie 4 (aktuell 95 Wörter, ab 11 pt, ungeprüfte Behauptung):**
* Linke Spalte kürzen und nach A7 exakt benennen; bis dahin klare Formulierung:
* `Swissgrid-Rohdatei (2024): 64 Viertelstunden-Reihen (lokales Intervallende) · Blatt «Uebersicht» (Jahreswerte/Pmax) · keine Kalender-/Feiertagsmerkmale · keine Erwartungswerte · Korrekturen bis 6 Monate`
* `Unser Dashboard: UTC-Kalendertage (23/25 h korrekt) · Tagesart mit kantonalem Feiertagsanteil · Median-Erwartungswert & Rangliste nach GWh · SHA-256 & Quellzeile je Viertelstunde`


* Fusszeile: `Grundlage: EnergieUebersichtCH-2024.xlsx und swissgrid.ch (geprüft am 08.12.2026 [nach A7]).`


* **Folie 5 (aktuell 106 Wörter, 41 Shapes, ab 11 pt → visuell halbieren):**
* Titel beibehalten: `Der Lebenszyklus bekommt zwei Datenquellen und eine Serving-Schicht dazu`
* Phasen kompakt (nur je 3–5 Stichwörter für «Neu in Teil 2», Schrift ≥ 14 pt):
* `Generation: + Feiertage & Bevölkerung (BFS)`
* `Ingestion: + CSV-Manifest mit SHA-256`
* `Storage: + serving.sqlite (Kern unverändert)`
* `Transformation: + Feiertagsanteil, Tagesart, Kennzahl`
* `Serving: + Flask-Dashboard & Docker-Setup`


* Unterströmungen in 1 kompakt lesbarer Leiste (≥ 13–14 pt): `Security: Nur-Lese-DB, Non-Root | Data Mgmt: Vertrag + Quellzeile | DataOps: 28 Tests (20 im Build), /health | Datenarchitektur: Roh–Kern–Serving | Orchestrierung: 2 Skripte | SE: reine Module`


* **Folie 9 (aktuell 114 Wörter, 7×3-Tabelle 13–14 pt):**
* Tabellenspalte «Ansicht» kürzen (z. B. `Start`, `Verlauf`, `Vergleich`, `Profile`, `Detail`, `Mehrjahres-Plan`), rechte Anforderungen auf 4 Kurzzeilen (≥ 14 pt): `18 Jahre (~631'000 Zeilen) · Wenige Leser, 1 Batch/Monat · Ziel: p95 ≤ 100 ms · GitHub-Limit: 100 MiB`.
* Hinweis auf synthetische Jahre als gut sichtbare Fusszeile in 14 pt belassen.


* **Folie 10 (Widerspruch zu eigenem SLO beheben):**
* Titel ändern zu: `SQLite reicht mit Serving-Tabellen bis 10 Jahre; bei 18 Jahren liegt A3 knapp darüber`
* Kachel 2 präzisieren: `126 ms – A3 (Stundenprofil, 18 J.) verfehlt 100-ms-Regel → Monatstabelle bis 13.1.`


* **Folie 11 (Ehrlicher Stand beim Container):**
* Titel ändern zu: `Das Dashboard läuft lokal mit Flask; das Docker-Setup ist vorbereitet` (nach erfolgreichem A3-Test wieder auf «läuft lokal und im Container» ändern).


* **Folie 12 (aktuell 103 Wörter → straffen):**
* Grenzen auf 4 kurze Stichpunkte (je max. 8 Wörter, ≥ 15 pt): `1 Jahr: 8 Feiertage, einseitige Jahresränder · Feiertage nicht amtlich geprüft; Bevölkerung als Gewicht · Speichertest synthetisch; A3 bei 18 J. > 100 ms · Kennzahl zeigt Wann, nicht Warum`.
* Drei Fragen unverändert klar nummeriert lassen.


* **Folie 16 (Anhang, ab 8 pt + Platzhalter):**
* Schriftgrösse auf mind. 13–14 pt erhöhen; Platzhaltersatz «Noch einzutragen...» durch konkrete, abgeschlossene Beiträge von Erik, Kashif und Hebert ersetzen.



### 4.6 Rückfragen

Die fünf wahrscheinlichsten Rückfragen, die in `presentation/STICHWORTE_TEIL2.md` fehlen oder dort zu schwach adressiert sind, folgen mit konkreten Antwortvorschlägen in **Abschnitt 5**.

### 4.7 Eigenständigkeit – konkreter Fahrplan bis zum Kolloquium

Damit jedes Mitglied seinen Teil glaubwürdig ohne Ablesen vertreten kann, reichen reine Lesedurchgänge nicht. Bis zum 8.12. (Pflichtteil) bzw. 16.12. (Vortragsreife) sollte die Gruppe konkret Folgendes selbst durchführen und in `KI_NUTZUNG.md` festhalten:

* **Erik (Konzept, F1, Mehrwert, Lebenszyklus, Gesamtleitung):**
1. *Lesen & prüfen:* `docs/PROJEKTBERICHT_TEIL2.md` (Abschn. 1–3, 6), `teil2/kennzahl.py` (vollständig, 112 Zeilen), `teil2/config.py`, `docs/QUELLEN_TEIL2.md`.
2. *Rechnung von Hand nachvollziehen:* In `teil2/data/serving.sqlite` (oder über Python/SQL) den 21.04.2024 und den 01.01.2024 nachschlagen, die Vergleichstage im ±28-Tage-Fenster auflisten, deren Median bestimmen und `deviation_pct` sowie `energy_gap_gwh` einmal per Taschenrechner/Excel nachrechnen.
3. *Eigene Prüfung & Entscheidung treffen:* Swissgrid-Webseite und alle Blätter von `EnergieUebersichtCH-2024.xlsx` prüfen (A7); konkrete Folgehandlung des Anwendungsfalls (Befund 6) und geschärfte Formulierung von F1 (Befund 7) selbst festlegen; Folien 2–5 und 16 in eigenen Worten überarbeiten (A8) und die Review-Zusammenführung (`reviews/ZUSAMMENFUEHRUNG.md`, A9) leiten.


* **Hebert (Fachlichkeit, F2, Feiertage, Statistik):**
1. *Lesen & prüfen:* `teil2/referenzdaten.py`, `teil2/analyse.py`, `teil2/statistik.py`, `data/reference/feiertage_ch_2024.csv`, `data/reference/bevoelkerung_kantone_2023.csv`.
2. *Rechnung von Hand nachvollziehen:* `teil2/results/feiertage_paare.csv` öffnen, für mindestens zwei Feiertage (z. B. Karfreitag und Neujahr) die Differenz aus `mean_mw` und `reference_mw` nachrechnen sowie das Prinzip $1/2^8 = 1/256 = 0{,}0039$ frei erklären können (A6).
3. *Eigene Prüfung & Entscheidung treffen:* Die 8 Hauptfeiertage und den 1. Mai gegen die Liste des Bundesamts für Justiz prüfen (A5) und eigenständig entscheiden, ob für die Schlussabgabe weitere echte Jahre (2022, 2023, 2025) geladen werden sollen (C2).


* **Kashif (Technik, F3, Storage, Dashboard, Docker):**
1. *Lesen & prüfen:* `teil2/build_serving.py`, `teil2/sql/serving_schema.sql`, `teil2/queries.py`, `teil2/benchmark_speicher.py`, `teil2/app.py`, `Dockerfile`, `docker-compose.yml`.
2. *Eigene Ausführung & Messung:* `docker compose up --build` real ausführen, `/health` und alle 5 Ansichten im Browser testen (A3); `python run_teil2.py --speichertest` auf eigenem Rechner laufen lassen und die eigenen p95-Werte samt Hardware in Bericht 5.3, Folie 10 und 14 eintragen (A4).
3. *Eigene Entscheidung treffen:* Festlegen, wie A3 bis zum 13.1. unter 100 ms gebracht wird (Monatstabelle vs. `day_type` in `serving_day_hour`), und das 60-Sekunden-Demo-Drehbuch inklusive Ersatz-Screenshots (B3) einüben.


* **Alle drei gemeinsam:** A1 auf dem eigenen Betriebssystem ausführen (inkl. `pip install -r requirements-teil2.txt`, damit alle **20** Tests inklusive der 3 Web-Tests laufen!), Rollentausch üben (B4) und zwei vollständige Generalproben mit Stoppuhr zwischen 13:30 und 14:30 Minuten durchführen (B2).

### 4.8 Quellen (Code-Kommentare und `docs/QUELLEN_TEIL2.md`)

* **Quellen im Code (Organisationsfolien PDF-S. 8):** In den meisten Kernmodulen (`teil2/app.py`, `benchmark_speicher.py`, `kennzahl.py`, `referenzdaten.py`, `statistik.py`, `sql/serving_schema.sql`, `web/static/app.js`, `Dockerfile`) sind Quellen sauber als Kopfkommentar hinterlegt. **Mängel:**
* `teil2/abbildungen.py`, `teil2/config.py`, `teil2/web/static/style.css` und `run_teil2.py` enthalten keine Quellenkommentare (widerspricht `ANFORDERUNGSABGLEICH_TEIL2.md:18`).
* `teil2/app.py:11` enthält den toten Verweis `README_TEIL2.md` (Befund 5).
* `teil2/statistik.py:3` verweist auf `Fisher, 1935`, das im Quellenverzeichnis fehlt (Befund 5).


* **Prüfung von `docs/QUELLEN_TEIL2.md`:**
* *Form & Konsistenz:* Saubere APA-Gliederung (Daten, Kursunterlagen, Methoden, Software, KI-Hilfsmittel). Die lokale Version von `plotly.min.js` (`v4.1.1`) stimmt exakt mit dem Dateiheader überein; die gepinnten Versionen (`Flask==3.1.3`, `gunicorn==27.0.1`, `tzdata==2026.5`) stimmen mit `requirements-teil2.txt` überein, `python-holidays 0.110` und die BFS-Summe `8'962'258` mit `data/reference/manifest.json`.
* *Nicht extern prüfbar (offen für die Gruppe):* Ohne Live-Internet-/Moodle-Zugang konnten weder die Erreichbarkeit der URLs noch die Korrektheit der angegebenen PDF-Seitenzahlen der Kursfolien oder die Existenz/Kompatibilität der gepinnten Paketversionen auf PyPI gegengeprüft werden – die Gruppe muss dies wie in `QUELLEN_TEIL2.md:46` vermerkt noch selbst verifizieren.



---

## 5. Fünf Rückfragen fürs Kolloquium (mit kurzen Antworten)

Diese fünf Fragen fehlen in `presentation/STICHWORTE_TEIL2.md` oder sind dort bislang nicht ausreichend abgedeckt:

1. **«Ihre eigene Entscheidungsregel lautet: p95 ≤ 100 ms für jede typische Abfrage. Bei 18 Jahren meldet Ihr eigenes `speichertest.json` `serving_tables_meet_slo: false`, weil A3 bei 126 ms liegt. Wieso schliessen Sie trotzdem, dass SQLite reicht?»**
* *Antwort:* «Da haben Sie recht – strikt nach unserer Regel erfüllt das aktuelle Schema das Ziel nur bis 10 Jahre (max. 66 ms). Bei 18 Jahren scannt A3 über 157'000 Zeilen in `serving_day_hour`, obwohl die Datenmenge insgesamt nur 5,8 MiB gross ist. Der Engpass ist also nicht SQLite als Engine, sondern unsere Tabellen-Granularität für A3. Bis zum 13. Januar ergänzen wir eine voraggregierte Monatstabelle je Tagesart und Stunde, wodurch A3 bei 18 Jahren deutlich unter 100 ms fällt.»


2. **«"Ein Zeitfenster anklicken und Viertelstunden anschauen" ist eine Bedienung der Oberfläche, aber noch keine fachliche Aktion. Was genau löst Ihr Dashboard in der Energieanalyse-Abteilung aus – und warum reicht dafür nicht Excel auf der Swissgrid-Datei?»**
* *Antwort:* «Die eigentliche Handlung ist die Priorisierung von Ursachenanalysen: Statt 366 Tage manuell zu prüfen, pickt das Team im Monats- oder Jahresrückblick die Top-Zeitfenster nach GWh-Abweichung heraus und verknüpft nur diese mit externen Quellen wie Wetter-, Preis- oder Kraftwerksdaten. In Excel müsste man dafür jedes Mal Zeitumstellungen über UTC korrigieren, kantonale Feiertage gewichten und rollierende Mediane je Tagesart neu bauen – das Dashboard liefert genau diese wiederholbare, qualitätsgeprüfte Vorselektion samt Quellzeile.»


3. **«Karfreitag und Ostermontag sowie Weihnachten und Stephanstag liegen direkt nebeneinander und teilen sich dasselbe saisonale Umfeld. Sind die acht Paare im Permutationstest überhaupt unabhängig – und hält das Ergebnis auch ohne die Jahresrand-Tage mit nur zwei Vergleichstagen?»**
* *Antwort:* «Das ist eine echte Einschränkung eines einzelnen Jahres: Oster- und Weihnachtstage sind zeitlich gekoppelt, und am Jahresrand (Neujahr, Weihnachten, Stephanstag) ist das Referenzfenster einseitig. Selbst wenn wir nur die fünf Feiertage im Jahresinnern betrachten, liegen alle fünf deutlich unter ihren Werktagsreferenzen (zwischen −12,0 % und −21,7 %); der kleinstmögliche einseitige p-Wert bei n = 5 liegt bei 1/32 = 0,031 und wäre weiterhin unter 0,05. Genau deshalb fragen wir heute, ob wir für die Schlussabgabe weitere echte Jahre laden sollen, um mehr unabhängige Paare und zweiseitige Jahresränder zu erhalten.»


4. **«Auf Folie 8 zeigen Sie, dass die 8 Feiertage im Mittel nur 2,8 % vom Sonn-/Feiertagsprofil abweichen – aber die 8 Feiertage stecken ja selbst in diesem Profil drin. Und warum tauchen Brückentage wie der 10. Mai oder der 2. August weiterhin als auffällige Tage auf?»**
* *Antwort:* «Guter Punkt: Die 8 Feiertage machen 8 von 60 Tagen im Sonn-/Feiertagsprofil aus; die Nähe ist also leicht geschönt, aber selbst gegen reine Sonntage liegen sieben der acht Feiertage innerhalb von ±5,7 % (`auswertung.json`). Brückentage wie den 10. Mai oder 2. August behandeln wir bewusst nicht als gesetzliche Feiertage, weil dafür keine amtliche Regel existiert – genau dass die Kennzahl sie als −14 % bzw. −13 % markiert, zeigt, dass sie ungewöhnliche Nachfragetage zuverlässig sichtbar macht.»


5. **«Sie messen im Speichertest nur sequenzielle Einzelabfragen und haben kein Login und noch keinen getesteten Container. Was passiert in Ihrer Architektur, wenn zehn Analystinnen gleichzeitig zugreifen oder wenn während des Betriebs ein monatlicher Neuaufbau der Serving-Datenbank läuft?»**
* *Antwort:* «Im Dashboard öffnen alle Anfragen die SQLite-Dateien ausschliesslich im Nur-Lese-Modus (`mode=ro`), und Gunicorn bedient mehrere parallele Leser über zwei Worker-Prozesse; parallele Lesezugriffe blockieren sich in SQLite nicht. Beim Neuaufbau schreibt `build_serving.py` zuerst in eine temporäre Datei und ersetzt `serving.sqlite` erst nach allen Prüfungen atomar, sodass Leser nie einen halbfertigen Stand sehen. Für einen produktiven Multi-User-Betrieb im Netz bräuchte es zusätzlich Authentifizierung und TLS vor dem Container – das liegt ausserhalb unseres lokalen Projektumfangs.»



---

## 6. Geprüft und nicht geprüft

### Ausgeführt (in isolierter Kopie `/tmp/proj_review`; Originaldateien im Projekt unverändert)

* Entpacken von `data-engineering-stromverbrauch-teil2-zwischenstand.zip` und Sicherungskopie von `teil2/results/`
* `python -m unittest discover -s teil2/tests -t . -v` → **17 Tests bestanden**, 1 Testklasse (`WebTests`, 3 Tests) übersprungen, da `flask` in der Prüfumgebung nicht vorinstalliert ist
* `python -m unittest discover -s tests -v` → **8 von 8 Tests aus Teil 1 bestanden**
* `python run_teil2.py` (ohne `--speichertest`) → erfolgreich in 0,215 s (Serving-Build); Abgleich von `auswertung.json`, `feiertage_paare.csv`, `feiertage_anteil.csv` gegen Sicherungskopie (inhaltlich identisch, nur Gleitkomma-Rundung $\le 10^{-12}$)
* Direkte Auslesung und Nachrechnung mit Python auf: `data/raw/EnergieUebersichtCH-2024.xlsx` (`Uebersicht!C14`), `teil2/data/serving.sqlite` (`serving_day`, `serving_metadata`), `teil2/results/auswertung.json` (inkl. Nachrechnung der 2,77 % / 14,47 % aus Bericht 4.3), `teil2/results/speichertest.json`, `presentation/Stromverbrauch_Teil2_Zwischenstand.pptx` (Wortzahlen, Shapes, Tabellen, Schriftgrössen, Notizen) und `presentation/Stromverbrauch_Teil2_Zwischenstand.pdf` (Seitenzahl: 16)
* Automatische Prüfung aller Kopfkommentare in `teil2/`, `run_teil2.py`, `Dockerfile`, `docker-compose.yml` sowie projektweite Suche nach toten Referenzen (`README_TEIL2.md`, `TODO`, Altprototypen)

### Nur gelesen (ohne eigene Ausführung)

* `REVIEW_README.md`, `AUFGABEN.md`, `README.md`, `KI_NUTZUNG.md`
* `docs/PROJEKTBERICHT_TEIL2.md`, `docs/ANFORDERUNGSABGLEICH_TEIL2.md`, `docs/QUELLEN_TEIL2.md`, `docs/DATENWOERTERBUCH.md`
* `data/reference/README.md`, `data/reference/manifest.json`, `data/raw/source_manifest.json`
* `presentation/STICHWORTE_TEIL2.md`
* `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `requirements-teil2.txt`, `requirements.txt`, `run_teil2.py`
* Kopfkommentare (je erste 12–30 Zeilen) aller Dateien unter `teil2/` sowie Dateiheader von `teil2/web/static/plotly.min.js`

### Nicht geprüft / nicht zugänglich

* **Web-Anwendung im Browser (`python -m teil2.app`) und die 3 Flask-`WebTests`:** `flask` war in der Prüfumgebung nicht installiert.
* **Docker-Build (`docker compose up --build`):** Kein Docker-Daemon in der Prüfumgebung verfügbar.
* **Speichertest (`run_teil2.py --speichertest`):** Gemäss `REVIEW_README.md` Schwerpunkt B vorbehalten; Werte aus `teil2/results/speichertest.json` wurden geprüft, nicht neu gemessen.
* **Windows/macOS und Python 3.12/3.13:** Prüfumgebung lief unter Linux mit Python 3.10.16.
* **Externe Webquellen & Moodle-Originale:** Kein Live-Abruf von `swissgrid.ch` (Gegenprüfung Bericht 3.3 / Folie 4), BFS-Dokumenten, PyPI-Paketversionen, Liste des Bundesamts für Justiz sowie der ZHAW-Moodle-Unterlagen (Organisations-/Kursfolien-Seitenzahlen, Bewertungsraster-XLSX, E-Mail vom 4.12.).
* **Visuelle Beamer-Sichtprüfung:** Die PNG-Abbildungen und gerenderten PPTX-Folien wurden nicht visuell betrachtet; die Layout-/Schriftgrössenanalyse erfolgte strukturell über `python-pptx`.

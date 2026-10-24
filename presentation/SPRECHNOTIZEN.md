# Sprechernotizen und Zeitplan

Vorschlag zur Aufteilung, keine Behauptung bereits geleisteter individueller Beiträge.

## 1. Stromverbrauch im Regelblock Schweiz

**Erik Rutzer · 30 Sekunden**

Wir untersuchen, wie sich der Endverbrauch im Regelblock Schweiz nach Wochentag, Tageszeit und Saison unterscheidet. Im Zentrum steht eine überprüfbare Datenpipeline. Die Kennzahl und die Zeitbehandlung sind entscheidend, bevor wir Zahlen vergleichen. Das Projekt umfasst 2024 und bildet die Grundlage für ein späteres Analytik-Dashboard.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 2. Problem und Nutzen

**Erik Rutzer · 55 Sekunden**

Unser Anwendungsfall ist eine erste Lastanalyse. Nutzer sollen nachvollziehen können, welche Tagesarten und Zeitfenster höhere Lastniveaus aufweisen. Dafür genügt es nicht, eine Excel-Spalte zu summieren: Tageslänge, Einheiten und Quelle müssen zusammenpassen. Wir beschränken uns bewusst auf die aggregierte nationale Regelblockebene. Die Lösung unterstützt weiterführende Untersuchungen, sie steuert kein Stromnetz. Der Nutzen von Teil 1 liegt in der reproduzierbaren Datengrundlage und in verständlichen Vergleichswerten.

Quelle: Projektkonzept, Notebook Abschnitte 1 und 4. Kein realer Auftraggeber behauptet.

## 3. Forschungsfragen

**Erik Rutzer · 70 Sekunden**

Für H1 vergleichen wir in jeder vollständigen Woche das mittlere Tageslastniveau von Montag bis Freitag mit Samstag und Sonntag. Feiertage bleiben in der Hauptanalyse enthalten. Für H2 vergleichen wir zuerst innerhalb eines Tages die mittlere Leistung von acht bis zwanzig Uhr mit derjenigen von null bis sechs Uhr. Danach bilden wir Wochenmittel dieser Differenzen. Beide Nullhypothesen lauten, dass die mittlere Differenz höchstens null ist. Die dritte Frage beschreibt saisonale Muster. Wir testen hier keine weitere gerichtete Hypothese. Die Zeitfenster wurden vor dem ersten aggregierten Analyselauf festgelegt, aber nicht extern präregistriert.

Quelle: Notebook Abschnitt 2; src/analysis.py.

## 4. Lebenszyklus und Datenfluss

**Erik Rutzer · 80 Sekunden**

Die Generierung liegt ausserhalb unseres Projekts. Swissgrid stellt die aggregierten Daten bereit. Unsere Ingestion lädt einen unveränderten Jahressnapshot. Storage umfasst die Rohdatei und eine relationale SQLite-Datenbank. Die Transformation normalisiert Zeit und Einheiten, ergänzt Kalendermerkmale und erzeugt die Analyse. Als Serving-Artefakt gibt es jetzt ein ausgeführtes Notebook. Für Teil 2 planen wir ein bereitgestelltes Dashboard. Die Unterströmungen konkretisieren wir durch Hash und Herkunft, keine Zugangsschlüssel, Prüfungen mit Abbruch bei Fehlern, modulare Funktionen und einen sequenziellen Batch-Aufruf. Streaming ist für diesen historischen Anwendungsfall nicht nötig.

Quelle: Notebook Abschnitt 4; Organisationsfolien HS26, PDF-Seite 5, https://moodle.zhaw.ch/mod/resource/view.php?id=2032858

## 5. Datenquelle und Kennzahl

**Erik Rutzer · 65 Sekunden**

Wir verwenden das vollständige Jahr 2024. Die ausgewählte Grösse ist der Endverbrauch und nicht der gesamte Energiebezug inklusive Pumpen, Verlusten und Kraftwerkseigenbedarf. Den Gesamtverbrauch bewahren wir für einen Sensitivitätsvergleich auf. Die Quelle liefert Energie in Kilowattstunden je Viertelstunde. Für die mittlere Leistung teilen wir durch eine Viertelstunde und durch tausend. Das ergibt Megawatt. Ein Beispiel: 1,5 Millionen Kilowattstunden in einer Viertelstunde entsprechen 6000 Megawatt. Der Regelblock umfasst auch kleinere Gebiete ausserhalb der Schweiz. Deshalb benennen wir ihn ausdrücklich.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 6. Ingestion und Qualitätsprüfung

**Kashif Ahmed · 60 Sekunden**

Die Quelle bleibt unverändert im Rohdatenordner. Ein SHA-256-Hash identifiziert den genauen Snapshot. Die Pipeline prüft das erwartete Schema und die Einheit kWh. Alle 35’136 Intervalle des Schaltjahrs sind vorhanden. Wir finden in den ausgewählten Spalten keine fehlenden oder negativen Werte. Der IQR-Test markiert 24 hohe Werte. Da eine statistische Auffälligkeit noch keinen Messfehler belegt, bleiben diese Werte erhalten. Zusätzlich vergleichen wir die Summe mit den Kontrollsummen im Originalblatt. Bei Zeitlücken oder Schemaänderungen bricht die Pipeline ab.

Quelle: results/quality.json; src/pipeline.py; Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 7. Zeitumstellung korrekt behandeln

**Kashif Ahmed · 60 Sekunden**

Im Herbst kommt die Stunde zwischen zwei und drei Uhr zweimal vor. Eine naive Duplikatbereinigung würde vier gültige Messungen löschen. Wir lokalisieren die Zeitachse mit Europe/Zurich und erhalten beide UTC-Offsets. Der Quellzeitstempel beschreibt das Ende des Intervalls. Wir ziehen in UTC fünfzehn Minuten ab und leiten erst dann den lokalen Tag ab. Damit gehört der Wert mit dem Quellende 1. Januar 2025 um null Uhr noch zum letzten Intervall von 2024. Für Tagesvergleiche verwenden wir die mittlere Leistung, damit 23- und 25-Stunden-Tage korrekt berücksichtigt werden.

Quelle: Notebook Abschnitt 6; pandas.DatetimeIndex.tz_localize, https://pandas.pydata.org/docs/reference/api/pandas.DatetimeIndex.tz_localize.html; Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 8. Speicherentscheidung: SQLite

**Kashif Ahmed · 60 Sekunden**

Wir haben drei Speicheroptionen verglichen. CSV ist einfach, bietet aber selbst keine Schlüssel und Transaktionen. PostgreSQL wäre sinnvoll für einen gemeinsamen Server mit mehreren schreibenden Nutzern. Für unseren lokalen historischen Batch verursacht das unnötige Einrichtung. SQLite bietet SQL, Constraints und Indizes in einer einzigen Datei. Es ist deshalb für unseren jetzigen Umfang geeignet. Die Beschränkung auf einen gleichzeitigen Schreiber benennen wir offen. GitHub ist die Versionsverwaltung, kein gemeinsam laufender Datenbankserver. CSV bleibt für den Datenaustausch enthalten.

Quelle: SQLite, Appropriate Uses For SQLite, https://www.sqlite.org/whentouse.html; Notebook Abschnitt 7.

## 9. Datenmodell und Nachvollziehbarkeit

**Kashif Ahmed · 60 Sekunden**

Die Messwerttabelle enthält die Energie, abgeleitete Leistung und Zeitangaben. Eine Tagesdimension verhindert, dass wir dieselben Kalenderattribute fachlich mehrfach definieren müssen. Über einen Fremdschlüssel ist jede Messung mit dem lokalen Tag verbunden. Ein weiterer Schlüssel verweist auf die Herkunftstabelle. Die Originalzeilennummer ermöglicht die Rückverfolgung bis in die Excel-Datei. CHECK-Constraints verbieten negative Werte und einen Endverbrauch über dem Gesamtverbrauch. Die SQL-View daily_consumption berechnet die Tagesdauer und Tageskennzahlen. Der Index auf Datum und Stunde unterstützt die späteren Filter.

Quelle: sql/schema.sql; docs/DATENWOERTERBUCH.md.

## 10. Reproduzierbarkeit und Betrieb

**Kashif Ahmed · 60 Sekunden**

Mit python run_all.py entstehen Datenbank und Ergebnisse erneut. Der Import ersetzt die Datenbank erst nach erfolgreicher Validierung. Ein veränderter Rohdatenhash führt zum Abbruch. Die acht Tests prüfen unter anderem die vollständige UTC-Achse, beide Zeitumstellungstage, den Jahreswechsel und die Einheitenumrechnung. Weitere Tests betreffen die Datenbankconstraints sowie Richtung und Reproduzierbarkeit des Bootstrap-Verfahrens. Das ist ein lokaler Batch. Eine zeitgesteuerte produktive Orchestrierung und ein Lasttest für grosse Datenmengen sind noch nicht umgesetzt. Für mehrere Jahre muss der aktuell feste Jahresparameter generalisiert werden.

Quelle: run_all.py; tests/test_project.py; README.md.

## 11. Jahresmenge und Saisonmuster

**Hebert Ordonez Rangel · 60 Sekunden**

Der Endverbrauch beträgt 53.369 Terawattstunden. Der Gesamtverbrauch beträgt 61.627 Terawattstunden. Im Diagramm vergleichen wir die mittlere Leistung der vier meteorologischen Jahreszeiten und nicht ihre unterschiedlich langen Energiesummen. Winter bedeutet Januar, Februar und Dezember 2024. Sein Niveau liegt 34.4 Prozent über dem Sommer. Das ist eine Beschreibung dieses Jahres. Ohne Wetterdaten können wir den Unterschied nicht kausal der Temperatur zuschreiben. Die höchste Viertelstundenleistung liegt am 12. Januar um 09:45 Uhr bei rund 9'466 Megawatt.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 12. Mo–Fr liegt über dem Wochenende

**Hebert Ordonez Rangel · 65 Sekunden**

Die Balken zeigen die mittleren Tageslastniveaus nach Wochentag über das ganze Jahr. Der Hypothesentest verwendet dagegen gepaarte Vergleiche innerhalb der 52 vollständigen Wochen. Das hält die saisonale Lage eines Vergleichs näher zusammen. Die mittlere Differenz beträgt 920,1 Megawatt, rund 17 Prozent des Wochenendniveaus derselben Wochen. Das Bootstrap-Intervall reicht ungefähr von 830 bis 998 Megawatt. Die letzten beiden Dezembertage gehören zu einer unvollständigen ISO-Woche. Sie bleiben in den Jahreszahlen, werden aber im gepaarten Test nicht verwendet. Mo–Fr enthält Feiertage.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 13. Das Tagesfenster hat die höhere Last

**Hebert Ordonez Rangel · 65 Sekunden**

Das Tagesprofil zeigt höhere Lasten am Tag. Für H2 vergleichen wir die beiden vorab festgelegten Zeitfenster innerhalb jedes Tages. Wir vergleichen mittlere Leistung, obwohl die Fenster zwölf beziehungsweise sechs Stunden lang sind. Anschliessend aggregieren wir auf vollständige Wochen. Die mittlere Differenz beträgt 1329,5 Megawatt beziehungsweise 25,6 Prozent. Das 95-Prozent-Intervall reicht von 1189 bis 1470 Megawatt. Die Wochendifferenzen sind jedoch stark zeitlich abhängig, mit Lag-1-Korrelation von 0,77. Deshalb sind der Test und das Intervall explorativ. Die beobachtete Jahresdifferenz ist davon getrennt zu betrachten.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 14. Tests, Sensitivität und Grenzen

**Hebert Ordonez Rangel · 70 Sekunden**

Wir behandeln die Viertelstunden nicht als unabhängige Stichprobe. Der Bootstrap zieht Blöcke zusammenhängender Wochendifferenzen. Unter der Nullhypothese zentrieren wir diese Differenzen auf null. Die zwei primären p-Werte werden mit Bonferroni korrigiert. Beide liegen bei ungefähr 0,00010, der Auflösungsgrenze der Simulation. Unter den Modellannahmen verwerfen wir die Nullhypothesen. Die 95-Prozent-Intervalle sind nicht simultan korrigiert. Blocklängen zwei und acht liefern ebenfalls positive Intervalle. H1 bleibt ohne die drei ausgewählten Feiertagswochen positiv. Beim Gesamtverbrauch ist der H1-Unterschied mit 466 Megawatt kleiner. Ein vollständiges Jahr ist keine Zufallsstichprobe aller Jahre. Insbesondere die saisonale H2-Struktur schwächt die Stationaritätsannahme.

Quelle: results/hypothesis_tests.json; Shalizi (2016), Time Series, https://stat.cmu.edu/~cshalizi/uADA/16/lectures/26.pdf

## 15. Fazit und nächster Leistungsnachweis

**Hebert Ordonez Rangel · 40 Sekunden**

Unsere drei Fragen sind für den ausgewählten Jahresdatensatz beantwortet. Die Pipeline erhält alle Messungen, kontrolliert Einheiten und Zeitgrenzen und stellt die Ergebnisse reproduzierbar bereit. Die Unterschiede sind beschreibend, nicht kausal. Für Teil 2 wählen wir die Analytik-Option: ein bereitgestelltes Dashboard mit nachvollziehbaren Filtern und Qualitätsanzeigen. Zusätzlich wollen wir das Kolloquiumsfeedback berücksichtigen und die Übertragbarkeit mit weiteren Daten prüfen.

Quelle: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.

## 16. Anhang: Testverfahren

**Diskussion · 0 Sekunden**

Die Resampling-Indizes bestehen aus zufälligen Startpositionen mit jeweils vier aufeinanderfolgenden Wochen. Am Reihenende wird zirkulär fortgesetzt. Es werden genügend Blöcke gezogen und auf 52 Werte gekürzt. Der Mittelwert der unzentrierten Resamples ergibt die Perzentilintervalle. Für den p-Wert wird die beobachtete Differenz vom Resample-Mittel abgezogen. Die +1-Korrektur verhindert p=0. Der Zufallsstartwert ist dokumentiert. Eine andere plausible Blocklänge ist eine Sensitivitätsprüfung, keine Garantie für die Annahmen.

Quelle: src/analysis.py, block_test; Shalizi (2016), https://stat.cmu.edu/~cshalizi/uADA/16/lectures/26.pdf

## 17. Anhang: Quellen und Artefakte

**Diskussion · 0 Sekunden**

Vollständige Quellen: Swissgrid AG: Energieübersicht Schweiz 2024, Zeitreihen0h15 und Uebersicht. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html (Abruf 20.10.2026). Berechnung: beigefügtes Notebook und src/analysis.py.
pandas: https://pandas.pydata.org/docs/reference/api/pandas.DatetimeIndex.tz_localize.html
SQLite: https://www.sqlite.org/whentouse.html
Shalizi: https://stat.cmu.edu/~cshalizi/uADA/16/lectures/26.pdf
Moodle Organisationsfolien: https://moodle.zhaw.ch/mod/resource/view.php?id=2032858
Bewertungsraster: https://moodle.zhaw.ch/mod/resource/view.php?id=2156594

Quelle: docs/QUELLEN.md

## 18. Anhang: KI-Unterstützung

**Diskussion · 0 Sekunden**

Die Arbeit wurde umfangreich mit ChatGPT erstellt. Die Offenlegung in KI_NUTZUNG.md benennt den Umfang. Technische Prüfungen wurden in der Erstellungsumgebung ausgeführt. Sie ersetzen nicht das Verständnis und die eigene fachliche Prüfung der Gruppenmitglieder. Die Präsentationsaufteilung ist ein Vorschlag. Diese Folie und das Dokument behaupten keine bereits erfolgte unabhängige Eigenprüfung.

Quelle: KI_NUTZUNG.md; OpenAI ChatGPT, Arbeitssitzung 20.10.2026.
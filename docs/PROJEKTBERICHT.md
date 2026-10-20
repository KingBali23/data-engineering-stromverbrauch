# Stromverbrauch im Regelblock Schweiz 2024
## Projektarbeit Data Engineering – Teil 1

**ZHAW, Wirtschaftsinformatik, Herbstsemester 2026**  
**Gruppe 8:** Erik Rutzer, Kashif Ahmed, Hebert Ordonez Rangel  
**Bearbeitungsstand:** 20. Oktober 2026 · **Abgabetermin:** 27. Oktober 2026, 23:59 Uhr

Dieses Notebook verbindet Konzept, ausführbaren Code und Ergebnisse. Der gesamte
Rechenweg lässt sich mit **Restart Kernel → Run All** reproduzieren. Die unveränderte
Swissgrid-Rohdatei liegt bei. Die Analyse arbeitet nach der Installation offline.

**Transparenz:** Konzeption, Code, Auswertungstexte und Präsentation wurden mit
ChatGPT erstellt. Die Details stehen in `KI_NUTZUNG.md`. Die Originaldaten stammen
von Swissgrid. Dieses Dokument behauptet keine bereits erfolgte unabhängige Prüfung
oder individuelle Eigenleistung der Gruppenmitglieder.

### Kurzfassung
Aus Viertelstundenwerten entsteht eine nachvollziehbare Datenbasis für den Vergleich
von Lastprofilen. Die Pipeline kontrolliert das Quellschema, behandelt Sommer- und
Winterzeit, speichert Messungen in SQLite und erzeugt Auswertungen. Zwei gerichtete
Hypothesen untersuchen Wochentags- und Tageszeitunterschiede. Ein Saisonvergleich
ergänzt die Analyse. Die Erkenntnisse gelten für den dokumentierten Jahresdatensatz.

## 1. Problemstellung, Nutzen und Abgrenzung

Eine Jahresenergiemenge zeigt nicht, wann besonders viel Elektrizität benötigt wird.
Für eine erste Lastanalyse müssen Zeitstempel, Einheiten und unterschiedlich lange
Perioden korrekt behandelt werden. Sonst entstehen beispielsweise beim Wechsel
zwischen Sommer- und Winterzeit falsche Tageswerte oder vermeintliche Duplikate.

**Anwendungsfall:** Eine fiktive Energieanalyse-Abteilung benötigt eine reproduzierbare
Grundlage, um typische Lastniveaus nach Kalendermerkmalen zu vergleichen. Die Lösung
unterstützt die Auswahl von Zeitfenstern für weitere Untersuchungen. Sie ist kein
betriebsfertiges Instrument zur Netzsteuerung und liefert keine individuelle
Verbrauchsprognose.

**Ziel von Teil 1:** Ein geprüfter Datensatz, eine implementierte Speicherumgebung,
erste Bereinigung, dokumentierte Analysen und Antworten auf die Forschungsfragen.
**Ziel von Teil 2:** Ein bereitgestelltes Analytik-Dashboard (Serving, Option A), das
auf dieser Datenbank aufbaut und Rückmeldungen des Kolloquiums berücksichtigt.

**Umfang:** Kalenderjahr 2024, Regelblock Schweiz, Viertelstundenauflösung. 2024 ist
ein vollständiges Schaltjahr und liegt deutlich ausserhalb des von Swissgrid genannten
sechsmonatigen Nachlieferungsfensters [S1]. Hauptmerkmal ist der **Endverbrauch**.
Der Gesamtverbrauch dient zur Sensitivitätsprüfung. Produktion wird als zusätzliche
Quellspalte gespeichert, aber nicht als eigener Analysegegenstand interpretiert.

**Räumliche Grenze:** Der Regelblock stimmt nicht exakt mit den Schweizer Landesgrenzen
überein [S1]. Aussagen über Haushalte, Kantone oder einzelne Unternehmen wären mit
diesen aggregierten Daten nicht begründbar. Wetter, Strompreise und wirtschaftliche
Aktivität sind keine erklärenden Variablen dieses Projekts.

## 2. Forschungsfragen und Hypothesen

| Frage | Operationalisierung | Erwartung |
|---|---|---|
| F1: Wie unterscheidet sich das Lastniveau von Montag bis Freitag und am Wochenende? | Pro vollständiger ISO-Woche: Mittelwert der täglichen mittleren Leistung Mo–Fr minus entsprechender Mittelwert Sa–So | H1: Die durchschnittliche Wochendifferenz ist grösser als 0 MW |
| F2: Wie unterscheiden sich Tag und Nacht? | Pro Tag: mittlere Leistung 08:00–20:00 minus 00:00–06:00, danach Mittelwert je vollständiger Woche | H2: Die durchschnittliche Wochendifferenz ist grösser als 0 MW |
| F3: Welche saisonalen Muster und Spitzen zeigt 2024? | Mittelwerte je meteorologischer Jahreszeit, Monatsenergiemengen und höchste Viertelstundenleistung | Explorativ, kein dritter Signifikanztest |

Für H1 und H2 gilt jeweils **H0: μΔ ≤ 0** und **H1: μΔ > 0**. Die Grenzen der Zeitfenster
sind links eingeschlossen und rechts ausgeschlossen. «Mo–Fr» bezeichnet Kalendertage
und schliesst Feiertage ein. «Winter» umfasst Januar, Februar und Dezember 2024 und
somit keinen einzelnen zusammenhängenden Winter.

Die Hypothesen wurden bei der Erstellung vor dem ersten aggregierten Analyselauf
festgelegt. Es gibt keine externe Präregistrierung. Die Auswertung ist explorativ.

## 3. Datenquelle und Kennzahlen

**Quelle:** Swissgrid AG, *Energieübersicht Schweiz 2024*, Blatt `Zeitreihen0h15` [S1, S2].
Die Datei ist eine Sekundärquelle für dieses Projekt: Swissgrid aggregiert Datenmeldungen
aus der Elektrizitätswirtschaft. Die Gruppe erhebt keine eigenen Messungen.

| Quellspalte | Bedeutung | Verwendung |
|---|---|---|
| A: Zeitstempel | Lokales Ende eines 15-Minuten-Intervalls | UTC-Schlüssel, lokale Kalendermerkmale |
| B: Summe endverbrauchte Energie | Energiebezug der Endverbraucher, ohne Netzverluste, Pumpenergie und Kraftwerkseigenbedarf | Hauptanalyse |
| C: Summe produzierte Energie | Im Quellsystem ausgewiesene Produktion | Unverändert mitgeführt |
| D: Summe verbrauchte Energie | Gesamtverbrauch einschliesslich der bei B ausgeschlossenen Komponenten | Sensitivitätsvergleich |

Die Originalwerte stehen in **kWh je Viertelstunde**. Energiemengen werden summiert.
Für unterschiedlich lange Zeitfenster verwenden wir mittlere Leistung:

\[P_{MW}=E_{kWh}/(0{,}25\,h)/1000.\]

GWh = kWh / 10⁶, TWh = kWh / 10⁹. Eine Multiplikation von kWh mit vier ergibt kW,
nicht kWh. Der Begriff «Spitze» meint hier die höchste **mittlere Viertelstundenleistung**,
keinen momentanen Messwert.

Eine einzige fachlich geeignete Quelle deckt den abgegrenzten Anwendungsfall ab.
Der Kalender wird deterministisch aus der Zeitachse abgeleitet und ist keine zweite
empirische Datenquelle. Zusätzliche Datenquellen werden nicht als bereits umgesetzt dargestellt.

## 4. Entwurf des Data-Engineering-Lebenszyklus

| Phase | Umsetzung / Übergabe | Status Teil 1 |
|---|---|---|
| Generation | Messung und Aggregation durch externe Organisationen, Bereitstellung durch Swissgrid | Extern, dokumentiert |
| Ingestion | Jahres-XLSX über HTTPS, SHA-256-Snapshot und Herkunftsmanifest | Implementiert |
| Storage | Unveränderte Rohdatei, SQLite mit Zeit- und Herkunftsschlüsseln, CSV für Austausch | Implementiert |
| Transformation | Schema-/Zeitprüfung, kWh/MW, Kalender, Tages-/Wochenaggregation, erste Qualitätsanalyse | Implementiert |
| Serving | Notebook, Tabellen und Diagramme für Teil 1; später Dashboard mit Filtern | Teil 1 vorhanden, Dashboard geplant |

**Datenfluss:** Swissgrid-XLSX wird in `data/raw` versioniert. `pipeline.py` überführt
die geprüften Spalten in `data/processed/electricity.sqlite`. `analysis.py` liest die
Datenbank und schreibt ausschliesslich daraus Ergebnisse nach `results`. Das Notebook
ruft dieselben Funktionen auf. Rohdaten werden nicht überschrieben.

### Unterströmungen und Betriebsüberlegungen

| Bereich | Konkrete Entscheidung |
|---|---|
| Security | Öffentliche aggregierte Daten, keine Zugangsschlüssel im Projekt; private Repositories gezielt freigeben |
| Data Management / Governance | Herkunft, SHA-256, Quellzeile, Begriffsdefinitionen, Datum und Qualitätsbericht erhalten |
| DataOps | Wiederholbarer Batch-Lauf, feste Abhängigkeiten, Fehler führen zu Abbruch statt stiller Reparatur |
| Architektur | Modulare Schritte und einfache lokale Komponenten für den aktuellen Umfang |
| Orchestrierung | Ein sequenzieller Aufruf über `run_all.py`; keine zeitgesteuerte Ausführung in Teil 1 |
| Software Engineering | Funktionen für Download, Transformation, Persistenz und Analyse; SQL-Schema und gezielte Tests |

**Trade-off:** Batch passt zu einem historischen Jahresdatensatz. Streaming würde
zusätzliche Betriebsarbeit verursachen, ohne die Forschungsfragen besser zu beantworten.
Für mehrere Jahre wird ein parametrisierter Jahresimport benötigt. Für parallele
Schreibzugriffe oder eine gemeinsam betriebene Anwendung wäre PostgreSQL der nächste
Schritt. Beides ist ein Erweiterungsentwurf und keine bereits getestete Skalierung.

## 5. Ausführungsumgebung

Python 3.12, pandas, NumPy, openpyxl und Matplotlib verarbeiten und visualisieren die
Daten. SQLite gehört zur Python-Standardbibliothek. Jupyter-Komponenten dienen dem
Notebook. Die getesteten Versionen stehen in `requirements.txt` und
`results/software_versions.json`. Windows- und VS-Code-Anleitung: `README.md`.

## 6. Ingestion und initiale Bereinigung

`acquire()` nutzt die beigelegte Datei. Nur bei fehlender Rohdatei lädt es sie erneut.
Ein vorhandenes Manifest fixiert den Hash. Eine abweichende Quelle erfordert eine
bewusste neue Datenversion. Dadurch bleibt die Abgabe auch bei späteren Änderungen
auf der Swissgrid-Website reproduzierbar.

`load_and_clean()` prüft Überschriften und Einheiten, konvertiert Zahlen strikt und
löst die lokale Zeitachse auf. Der erste Quellwert endet um 00:15, der letzte am
01.01.2025 um 00:00. Diese Struktur und die vollständige Jahresachse begründen die
Interpretation als Intervallende. Die Zeitverschiebung zum Intervallbeginn erfolgt
in UTC, bevor lokale Kalenderattribute erzeugt werden [S3].

**Bereinigungsregeln:** Keine stillen Nullersetzungen. Fehlende Werte, negative Energie,
unerwartete Zeitlücken und echte UTC-Duplikate stoppen den Lauf. Bei diesem Snapshot
ist keine Imputation nötig. Werte ausserhalb der 1,5-IQR-Grenzen werden markiert,
aber ohne fachlichen Fehlernachweis erhalten. Eine frühe Filterung hoher Werte würde
die Analyse der Lastspitzen verzerren.

### Zeitumstellung als Datenqualitätsfall

Der 31. März hat 92 Intervalle, der 27. Oktober 100. Das ist fachlich korrekt.
Im Oktober tragen je zwei Messungen dieselbe Uhrzeit, aber unterschiedliche
UTC-Offsets. Eine Bereinigung mit `drop_duplicates` auf dem lokalen Zeitstempel
würde gültige Messungen löschen. Der Primärschlüssel ist deshalb der UTC-Intervallbeginn.

## 7. Evaluation und Implementierung der Speicherumgebung

| Kriterium | CSV allein | SQLite (gewählt) | PostgreSQL |
|---|---|---|---|
| Installation | Sehr gering | Keine separate Serverinstallation | Server oder Container |
| Datenintegrität | Muss im Code geprüft werden | Primär-/Fremdschlüssel, CHECK, Transaktionen | Ebenfalls vorhanden |
| Abfragen | Datei meist erneut einlesen | SQL, Index und Views | SQL, Index und Views |
| Gemeinsame Nutzung | Dateiversionen koordinieren | Lokale Analyse, ein Schreiber | Gemeinsamer Server, mehrere Schreiber |
| Übergabe | Einfach, aber schwaches Schema | Eine portable Datenbankdatei | Dump und Startkonfiguration nötig |

**Entscheidung:** SQLite erfüllt die Anforderungen an 35'136 Intervalle und lokale
reproduzierbare Analyse bei geringer Einrichtungslast. Die Beschränkung auf einen
gleichzeitigen Schreiber ist für diesen sequenziellen Batch akzeptabel [S4]. GitHub
dient der Versionsverwaltung, nicht als gleichzeitig beschreibbarer Datenbankserver.
CSV bleibt ein ergänzendes Austauschformat. Die Original-XLSX ist der Rohdatensnapshot.

**Schema:** `source_file` enthält Herkunft und Hash. `calendar_day` enthält je Tag
Kalendermerkmale. `measurement` referenziert beide Tabellen und speichert Quellzeile,
Zeitstempel und Messwerte. `quality_result` dokumentiert Prüfungen. Die View
`daily_consumption` berechnet Tageswerte. Der Index `(date, hour)` unterstützt
Tages- und Stundenfilter. Die neue Datenbank wird erst nach erfolgreichem Aufbau
an den Zielpfad verschoben.

## 8. Analyse aus der Datenbank

Die folgenden Ergebnisse entstehen aus SQLite. Energiemengen werden in GWh/TWh,
Lastniveaus in MW dargestellt. Für Vergleiche von Tagen wird die Tagesenergie durch
die tatsächliche Tageslänge geteilt. Damit sind 23-, 24- und 25-Stunden-Tage vergleichbar.

### Erste Befunde

Der ausgewiesene Endverbrauch beträgt **53.369 TWh**, der
Gesamtverbrauch **61.627 TWh**. Beide Werte stimmen bis auf
numerische Rundung mit den Kontrollsummen des Originalblatts `Uebersicht` überein.
Die mittlere Leistung beträgt **6075.7 MW**.
Das höchste 15-Minuten-Mittel liegt bei **9465.7 MW**, beginnend am
**12. Januar 2024 um 09:45 Uhr**.

Der Gesamtverbrauch liegt definitionsgemäss über dem Endverbrauch. Die Differenz
darf ohne getrennte Komponenten nicht vollständig als Netzverlust bezeichnet werden.
Monatssummen werden auch von der Anzahl Tage beeinflusst. Deshalb folgt zusätzlich
ein Saisonvergleich auf Basis mittlerer Leistung.

## 9. Hypothesentests und methodische Grenzen

35'136 Viertelstunden sind keine 35'136 unabhängigen Beobachtungen. Benachbarte Werte
ähneln sich. Wir berechnen deshalb **52 vollständige Wochendifferenzen** und verwenden
einen zirkulären Block-Bootstrap mit vier aufeinanderfolgenden Wochen pro Block,
20'000 Wiederholungen und festem Zufallsstartwert [S5]. Der Ansatz erhält einen Teil
der zeitlichen Abhängigkeit. Blocklängen zwei und acht dienen der Sensitivitätsprüfung.

Für die Nullverteilung wird die Reihe der Wochendifferenzen um ihren Mittelwert
zentriert. Der einseitige p-Wert ist der Anteil der zentrierten Bootstrap-Mittelwerte,
die mindestens so gross wie die beobachtete Differenz sind, mit einer +1-Korrektur.
Die 95%-Perzentilintervalle stammen aus den unzentrierten Wiederholungen. Zwei primäre
Tests werden mit Bonferroni korrigiert: `p_adj = min(1, 2*p)`, Schwelle 0,05.
Die angegebenen 95%-Intervalle sind **nicht** simultan korrigiert.

**Wichtig:** Das vollständige Jahr ist eine beobachtete endliche Grundgesamtheit.
Seine Mittelwertdifferenzen stehen ohne Signifikanztest fest. Die Tests interpretieren
2024 zusätzlich als eine Realisation eines zeitlichen Prozesses. Das setzt ungefähr
stationäre Differenzen und begrenzte Abhängigkeit voraus. Besonders H2 weist
saisonale Struktur auf. Ihre Inferenz ist daher nur explorativ; robuste Aussagen
über andere Jahre erfordern weitere Daten. Kleine p-Werte sind kein Beleg für
Kausalität und kein Nachweis der Modellannahmen.

### Interpretation H1 und H2

**F1 / H1:** Über die vollständigen Wochen liegt die mittlere Tagesleistung Mo–Fr um
**920.1 MW** beziehungsweise **17.0 %**
über Sa–So. Der Prozentwert bezieht sich auf das mittlere Wochenendniveau der gleichen
52 Wochen. Das 95%-Bootstrap-Intervall beträgt **830.2 bis 998.2 MW**.

**F2 / H2:** Das Tagesfenster liegt im Wochenmittel um **1329.5 MW**
beziehungsweise **25.6 %** über dem Nachtfenster.
Das 95%-Intervall beträgt **1189.2 bis 1469.8 MW**.

Für beide Tests ergibt sich korrigiert ungefähr **p = 0,00010**. Das ist die
Auflösungsgrenze der Simulation mit 20'000 Wiederholungen und kein exakt bekannter
extrem kleiner p-Wert. Unter den Modellannahmen wird die jeweilige Nullhypothese
verworfen. Die beobachteten Differenzen stützen die gerichteten Hypothesen für 2024.
Bei H2 ist die Lag-1-Autokorrelation der Wochendifferenzen mit
**0.77** hoch. Deren p-Wert und Intervall müssen besonders
vorsichtig interpretiert werden. Die deskriptive Differenz bleibt davon unberührt.

### Sensitivitätsprüfungen

Neben den Blocklängen prüfen wir H1 ohne die Wochen mit 1. Januar, 1. August und
25. Dezember. Das ist eine begrenzte Prüfung und kein vollständiger Feiertagskalender.
Durch das Weglassen entstehen zeitliche Lücken, weshalb für diese Teilmenge vor allem
die Effektgrösse relevant ist. Eine weitere Auswertung verwendet den Gesamtverbrauch.
Diese Zusatzanalysen sind explorativ und gehören nicht zur Familie der zwei primären Tests.

H1 bleibt nach dem Ausschluss der drei Feiertagswochen positiv
(959.7 MW).
Auch beim Gesamtverbrauch bleibt das Vorzeichen positiv, die Differenz ist aber
kleiner (466.3 MW).
Die Kennzahlwahl beeinflusst somit die Grösse des beobachteten Wochenmusters.
Bei Blocklängen von zwei bis acht Wochen bleiben die Intervalle beider Hauptanalysen
oberhalb null. Diese Stabilität beseitigt die Grenzen eines einzelnen Jahres nicht.

## 10. Saisonvergleich und Beantwortung von F3

Die meteorologischen Jahreszeiten sind Winter (Dez/Jan/Feb), Frühling (Mär–Mai),
Sommer (Jun–Aug) und Herbst (Sep–Nov). Der Vergleich nutzt mittlere Leistung und
berücksichtigt so unterschiedliche Stundenanzahlen. Er ist rein deskriptiv.

Die mittlere Leistung im Winter liegt **34.4 %**
über dem Sommerniveau. Die höchste Viertelstundenleistung tritt im Januar auf.
Damit zeigen die Daten ausgeprägte jahreszeitliche Unterschiede. Weder Temperatur
noch Heizbedarf wurden gemessen oder in einem Erklärungsmodell kontrolliert.
Eine kausale Aussage wie «Kälte verursacht genau diesen Mehrverbrauch» wäre daher
nicht gerechtfertigt. Auch eine Aussage über einen langfristigen Verbrauchstrend
lässt sich aus einem Jahr nicht ableiten.

## 11. Limitationen und Reflexion

1. **Räumliche und fachliche Abdeckung:** Regelblock statt exakte Landesgrenzen,
   aggregierter Netzbezug statt individueller Verbrauch. Die Quelle legt die Grenze fest.
2. **Ein Jahr:** Keine externe zeitliche Validierung. 2024 kann Besonderheiten enthalten.
3. **Feiertage und Ursachen:** Mo–Fr enthält Feiertage. Wetter, Preise und Wirtschaft
   fehlen. Die Ergebnisse beschreiben Zusammenhänge, keine Ursachen.
4. **Zeitinterpretation:** Quellreihenfolge und Jahresachse stützen lokale Intervallenden.
   Die Pipeline stoppt bei geänderter Struktur. Eine produktive Schnittstelle sollte
   Zeitkonventionen explizit vertraglich festhalten.
5. **Messqualität:** Vollständigkeit, Plausibilität und Summenabgleich prüfen die Datei,
   nicht die physische Richtigkeit aller zugrunde liegenden Zähler.
6. **Statistik:** Blocklänge, saisonale Struktur und nur 52 Wochen begrenzen die
   Inferenz. H2 ist stärker abhängig. Effektgrössen und deskriptive Befunde stehen im Vordergrund.
7. **Betrieb:** Lokaler Batch mit einem Jahr. Kein Lasttest für grosse Datenmengen,
   keine automatische Überwachung eines produktiven Dienstes, kein Dashboard in Teil 1.

**Eigenständiger fachlicher Schwerpunkt des Projektentwurfs:** Die Verbindung aus
korrekter Intervallzuordnung, Erhalt der doppelten Herbststunde, Energie-/Leistungs-
unterscheidung und Vergleich von End- und Gesamtverbrauch macht typische Fehler
sichtbar. «Originalität» bezeichnet hier diesen projektspezifischen Aufbau, nicht
eine neue statistische Methode oder einen Anspruch auf erstmalige Entdeckung.

## 12. Ausblick auf Teil 2 und Abnahmekriterien

Serving wird als **Analytik-Anwendungsfall (Option A)** weitergeführt. Geplant sind
ein Streamlit-Dashboard, Filter für Zeitraum und Tagesart sowie Anzeigen von Energie,
mittlerer Last und Datenqualität. Ein definiertes Deployment wird dokumentiert und
von einem zweiten Rechner aus geprüft. Die Umsetzung ist noch nicht Bestandteil
dieses ersten Leistungsnachweises.

Vor Teil 2: Feedback aus dem Kolloquium einarbeiten, mögliche Erweiterung um ein
zweites vollständiges Jahr prüfen und Feiertagsbehandlung verbessern. Bei Erweiterung
werden Eingabeparameter, Datenmodell und Tests angepasst. Eine Wetterverknüpfung ist
eine mögliche zusätzliche Fragestellung, keine Voraussetzung für die aktuelle Antwort.

**Abnahmekriterien Teil 1:** Alle erwarteten Intervalle vorhanden; Zeitachse eindeutig;
keine stillen Datenkorrekturen; Jahressummen mit Quelle abgeglichen; Datenbank lesbar;
Notebook vollständig ausführbar; Testentscheidungen und Grenzen dokumentiert;
Präsentation deckt die fünf Bewertungsbereiche ab. Die Zuordnung zu allen neun
Querschnittskriterien steht in `docs/ANFORDERUNGSABGLEICH.md`.

## 13. Quellen und Hilfsmittel

[S1] Swissgrid AG. (o. J.). *Aggregierte Energiedaten aus dem Regelblock Schweiz / Energieübersicht Schweiz*.
Abgerufen am 20.10.2026. https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html

[S2] Swissgrid AG. (2025, 31. Januar gemäss Downloadliste). *Energieübersicht Schweiz 2024* [XLSX].
Blätter `Zeitreihen0h15` und `Uebersicht`. Abgerufen am 20.10.2026.
https://www.swissgrid.ch/dam/jcr%3A4d4ca899-395d-4d3d-9958-5ace16ecbfbf/EnergieUebersichtCH-2024.xlsx
Der tatsächliche Snapshot ist über `source_manifest.json` identifiziert.

[S3] pandas development team. (o. J.). *pandas.DatetimeIndex.tz_localize*. API-Dokumentation.
https://pandas.pydata.org/docs/reference/api/pandas.DatetimeIndex.tz_localize.html

[S4] SQLite. (o. J.). *Appropriate Uses For SQLite*. https://www.sqlite.org/whentouse.html

[S5] Shalizi, C. R. (2016). *Time Series*. Advanced Data Analysis from an Elementary Point of View,
Vorlesungsunterlagen, Carnegie Mellon University. Abschnitt zum Circular Block Bootstrap.
https://stat.cmu.edu/~cshalizi/uADA/16/lectures/26.pdf

[S6] Rothstein, M. (2026, 15. September). *Data Engineering HS26 – Organisatorisches*.
ZHAW Moodle, insbesondere PDF-Seiten 4–8.
https://moodle.zhaw.ch/mod/resource/view.php?id=2032858

[S7] ZHAW. (2026). *DAENG_LNW1_2_Bewertungsraster_Projekte_2026.xlsx*. Blatt `LN1_Gruppe 1`.
https://moodle.zhaw.ch/mod/resource/view.php?id=2156594

[S8] ZHAW. (2026). *Projektarbeit, Teil 1 – Abgabehinweise*. Moodle Data Engineering HS26.
https://moodle.zhaw.ch/course/view.php?id=29847#section-7

[S9] OpenAI. (2026). *ChatGPT*, Arbeitssitzung vom 20. Oktober 2026.
Hilfsmittel für Konzeption, Implementierung, Formulierung und technische Prüfung.
Keine empirische Quelle. Umfang und Verantwortungsabgrenzung: `KI_NUTZUNG.md`.

Alle Abbildungen und Ergebniszahlen entstehen aus [S2] mit dem beigefügten Code.
Es wurde kein fremdes vollständiges Projekt oder Notebook als Vorlage übernommen.
Die Implementierung des Block-Bootstraps orientiert sich methodisch an [S5].
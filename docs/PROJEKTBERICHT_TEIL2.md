# Stromverbrauch im Regelblock Schweiz 2024
## Projektarbeit Data Engineering, Teil 2 (Zwischenstand)

**ZHAW, Data Engineering HS26, Gruppe 8:** Erik Rutzer, Kashif Ahmed, Hebert Ordonez Rangel
**Stand:** 8. Dezember 2026, nach der Review-Runde der Gruppe (`reviews/ZUSAMMENFUEHRUNG.md`). **Zwischenabgabe:** 8. Dezember 2026, 23:59 Uhr. **Kolloquium:** 16. Dezember 2026, 19:12 Uhr. **Schlussabgabe:** 13. Januar 2027, 23:59 Uhr.

**Transparenz:** Code, Auswertungen, Texte und Folien dieses Zwischenstands wurden mit KI-Unterstützung erstellt (Teil 1: ChatGPT, Teil 2: Claude). Details stehen in `KI_NUTZUNG.md`. Die Prüfung durch die Gruppenmitglieder ist in `AUFGABEN.md` geplant und wird hier nicht als erledigt behauptet. Alle Ergebniszahlen stammen aus `teil2/results/` und lassen sich mit `python run_teil2.py --speichertest` neu erzeugen. Werte aus den Reviews und aus Nachmessungen vom 8.12. sind im Text als solche bezeichnet; sie stehen in `reviews/` und lassen sich mit den Skripten unter `reviews/nachrechnung/` wiederholen.

## Kurzfassung

Teil 2 richtet die Arbeit an den drei Fragen aus dem schriftlichen Feedback vom 4. Dezember 2026 aus.

1. **Nutzen des Dashboards.** Die Kennzahl ist die Abweichung der mittleren Tagesleistung vom Erwartungswert vergleichbarer Tage. Sie findet 2024 bei einer Schwelle von 10 Prozent 11 Zeitfenster. Das grösste liegt vom 9. bis 14. Januar mit +13,6 Prozent und +135 GWh.
2. **Feiertage.** An den acht Feiertagen, die auf Montag bis Freitag fallen und für mindestens die Hälfte der Bevölkerung gelten, liegt die Tagesleistung im Mittel 18,1 Prozent (1'207 MW) unter derjenigen vergleichbarer Werktage. Der exakte Permutationstest ergibt p = 0,0039. Wir führen den Feiertagsanteil deshalb als Attribut des Kalendertags und Feiertage als eigene Tagesart.
3. **Speicher.** Bis 10 Jahre erfüllen mit Serving-Tabellen alle sechs typischen Abfragen das Ziel von 100 ms. Bei 18 Jahren erfüllen es fünf von sechs: Das Stundenprofil über den gesamten Bestand verfehlt es (p95 im Referenzlauf 126 ms, in anderen Läufen 91 bis 181 ms). Nach unserer eigenen Regel reicht das heutige Schema damit bis 10 Jahre. Eine im Review gemessene Abhilfe ist noch nicht umgesetzt. Ohne Serving-Tabellen überschreiten im gemessenen Schema alle fünf vergleichbaren Abfragen das Ziel. Der erste harte Engpass ist die Dateigrösse: Die Viertelstunden-Datenbank überschreitet ab neun Jahren die 100-MiB-Grenze von GitHub.

Bereitgestellt wird ein Dashboard mit Flask und SQLite, das lokal oder in einem Docker-Container startet. Der Container wurde am 8.12. auf GitHub mit dem offiziellen Image gebaut und gestartet, auf einem Rechner der Gruppe mit Docker noch nicht.

## 1. Ausgangslage und Feedback

Teil 1 lieferte eine geprüfte Viertelstunden-Datenbank (35'136 Intervalle, SQLite) und drei beschreibende Fragen zu Wochentag, Tageszeit und Saison. Die Dozierenden hielten im Feedback fest, dass die Pipeline die Zeitumstellung korrekt behandelt und die Quelldatei über ihre Prüfsumme nachvollziehbar macht. Für das zweite Kolloquium stellten sie drei Fragen:

| Nr. | Frage aus dem Feedback (4.12.2026) | Antwort in diesem Bericht |
|---|---|---|
| 1 | Anhand welcher Kennzahl erkennt die Energieanalyse-Abteilung Zeitfenster für vertiefte Untersuchungen? Welchen zusätzlichen Erkenntnisgewinn bietet das Dashboard gegenüber den Daten und Auswertungen von Swissgrid? | Abschnitt 3 |
| 2 | Welche Entscheidungen für die Pipeline sollen Forschungsfragen und Hypothesen überprüfen? Beispiel: Wie wirkt sich die separate Behandlung von Feiertagen auf das typische Werktagsprofil aus, und welche zusätzlichen Daten braucht es dafür? | Abschnitt 4 |
| 3 | Welche Anforderungen stellt das Dashboard an die Datenbank, wenn mehrere Jahre hinzukommen? Anhand welcher typischen Abfragen lässt sich prüfen, ob SQLite weiterhin ausreicht? | Abschnitt 5 |

Die Moodle-Ankündigung vom 24. November 2026 verlangt zusätzlich, dass jede Forschungsfrage hilft, eine Gestaltung des Lebenszyklus zu begründen. Die drei Fragen von Teil 1 erfüllen das nicht: Ihre Antwort ändert keinen Pipelineschritt. Sie bleiben als Inhalte des Dashboards erhalten (Ansichten Tagesprofile und Zeiträume vergleichen).

## 2. Anwendungsfall, Forschungsfragen und Hypothesen

**Wer braucht welche Daten wofür?** Eine fiktive Energieanalyse-Abteilung will Zeitfenster auswählen, in denen sich eine vertiefte Untersuchung lohnt, zum Beispiel mit Wetter- oder Preisdaten. Sie arbeitet rückblickend mit abgeschlossenen Monaten (Business Analytics, Kursfolien Serving, PDF-S. 17). Die ausgelöste Handlung ist die Auswahl eines Zeitfensters und der Blick in dessen Viertelstunden (ebd., PDF-S. 9: «Welche Aktion werden diese Daten auslösen?»).

Daraus folgt der Datenbedarf: Tageswerte mit korrekter Dauer, eine Einteilung in vergleichbare Tage, ein Erwartungswert je Tag, die Viertelstunden für die Detailansicht und der Verweis auf die Quellzeile.

| Frage | Entscheidung im Lebenszyklus | Hypothese oder Entscheidungsregel | Methode |
|---|---|---|---|
| **F1** Mit welcher Kennzahl erkennt die Abteilung Zeitfenster für vertiefte Untersuchungen? | Serving: welche Tabellen und Ansichten gebaut werden | keine Hypothese, Entwurfsfrage mit Sensitivitätsprüfung der Schwelle | Abschnitt 3 |
| **F2** Wie stark verändert die separate Behandlung von Feiertagen das Werktagsniveau und die Liste auffälliger Tage? | Transformation: Feiertagsanteil im Kalender, eigene Tagesart | **H1:** Mo–Fr-Feiertage haben eine tiefere mittlere Tagesleistung als vergleichbare Werktage. **H0:** mittlere Differenz ≥ 0 MW. α = 0,05 | exakter Vorzeichen-Permutationstest, gepaart |
| **F3** Reicht SQLite für die typischen Abfragen des Dashboards, wenn bis zu 18 Jahre vorliegen? | Storage und Serving: Berechnung beim Lesen oder gespeicherte Serving-Tabellen; Neuaufbau oder inkrementelle Pflege | **Regel:** ausreichend, wenn das 95. Perzentil jeder typischen Abfrage ≤ 100 ms bleibt | Messung mit 1, 5, 10 und 18 Jahren |

Die Schwelle von 50 Prozent, das Fenster von ±28 Tagen und das Ziel von 100 ms sind in `teil2/config.py` festgelegt. Dass sie vor Hypothesentest und Speichertest feststanden, lässt sich am Zwischenstand nicht belegen: Er entstand ohne Versionsgeschichte, und die Tageswerte wurden vor dem Test explorativ gesichtet. Eine Präregistrierung gibt es nicht. Mit dem ersten Commit wird jede spätere Änderung der Festlegungen nachvollziehbar.

## 3. F1: Kennzahl und Mehrwert des Dashboards

### 3.1 Die Kennzahl

**Abweichung vom Erwartungswert in Prozent.** Der Erwartungswert eines Tages ist der Median der mittleren Tagesleistung aller Tage gleicher Tagesart innerhalb von 28 Tagen davor und danach. Der Tag selbst zählt nicht mit. Tagesarten sind Werktag, Samstag und Sonn-/Feiertag. Es braucht mindestens vier vergleichbare Tage.

- Der Median reagiert kaum auf einzelne Extremtage (Kursfolien Transformation, PDF-S. 86).
- Das Fenster von vier Wochen folgt dem Jahresgang, ohne ein Saisonmodell zu brauchen.
- Die mittlere Leistung ist Energie geteilt durch die tatsächliche Dauer. Tage mit 23 und 25 Stunden bleiben vergleichbar.

Ein Tag gilt als auffällig, wenn der Betrag der Abweichung mindestens 10 Prozent erreicht. Aufeinanderfolgende auffällige Tage mit gleichem Vorzeichen bilden ein Zeitfenster. Die Fenster werden nach der Energiedifferenz zur Erwartung in GWh geordnet, damit grosse Fenster vor einzelnen Ausreissertagen stehen. Die Schwelle ist im Dashboard verstellbar.

### 3.2 Was die Kennzahl 2024 zeigt

Die übliche Abweichung ist klein: Der Median des Betrags liegt bei 2,6 Prozent, 90 Prozent der Tage liegen unter 8,9 Prozent. Die Schwelle von 10 Prozent markiert 29 Tage in 11 Zeitfenstern.

| Rang | Zeitfenster | Tage | Mittlere Abweichung | Energiedifferenz | Hinweis |
|---|---|---|---|---|---|
| 1 | 09.01. bis 14.01. | 6 | +13,6 % | +135 GWh | |
| 2 | 01.01. bis 04.01. | 4 | −16,0 % | −115 GWh | Neujahr, Berchtoldstag (38 %) |
| 3 | 20.04. bis 24.04. | 5 | +15,3 % | +103 GWh | |
| 4 | 19.01. bis 22.01. | 4 | +15,2 % | +95 GWh | |
| 5 | 21.11. bis 23.11. | 3 | +10,3 % | +52 GWh | |

Weitere Fenster betreffen unter anderem den 10. Mai und den 2. August, also die Freitage nach Auffahrt und nach dem Nationalfeiertag. Die Kennzahl sagt, wann der Verbrauch abweicht, nicht warum. Für die Ursache bräuchte die Abteilung weitere Daten, etwa Temperaturen. Das ist ausdrücklich nicht Teil dieser Arbeit.

Sensitivität der Schwelle (`auswertung.json`, `threshold_sensitivity`): 5 % ergibt 34 Fenster, 7,5 % ergibt 19, 10 % ergibt 11, 12,5 % ergibt 8, 15 % ergibt 4.

Sensitivität des Vergleichsfensters (`auswertung.json`, `robustheit.window_sensitivity`): Bei der Schwelle von 10 Prozent ergeben ±21 Tage 10 Fenster mit 24 Tagen, ±28 und ±35 Tage je 11 Fenster mit 29 Tagen. Mit ±21 Tagen haben drei Tage am Jahresanfang zu wenige Vergleichstage und keinen Erwartungswert.

### 3.3 Mehrwert gegenüber Swissgrid

| Swissgrid stellt bereit | Das Dashboard ergänzt |
|---|---|
| Jahresdatei mit 64 Zeitreihen in Viertelstunden, Zeitstempel als lokales Intervallende | Zuordnung zu lokalen Kalendertagen über UTC, korrekt bei Zeitumstellung |
| Blatt «Uebersicht» mit Jahresenergie und Pmax je Grösse | Tageswerte, Zeitraumvergleiche nach tatsächlicher Dauer, Stundenprofile je Tagesart |
| Keine Kalendermerkmale | Tagesart inklusive Feiertagsanteil der Bevölkerung |
| Keine Erwartungs- oder Vergleichswerte | Erwartungswert, Abweichung und Rangliste der Zeitfenster |
| Hinweis, dass Werte bis sechs Monate korrigiert werden können | Prüfsumme der Quelldatei und Quellzeile je Viertelstunde, Vertragsprüfung beim Start |

Grundlage der linken Spalte sind die Jahresdatei 2024 (Blätter `Uebersicht` und `Zeitreihen0h15`) und die Swissgrid-Seite «Energieübersicht Schweiz», abgerufen am 5. und erneut am 8. Dezember 2026. Die Seite bietet nur Dateien zum Herunterladen (eine Excel-Datei je Jahr, 2009 bis 2026, dazu Regelzonenbilanz), keine Diagramme und keine Tages- oder Stundenauswertungen. Die Prüfung vom 8.12. erfolgte durch Claude über einen Webabruf, nicht durch ein Mitglied der Gruppe.

**Abgrenzung zum Energiedashboard des Bundes.** Das Energiedashboard des Bundesamts für Energie (dashboard-energie.admin.ch) zeigt den Landesverbrauch der letzten Wochen mit täglicher Aktualisierung gegen Durchschnitt, Minimum und Maximum der letzten fünf Jahre, dazu eine modellbasierte Schätzung und eine Prognose für fünf Tage. Es vergleicht also mit früheren Jahren. Eine Unterscheidung nach Tagesart, markierte Zeitfenster oder Viertelstundenwerte nennt die Seite nicht. Unser Dashboard vergleicht dagegen innerhalb desselben Jahres mit Tagen gleicher Tagesart, behandelt Feiertage, ordnet Zeitfenster nach der Energiedifferenz und zeigt den einzelnen Tag in Viertelstunden. Beide Sichten ergänzen sich: Der Vergleich mit früheren Jahren zeigt das Niveau, unsere Kennzahl zeigt kurzfristige Abweichungen vom Üblichen.

## 4. F2: Feiertage

### 4.1 Zusätzliche Daten

Unsere Zielreihe misst den Endverbrauch im Regelblock als eine Summe, Feiertage sind aber kantonal. Swissgrid liefert im selben Blatt auch regionale Verbrauchsreihen, allerdings nur für 11 Kantone einzeln und für die übrigen 15 in 7 Gruppen (zum Beispiel «Verbrauch Kantone SH, ZH»). Für eine einheitliche Gewichtung aller 26 Kantone verwenden wir deshalb deren Wohnbevölkerung. Es braucht zwei zusätzliche Tabellen (`data/reference/`):

- **Feiertage je Kanton** für 2024 aus dem Paket python-holidays 0.110.
- **Ständige Wohnbevölkerung je Kanton** am 31.12.2023 vom BFS als Gewicht.

Daraus entsteht je Datum der **Feiertagsanteil**: der Anteil der Bevölkerung, deren Wohnkanton einen gesetzlichen Feiertag hat. Die Bevölkerung ist ein Ersatz für den Verbrauchsanteil der Kantone, den Swissgrid nicht für jeden Kanton einzeln ausweist. Ab einem Anteil von 50 Prozent zählt ein Tag als Feiertag und erhält die Tagesart Sonn-/Feiertag.

2024 trifft das auf acht Mo–Fr-Tage zu: Neujahr, Karfreitag, Ostermontag, Auffahrt, Pfingstmontag, Nationalfeiertag, Weihnachten und Stephanstag. Mit einer Schwelle von 25 Prozent wären es 13 Tage, mit 90 Prozent 4.

### 4.2 Hypothesentest

**Aufbau.** Jeder der acht Feiertage wird mit dem Mittel desselben Wochentags eine und zwei Wochen davor und danach verglichen. Als Vergleichstage zählen nur Tage ohne jeden kantonalen Feiertag, mindestens zwei pro Feiertag. So bleiben Wochentag und Jahreszeit nahe beieinander.

**Test.** Exakter Vorzeichen-Permutationstest für gepaarte Differenzen, einseitig. Unter H0 ist das Vorzeichen jeder Differenz zufällig. Der Test zählt alle 2⁸ = 256 Vorzeichenkombinationen aus. Er setzt keine Normalverteilung voraus und ist für kleine Stichproben exakt.

**Ergebnis** (`teil2/results/feiertage_paare.csv`):

| Feiertag | Leistung | Vergleichstage | Differenz |
|---|---|---|---|
| Neujahr, Mo 01.01. | 5'733 MW | 7'966 MW | −28,0 % |
| Karfreitag, Fr 29.03. | 5'351 MW | 6'078 MW | −12,0 % |
| Ostermontag, Mo 01.04. | 5'237 MW | 6'082 MW | −13,9 % |
| Auffahrt, Do 09.05. | 4'829 MW | 6'167 MW | −21,7 % |
| Pfingstmontag, Mo 20.05. | 4'568 MW | 5'788 MW | −21,1 % |
| Nationalfeiertag, Do 01.08. | 4'434 MW | 5'276 MW | −16,0 % |
| Weihnachten, Mi 25.12. | 6'339 MW | 7'722 MW | −17,9 % |
| Stephanstag, Do 26.12. | 6'610 MW | 7'680 MW | −13,9 % |

Die mittlere Differenz beträgt −1'207 MW oder −18,1 Prozent. Alle acht Differenzen sind negativ. Nur eine der 256 Kombinationen ist so extrem wie die beobachtete: **p = 1/256 = 0,0039 < 0,05, H0 wird verworfen.** Kleiner kann der p-Wert bei acht Paaren nicht werden.

**Robustheit (ergänzt nach der Review-Runde vom 8.12., `auswertung.json`, `robustheit`).** Der p-Wert setzt voraus, dass die Vorzeichen der acht Differenzen unter H0 unabhängig und gleich wahrscheinlich sind. Zwei Punkte sprechen dagegen. Erstens liegen Karfreitag und Ostermontag sowie Weihnachten und Stephanstag nebeneinander. Zweitens haben Neujahr, Weihnachten und Stephanstag am Jahresrand nur zwei Vergleichstage, alle auf derselben Seite. Drei Gegenrechnungen:

| Variante | Werte | Mittlere Differenz | p einseitig |
|---|---|---|---|
| Haupttest | 8 | −1'207 MW (−18,1 %) | 1/256 = 0,0039 |
| Ohne die drei Tage am Jahresrand | 5 | −994 MW (−16,9 %) | 1/32 = 0,031 |
| Ostern und Weihnachten je als ein Wert | 6 | −1'274 MW | 1/64 = 0,016 |
| Beides zusammen | 4 | −1'046 MW | 1/16 = 0,0625 |

In jeder Variante liegen alle Werte unter der Referenz, der p-Wert ist also jeweils der kleinste mögliche. Mit vier Werten kann der Test die Schwelle von 0,05 nicht mehr unterschreiten. Richtung und Grösse des Effekts sind stabil. Die statistische Absicherung hängt an der Zahl unabhängiger Feiertage und damit an weiteren Jahren.

**Einordnung der Grösse.** Dieselbe Rechnung für 242 gewöhnliche Werktage ergibt einen Median von −0,1 Prozent, 90 Prozent der Werte liegen zwischen −7,5 und +7,8 Prozent. Nur 6 dieser Werktage (2,5 Prozent) liegen so tief wie der schwächste Feiertag (−12,0 Prozent).

**Zusammenhang mit dem Feiertagsanteil (explorativ).** Über alle 20 Mo–Fr-Tage mit einem Feiertag in mindestens einem Kanton sinkt die Leistung umso stärker, je grösser der Feiertagsanteil ist: Spearman ρ = −0,87, Permutations-p ≈ 0,00001 (Auflösungsgrenze bei 100'000 Wiederholungen). Der Tag der Arbeit (43 Prozent) liegt 14,0 Prozent tiefer, Allerheiligen (33 Prozent) 8,4 Prozent, Fronleichnam (29 Prozent) 3,7 Prozent. Der Berchtoldstag fällt mit −24,3 Prozent bei 38 Prozent aus der Reihe.

Die Anteile sind Werte aus dem Paket, keine amtlichen Werte. Das Review Schwerpunkt A fand zwei Abweichungen: Das Paket zählt den Aargau am 1. Mai mit, obwohl der Tag dort laut Merkblatt des Kantons kein gesetzlicher Feiertag ist (ohne Aargau 34,6 statt 42,7 Prozent). Und es führt den Karfreitag für Graubünden nur als «optional» (mit Graubünden 91,9 statt 89,6 Prozent; von uns noch nicht amtlich geprüft). Beide Tage bleiben auf derselben Seite der 50-Prozent-Schwelle. Tagesarten, Kennzahl und Haupttest ändern sich deshalb nicht, ρ läge bei −0,88. Ob wir die Tabelle korrigieren, ist offen (`reviews/ZUSAMMENFUEHRUNG.md`, Befund 5).

### 4.3 Wirkung auf Werktagsprofil und Kennzahl

- **Jahresprofil.** Bleiben die acht Feiertage in Mo–Fr enthalten, liegt das Stundenprofil im Mittel nur 0,44 Prozent tiefer, höchstens 0,85 Prozent in einer Stunde. Acht von 262 Tagen fallen im Jahresmittel kaum ins Gewicht.
- **Monatsniveau.** Im Mai mit zwei Feiertagen liegt das Mo–Fr-Niveau 1,7 Prozent tiefer, im Dezember 1,2 Prozent.
- **Kennzahl.** Ohne Feiertagsbehandlung sind 6 der 10 grössten Abweichungen Feiertage. Mit Feiertagsbehandlung ist es keine. Von 36 auffälligen Tagen sind ohne Behandlung 8 Feiertage, mit Behandlung ist es 1 von 29 (Neujahr, siehe Grenzen).
- **Feiertage verhalten sich ähnlich wie Sonntage.** Gegenüber den Sonntagen im Fenster von ±28 Tagen weichen sieben der acht Feiertage um höchstens 4,7 Prozent ab. Die Ausnahme ist Neujahr mit −14,0 Prozent (siehe Grenzen). Das Stundenprofil der acht Feiertage liegt im Mittel des Betrags 3,2 Prozent neben dem Profil der Sonntage und 14,5 Prozent neben dem Werktagsprofil. Gegenüber dem Sonn-/Feiertagsprofil sind es 2,8 Prozent; dieses Profil enthält die acht Feiertage aber selbst (`robustheit`).

**Entscheidung für die Pipeline.** Der Kalender erhält die Spalten `holiday_name` und `holiday_share`. Die Tagesart wird daraus abgeleitet. Für ein Jahresprofil wäre der Aufwand kaum nötig. Für die Kennzahl ist er entscheidend, weil sonst bekannte Feiertage die Liste der auffälligen Tage füllen.

## 5. F3: Speicherwahl und Serving

### 5.1 Anforderungen des Dashboards an die Datenbank

| Anforderung | Festlegung |
|---|---|
| Datenmenge | 35'040 bis 35'136 Viertelstunden pro Jahr. Swissgrid bietet 18 Jahresdateien an (2009 bis 2026), also rund 631'000 Zeilen. |
| Lesen | Wenige Analystinnen und Analysten gleichzeitig, nur lesend. |
| Schreiben | Ein Batch-Prozess. Swissgrid veröffentlicht monatlich und korrigiert bis sechs Monate rückwirkend. |
| Antwortzeit | p95 ≤ 100 ms je Abfrage auf dem Server. Bis 0,1 s wirkt eine Reaktion unmittelbar (Nielsen, 1993). |
| Nachvollziehbarkeit | Jede Kennzahl führt zur Quelldatei und Quellzeile zurück. |
| Ablage | Code, Daten und Datenbank liegen im GitHub-Repository. Einzelne Dateien über 100 MiB blockiert GitHub. |

### 5.2 Typische Abfragen

| Nr. | Abfrage | Ansicht | Liest |
|---|---|---|---|
| A1 | Tagesverlauf mit Erwartungswert | Jahresverlauf | `serving_day` |
| A2 | Kennzahlen eines Zeitraums, Vergleich zweier Zeiträume | Zeiträume vergleichen | `serving_day` |
| A3 | Stundenprofil je Tagesart | Tagesprofile | `serving_day_hour` |
| A4 | Auffällige Zeitfenster | Startansicht | `serving_day` |
| A5 | Viertelstunden eines Tages mit Quellzeile | Detail zu einem Fenster | `measurement` über Index |
| A6 | Monatswerte je Jahr | Mehrjahresvergleich (geplant) | `serving_day` |

### 5.3 Messung

Der Bestand wurde auf 1, 5, 10 und 18 Jahre vergrössert. **Die zusätzlichen Jahre sind synthetisch:** echte Zeitachse und echter Kalender je Jahr, als Messwerte die Werte von 2024. Das taugt für Laufzeit und Dateigrösse, nicht für fachliche Aussagen. Jede Abfrage lief nach 3 Aufwärmläufen 30-mal je Variante, in abwechselnder Reihenfolge, jeweils mit neuer Nur-Lese-Verbindung. Gemessen wurden SQL, Lesen der Zeilen und Aufbereitung in Python, ohne HTTP und Browser. Umgebung des Referenzlaufs: Linux-Container, Python 3.13.18, SQLite 3.53.1.

p95 in Millisekunden bei 18 Jahren über den gesamten Bestand (`teil2/results/speichertest.json`):

| Abfrage | Serving-Tabellen | Direkt aus Viertelstunden |
|---|---|---|
| A1 Tagesverlauf | 27 | 157 |
| A2 Zeitraumkennzahlen | 2 | 144 |
| A3 Stundenprofil | **126** | 396 |
| A4 Auffällige Zeitfenster | 34 | 257 |
| A5 Viertelstunden eines Tages | 2 | (gleiche Abfrage) |
| A6 Monatswerte | 4 | 355 |

Die direkten Varianten rechnen etwas weniger als die Serving-Varianten: A3 unterscheidet dort nur Mo–Fr und Sa–So, A4 kennt keine Feiertage. Sie sind also eher zu günstig gemessen. Die direkte Variante nutzt nur den Index aus Teil 1. Mit einem zusätzlichen abdeckenden Index fielen A1 und A2 in zwei Nachmessungen auf p95 53 bis 102 ms (Review Schwerpunkt B und Nachmessung vom 8.12., nicht Teil des Referenzlaufs). A3, A4 und A6 blieben laut Review bei 140 bis 200 ms.

- **Bis 10 Jahre** erfüllen alle sechs Abfragen mit Serving-Tabellen das Ziel (grösster Wert 66 ms).
- **Bei 18 Jahren** verfehlt A3 über den gesamten Bestand das Ziel. Im Referenzlauf beträgt der p95 126 ms und der Median 124 ms, 20 von 30 Messungen liegen über 100 ms. Der Wert hängt von Lauf und Rechner ab: Ein früherer Lauf am selben Tag, dessen Messwerte nicht gespeichert sind, ergab einen Median von 82 ms. Zwei Läufe im Review Schwerpunkt B ergaben p95 91 und 94 ms, drei Nachmessungen am 8.12. p95 167 bis 181 ms. Stabil ist der Befund «A3 erfüllt die Regel nicht verlässlich», der genaue Wert ist es nicht.
- **Auf ein Jahr begrenzte Abfragen** bleiben unabhängig vom Bestand schnell (A1 für ein Jahr: p95 2 ms bei 18 Jahren).
- **Dateigrösse:** 12,5 MiB pro Jahr in der Viertelstunden-Datenbank, 223,5 MiB bei 18 Jahren. Die Serving-Datenbank bleibt bei 5,8 MiB.
- **Neuaufbau der Serving-Tabellen:** 0,06 s für ein Jahr, 1,3 s für 18 Jahre.

### 5.4 Entscheidungen

1. **SQLite bleibt, mit einem Vorbehalt für A3.** Bis 10 Jahre ist die Regel für alle sechs Abfragen erfüllt (grösster p95 66 ms). Bei 18 Jahren verfehlt sie A3, `speichertest.json` meldet deshalb `serving_tables_meet_slo: false`. Die Ursache liegt im Zuschnitt der Stundentabelle, nicht in SQLite: Die Abfrage verbindet und sortiert rund 158'000 Stundenzeilen. Zwei Nachmessungen (Review Schwerpunkt B und 8.12.) mit der Tagesart als Spalte der Stundentabelle und einem Index in Gruppierreihenfolge ergaben 15 bis 28 ms im Median bei gleichen Ergebnissen; die Serving-Datenbank wächst dabei von 5,8 auf 12 bis 14 MiB. Diese Änderung ist noch nicht umgesetzt (Aufgabe C3). Ein Wechsel auf einen Datenbankserver wäre erst bei mehreren gleichzeitigen Schreibern oder einem gemeinsamen Netzwerkzugriff begründet (SQLite, o. J.).
2. **Materialisieren statt beim Lesen rechnen** (Kursfolien Architekturen, PDF-S. 35, Regler «Compute-on-read ↔ Materialisierung»). Preis: ein zusätzlicher Aufbauschritt und die Gefahr veralteter Tabellen. Risikobegrenzung: Der Vertrag enthält die Prüfsummen von Quelldatenbank und Referenztabellen sowie die Festlegungen. Die Anwendung prüft sie beim Start.
3. **Vollständiger Neuaufbau statt inkrementeller Pflege.** Bei 1,3 s für 18 Jahre bringt eine inkrementelle Logik keinen spürbaren Gewinn, aber zusätzliche Fehlerquellen (Kursfolien Ingestion, PDF-S. 22, Snapshot gegenüber differentieller Extraktion).
4. **Offen für die Schlussabgabe:** A3 für lange Zeiträume entlasten, zum Beispiel mit einer Monatstabelle je Tagesart und Stunde. Und die Viertelstunden-Datenbank ab neun Jahren nicht mehr ins Repository legen, sondern aus den Rohdateien aufbauen (8 Jahre: 99,9 MiB, 9 Jahre: 112 MiB; GitHub warnt bereits ab 50 MiB, also ab fünf Jahren). Nicht gemessen sind gleichzeitige Zugriffe und der Weg über HTTP; das Review Schwerpunkt B fand bei vier gleichzeitigen Aufrufen über 18 Jahre Antwortzeiten von 100 bis 140 ms.

## 6. Finaler Data-Engineering-Lebenszyklus

| Phase | Teil 1 | Neu in Teil 2 | Begründung aus dem Anwendungsfall |
|---|---|---|---|
| Generation | Swissgrid, Energieübersicht 2024 | Feiertage je Kanton (python-holidays), Bevölkerung je Kanton (BFS) | Tagesarten brauchen Feiertage, die Quelle liefert keine |
| Ingestion | Jahresdatei als Snapshot mit SHA-256 | Referenztabellen als CSV mit Manifest und Prüfsummen | Abgeschlossenes Jahr, rückblickende Analyse: Batch genügt |
| Storage | Rohdatei, SQLite `electricity.sqlite` | Serving-Datenbank `serving.sqlite` als eigene Datei | Trennung von geprüftem Bestand und zweckgebundener Sicht (Data Mart, Kursfolien Architekturen, PDF-S. 42) |
| Transformation | Zeitachse, Einheiten, Kalender, Qualitätsprüfung | Feiertagsanteil, Tagesart, Erwartungswert, Abweichung, Stundenaggregate | F1 und F2 |
| Serving | Notebook und Abbildungen | Flask-Anwendung mit JSON-Schnittstelle, Dashboard, Docker-Container | Nutzende wählen Zeitfenster ohne Python oder SQL |

**Unterströmungen**

| Bereich | Umsetzung |
|---|---|
| Security | Öffentliche Daten, keine Zugangsdaten. Datenbanken nur lesend geöffnet, SQL ausschliesslich mit Parametern, Container ohne Root-Rechte. Keine Anmeldung: für einen gemeinsamen Betrieb wäre sie nötig. |
| Data Management | Vertrag der Serving-Schicht in `serving_metadata` (Version, Prüfsummen, Festlegungen), Datenwörterbuch, Quellzeile je Viertelstunde. |
| DataOps | 35 automatische Tests (8 aus Teil 1, 27 für Teil 2), Vertragsprüfung beim Start, `/health`-Endpunkt. Die 27 Tests von Teil 2 laufen beim Bau des Containers. |
| Datenarchitektur | Drei bewusst einfache Schichten: Rohdatei, geprüfter Kern, Serving. Trade-offs in Abschnitt 5.4. |
| Orchestrierung | `run_all.py` (Teil 1), danach `run_teil2.py`. Kein Zeitplan: Die Quelle ändert sich für 2024 nicht mehr. |
| Software Engineering | Module mit je einer Aufgabe, reine Funktionen für Kennzahl und Statistik, Quellenangaben im Code. |

## 7. Serving: Anwendung und Deployment (Option A)

Die Anwendung hat fünf Ansichten: Auffällige Zeitfenster (Start), Jahresverlauf, Zeiträume vergleichen, Tagesprofile, Daten und Qualität. Jede Ansicht ruft genau eine oder zwei der typischen Abfragen auf. Die Fusszeile zeigt die Serverzeit der letzten Abfrage.

| Start | Befehl | Stand |
|---|---|---|
| Lokal | `python -m teil2.app`, dann http://localhost:5000 | ausgeführt und im Browser geprüft (Linux). Am 8.12. auf einem Laptop der Gruppe ausgeführt (Windows 11, Python 3.14.5): 27 Tests bestanden, `/health` meldet ok |
| Container | `docker compose up --build` | Am 8.12. auf einem Rechner von GitHub (GitHub Actions, Ubuntu) mit dem offiziellen Image `python:3.12-slim` gebaut und gestartet: 27 Tests im Build bestanden, Healthcheck `healthy`, `/health` meldet ok, Stoppen in 0,5 s (`.github/workflows/docker-pruefen.yml` im Branch `ci-docker-test`). Zuvor im Review Schwerpunkt B auf einem Ersatz-Basisimage. **Auf einem Rechner der Gruppe mit Docker noch nicht ausgeführt** (Aufgabe A3) |
| Produktionsserver | `gunicorn 'teil2.app:create_app()'` | ausgeführt (Linux) |

Der Aufbau folgt dem Kursbeispiel «Webbasiertes Deployment mit Docker & Flask» (Kursfolien Serving, PDF-S. 19–21). Im Container werden die Serving-Tabellen beim Build neu erzeugt und die Tests ausgeführt. Ein Image mit veraltetem oder fehlerhaftem Stand entsteht so nicht.

**Offene Frage an die Dozierenden:** Genügt ein Container, der auf dem eigenen Rechner läuft, als Deployment-Umgebung? Oder wird eine von aussen erreichbare Bereitstellung erwartet? Die Kursfolien nennen GitHub Pages als statische Bereitstellungsschicht (PDF-S. 3). Diese Variante könnte die Serving-Tabellen als Dateien ausliefern, böte aber keine freien Abfragen der Viertelstunden.

## 8. Grenzen

1. **Ein Jahr.** Der Hypothesentest stützt sich auf acht Feiertage eines Jahres. Weitere Jahre würden ihn deutlich stärken.
2. **Jahresränder.** Am Anfang und Ende des Jahres ist das Vergleichsfenster einseitig. Neujahr, Weihnachten und Stephanstag haben im Test nur zwei Vergleichstage, alle auf derselben Seite, der Nationalfeiertag hat drei. Die Vergleichstage für Neujahr liegen in einer Phase mit hohem Verbrauch; ob das am Wetter lag, haben wir nicht geprüft. Der Wert für Neujahr (−28 Prozent) ist deshalb vermutlich zu gross. Auch die Kennzahl ist am Jahresrand empfindlich: Neujahr liegt mit ±28 Tagen 14,0 Prozent unter der Erwartung, mit ±35 Tagen 9,4 Prozent.
3. **Feiertagsdaten.** Erfasst sind gesetzliche Feiertage je Kanton. Brückentage, Betriebsferien und regionale Bräuche fehlen. Der Berchtoldstag zeigt das. Die Tabelle stammt aus einem von Freiwilligen gepflegten Paket und ist noch nicht vollständig gegen eine amtliche Liste geprüft. Bekannt sind zwei Abweichungen (1. Mai im Aargau, Karfreitag in Graubünden, Abschnitt 4.2). Im Aargau gelten mehrere Feiertage zudem nur in einem Teil der Bezirke; die Tabelle kennt nur ganze Kantone.
4. **Bevölkerung als Gewicht.** Swissgrid weist den Verbrauch nur für 11 Kantone einzeln aus, für die übrigen 15 in 7 Gruppen. Mit der Bevölkerung als Gewicht zählen Kantone mit viel Industrie zu wenig. Eine Gegenrechnung mit den regionalen Verbrauchsreihen ist offen.
5. **Kennzahl ohne Ursache.** Die Kennzahl zeigt Abweichungen. Wetter, Preise und Ferien sind nicht verknüpft.
6. **Speichertest.** Synthetische Zusatzjahre, eine Maschine, warmer Cache, keine gleichzeitigen Zugriffe, ohne HTTP und Browser. Die Zeiten schwanken zwischen Läufen.
7. **Deployment.** Der Docker-Build lief auf GitHub und im Review, aber auf keinem Rechner der Gruppe. Lokal ist die Anwendung unter Linux und Windows 11 geprüft, unter macOS nicht.
8. **Regelblock.** Er deckt sich nicht exakt mit der Landesgrenze (Abweichung laut Swissgrid unter 2 Prozent). Die Feiertagsgewichte beziehen sich auf die Schweiz.

## 9. Offene Punkte bis zur Schlussabgabe

Siehe `AUFGABEN.md`. Die wichtigsten: eigene Ausführung auf den Rechnern der Gruppe, Docker-Build, Stichprobe der Feiertagstabelle, Entscheidung über weitere echte Jahre, Entlastung von A3, Einarbeitung des Feedbacks aus dem zweiten Kolloquium.

## 10. Quellen

Vollständige Liste mit Links: `docs/QUELLEN_TEIL2.md`.

## 1. Urteil in fünf Sätzen

Der Zwischenstand von Gruppe 8 ist für die Abgabe am 8. Dezember nach drei kleinen, fachlich wichtigen Korrekturen geeignet.  
Erstens sollte die Gruppe die Wahl der Bevölkerungsgewichte richtig begründen, denn die Swissgrid-Datei enthält Verbrauchsreihen für einzelne Kantone und Kantonsgruppen.  
Zweitens muss sie die Feiertagsanteile als Modellwerte ausweisen, denn zwei amtlich belegte Abweichungen betreffen den 1. Mai im Aargau und den Karfreitag in Graubünden.  
Drittens sollte sie den p-Wert an seine Annahmen knüpfen und den Vergleich mit reinen Sonntagen zeigen, weil die bisherige Referenz weitere Feiertage enthält.  
Für das Kolloquium am 16. Dezember ist Heberts Teil vortragsreif, sobald diese Aussagen auf den Folien stehen und er die beiden unterschiedlichen Referenzwerte für Neujahr selbst erklären kann.

## 2. Befunde nach Auswirkung

**Review für Hebert Ordonez Rangel · Schwerpunkt A, Fachlichkeit und Statistik · ChatGPT · 8. Dezember 2026.** «Bericht» bezeichnet unten `docs/PROJEKTBERICHT_TEIL2.md`, «Stichworte» die Datei `presentation/STICHWORTE_TEIL2.md`. Foliennummern gelten für PPTX und PDF.

| Schwere | Fundstelle und Beleg | Kleinste sinnvolle Korrektur | Aufwand und Frist |
|---|---|---|---|
| **Kritisch** | Bericht Z. 89–94, 226 und Stichworte Z. 38 begründen den Proxy mit einer einzigen nationalen Summe. In der gelieferten XLSX, Blatt `Zeitreihen0h15`, stehen unter anderem «Verbrauch Kanton AG» in AA1, «Verbrauch Kanton TI» in AQ1 und «Verbrauch Kantone SH, ZH» in BI1. Insgesamt sind elf Kantone einzeln und die übrigen 15 in sieben Gruppen ausgewiesen. | Bericht Z. 89–94 ersetzen durch «Unsere Zielreihe misst den Endverbrauch im Regelblock. Swissgrid liefert auch regionale Verbrauchsreihen, mehrere Kantone jedoch nur gemeinsam. Für eine einheitliche Gewichtung aller 26 Kantone verwenden wir deren Wohnbevölkerung.» Z. 226 als mögliche Verzerrung formulieren. Vor einer Verwendung der regionalen Reihen Messgrösse, Gebietsabdeckung und Bezugsjahr prüfen. | 15 Min. vor Abgabe am 8.12. |
| **Wichtig** | `data/reference/feiertage_ch_2024.csv` Z. 61, 102, 108, 110, Bericht Z. 94–96, 121, Folien 6 und 13. Aargau zählt am 1. Mai vollständig, obwohl der Kanton diesen Tag ausdrücklich ausschliesst. Graubünden fehlt an Karfreitag, weil das Paket ihn dort als `optional` führt. Amtliche Belege und Rechnung in § 4.2. | Vor Abgabe 43 % als Paketwert kennzeichnen, die zwei belegten Abweichungen in `data/reference/README.md` nennen. Vor dem Vortrag die zwei Korrekturen über eine dokumentierte Liste einspielen, Prüfsummen, Auswertung und Folien gemeinsam aktualisieren. Kantonale Teilgebiete separat offenlassen. | 20 Min. vor 8.12., 1–2 Std. vor 16.12. |
| **Wichtig** | Bericht Z. 40, 43, 100–117, `teil2/statistik.py` Z. 3–8, 17–31, Folien 6, 7, 13. Die 256 Vorzeichenkombinationen sind korrekt. Aus «mittlere Differenz ≥ 0» allein folgt keine Gleichwahrscheinlichkeit dieser Kombinationen. Ostern und Weihnachten liefern jeweils zeitlich benachbarte Beobachtungen. Die Konfiguration im ZIP belegt die Parameter, aber keine zeitliche Reihenfolge ihrer Festlegung. | Auf Folie 7 schreiben «Alle acht Feiertage lagen tiefer. Unter unabhängig wechselbaren Vorzeichen ergibt sich einseitig p = 0,0039. Ohne die drei einseitig verglichenen Randtage bleiben fünf von fünf tiefer (−16,9 %).» In Bericht Z. 43 «im Code festgelegt, nach explorativer Sichtung, ohne Präregistrierung» schreiben. | 25 Min. vor 8.12. |
| **Wichtig** | Bericht Z. 128, Stichworte Z. 42, Folie 8. `teil2/analyse.py` Z. 80–83 verwendet den gemischten Typ Sonn-/Feiertag. Auch die Jahreskurve in Z. 125–136 enthält die acht untersuchten Feiertage selbst. Der mittlere absolute Stundenabstand steigt von 2,77 % auf 3,21 %, wenn nur echte Sonntage die Vergleichskurve bilden. | Auf Folie 8 schreiben «Sieben von acht Feiertagen lagen 2024 innerhalb von ±4,7 % des lokalen Sonntagsmedians. Neujahr lag 14,0 % darunter.» Für die gezeichnete Vergleichskurve echte Sonntage filtern (`weekday = 6`) oder sie ausdrücklich als gemischte Kurve beschriften. | 20 Min. Text vor 8.12., 30 Min. Grafik vor 16.12. |
| **Wichtig** | Bericht Z. 49–71, 224, Folie 7. Bei ±28 Tagen liegt Neujahr 14,0 % unter dem Dashboard-Median, bei ±35 Tagen nur 9,4 %. Folie 7 nennt zwei Feiertage mit nur zwei Test-Vergleichstagen, obwohl auch der Stephanstag dazugehört. Die «kalte Phase» in Z. 224 hat keine Temperaturreihe als Beleg. | Jahresrand bei der Kennzahl kennzeichnen. Z. 224 ersetzen durch «Für Neujahr liegen nur zwei spätere Montage vor, für Weihnachten und Stephanstag nur je zwei frühere gleiche Wochentage. Richtung und Grösse eines möglichen Randeffekts sind offen.» Auf Folie 7 alle drei nennen. | 15 Min. vor 8.12. |
| **Wichtig** | Bericht Z. 41, 164–181, README Z. 21, Folie 10, Stichworte Z. 83. Nach der eigenen Entscheidungsregel müssen **alle** Abfragen das Ziel erreichen. Das gespeicherte Ergebnis lautet `serving_tables_meet_slo: false`. A3 braucht p95 126,1 ms. | Folie 10 und Kurzantwort ändern zu «SQLite bleibt für den Zwischenstand. Bei 18 synthetischen Jahren erreichen fünf von sechs Abfragen das Ziel. Das Stundenprofil überschreitet es um 26 ms.» Volumentest und ausstehende Messung bei gleichzeitigen Zugriffen ausdrücklich unterscheiden. | 10 Min. vor 8.12. |
| **Klein** | Folie 3 und Stichworte Z. 32 nennen «±2,6 %» für den Median der **Beträge**. Stichworte Z. 40 nennen «±7,5 %» für ein asymmetrisches Intervall. Folie 11 und Stichworte Z. 22 bezeichnen den Container als laufend, obwohl README Z. 94 und Bericht Z. 214 den Build offenführen. | «Median der absoluten Abweichung: 2,6 %», «mittlere 90 %: −7,5 bis +7,8 %», «Flask lokal geprüft, Docker-Build ausstehend». | 10 Min. vor 8.12. |

## 3. Abgleich der Kernzahlen

Die Angaben in der Spalte «Review» beziehen sich auf den im ZIP verwendeten Kalender. Amtlich begründete Änderungen stehen gesondert in § 4.2.

| Grösse | Erwartet laut Projekt | Review | Urteil |
|---|---:|---:|---|
| Tage / Viertelstunden / Jahresenergie | 366 / 35’136 / 53’369’088,86 MWh | 366 / 35’136 / 53’369’088,86 MWh | Tagesdatenbank und Originalzelle `Uebersicht!C14` stimmen auf 0,01 MWh überein. |
| Werktage / Samstage / Sonn- und Feiertage | 254 / 52 / 60 | 254 / 52 / 60 | Bestätigt. 60 umfasst 52 Sonntage und acht weitere Tage. |
| 10-%-Schwelle | 11 Fenster / 29 Tage | 11 / 29 | Unabhängig aus Tagesleistungen rekonstruiert. |
| Grösstes Fenster nach absoluter Energiedifferenz | 9.–14. Januar, +13,6 %, +134,6 GWh | 6 Tage, +13,57 %, +134,58 GWh | Die +135 GWh der Folie sind korrekt gerundet. |
| Weitere vier Fenster auf Folie 3 | 1.–4.1. / 20.–24.4. / 19.–22.1. / 21.–23.11. | −16,03 % / +15,34 % / +15,20 % / +10,33 % und −114,56 / +102,85 / +95,34 / +52,40 GWh | Reihenfolge, Richtung und Rundung stimmen. |
| Betrag der Tagesabweichung, Median / 90. Perzentil | 2,6 % / 8,9 % | 2,575 % / 8,890 % | Bestätigt. |
| Feiertagstest | 8 / −1’207 MW / −18,1 % / p = 1/256 | 8 / −1’207,08 MW / −18,056 % / 0,00390625 | Bestätigt. Prozentwert ist das Mittel der acht individuellen Prozentdifferenzen. Alle acht Zeilen auf Folie 13 stimmen gerundet mit der Paar-CSV überein. |
| Gewöhnliche Werktage, 5./95. Perzentil | 242 / −7,5 % / +7,8 % | 242 / −7,479 % / +7,764 % | Bestätigt. 6 von 242 liegen mindestens so tief wie der schwächste Feiertag. |
| Spearman über Tage mit positivem Anteil, Mo–Fr | 20 / −0,87 | 20 / −0,87010 | Bestätigt, explorativ. |
| Feiertage in Top 10, ohne / mit Behandlung | 6 / 0 | 6 / 0 | Bestätigt. Unter **allen** markierten Tagen sind es 8 von 36 bzw. 1 von 29. |
| Mo–Fr-Stundenprofil mit Feiertagen, mittlere / grösste absolute Änderung | −0,44 % / 0,85 % | −0,4418 % / 0,8484 % | Mittlere Änderung vorzeichenbehaftet. Monatsmittel Mai −1,676 %, Dezember −1,218 %. |
| Feiertage Mo–Fr bei 25 / 50 / 90 % | 13 / 8 / 4 | 13 / 8 / 4 | Reproduziert. Nach der GR-Korrektur allein steigt die letzte Zahl auf 5. |
| 18 Jahre, p95 A1 bis A6 in ms | 27 / 2 / 126 / 34 / 2 / 4 | 27,48 / 2,01 / 126,10 / 33,82 / 1,95 / 3,90 | Gespeicherter Referenzlauf, keine eigene Zeitmessung. Direkte Varianten A1/A2/A3/A4/A6 runden auf 157/144/396/257/355 ms. |
| Volumentest bei 18 Jahren | rund 631’000 Intervalle / 223 MiB / 1,3 s Neuaufbau | 631’104 / 223,457 MiB / rund 1,3 s | Werte aus `speichertest.json`. Die im Vortrag erwähnten 82 ms eines früheren A3-Laufs sind laut Bericht Z. 174 nicht archiviert. |

## 4. Antworten auf die Prüfpunkte A

### 4.1 Kennzahl und Jahresrand

Für jeden Tag wurde aus `serving_day.mean_mw` eine neue Vergleichsgruppe gebildet. Der betrachtete Tag bleibt ausgeschlossen. Die gleiche Tagesart, ein Abstand von höchstens 28 Kalendertagen und mindestens vier Vergleichstage sind erforderlich. Die Abweichung beträgt `100 × (Ist / Median − 1)`. Die gespeicherten Abweichungen wurden erst nach der Rechnung zum Vergleich herangezogen. Alle 366 stimmen bis auf Rundung im Bereich von 10⁻¹⁴ Prozentpunkten überein.

| Tag | Vergleichstage vorher / nachher | So entsteht der Median | Ist / Median in MW | Abweichung |
|---|---:|---|---:|---:|
| 1. Januar, Montag, Neujahr | 0 / 4 | Die Sonntage 7., 14., 21. und 28. Januar liefern sortiert 6’168,8 / 6’327,3 / 7’002,8 / 7’045,1 MW. Mittel der beiden mittleren Werte. | 5’733,11 / 6’665,07 | −13,98 % |
| 21. April, Sonntag | 6 / 5 | Unter elf Sonn-/Feiertagen ist der sechste sortierte Wert der von Auffahrt, 9. Mai. | 5’682,25 / 4’828,78 | +17,67 % |
| 31. Dezember, Dienstag, Werktag nach 50-%-Regel | 18 / 0 | Die mittleren Werte sind 7’473,22 und 7’491,89 MW vom 3. und 16. Dezember. | 6’879,91 / 7’482,55 | −8,05 % |

**Sensitivität.** Jede Zelle zeigt *Anzahl Zeitfenster / Anzahl markierte Tage*. Die Gruppierung verlangt aufeinanderfolgende Kalendertage und das gleiche Vorzeichen. Unterschreitet ein Tag vier Vergleichstage, bleibt die Kennzahl offen.

| Vergleichsfenster | bei 5 % | bei 7,5 % | bei 10 % | bei 12,5 % | bei 15 % | Tage ohne Kennzahl |
|---|---:|---:|---:|---:|---:|---:|
| ±21 Tage | 35 / 85 | 17 / 45 | 10 / 24 | 7 / 15 | 5 / 11 | 3 |
| ±28 Tage | 34 / 90 | 19 / 53 | 11 / 29 | 8 / 20 | 4 / 10 | 0 |
| ±35 Tage | 36 / 97 | 18 / 55 | 11 / 29 | 7 / 18 | 4 / 10 | 0 |

Die identische Anzahl bei ±28 und ±35 Tagen verdeckt einen Wechsel. Bei 10 % fallen der 1. und 4. Januar weg, der 15. Januar und der 29. Juli kommen hinzu. Der 1. Januar wechselt von «zu wenige Vergleichstage» über −13,98 % zu −9,39 %. Der 31. Dezember bleibt mit −7,43 %, −8,05 % und −7,92 % in allen drei Varianten unter der Meldeschwelle. Ein wahrer Randfehler ist ohne Daten aus Dezember 2023 und Januar 2025 nicht messbar. Die Rechnungen beziffern, wie stark die Entscheidung auf die verfügbare Referenz reagiert.

**Urteil zu F1.** Der lokale Median ist für eine rückblickende Auswahl plausibel. Er ist robust gegenüber einzelnen Extremtagen, lässt sich bis zur Quelldatei erklären und liefert bei ±28 Tagen für jeden Tag einen Wert. Die Wahl von 10 % bestimmt den Prüfaufwand erheblich. Eine prüfbare Formulierung für die Feedbackfrage lautet «Welche Zeitfenster priorisiert die Abteilung bei 10 % und wie ändert sich ihre Prüfliste bei anderen Schwellen?» Die Abteilung kann im grössten Fenster sechs Tage vertiefen und über die Quellzeilen zu den Viertelstunden springen. Swissgrid dokumentiert aggregierte Viertelstundenreihen und Korrekturen. Als belegbaren Mehrwert die Rangliste mit Kalendervergleich, GWh und Detailansicht zeigen. Der symmetrische Median benötigt spätere Messwerte und eignet sich in dieser Form für den Rückblick. [Swissgrid, Energieübersicht Schweiz](https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html)

### 4.2 Feiertagsdaten und Bevölkerung

Alle 26 kantonalen Werte in `data/reference/bevoelkerung_kantone_2023.csv` stimmen einzeln mit der Spalte «Bevölkerungsstand am 31. Dezember» der BFS-Tabelle T2 überein. Ihre Summe beträgt 8’962’258. Aargau hat 726’894 Einwohner, Graubünden 204’888. Das macht zwei Feststellungen aus dem Quellenvergleich unmittelbar nachrechenbar. [BFS, T2, Seite 6](https://dam-api.bfs.admin.ch/hub/api/dam/assets/32174452/master#page=6)

| Datum 2024 | Anteil im Projekt | Was die amtliche Gegenprüfung trägt |
|---|---:|---|
| 1. Januar, Neujahr | 100 % | Die SECO-Matrix führt alle 26 Kantone. |
| 29. März, Karfreitag | 89,64 % | GR ist im Paket nur `optional`, im Bündner Ruhetagsgesetz aber ausdrücklich enthalten. GR allein hinzugerechnet ergibt **91,93 %**. Die 50-%-Klasse bleibt, die 90-%-Klasse wechselt. |
| 1. April, Ostermontag | 84,50 % | Der Feiertag ist breit belegt. Das Paket zählt ganz AG, während der Bezirk Bremgarten ausgenommen ist. FR kennt Teilgebiete mit Feiertag. Der genaue Anteil braucht feinere Gewichte. |
| 1. Mai, Tag der Arbeit | 42,67 % | AG zählt im Paket zu Unrecht voll. Allein diese Korrektur ergibt **34,56 %**. TI führt den 1. Mai als offiziellen Feiertag, die SECO-Matrix führt TI für die engere Sonntagsgleichstellung an diesem Tag nicht. SO ist im Datensatz als Halbtag separat erfasst. Alle genannten Varianten liegen unter 50 %. |
| 9. Mai, Auffahrt | 100 % | In der SECO-Matrix für alle Kantone ausgewiesen. |
| 20. Mai, Pfingstmontag | 84,50 % | Wie an Ostermontag gilt die AG-Zeile nur für einen Teil des Kantons. Das Tessiner Gesetz nennt den Tag als offiziellen Feiertag. Die Rechtsdefinition beeinflusst den Anteil. |
| 1. August, Bundesfeiertag | 100 % | Landesweit bestätigt. Im Test gibt es drei unbelastete Vergleichsdonnerstage, weil am 15. August kantonale Feiertage vorliegen. |
| 25. Dezember, Weihnachten | 100 % | In der SECO-Matrix für alle Kantone ausgewiesen. |
| 26. Dezember, Stephanstag | 68,38 % | Weit verbreitet, aber AG gilt nur teilweise. Umgekehrt deckt das Paket mit FR als `optional` die Gemeinden mit Sonntagsgleichstellung nicht ab. NE kennt eine Sonntagsbedingung für Weihnachten, die 2024 nicht erfüllt war. |

Grundlage sind die SECO-Matrix mit Stand 12.12.2024 samt regionalen Ausnahmen sowie die kantonalen Quellen. Das BJ-Verzeichnis bildet auch gleichgestellte Tage für **Fristen** ab und hat Stand 2011. Für die Frage nach Arbeitsruhe ist das SECO der passendere Vergleich. Das BJ erläutert diesen Geltungsbereich selbst. [SECO, Feiertage Schweiz, Seiten 2–7](https://www.seco.admin.ch/dam/de/sd-web/x5LtHPJdNis5/Anhang-Feiertage-Schweiz-Auszug-ArG-ArGV1-5-SECO-SB-2024-DE.pdf) · [BJ, Hinweise zum Verzeichnis](https://www.bj.admin.ch/dam/de/sd-web/4Ad6GMn8rA0i/hinweise-kant-feiertage.pdf) · [Aargau, Feiertage nach Bezirk](https://www.ag.ch/media/kanton-aargau/dvi/dokumente/awa/awa/arbeitnehmerschutz-im-betrieb/feiertage.pdf) · [Graubünden, Art. 2](https://www.gr-lex.gr.ch/api/de/versions/2604/pdf_file) · [Tessin, Art. 1](https://m3.ti.ch/CAN/RLeggi/public/index.php/raccolta-leggi/pdfatto/atto/568) · [Neuenburg, Art. 3](https://rsn.ne.ch/DATA/program/books/RSN2024/20246/htm/941.02.htm)

**Entscheidung für die Transformation.** Für eine erste, reproduzierbare Klassifikation ist `public` brauchbar. Als Anteil der Menschen, die tatsächlich frei haben, ist der Wert zu stark formuliert. Arbeitsort, Wirtschaftszweig, Halbtage und Betriebsferien fehlen. Die zwei eindeutig belegten Änderungen (AG am 1. Mai abziehen, GR an Karfreitag ergänzen) lassen die acht Tage der 50-%-Regel unverändert. Wendet man nur diese zwei Änderungen an, ergibt sich für die 20 Tage ρ = −0,878 statt −0,870. Das ist eine Sensitivitätsrechnung. Die exakten schweizweiten Anteile für regional geteilte Feiertage bleiben offen.

### 4.3 Hypothesentest, Vergleichstage und Vorfestlegung

Der Test und die Dashboard-Kennzahl beantworten zwei unterschiedliche Fragen. Für den Test zählt der **gleiche Wochentag** im Abstand von 7 und 14 Tagen. Referenztage müssen laut Paket einen Feiertagsanteil von null haben. Für die Kennzahl zählt der **Median der gleichen Tagesart** in einem Fenster von ±28 Tagen. Deshalb sind beide Zahlen für Neujahr richtig.

| Beispiel aus der Paar-CSV | Referenz im Hypothesentest | Differenz |
|---|---|---|
| Neujahr, 5’733,11 MW | Montage 8. und 15. Januar mit 7’967,67 und 7’964,30 MW. Mittel 7’965,99 MW. | 5’733,11 − 7’965,99 = **−2’232,88 MW oder −28,03 %**. Gegen die Dashboard-Referenz sind es −13,98 %. |
| Karfreitag, 5’351,24 MW | Freitage 15. und 22. März sowie 5. und 12. April mit 6’477,06 / 6’132,28 / 5’925,44 / 5’775,88 MW. Mittel 6’077,67 MW. | 5’351,24 − 6’077,67 = **−726,43 MW oder −11,95 %**. |

Der Code prüft für alle möglichen Vorzeichenkombinationen, wie oft der Mittelwert mindestens so tief liegt wie der beobachtete. Das ist korrekt implementiert. Für den exakten p-Wert muss unter der Nullhypothese die gemeinsame Verteilung gegenüber den verwendeten Vorzeichenwechseln invariant sein. Unabhängige, um null symmetrische Differenzen wären eine hinreichende Annahme. Feiertage wurden hier kalendarisch beobachtet. Ostern und Weihnachten können innerhalb desselben Ereignisses gemeinsame Einflüsse haben. Ein Vergleichstag am selben Wochentag vermindert Wochenmuster, kann diese Abhängigkeit und die einseitige Auswahl am Jahresrand aber nicht aufheben. [Winkler et al., Permutation inference for the general linear model](https://doi.org/10.1016/j.neuroimage.2014.01.060)

| Sensitivitätsrechnung | Beobachtungen | Mittlere Differenz | Einseitiger p-Wert unter den jeweiligen Vorzeichenannahmen |
|---|---:|---:|---:|
| Alle Feiertage | 8 von 8 negativ | −1’207,08 MW / −18,06 % | 1/256 = 0,00391 |
| Ohne 1.1., 25.12. und 26.12. | 5 von 5 negativ | −994,24 MW / −16,92 % | 1/32 = 0,03125 |
| Dieselben fünf, beide Ostertage wechseln ihr Vorzeichen gemeinsam | 4 Blöcke, alle negativ | Gleiche fünf Tagesdifferenzen | 1/16 = 0,0625 |

Die letzte Zeile illustriert die Auswirkung einer möglichen Abhängigkeit. Die fünf Tage bleiben dieselben, nur die beiden Ostervorzeichen dürfen gemeinsam wechseln. Vier unabhängige Blöcke sind ebenfalls eine Annahme. Die beobachtete Richtung bleibt bei jeder Rechnung erhalten, die Entscheidung an der 5-%-Grenze hängt vom Modell ab. Im ZIP ist weder eine Präregistrierung noch eine unabhängig datierte Festlegung vor der Sichtung dokumentiert. Die 242 gewöhnlichen Werktage beschreiben die übliche Streuung und liefern wegen überlappender Referenzen keine 242 unabhängigen Wiederholungen des Feiertagstests.

### 4.4 Deutung, Pipeline-Entscheid und Feedback

**F2 ist durch den Vorher-nachher-Vergleich beantwortet.** Acht Feiertage unter 262 Mo–Fr-Tagen verändern das gemittelte Jahresstundenprofil um −0,44 %. Für die Priorisierung der zehn grössten absoluten Tagesabweichungen macht die Behandlung dagegen einen sichtbaren Unterschied: sechs bekannte Feiertage ohne und null mit Kalenderbehandlung. Das trägt die Entscheidung, den Anteil zu speichern und daraus eine Tagesart abzuleiten. Es zeigt auch die Wirkung der gewählten Vergleichsregel selbst. Ob die verbleibenden Treffer für Analystinnen und Analysten tatsächlich relevanter sind, wurde nicht bewertet.

**Wie ähnlich sind sich Sonntage und Feiertage?** Beim Vergleich jedes Feiertags ausschliesslich mit Sonntagen im örtlichen Zeitfenster erreichen sieben von acht höchstens 4,70 % absolute Abweichung. Im Jahresstundenprofil beträgt der mittlere absolute prozentuale Abstand zu reinen Sonntagen 3,21 %, zum gemischten Sonn-/Feiertagsprofil 2,77 % und zu Werktagen 14,47 %. Die Daten stützen die gemeinsame Kalendergruppe für diese Auswertung. Eine allgemeine Gleichheit beider Tagesarten lässt sich aus einem Jahr und acht Feiertagen nicht ableiten. Bericht Z. 69 grenzt die Aussage zur Witterung richtig ein. Die Behauptung einer kalten Referenzphase in Z. 224 sollte entfallen.

**F3 begründet eine bedingte Speicherentscheidung.** Die Abfragen A1–A6 übersetzen den Anwendungsfall in messbare Anforderungen. Tabelle und gespeichertes Ergebnis beantworten die Feedbackfrage nachvollziehbar, das pauschale «SQLite reicht» ist weitergehend. Treffender wäre «Für welche unserer Abfragen halten gespeicherte Serving-Tabellen das p95-Ziel bei wachsenden Datenmengen ein?» A3 überschreitet es bei 18 synthetischen Jahren. A6 ist als Abfrage vorhanden, die Mehrjahresansicht ist geplant. Gleichzeitige Nutzung und laufende Aktualisierung sind laut Bericht Z. 228 offen. Aus der früheren Einzelmessung von 82 ms lässt sich der dokumentierte p95-Wert nicht ersetzen.

### 4.5 Explorative Spearman-Auswertung

Bericht Z. 121, Folie 6 und `teil2/analyse.py` Z. 166 kennzeichnen die Analyse als explorativ. In der unabhängigen Nachrechnung mit Mittelrängen bei Bindungen ergeben die 20 Mo–Fr-Tage mit positivem Feiertagsanteil **ρ = −0,8701**. Ohne den am 2. Januar auffälligen Berchtoldstag sind es **ρ = −0,9145 bei n = 19**. Der Zusammenhang wird stärker. Den Tag im Hauptresultat belassen und die zweite Zahl als Sensitivität ausweisen. Der Berchtoldstag zeigt, dass der Kalender allein das Ausmass der Abweichung nicht erklärt. Welchen Anteil Betriebsferien daran hatten, ist offen.

Der im Projekt genannte einseitige Permutations-p-Wert von rund 0,00001 entspricht mit 100’000 zufälligen Permutationen und der +1-Korrektur der kleinsten ausgebbaren Zahl. Er setzt Austauschbarkeit der Tage für diese Rechnung voraus. Für den Vortrag genügen Richtung, Grösse und Stichprobe. Aus der Rangkorrelation lässt sich weder eine kausale Wirkung je Prozentpunkt noch die optimale 50-%-Schwelle ableiten.

## 5. Fünf Rückfragen fürs Kolloquium

1. **Warum ist Neujahr auf einer Folie 28 % und im Dashboard nur 14 % tiefer?** Im Test vergleiche ich den Feiertagsmontag mit zwei gewöhnlichen Montagen. Im Dashboard vergleiche ich ihn mit vier Januarsonntagen. Die gemessenen 5’733 MW bleiben gleich, die beiden Referenzen sind 7’966 und 6’665 MW.
2. **Was bleibt, wenn wir die drei Randtage weglassen und Ostern als zusammenhängendes Ereignis betrachten?** Alle fünf verbleibenden Feiertage liegen tiefer, im Mittel um 16,9 %. Bei fünf unabhängigen Vorzeichen ist p = 0,031. Wechseln die beiden Ostertage gemeinsam das Vorzeichen, ist p = 0,063. Deshalb stütze ich die Entscheidung vor allem auf die beobachteten Differenzen und die Rangliste.
3. **Warum verwenden wir Bevölkerungszahlen, wenn Swissgrid regionale Verbrauchsdaten hat?** Wir benötigen ein einheitliches Gewicht je Kanton. Swissgrid fasst zum Beispiel Zürich und Schaffhausen zusammen. Die Bevölkerung gibt uns alle 26 Gewichte aus derselben Quelle. Für die Schlussabgabe können wir die einzeln ausgewiesenen Kantone mit passenden Verbrauchsgrössen vergleichen.
4. **Wie verlässlich sind die 43 % am 1. Mai?** Das ist der Paketwert. Aargau zählt darin vollständig, obwohl der 1. Mai dort kein gesetzlicher Feiertag ist. Ziehen wir allein Aargau ab, bleiben 34,56 %. Der Tag bleibt in beiden Varianten unter unserer 50-%-Schwelle.
5. **Wozu eine Feiertagsbehandlung, wenn das Jahresprofil nur um 0,44 % sinkt?** Unser Dashboard soll einzelne Zeitfenster zur Untersuchung auswählen. Ohne Kalenderkorrektur waren sechs der zehn grössten Tagesabweichungen bekannte Feiertage. Mit Korrektur sind es null. Genau diese Änderung ist für den Anwendungsfall relevant.

## 6. Geprüft und nicht geprüft

**Ausgeführt.** Review auf einer entpackten Arbeitskopie mit Linux und Python 3.12.16. Die separat gelieferten Markdown-Dateien und die PPTX wurden mit den ZIP-Versionen verglichen. Vor dem Neuaufbau wurde `teil2/results/` gesichert.

| Befehl oder Prüfung | Ergebnis |
|---|---|
| `python -m unittest discover -s teil2/tests -t . -v` | 17 Testmethoden erfolgreich. Die Klasse mit drei Flask-Tests wurde mangels Flask beim Klassenaufbau übersprungen. Somit kein eigener Nachweis für alle 20. |
| `python -m unittest discover -s tests -v` | 8 von 8 Tests aus Teil 1 erfolgreich. |
| `python run_teil2.py` | Serving-Datenbank und Auswertung neu erzeugt. Bytevergleich der gesicherten `auswertung.json`, `feiertage_paare.csv` und `feiertage_anteil.csv` mit den neuen Dateien jeweils identisch. |
| `python -m pip install -r requirements-teil2.txt` und `python -m teil2.app` | Die Umgebung konnte Flask 3.1.3 nicht beziehen. Der Start brach beim Import von Flask ab. Das ist eine Grenze dieses Reviewlaufs. |
| Unabhängige Python-/SQL-Rechnung auf `serving_day`, `serving_day_hour` und den beiden CSV | Tagesmediane und Sensitivitätsmatrix ohne Import von Projektfunktionen, reine Sonntagsprofile, Teilstichproben, Rangkorrelation mit und ohne Berchtoldstag, BFS-Gewichte und zwei gezielte Kalenderkorrekturen. |
| Original-XLSX mit `openpyxl` gelesen, PDF mit `pdftotext -layout` und PPTX-Folientexte abgeglichen | Kontrollsumme, 64 Messreihen, regionale Spalten und Ergebnisbeschriftungen geprüft. |

**Kurzer Rechenweg zum Wiederholen.** Aus dem entpackten Projektordner mit Python 3 starten. Der Block benötigt nur die Standardbibliothek und liest die mitgelieferte Datenbank und Paar-CSV. Er zeigt die drei Tagesmediane und beide Hauptvarianten des Tests.

```python
import csv
import sqlite3
from datetime import date
from itertools import product
from statistics import mean, median

db = sqlite3.connect("file:teil2/data/serving.sqlite?mode=ro", uri=True)
rows = [(date.fromisoformat(tag), art, mw) for tag, art, mw in
        db.execute("SELECT date, day_type, mean_mw FROM serving_day")]
for tag, art, ist in rows:
    if tag.isoformat() in {"2024-01-01", "2024-04-21", "2024-12-31"}:
        peers = [mw for datum, typ, mw in rows
                 if typ == art and 0 < abs((datum - tag).days) <= 28]
        basis = median(peers)
        print(tag, len(peers), round(basis, 2), round(100 * (ist / basis - 1), 2))
db.close()

with open("teil2/results/feiertage_paare.csv", encoding="utf-8") as f:
    paare = list(csv.DictReader(f))
rand = {"2024-01-01", "2024-12-25", "2024-12-26"}
for gruppe in (paare, [r for r in paare if r["date"] not in rand]):
    diff = [float(r["difference_mw"]) for r in gruppe]
    extrem = sum(sum(s * abs(x) for s, x in zip(v, diff)) <= sum(diff) + 1e-8
                 for v in product((-1, 1), repeat=len(diff)))
    print(len(diff), round(mean(diff), 2), extrem / 2**len(diff))
```

**Gelesen bzw. zum Abgleich eingesehen.** `REVIEW_README.md`, `README.md`, `AUFGABEN.md`, `KI_NUTZUNG.md`, `docs/PROJEKTBERICHT_TEIL2.md`, `docs/QUELLEN_TEIL2.md`, `data/reference/` (beide CSV, README und Manifest), `teil2/config.py`, `kennzahl.py`, `referenzdaten.py`, `build_serving.py`, `sql/serving_schema.sql`, `queries.py`, `analyse.py`, `statistik.py`, `benchmark_speicher.py`, `tests/test_teil2.py`, `app.py`, Dashboard-Beschriftungen, Docker-Konfiguration, `run_teil2.py`, Ergebnis-JSON/CSV, Folien 1–16 und `presentation/STICHWORTE_TEIL2.md`. Amtliche und methodische Belege stehen beim jeweiligen Befund.

**Offen.** Keine erneute Laufzeitmessung (gemäss Auftrag nur Schwerpunkt B), kein Docker-Build, kein eigener Browser- oder Plattformtest unter Windows/macOS. Keine vollständige gemeindescharfe Rekonstruktion des Feiertagskalenders, kein Verbrauchsvergleich mit echten Nachbarjahren und keine Witterungsanalyse. Der genaue Festlegungszeitpunkt der Testregel, die frühere Laufzeitmessung und die Bestätigung des Kolloquiumstermins sind im Paket nicht nachgewiesen. Moodle-Folien und E-Mails wurden nicht gegen das Original geprüft. Dieses KI-Review ist ein Beleg für Aufgabe A2. Heberts persönliche Nachrechnung und Vortragsprobe sind von ihm selbst zu dokumentieren.

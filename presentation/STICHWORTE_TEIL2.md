# Stichworte für das Kolloquium Teil 2

Gruppe 8, Mittwoch, 16. Dezember 2026, 19:12 bis 19:27 Uhr, Diskussion bis 19:35 Uhr.
Folien: `Stromverbrauch_Teil2_Zwischenstand.pptx`. Dieselben Stichworte stehen in den Notizen der Folien.

Die Dozierenden empfehlen, frei zu sprechen (Moodle-Ankündigung vom 24.11.). Hier stehen deshalb Stichworte und keine ausformulierten Texte. Die Aufteilung hat die Gruppe am 8.12. festgelegt: dreimal fünf Minuten, je eine Forschungsfrage pro Person.

## Ablauf

| Folie | Titel | Wer | Zeit | Die eine Aussage |
|---|---|---|---|---|
| 1 | Titel | Erik | 0:20 | Teil 2 macht aus der Datenbank ein Dashboard |
| 2 | Drei Fragen aus dem Feedback | Erik | 1:00 | Jede Feedback-Frage wird zu einer Forschungsfrage mit Entscheidung |
| 3 | Kennzahl | Erik | 1:30 | Abweichung vom Median vergleichbarer Tage zeigt die Zeitfenster |
| 4 | Mehrwert gegenüber Swissgrid | Erik | 1:00 | Swissgrid liefert Messwerte, wir den Vergleich |
| 5 | Lebenszyklus | Erik | 1:10 | Zwei Datenquellen und eine Serving-Schicht kommen dazu |
| 6 | Feiertage: Daten und Hypothese | Hebert | 1:40 | Kantonale Feiertage, gewichtet mit der Bevölkerung |
| 7 | Testergebnis | Hebert | 1:40 | 18 % tiefer, p = 0,0039 |
| 8 | Wirkung auf Profil und Kennzahl | Hebert | 1:40 | Für die Kennzahl entscheidend, fürs Jahresprofil kaum |
| 9 | Anforderungen und Abfragen | Kashif | 1:00 | Sechs Abfragen sind der Massstab |
| 10 | Ergebnis Speichertest | Kashif | 1:15 | Bis 10 Jahre reicht SQLite mit Serving-Tabellen, bei 18 verfehlt das Stundenprofil das Ziel |
| 11 | Dashboard und Demo | Kashif | 1:45 | Läuft lokal, der Container ist vorbereitet (nach Aufgabe A3 anpassen) |
| 12 | Grenzen und nächste Schritte | Kashif | 1:00 | Grenzen selbst nennen, dann drei Schritte bis 13. Januar |
| 13 bis 16 | Anhang | bei Rückfragen | | |

Summe: 15:00. Das Review Schwerpunkt C rät zu 13:30 bis 14:00 Minuten mit Puffer für die Übergaben und zu einer Demo mit drei Klicks in 60 bis 75 Sekunden. Entscheid der Gruppe: `reviews/ZUSAMMENFUEHRUNG.md`, Befund 15.

## Stichworte je Folie

**2 Feedback (Erik).** Feedback vom 4.12. · drei Fragen · Hinweis vom 24.11.: Forschungsfrage soll eine Entscheidung der Pipeline begründen · alte Fragen ändern keinen Schritt, bleiben als Ansichten.

**3 Kennzahl (Erik).** Wer: Energieanalyse, rückblickend · Handlung: Zeitfenster wählen · Tagesleistung gegen Median vergleichbarer Tage · gleiche Tagesart, vier Wochen davor und danach · üblich: Betrag der Abweichung im Median 2,6 % · ab 10 % auffällig · 11 Fenster · grösstes: 9. bis 14. Januar, +135 GWh · wir sagen wann, nicht warum.

**4 Mehrwert (Erik).** Swissgrid: 64 Reihen, Viertelstunden, Jahressumme · wir: Tageszuordnung, Tagesart, Erwartungswert, Rangliste, Quellzeile.

**5 Lebenszyklus (Erik).** Türkis ist neu · Generation: Feiertage, Bevölkerung · Storage: eigene Serving-Datenbank, Kern unverändert · Serving: Flask, Container · Unterströmungen konkret: nur lesend, Vertrag mit Prüfsumme, 35 Tests (27 laufen beim Bau des Containers) · Übergabe an Hebert.

**6 Feiertage Daten (Hebert).** Zielreihe: eine Summe für den Regelblock · Feiertage: kantonal · Swissgrid hat regionale Verbrauchsreihen, aber nur 11 Kantone einzeln, deshalb Bevölkerung als einheitliches Gewicht · zwei Tabellen dazu · Beispiel 1. Mai 43 % laut Paket (ohne Aargau 35 %), Auffahrt 100 % · Regel 50 %: acht Tage · Grafik: mehr Anteil, tiefere Last · Berchtoldstag als Ausnahme.

**7 Test (Hebert).** Gleicher Wochentag, eine und zwei Wochen davor und danach · alle acht tiefer · Münzwurf-Erklärung: acht Vorzeichen, 256 Möglichkeiten, eine so extrem · p = 1/256 · 90 % der gewöhnlichen Werktage zwischen −7,5 und +7,8 % · Grenzen: Jahresrand (Neujahr, Weihnachten, Stephanstag mit zwei Vergleichstagen), Nachbartage an Ostern und Weihnachten · ohne die drei Randtage: fünf Feiertage, −16,9 %, p = 1/32 = 0,031.

**8 Wirkung (Hebert).** Jahresprofil nur −0,4 % · Mai −1,7 % · Kennzahl: 6 von 10 ohne, 0 von 10 mit · Feiertage liegen nahe am Sonntagsprofil (im Mittel 3,2 % daneben, sieben von acht Tagen innerhalb ±4,7 %, Ausnahme Neujahr) · Entscheidung: Spalte im Kalender, eigene Tagesart · Übergabe an Kashif.

**9 Anforderungen (Kashif).** Erst Anforderungen, dann Technik · jede Ansicht eine Abfrage · 18 Jahre: alles von Swissgrid · 100 ms wirkt unmittelbar · Zusatzjahre synthetisch, offen sagen.

**10 Ergebnis (Kashif).** Blau Serving-Tabellen, orange direkt · bis 10 Jahre alles unter 100 ms · 18 Jahre: Stundenprofil verfehlt das Ziel (126 ms, andere Läufe 91 bis 181 ms), eigene Regel also nur bis 10 Jahre erfüllt · Ursache: Zuschnitt der Stundentabelle, Abhilfe gemessen, noch nicht umgesetzt · direkt: alle darüber · zuerst reisst die Dateigrösse (GitHub 100 MiB) · Neuaufbau 1,3 s, kein inkrementeller Aufbau nötig.

**11 Dashboard (Kashif).** Demo nach Drehbuch unten · Browser, Flask, SQLite nur lesend · Vertragsprüfung beim Start · Stand ehrlich nennen.

**12 Schluss (Kashif).** Grenzen selbst nennen · drei Fragen stellen · mitschreiben lassen.

## Demo-Drehbuch (höchstens zwei Minuten)

1. Startansicht: vier Kacheln, 11 Zeitfenster bei 10 %.
2. In der Tabelle auf «20.04.2024 bis 24.04.2024» klicken: Viertelstunden gegen Erwartung. Mit der Maus über die Linie fahren: Quellzeile der Swissgrid-Datei.
3. Schwelle auf 15 % schieben: noch 4 Fenster.
4. Ansicht «Tagesprofile»: drei Tagesarten.
5. Ansicht «Daten und Qualität»: Prüfsumme der Quelldatei, Vertragsversion.
6. Fusszeile: Abfragezeit in Millisekunden.

Vor dem Kolloquium: Dashboard starten, Browser auf 125 % Zoom stellen, Ersatzbilder unter `presentation/abbildungen/` bereithalten. Fällt die Demo aus, Folie 11 erklären.

## Wahrscheinliche Rückfragen

Die Antworten sind Vorschläge. Formuliert sie in eigenen Worten um und prüft sie am Code.

**Warum ein Median über vier Wochen und kein Modell mit Temperatur?**
Die Abteilung soll Zeitfenster finden, nicht erklären. Der Median braucht keine weiteren Daten und ist in einem Satz erklärbar. Der Preis: Wetter steckt in der Abweichung, und am Jahresrand ist das Fenster einseitig.

**Warum 50 Prozent als Schwelle für einen Feiertag?**
Mehr als die Hälfte der Bevölkerung hat frei. Mit 25 Prozent wären es 13 Tage, mit 90 Prozent 4. Der Zusammenhang zwischen Anteil und Rückgang (ρ = −0,87) spricht dafür, den Anteil selbst zu speichern. Das tun wir, die Schwelle ist nur die Einteilung in Tagesarten.

**Acht Feiertage, ist das nicht zu wenig?**
Der Test ist exakt und gilt auch für acht Paare. Kleiner als 1/256 kann p nicht werden. Wichtiger ist die Grösse: 18 Prozent, während 90 Prozent der gewöhnlichen Werktage zwischen −7,5 und +7,8 Prozent liegen. Mehr Jahre würden das Ergebnis absichern.

**Sind die acht Paare unabhängig, und hält das Ergebnis ohne die Tage am Jahresrand?**
Nicht ganz unabhängig: Karfreitag und Ostermontag sowie Weihnachten und Stephanstag liegen nebeneinander. Am Jahresrand haben Neujahr, Weihnachten und Stephanstag nur zwei Vergleichstage auf einer Seite. Ohne diese drei bleiben fünf Feiertage, alle tiefer: −16,9 Prozent, p = 1/32 = 0,031. Zählen Ostern und Weihnachten je als ein Wert, sind es sechs Werte mit p = 1/64. Beides zusammen ergibt vier Werte, dann kann p nicht unter 1/16 = 0,0625 fallen. Richtung und Grösse bleiben, die Absicherung braucht mehr Jahre.

**Das Energiedashboard des Bundes zeigt den Stromverbrauch doch schon. Was ist bei euch neu?**
Das Dashboard des BFE vergleicht den Tagesverbrauch mit dem Durchschnitt und der Spanne der letzten fünf Jahre. Es zeigt also das Niveau gegenüber früheren Jahren. Wir vergleichen innerhalb desselben Jahres mit Tagen gleicher Tagesart, behandeln Feiertage, ordnen Zeitfenster nach der Energiedifferenz und zeigen den Tag in Viertelstunden. Die Swissgrid-Seite selbst bietet nur Dateien zum Herunterladen.

**Warum die Bevölkerung als Gewicht?**
Swissgrid liefert regionale Verbrauchsreihen, aber nur für 11 Kantone einzeln, die übrigen 15 in 7 Gruppen. Die Bevölkerung gibt es für alle 26 Kantone einheitlich. Kantone mit viel Industrie zählen damit zu wenig. Eine Gegenrechnung mit den regionalen Reihen ist offen.

**Warum ist Neujahr trotz Feiertagsbehandlung auffällig?**
Am 1. Januar gibt es nur Vergleichstage danach. Die Sonntage im Januar 2024 lagen in einer Phase mit hohem Verbrauch; die Ursache haben wir nicht geprüft. Mit einem Fenster von ±35 statt ±28 Tagen wären es −9,4 statt −14,0 Prozent. Das ist die Grenze des einseitigen Fensters am Jahresrand.

**Warum nicht PostgreSQL?**
Wenige Lesende, ein schreibender Batch, rund 631'000 Zeilen bei 18 Jahren. Mit Serving-Tabellen bleiben die Abfragen bis 10 Jahre im Ziel, bei 18 Jahren fünf von sechs. Ein Server lohnt sich bei mehreren gleichzeitigen Schreibern oder gemeinsamem Netzwerkzugriff.

**Warum Serving-Tabellen statt der View aus Teil 1?**
Direkt aus den Viertelstunden überschreiten bei 18 Jahren alle fünf verglichenen Abfragen 100 ms. Mit einem zusätzlichen Index lägen zwei davon nahe bei 100 ms, drei blieben klar darüber. Der Preis sind ein Aufbauschritt und das Risiko veralteter Tabellen. Dagegen prüft die Anwendung beim Start die Prüfsummen von Quelldatenbank und Referenztabellen sowie die Festlegungen.

**Eure Regel verlangt p95 ≤ 100 ms für jede Abfrage, das Stundenprofil liegt bei 126 ms. Warum bleibt ihr bei SQLite?**
Nach unserer Regel reicht das heutige Schema bis 10 Jahre. Bei 18 Jahren verfehlt nur das Stundenprofil das Ziel, je nach Lauf mit 91 bis 181 ms. Die Ursache ist der Zuschnitt der Stundentabelle: Die Abfrage verbindet und sortiert rund 158'000 Zeilen. Mit der Tagesart als Spalte und einem passenden Index waren es in den Nachmessungen 15 bis 28 ms. Wir ändern also die Serving-Tabelle, nicht die Datenbank. Das setzen wir nach dem Kolloquium für die Schlussabgabe um.

**Was ist am Speichertest synthetisch?**
Nur die Messwerte der Zusatzjahre: Es sind die Werte von 2024. Zeitachse, Kalender und Zeitumstellungen jedes Jahres sind echt. Der Test sagt etwas über Laufzeit und Dateigrösse, nichts über den Verbrauch anderer Jahre.

**Was passiert, wenn Swissgrid Werte korrigiert?**
Eine neue Datei hat eine andere Prüfsumme. Die Pipeline aus Teil 1 bricht dann bewusst ab, bis wir die neue Version annehmen. Danach dauert der Neuaufbau der Serving-Tabellen für ein Jahr weniger als eine Sekunde (0,06 s; bei 18 Jahren 1,3 s). Für 2024 ist die Korrekturfrist von sechs Monaten abgelaufen.

**Was genau ist eure Deployment-Umgebung?**
Ein Docker-Image mit Python, Flask, gunicorn, der geprüften Datenbank und dem Code. Beim Bau entstehen die Serving-Tabellen neu und die 27 Tests von Teil 2 laufen. Stand: am 8.12. auf GitHub mit dem offiziellen Image gebaut und gestartet (27 Tests im Build, Healthcheck in Ordnung), auf unseren eigenen Rechnern noch nicht (Aufgabe A3).

**Was ist euer eigener Beitrag bei so viel KI-Unterstützung?**
Ehrlich antworten und `KI_NUTZUNG.md` zeigen: was jede Person selbst ausgeführt, geprüft, geändert und entschieden hat. Diese Antwort könnt nur ihr geben.

## Keine Fragen ans Plenum (Entscheid der Gruppe vom 8.12.)

Folie 12 nennt Grenzen und nächste Schritte. Falls die Dozierenden in der Diskussion fragen, wozu wir Feedback möchten, sind das unsere drei Punkte:

1. Genügt ein Container auf dem eigenen Rechner als Deployment-Umgebung, oder wird eine von aussen erreichbare Bereitstellung erwartet?
2. Reicht der Volumentest mit synthetischen Jahren, oder sollen wir weitere echte Jahre von Swissgrid laden?
3. Genügt der Test mit acht Feiertagen eines Jahres als Hypothesenprüfung?

# Teamleitfaden – Gruppe 8

Erik Rutzer · Kashif Ahmed · Hebert Ordonez Rangel

## Vor der Abgabe

1. ZIP entpacken, README befolgen, `python run_all.py` und `python -m unittest discover -s tests -v` ausführen. Notebook von oben nach unten ausführen. Die gespeicherten Ergebnisse dienen als Vergleich.
2. Jedes Mitglied liest Notebook und KI_NUTZUNG.md, prüft Aussagen und kann den eigenen Vortragsteil sowie die Gesamtpipeline erklären. Eigene Änderungen und Beiträge wahrheitsgemäss ergänzen.
3. Folien 1–15 zusammen proben: je fünf Minuten, total 15 Minuten; danach sieben Minuten Diskussion. Folien 16–18 sind Anhang. Die Aufteilung in den Sprechernotizen ist ein Vorschlag.
4. Projekt in GitHub hochladen. Bei privatem Repository `MariaPelli` und `vp-82` berechtigen. Separaten, eingefrorenen Abgabe-Branch für Teil 1 erstellen. Nur dessen direkten URL in der Moodle-Abgabe für Gruppe 8 eintragen. Termin: 27.10.2026, 23:59 Uhr. Die Berechtigungen und Erreichbarkeit des Branches prüfen.

## Verständnisfragen mit kurzen Antworten

**Was messen wir?** Swissgrid-Endverbrauch im Regelblock Schweiz, nicht exakt innerhalb der Landesgrenzen. Netzverluste, Pumpenergie und Kraftwerkseigenbedarf sind ausgeschlossen. Der Gesamtverbrauch ist eine andere Messgrösse.

**Warum kWh und MW?** kWh ist Energie eines Viertelstundenintervalls. Die mittlere Leistung ist Energie geteilt durch Zeit: kWh × 4 / 1000 = MW. Tagesenergie wird summiert; Tagesleistung berücksichtigt die tatsächliche Tagesdauer.

**Warum 35'136 Zeilen?** 2024 ist ein Schaltjahr mit 366 Tagen. 366 × 96 = 35'136 Intervalle. Die Zeitumstellung ändert einzelne lokale Tage, aber nicht die Gesamtzahl des Jahres.

**Was passiert bei der Zeitumstellung?** Lokale Uhrzeiten werden mit Europe/Zurich in eindeutige UTC-Zeitpunkte übersetzt. Der Frühlingstag enthält 92 und der Herbsttag 100 Intervalle. Die vier wiederholten Uhrzeitlabels im Herbst sind keine doppelten Messungen. Swissgrid bezeichnet das Intervallende; wir leiten den Anfang durch Subtraktion von 15 Minuten ab.

**Weshalb SQLite?** Das kleine, strukturierte und weitgehend statische Jahresdataset benötigt keine Serverplattform. SQLite bietet Constraints, SQL-Abfragen und eine portable Datei. Viele gleichzeitige Schreibzugriffe wären ein Grund, etwa PostgreSQL zu wählen.

**Was wird geprüft?** Vollständige UTC-Zeitachse, eindeutige Schlüssel, numerische und nichtnegative Messwerte, Gesamtverbrauch mindestens Endverbrauch, Datenbankintegrität und Abgleich mit Swissgrids Jahreskontrollsummen. IQR-Ausreisser werden markiert, nicht automatisch gelöscht.

**Was prüfen die Hypothesen?** H1 vergleicht Werktags- und Wochenendleistung innerhalb derselben vollständigen ISO-Woche. H2 vergleicht Tag (08–20 Uhr) und Nacht (00–06 Uhr), erst pro Tag und dann pro Woche. Beide verwenden 52 vollständige Wochen. Die letzten beiden Jahrestage bleiben in Jahresauswertungen enthalten.

**Warum kein gewöhnlicher t-Test über alle Viertelstunden?** Benachbarte Zeitpunkte sind abhängig; sie wären keine unabhängigen Wiederholungen. Die Analyse aggregiert und verwendet einen zirkulären Block-Bootstrap über Wochen.

**Was bedeutet der Bootstrap?** Zusammenhängende Wochenblöcke werden wiederholt gezogen. Das erhält einen Teil der Abhängigkeit. Hauptlänge vier Wochen, zusätzlich zwei und acht Wochen als Sensitivitätsprüfung, 20'000 Wiederholungen und fester Zufallsseed. Für den p-Wert werden Differenzen unter der Nullhypothese zentriert. Bonferroni korrigiert die zwei primären Tests.

**Was bedeutet das kleine p?** Es ist ein modellabhängiger Hinweis auf positive Differenzen; bei 20'000 Simulationen ist die Auflösung begrenzt. Es beweist keine Ursache. Die saisonale Struktur und hohe Autokorrelation bei H2 begrenzen die Inferenz deutlich; die Ergebnisse gelten zunächst deskriptiv für 2024.

**Warum keine Aussage über den Wettereffekt?** Wetter ist nicht im Datensatz verknüpft. Ein Winter-Sommer-Unterschied belegt weder einen Temperatureffekt noch eine Ursache. Wetterdaten und mehrere Jahre wären ein sinnvoller Ausbau für Teil 2.

**Wie wurde KI verwendet?** Umfangreiche Unterstützung bei Konzeption, Code, Analyse und Formulierungen; siehe KI_NUTZUNG.md. Es werden keine bereits geleisteten individuellen Beiträge oder menschlichen Prüfungen behauptet.

## Kernzahlen zum Gegenprüfen

- Endverbrauch: 53.3691 TWh; Gesamtverbrauch: 61.6267 TWh.
- Werktage minus Wochenende: etwa 920 MW, bezogen auf vollständige Wochen.
- Tag minus Nacht: etwa 1'330 MW.
- 35'136 Viertelstunden; keine fehlenden Messwerte und keine doppelten UTC-Zeitpunkte.

Die JSON- und CSV-Dateien in `results` enthalten die ungerundeten Werte; die ausgeführten Notebook-Zellen zeigen den Rechenweg.

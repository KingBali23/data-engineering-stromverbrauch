# Referenzdaten für die Feiertagsbehandlung

| Datei | Inhalt | Quelle |
|---|---|---|
| `feiertage_ch_2024.csv` | Feiertage 2024 je Kanton mit Kategorie (`public`, `optional`, `half_day`, `de_facto`) | Paket python-holidays 0.110, https://github.com/vacanza/holidays (MIT-Lizenz). Erzeugt mit `python -m teil2.referenzdaten --erzeugen 2024`. |
| `bevoelkerung_kantone_2023.csv` | Ständige Wohnbevölkerung je Kanton am 31.12.2023 | Bundesamt für Statistik (2024, 22. August). *Bestand und Entwicklung der Bevölkerung der Schweiz im Jahr 2023: definitive Ergebnisse*, Tabelle T2. https://dam-api.bfs.admin.ch/hub/api/dam/assets/32174452/master |
| `manifest.json` | Prüfsummen, Versionen und Abrufangaben beider Dateien | erzeugt vom Skript |

Ausgewertet wird nur die Kategorie `public`. Die Summe der 26 Kantone ergibt 8'962'258 und stimmt mit dem Total der BFS-Tabelle überein.

**Noch zu prüfen durch die Gruppe:** Die Feiertagstabelle stammt aus einem von Freiwilligen gepflegten Paket. Vor der Schlussabgabe eine Stichprobe gegen die Feiertagsliste des SECO (den Sonntagen gleichgestellte Tage nach Arbeitsgesetz) prüfen, als zweite Quelle gegen die Liste des Bundesamts für Justiz («Gesetzliche Feiertage und Tage, die in der Schweiz wie gesetzliche Feiertage behandelt werden»), vor allem Kantone mit bezirksweise unterschiedlichen Feiertagen wie den Aargau. Die Einstufung der acht Feiertage über 50 Prozent ändert sich dadurch voraussichtlich nicht, die Anteile der kleineren Feiertage schon.

## Bekannte Abweichungen (Review-Runde vom 8. Dezember 2026)

Das Review Schwerpunkt A (`reviews/REVIEW_Hebert_ChatGPT.md`) fand Abweichungen zwischen dem Paket und amtlichen Angaben. Die Tabelle ist **nicht korrigiert**, die Anteile sind deshalb Werte laut Paket. Der Entscheid liegt bei der Gruppe (`reviews/ZUSAMMENFUEHRUNG.md`, Befund 5).

| Datum | Paket | Abweichung | Feiertagsanteil laut Paket | korrigiert | Stand der Prüfung |
|---|---|---|---|---|---|
| 1. Mai 2024 | Aargau mit Kategorie `public` | Der 1. Mai ist im Aargau kein gesetzlicher Feiertag | 42,67 % | 34,56 % | bestätigt am Merkblatt des Kantons Aargau (Quelle in `docs/QUELLEN_TEIL2.md`) |
| Karfreitag, 29. März 2024 | Graubünden mit Kategorie `optional`, zählt also nicht | Laut Review ist der Karfreitag in Graubünden ein Feiertag | 89,64 % | 91,93 % | noch nicht an einer amtlichen Liste geprüft (Aufgabe A5) |
| Ostermontag, Pfingstmontag, Stephanstag | Aargau als ganzer Kanton | Im Aargau gelten diese Tage nur in einem Teil der Bezirke | 84,50 %, 84,50 %, 68,38 % | offen | Die Tabelle kennt nur ganze Kantone |

Wirkung der ersten beiden Zeilen, nachgerechnet mit `reviews/nachrechnung/nachrechnen.py`: Beide Tage bleiben auf derselben Seite der 50-Prozent-Schwelle. Tagesarten, Kennzahl und Hypothesentest ändern sich nicht. Der Zusammenhang zwischen Feiertagsanteil und Differenz läge bei ρ = −0,88 statt −0,87. Das Review empfiehlt als Vergleich die Feiertagsliste des SECO (den Sonntagen gleichgestellte Tage nach Arbeitsgesetz) statt der Liste des Bundesamts für Justiz.

# Datenwörterbuch

Granularität von `measurement`: ein 15-Minuten-Intervall im Jahr 2024.

| Feld | Typ / Einheit | Bedeutung |
|---|---|---|
| interval_start_utc | TEXT, ISO 8601 UTC | Eindeutiger Beginn, Primärschlüssel |
| interval_end_utc | TEXT, ISO 8601 UTC | Ende, exakt 15 Minuten nach Beginn |
| interval_start_local | TEXT mit UTC-Offset | Beginn in Europe/Zurich |
| source_end_local | TEXT | Originalzeitstempel des Intervallendes |
| date | TEXT YYYY-MM-DD | Lokales Datum des Beginns, Fremdschlüssel |
| hour | INTEGER 0–23 | Lokale Stunde des Beginns |
| source_row | INTEGER | Zeilennummer in der Original-XLSX, erste Datenzeile 3 |
| end_use_kwh | REAL, kWh | Endverbrauch während des Intervalls |
| total_use_kwh | REAL, kWh | Gesamtverbrauch während des Intervalls |
| production_kwh | REAL, kWh | Quellwert Produktion, keine eigene Analyse |
| end_use_mw | REAL, MW | end_use_kwh × 4 / 1000 |
| total_use_mw | REAL, MW | total_use_kwh × 4 / 1000 |
| iqr_flag | INTEGER 0/1 | Globale 1,5-IQR-Auffälligkeit; keine Löschentscheidung |
| source_sha256 | TEXT | Fremdschlüssel zur Rohdatei |

`calendar_day`: ein Datensatz je lokalem Tag. `weekday` 0=Montag bis 6=Sonntag,
`is_weekend` 1 für Samstag/Sonntag, `iso_week` enthält ISO-Jahr und -Woche.
`season` folgt meteorologischen Jahreszeiten. `month` reicht von 1 bis 12.
`source_file`: Titel, URL, UTC-Abrufzeit, Bytezahl, Jahr und SHA-256.
`quality_result`: Prüfungsname und JSON-Ergebnis.

`daily_consumption`: View mit Intervallzahl, tatsächlicher Tagesdauer,
Energiesummen, mittlerer und höchster Viertelstundenleistung.
UTC-Werte sind sortierbar. Lokale Werte dienen fachlichen Kalendervergleichen.

## Teil 2: Serving-Datenbank `teil2/data/serving.sqlite`

Vertragsversion 1.0. Schema: `teil2/sql/serving_schema.sql`. Aufbau: `python -m teil2.build_serving`.

### `serving_day` (ein Datensatz je lokalem Kalendertag)

| Spalte | Einheit | Bedeutung |
|---|---|---|
| `date` | ISO-Datum | Lokaler Kalendertag in Europe/Zurich, Primärschlüssel |
| `year`, `month`, `weekday` | | Jahr, Monat, Wochentag (0 = Montag) |
| `intervals`, `hours` | Anzahl, h | Viertelstunden und Dauer des Tages: 92/23, 96/24 oder 100/25 |
| `end_use_mwh` | MWh | Tagesenergie Endverbrauch |
| `mean_mw` | MW | `end_use_mwh / hours` |
| `peak_mw` | MW | Höchstes Viertelstundenmittel des Tages |
| `holiday_name` | | Name des Feiertags, leer ohne kantonalen Feiertag |
| `holiday_share` | 0 bis 1 | Anteil der Bevölkerung, deren Wohnkanton einen gesetzlichen Feiertag hat |
| `day_type` | | `Werktag`, `Samstag` oder `Sonn-/Feiertag` (Sonntag oder `holiday_share` ≥ 0,5) |
| `expected_mw` | MW | Median von `mean_mw` der Tage gleicher Tagesart innerhalb ±28 Tagen, ohne den Tag selbst |
| `comparable_days` | Anzahl | Zahl dieser Vergleichstage (mindestens 4, sonst kein Erwartungswert) |
| `deviation_pct` | % | `(mean_mw − expected_mw) / expected_mw × 100` |
| `energy_gap_gwh` | GWh | `(mean_mw − expected_mw) × hours / 1000` |

### `serving_day_hour` (ein Datensatz je Tag und lokaler Uhrstunde)

| Spalte | Einheit | Bedeutung |
|---|---|---|
| `date`, `hour` | | Tag und Stunde des Intervallbeginns (0 bis 23), Primärschlüssel |
| `intervals` | Anzahl | Viertelstunden in dieser Stunde: 4, in der doppelten Herbststunde 8. Die Frühlingsstunde 2 Uhr fehlt. |
| `end_use_mwh` | MWh | Energie dieser Stunde |

### `serving_metadata` (Vertrag und Herkunft)

Schlüssel: `contract_version`, `built_at_utc`, `core_db_sha256`, `source_files`, `holidays_csv_sha256`, `population_csv_sha256`, `holiday_threshold`, `window_days`, `min_comparable_days`, `first_date`, `last_date`, `days`, `intervals`, `end_use_mwh`, `definitions`.

Beim Start vergleicht die Anwendung `contract_version`, `core_db_sha256`, `holidays_csv_sha256`, `population_csv_sha256`, `holiday_threshold`, `window_days` und `min_comparable_days` mit dem aktuellen Stand von Dateien und `teil2/config.py`. Weicht ein Wert ab, meldet `/health` den Status «veraltet» (HTTP 503), bis die Serving-Tabellen neu gebaut sind. Enthalten die Messdaten ein Jahr ohne Einträge in der Feiertagstabelle, bricht der Aufbau ab.

### `teil2/results/auswertung.json`, Abschnitt `robustheit` (seit 8.12.2026)

| Schlüssel | Inhalt |
|---|---|
| `test_variants` | Haupttest ohne die Feiertage am Jahresrand, mit benachbarten Feiertagen als ein Wert, und beides zusammen: `n`, `mean_difference` (MW), `p_one_sided` |
| `year_edge` | Ausgeschlossene Feiertage und Zahl der Vergleichstage je Feiertag |
| `holidays_against_pure_sundays` | Je Feiertag die Abweichung vom Median der Sonntage im Fenster von ±28 Tagen (%) und zum Vergleich die Abweichung der Kennzahl |
| `hourly_profile_mean_abs_distance` | Mittlerer Betrag des Abstands zwischen dem Stundenprofil der acht Feiertage und dem Profil der Sonntage, der Tagesart Sonn-/Feiertag und der Werktage (%) |
| `window_sensitivity` | Fenster und auffällige Tage bei 10 % für ±21, ±28 und ±35 Tage, Tage ohne Erwartungswert, Abweichung des ersten Tages |


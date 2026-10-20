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

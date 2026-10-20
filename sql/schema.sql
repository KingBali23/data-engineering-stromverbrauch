-- Quelle: eigenes Projektschema, KI-unterstützt erstellt (siehe KI_NUTZUNG.md).
CREATE TABLE source_file (
 sha256 TEXT PRIMARY KEY CHECK(length(sha256)=64),
 title TEXT NOT NULL, url TEXT NOT NULL, retrieved_at_utc TEXT NOT NULL,
 size_bytes INTEGER NOT NULL CHECK(size_bytes>0), year INTEGER NOT NULL
);
CREATE TABLE calendar_day (
 date TEXT PRIMARY KEY, month INTEGER NOT NULL CHECK(month BETWEEN 1 AND 12),
 weekday INTEGER NOT NULL CHECK(weekday BETWEEN 0 AND 6),
 is_weekend INTEGER NOT NULL CHECK(is_weekend IN (0,1)),
 iso_week TEXT NOT NULL, season TEXT NOT NULL
);
CREATE TABLE measurement (
 interval_start_utc TEXT PRIMARY KEY, interval_end_utc TEXT NOT NULL,
 interval_start_local TEXT NOT NULL, source_end_local TEXT NOT NULL,
 date TEXT NOT NULL REFERENCES calendar_day(date),
 hour INTEGER NOT NULL CHECK(hour BETWEEN 0 AND 23), source_row INTEGER NOT NULL,
 end_use_kwh REAL NOT NULL CHECK(end_use_kwh>=0),
 total_use_kwh REAL NOT NULL CHECK(total_use_kwh>=end_use_kwh),
 production_kwh REAL NOT NULL CHECK(production_kwh>=0),
 end_use_mw REAL NOT NULL CHECK(end_use_mw>=0),
 total_use_mw REAL NOT NULL CHECK(total_use_mw>=0),
 iqr_flag INTEGER NOT NULL CHECK(iqr_flag IN (0,1)),
 source_sha256 TEXT NOT NULL REFERENCES source_file(sha256),
 UNIQUE(source_sha256,source_row)
);
CREATE INDEX idx_measurement_date_hour ON measurement(date,hour);
CREATE INDEX idx_calendar_month ON calendar_day(month);
CREATE TABLE quality_result (check_name TEXT PRIMARY KEY, result_json TEXT NOT NULL);
CREATE VIEW daily_consumption AS
 SELECT m.date,c.month,c.weekday,c.is_weekend,c.iso_week,c.season,
 COUNT(*) AS intervals,COUNT(*)*0.25 AS hours,
 SUM(m.end_use_kwh)/1000.0 AS end_use_mwh,
 AVG(m.end_use_mw) AS mean_end_use_mw,
 SUM(m.total_use_kwh)/1000.0 AS total_use_mwh,
 AVG(m.total_use_mw) AS mean_total_use_mw,
 MAX(m.end_use_mw) AS peak_end_use_mw
 FROM measurement m JOIN calendar_day c ON m.date=c.date GROUP BY m.date;

-- Serving-Schicht fuer das Dashboard (Teil 2). Eigenes Projektschema,
-- KI-unterstuetzt erstellt (KI_NUTZUNG.md). Bezug: Kursfolien Serving (1.12.2026),
-- Lernziel "aus einem qualitaetsgeprueften Checkpoint zweckspezifische
-- Serving-Tabellen erzeugen" und "Serving-Artefakte mit Metadaten, Version und
-- pruefbarem Vertrag exportieren".

-- Ein Datensatz je lokalem Kalendertag (Europe/Zurich).
CREATE TABLE serving_day (
 date TEXT PRIMARY KEY CHECK(length(date)=10),
 year INTEGER NOT NULL, month INTEGER NOT NULL CHECK(month BETWEEN 1 AND 12),
 weekday INTEGER NOT NULL CHECK(weekday BETWEEN 0 AND 6),      -- 0 = Montag
 intervals INTEGER NOT NULL CHECK(intervals IN (92,96,100)),    -- Viertelstunden des Tages
 hours REAL NOT NULL CHECK(hours IN (23,24,25)),
 end_use_mwh REAL NOT NULL CHECK(end_use_mwh>=0),               -- Tagesenergie Endverbrauch
 mean_mw REAL NOT NULL CHECK(mean_mw>=0),                       -- end_use_mwh / hours
 peak_mw REAL NOT NULL CHECK(peak_mw>=mean_mw),                 -- hoechstes Viertelstundenmittel
 holiday_name TEXT,                                             -- NULL, wenn kein kantonaler Feiertag
 holiday_share REAL NOT NULL CHECK(holiday_share BETWEEN 0 AND 1),
 day_type TEXT NOT NULL CHECK(day_type IN ('Werktag','Samstag','Sonn-/Feiertag')),
 expected_mw REAL,                                              -- Median vergleichbarer Tage
 comparable_days INTEGER NOT NULL,
 deviation_pct REAL,                                            -- Kennzahl des Dashboards
 energy_gap_gwh REAL
);
CREATE INDEX idx_serving_day_type ON serving_day(day_type, date);

-- Tagesenergie je lokaler Uhrstunde: genuegt fuer Stundenprofile beliebiger
-- Zeitraeume, ohne die Viertelstundenwerte zur Abfragezeit zu lesen.
CREATE TABLE serving_day_hour (
 date TEXT NOT NULL REFERENCES serving_day(date),
 hour INTEGER NOT NULL CHECK(hour BETWEEN 0 AND 23),
 intervals INTEGER NOT NULL CHECK(intervals BETWEEN 1 AND 8),   -- 8 in der doppelten Herbststunde
 end_use_mwh REAL NOT NULL CHECK(end_use_mwh>=0),
 PRIMARY KEY(date, hour)
) WITHOUT ROWID;

-- Vertrag und Herkunft: Version, Quellstand, Festlegungen, Erstellzeit.
CREATE TABLE serving_metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);

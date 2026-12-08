"""Nachmessung B-02/B-06/B-08: Stundenprofil ueber 18 synthetische Jahre, heutiges Schema gegen Vorschlag.

Aufruf aus dem Projektordner:  python reviews/nachrechnung/stundenprofil_messen.py   (rund 30 Sekunden)
Arbeitet nur in einem temporaeren Ordner. Aendert keine Projektdatei.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
import sqlite3, sys, tempfile, time, shutil
from pathlib import Path
sys.path.insert(0, '.')
from teil2 import config, queries
from teil2.benchmark_speicher import synthetic_core, template_values, direct
from teil2.build_serving import build
from teil2.statistik import percentile
from statistics import median
P = ('2009-01-01', '2026-12-31')
def timing(fn, n=30):
    for _ in range(3): fn()
    v = []
    for _ in range(n):
        t = time.perf_counter_ns(); fn(); v.append((time.perf_counter_ns() - t) / 1e6)
    return 'Median %.0f ms, p95 %.0f ms, max %.0f ms, ueber 100 ms: %d/%d' % (median(v), percentile(v, .95), max(v), sum(x > 100 for x in v), n)
with tempfile.TemporaryDirectory() as folder:
    core = Path(folder) / 'core.sqlite'; serving = Path(folder) / 'serving.sqlite'
    synthetic_core(core, 2009, 2026, template_values(config.CORE_DB))
    build(core, serving, allow_missing_holidays=True)
    today = queries.hourly_profile(*P, serving_db=serving)
    for run in (1, 2, 3):
        print('A3 heutiges Schema, Lauf %d:' % run, timing(lambda: queries.hourly_profile(*P, serving_db=serving)))
    # Vorschlag B-06: Tagesart in die Stundentabelle, abdeckender Index in Gruppierreihenfolge
    alt = Path(folder) / 'serving_b06.sqlite'; shutil.copy(serving, alt)
    con = sqlite3.connect(alt)
    con.executescript("""
      CREATE TABLE h2 (date TEXT NOT NULL, hour INTEGER NOT NULL, intervals INTEGER NOT NULL, end_use_mwh REAL NOT NULL,
                       day_type TEXT NOT NULL, PRIMARY KEY(date, hour)) WITHOUT ROWID;
      INSERT INTO h2 SELECT h.date, h.hour, h.intervals, h.end_use_mwh, d.day_type FROM serving_day_hour h JOIN serving_day d USING(date);
      CREATE INDEX idx_h2_type ON h2(day_type, hour, date, intervals, end_use_mwh);
      ANALYZE;""")
    con.commit(); con.close()
    sql = """SELECT day_type, hour, COUNT(*) AS days, SUM(intervals) AS intervals, SUM(end_use_mwh)/(SUM(intervals)*0.25) AS mean_mw
             FROM h2 INDEXED BY idx_h2_type WHERE date BETWEEN ? AND ? GROUP BY day_type, hour ORDER BY day_type, hour"""
    def proposal():
        c = sqlite3.connect(alt.as_uri() + '?mode=ro', uri=True); c.row_factory = sqlite3.Row
        try: return [dict(r) for r in c.execute(sql, P)]
        finally: c.close()
    new = proposal()
    same = len(new) == len(today) and all(a['day_type'] == b['day_type'] and a['hour'] == b['hour'] and a['days'] == b['days'] and abs(a['mean_mw'] - b['mean_mw']) < 1e-6 for a, b in zip(today, new))
    print('Vorschlag B-06 liefert dieselben Werte:', same)
    for run in (1, 2): print('A3 Vorschlag B-06, Lauf %d:' % run, timing(proposal))
    # Fuer den Groessenvergleich die alte Stundentabelle aus der Kopie entfernen (sonst zaehlt sie doppelt).
    con = sqlite3.connect(alt); con.execute('DROP TABLE serving_day_hour'); con.commit(); con.execute('VACUUM'); con.close()
    print('Groesse Serving: heute %.2f MiB, Vorschlag %.2f MiB' % (serving.stat().st_size / 2**20, alt.stat().st_size / 2**20))
    # B-08: direkte Abfragen mit abdeckendem Index
    for name in ('A1 Tagesverlauf', 'A2 Zeitraumkennzahlen'):
        print(name, 'direkt, ohne Zusatzindex:', timing(lambda: direct(core, name, *P), 10))
    con = sqlite3.connect(core); con.execute('CREATE INDEX idx_cover ON measurement(date, end_use_kwh, end_use_mw)'); con.execute('ANALYZE'); con.commit(); con.close()
    for name in ('A1 Tagesverlauf', 'A2 Zeitraumkennzahlen'):
        print(name, 'direkt, mit abdeckendem Index:', timing(lambda: direct(core, name, *P), 10))

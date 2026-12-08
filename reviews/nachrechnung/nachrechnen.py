"""Nachrechnung der Befunde aus dem Review Schwerpunkt A (Review-Runde vom 8.12.2026).

Aufruf aus dem Projektordner:  python reviews/nachrechnung/nachrechnen.py
Liest nur. Erwartete Ausgabe: siehe reviews/ZUSAMMENFUEHRUNG.md, Befunde 5 bis 8.
Die dauerhaften Gegenrechnungen stehen in teil2/analyse.py (robustheit) und sind getestet.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
import csv, json, sys, sqlite3
from collections import defaultdict
from statistics import mean, median
sys.path.insert(0, '.')
from teil2 import config, queries
from teil2.kennzahl import expected_values, windows
from teil2.statistik import exact_sign_flip_test, spearman_permutation
from teil2.referenzdaten import load_population, load_holidays, holiday_shares

pop = load_population(); total = sum(pop.values())
rows = list(csv.DictReader(open(config.HOLIDAYS_CSV, encoding='utf-8')))
print('== A-2 Feiertagstabelle ==')
for d in ('2024-05-01', '2024-03-29', '2024-04-01', '2024-05-20', '2024-12-26'):
    r = [x for x in rows if x['date'] == d]
    cats = defaultdict(list)
    for x in r: cats[x['category']].append(x['canton'])
    pub = sorted(cats.get('public', []))
    print(d, {k: ','.join(sorted(v)) for k, v in cats.items()}, 'Anteil public: %.2f %%' % (sum(pop[c] for c in pub) / total * 100))
print('AG Anteil Bev.: %.2f %%, GR: %.2f %%' % (pop['AG'] / total * 100, pop['GR'] / total * 100))
sh = holiday_shares()
s1 = sh['2024-05-01']['share']; s2 = sh['2024-03-29']['share']
print('1. Mai ohne AG: %.2f %%; Karfreitag mit GR: %.2f %%' % ((s1 - pop['AG'] / total) * 100, (s2 + pop['GR'] / total) * 100))

a = json.load(open('teil2/results/auswertung.json'))
pairs = list(csv.DictReader(open('teil2/results/feiertage_paare.csv')))
part = list(csv.DictReader(open('teil2/results/feiertage_anteil.csv')))
print('\n== A-3 Test ==')
for p in pairs: print(p['date'], p['weekday'], p['name'], '%.2f %%' % float(p['difference_pct']), 'n_ref=%d' % len(p['reference_days'].split()))
inner = [p for p in pairs if p['date'] not in ('2024-01-01', '2024-12-25', '2024-12-26')]   # ohne Jahresrand
t = exact_sign_flip_test([float(p['difference_mw']) for p in inner])
print('ohne Randtage: n=%d' % len(inner), t, 'mittel pct %.2f' % mean(float(p['difference_pct']) for p in inner))
# Ostern/Weihnachten als Block: Karfreitag+Ostermontag gemittelt, Weihnachten+Stephanstag gemittelt
def block(ps):
    g = defaultdict(list)
    for p in ps:
        key = {'2024-03-29': 'Ostern', '2024-04-01': 'Ostern', '2024-12-25': 'Weihnachten', '2024-12-26': 'Weihnachten'}.get(p['date'], p['date'])
        g[key].append(float(p['difference_mw']))
    return [mean(v) for v in g.values()]
print('alle, Bloecke:', exact_sign_flip_test(block(pairs)))
print('ohne Randtage, Ostern als Block:', exact_sign_flip_test(block(inner)))
# Spearman mit korrigierten Anteilen
x = []; y = []
for p in part:
    s = float(p['holiday_share'])
    if p['date'] == '2024-05-01': s -= pop['AG'] / total
    if p['date'] == '2024-03-29': s += pop['GR'] / total
    x.append(s); y.append(float(p['difference_pct']))
print('Spearman korrigiert:', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in spearman_permutation(x, y).items()})

print('\n== A-4 reine Sonntage ==')
days = queries.daily('2024-01-01', '2024-12-31')
hol = {d['date'] for d in days if d['holiday_share'] >= 0.5 and d['weekday'] < 5}
pure = expected_values([dict(d, day_type=('Feiertag' if d['date'] in hol else d['day_type'])) for d in days])
by = {d['date']: d for d in days}
import bisect
from datetime import date, timedelta
for h in sorted(hol):
    cur = date.fromisoformat(h)
    comp = [by[(cur + timedelta(days=o)).isoformat()] for o in range(-28, 29) if o and (cur + timedelta(days=o)).isoformat() in by]
    sundays = [c['mean_mw'] for c in comp if c['weekday'] == 6 and c['date'] not in hol]
    alls = [c['mean_mw'] for c in comp if c['day_type'] == 'Sonn-/Feiertag']
    print(h, by[h]['holiday_name'], 'gg. reine Sonntage: %+.2f %% (n=%d)' % ((by[h]['mean_mw'] / median(sundays) - 1) * 100, len(sundays)),
          'gg. Sonn-/Feiertag: %+.2f %% (n=%d)' % (by[h]['deviation_pct'], by[h]['comparable_days']))
con = queries.read_only(config.SERVING_DB)
def prof(where, args=()):
    return {r[0]: r[1] / (r[2] * 0.25) for r in con.execute(f"SELECT hour, SUM(h.end_use_mwh), SUM(h.intervals) FROM serving_day_hour h JOIN serving_day d USING(date) WHERE {where} GROUP BY hour", args)}
q = ','.join('?' * len(hol))
ph = prof(f'date IN ({q})', sorted(hol)); psun = prof(f'd.weekday=6 AND date NOT IN ({q})', sorted(hol)); pmix = prof("d.day_type='Sonn-/Feiertag'"); pw = prof("d.day_type='Werktag'")
f = lambda p: mean(abs(ph[i] - p[i]) / p[i] * 100 for i in range(24))
print('mittl. abs. Stundenabstand: reine Sonntage %.2f %%, gemischt %.2f %%, Werktag %.2f %%' % (f(psun), f(pmix), f(pw)))

print('\n== A-5 Fenstersensitivitaet ==')
for w in (21, 28, 35):
    d2 = expected_values([{k: v for k, v in d.items()} for d in days], window_days=w)
    line = []
    for thr in (5.0, 7.5, 10.0, 12.5, 15.0):
        f2 = windows(d2, thr); line.append('%d/%d' % (len(f2), sum(x['days'] for x in f2)))
    nj = next(x for x in d2 if x['date'] == '2024-01-01'); st = next(x for x in d2 if x['date'] == '2024-12-26'); wn = next(x for x in d2 if x['date'] == '2024-12-25')
    print('+-%d:' % w, ' '.join(line), '| ohne Kennzahl:', sum(x['deviation_pct'] is None for x in d2),
          '| Neujahr %s (n=%s) Weihn. %s (n=%s) Steph. %s (n=%s)' % tuple(v if v is None else round(v, 2) for v in (nj['deviation_pct'], nj['comparable_days'], wn['deviation_pct'], wn['comparable_days'], st['deviation_pct'], st['comparable_days'])))
print('\n== B-11 Fenstermittel, Dateigroessen ==')
for w in a['kennzahl']['windows_at_default'][:3]: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in w.items() if k != 'holidays'})
s = json.load(open('teil2/results/speichertest.json'))
for sc in s['scales']: print(sc['years'], 'Jahre: Kern %.1f MiB' % sc['core_db_mib'])
print('8 Jahre: %.1f MiB, 9 Jahre: %.1f MiB' % (8 * s['scales'][0]['core_db_mib'], 9 * s['scales'][0]['core_db_mib']))
print('Metadaten-Schluessel:', sorted(queries.metadata()))

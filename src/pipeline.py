"""Reproduzierbare Batch-Pipeline: Swissgrid 2024, Gruppe 8.

KI-Unterstützung: ChatGPT erstellte diese Implementierung im Projektauftrag.
Daten und Definitionen: Swissgrid, Energieübersicht Schweiz 2024, Blätter
Zeitreihen0h15 und Uebersicht. Siehe docs/QUELLEN.md und KI_NUTZUNG.md.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sqlite3
import time
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/EnergieUebersichtCH-2024.xlsx'
URL = 'https://www.swissgrid.ch/dam/jcr%3A4d4ca899-395d-4d3d-9958-5ace16ecbfbf/EnergieUebersichtCH-2024.xlsx'
PAGE = 'https://www.swissgrid.ch/de/home/customers/topics/energy-data-ch.html'
TZ = 'Europe/Zurich'
YEAR = 2024


def sha256(path):
    """Datei blockweise hashen, ohne eine zweite vollständige Kopie im RAM."""
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def acquire():
    """Vorhandenen Snapshot nutzen. Fehlende Rohdatei atomar herunterladen."""
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        temporary = RAW.with_suffix('.download')
        try:
            with urllib.request.urlopen(URL, timeout=120) as response, temporary.open('wb') as f:
                while block := response.read(1024 * 1024):
                    f.write(block)
            temporary.replace(RAW)
        finally:
            temporary.unlink(missing_ok=True)
    manifest_path = ROOT / 'data/raw/source_manifest.json'
    digest = sha256(RAW)
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if manifest['sha256'] != digest:
            raise ValueError('Rohdatei weicht vom dokumentierten Snapshot ab. Neue Version zuerst prüfen.')
    else:
        manifest = dict(source='Swissgrid AG', title='Energieübersicht Schweiz 2024',
                        url=URL, documentation=PAGE, sha256=digest,
                        retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
                        bytes=RAW.stat().st_size, sheet='Zeitreihen0h15',
                        period='2024', source_unit='kWh je Viertelstunde')
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
    return manifest


def load_and_clean():
    """Strikt validieren, Zeitzone auflösen und abgeleitete Merkmale ergänzen.

    Die erste Datenzeile endet um 00:15, die letzte am 01.01.2025 um 00:00.
    Daher interpretieren wir den Quellzeitstempel als Intervallende. Die
    Zuordnung zu Tag und Stunde erfolgt über den Beginn 15 Minuten früher.
    ambiguous='infer' erhält beide Herbststunden in ihrer Quellreihenfolge.
    Quelle zur API: pandas.DatetimeIndex.tz_localize, docs/QUELLEN.md [S3].
    """
    raw = pd.read_excel(RAW, sheet_name='Zeitreihen0h15', header=None, usecols='A:D', engine='openpyxl')
    assert str(raw.iloc[0, 1]).startswith('Summe endverbrauchte Energie'), 'Unerwartetes Quellschema B'
    assert str(raw.iloc[0, 3]).startswith('Summe verbrauchte Energie'), 'Unerwartetes Quellschema D'
    assert raw.iloc[1, 1] == raw.iloc[1, 3] == 'kWh', 'Einheit geändert'
    df = raw.iloc[2:].copy().reset_index(drop=True)
    df.columns = ['source_end_local', 'end_use_kwh', 'production_kwh', 'total_use_kwh']
    df['source_row'] = np.arange(3, len(df) + 3)
    for col in ['end_use_kwh', 'production_kwh', 'total_use_kwh']:
        df[col] = pd.to_numeric(df[col], errors='raise')
    naive_end = pd.DatetimeIndex(pd.to_datetime(df['source_end_local'], format='%d.%m.%Y %H:%M', errors='raise'))
    end = naive_end.tz_localize(TZ, ambiguous='infer', nonexistent='raise')
    start = end.tz_convert('UTC') - pd.Timedelta(minutes=15)
    local_start = start.tz_convert(TZ)
    expected = pd.date_range(f'{YEAR}-01-01', f'{YEAR+1}-01-01', freq='15min', tz=TZ, inclusive='left').tz_convert('UTC')
    if not start.equals(expected):
        raise ValueError('Zeitachse ist unvollständig, doppelt oder nicht chronologisch. Keine automatische Reparatur.')
    if not np.isfinite(df[['end_use_kwh', 'production_kwh', 'total_use_kwh']].to_numpy()).all():
        raise ValueError('Fehlende oder nicht endliche Messwerte. Analyse abgebrochen.')
    if (df[['end_use_kwh', 'production_kwh', 'total_use_kwh']] < 0).any().any():
        raise ValueError('Negative Energiemenge. Fachliche Prüfung erforderlich.')
    if (df.total_use_kwh < df.end_use_kwh).any():
        raise ValueError('Endverbrauch überschreitet Gesamtverbrauch.')

    df['interval_start_utc'] = start.strftime('%Y-%m-%dT%H:%M:%SZ')
    df['interval_end_utc'] = end.tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')
    df['interval_start_local'] = [t.isoformat() for t in local_start]
    df['date'] = local_start.strftime('%Y-%m-%d')
    df['month'] = local_start.month
    df['weekday'] = local_start.dayofweek
    df['hour'] = local_start.hour
    df['is_weekend'] = (df.weekday >= 5).astype(int)
    df['iso_week'] = [f'{t.isocalendar().year}-W{t.isocalendar().week:02d}' for t in local_start]
    df['season'] = df.month.map({12:'Winter',1:'Winter',2:'Winter',3:'Frühling',4:'Frühling',5:'Frühling',6:'Sommer',7:'Sommer',8:'Sommer',9:'Herbst',10:'Herbst',11:'Herbst'})
    # 15 min = 0.25 h. kWh / 0.25 h / 1000 = mittlere MW im Intervall.
    df['end_use_mw'] = df.end_use_kwh * 4 / 1000
    df['total_use_mw'] = df.total_use_kwh * 4 / 1000
    q1, q3 = df.end_use_mw.quantile([.25, .75])
    df['iqr_flag'] = ((df.end_use_mw < q1 - 1.5*(q3-q1)) | (df.end_use_mw > q3+1.5*(q3-q1))).astype(int)
    # Statistische Auffälligkeit ist kein Messfehler: niemals automatisch löschen.
    overview = load_workbook(RAW, read_only=True, data_only=True)['Uebersicht']
    controls = {'end_use_mwh': float(overview['C14'].value), 'total_use_mwh': float(overview['C20'].value)}
    assert abs(df.end_use_kwh.sum()/1000-controls['end_use_mwh']) < .001, 'Abgleich Endverbrauch fehlgeschlagen'
    assert abs(df.total_use_kwh.sum()/1000-controls['total_use_mwh']) < .001, 'Abgleich Gesamtverbrauch fehlgeschlagen'
    counts = df.groupby('date').size()
    quality = dict(rows=len(df), expected_rows=len(expected), days=len(counts),
                   missing_numeric=0, negative_energy=0, duplicate_utc=0,
                   repeated_wallclock_labels=int(naive_end.duplicated().sum()),
                   rows_deleted=0, values_imputed=0, iqr_flags=int(df.iqr_flag.sum()),
                   short_long_days={k:int(v) for k,v in counts.items() if v != 96},
                   source_control_mwh=controls,
                   end_use_control_difference_mwh=float(df.end_use_kwh.sum()/1000-controls['end_use_mwh']),
                   total_use_control_difference_mwh=float(df.total_use_kwh.sum()/1000-controls['total_use_mwh']),
                   first_interval=df.interval_start_local.iloc[0],
                   last_interval_end=end[-1].isoformat(),
                   timezone_interpretation='Europe/Zurich, Quellzeitstempel als Intervallende; gegen vollständige Jahresachse geprüft')
    return df, quality


def persist(df, quality, manifest):
    """Datenbank transaktional neu aufbauen; identische Eingabe erzeugt gleiche Fachdaten.

    Rohdaten und Ergebnisdaten bleiben getrennt. Schema und Qualitätsregeln
    liegen als SQL vor. Tagesdimension vermeidet wiederholte Kalenderattribute.
    """
    dest = ROOT / 'data/processed'
    dest.mkdir(parents=True, exist_ok=True)
    db = dest / 'electricity.sqlite'
    temporary = dest / 'electricity.build.sqlite'
    temporary.unlink(missing_ok=True)
    with sqlite3.connect(temporary) as con:
        con.execute('PRAGMA foreign_keys=ON')
        con.executescript((ROOT/'sql/schema.sql').read_text(encoding='utf-8'))
        con.execute('INSERT INTO source_file VALUES (?,?,?,?,?,?)',
                    (manifest['sha256'], manifest['title'], manifest['url'], manifest['retrieved_at_utc'], manifest['bytes'], 2024))
        cal = df[['date','month','weekday','is_weekend','iso_week','season']].drop_duplicates('date')
        con.executemany('INSERT INTO calendar_day VALUES (?,?,?,?,?,?)', cal.itertuples(index=False, name=None))
        fields = ['interval_start_utc','interval_end_utc','interval_start_local','source_end_local','date','hour','source_row','end_use_kwh','total_use_kwh','production_kwh','end_use_mw','total_use_mw','iqr_flag']
        con.executemany('INSERT INTO measurement VALUES ('+','.join(['?']*14)+')',
                        (tuple(r)+(manifest['sha256'],) for r in df[fields].itertuples(index=False,name=None)))
        for key,value in quality.items():
            con.execute('INSERT INTO quality_result VALUES (?,?)', (key,json.dumps(value,ensure_ascii=False)))
        assert con.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert con.execute('PRAGMA foreign_key_check').fetchall() == []
        assert con.execute('SELECT COUNT(*) FROM measurement').fetchone()[0] == len(df)
    con.close()
    temporary.replace(db)
    df.to_csv(dest/'measurements.csv',index=False,float_format='%.9f')
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results/quality.json').write_text(json.dumps(quality,indent=2,ensure_ascii=False),encoding='utf-8')
    return db


def run():
    t0=time.perf_counter()
    manifest=acquire()
    df, quality=load_and_clean()
    db=persist(df, quality, manifest)
    elapsed=time.perf_counter()-t0
    print(f'Pipeline erfolgreich: {len(df):,} Intervalle, {quality["days"]} Tage, {elapsed:.1f} s.')
    print(f'SQLite: {db.name}; Endverbrauch: {df.end_use_kwh.sum()/1e9:.6f} TWh')
    return df, quality, manifest


if __name__ == '__main__':
    run()

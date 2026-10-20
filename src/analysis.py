"""Deskriptive Analyse und explorative Hypothesentests.

Block-Bootstrap erhält kurze zeitliche Abhängigkeiten. Ein Jahr ist keine
Zufallsstichprobe aller Jahre. p-Werte sind modellabhängige Zusatzinformationen.
KI-unterstützt erstellt. Methodenbeschreibung und Quellen im Notebook.
"""
import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
SEED=20261020


def read_data():
    with sqlite3.connect(ROOT/'data/processed/electricity.sqlite') as con:
        daily=pd.read_sql_query('SELECT * FROM daily_consumption ORDER BY date',con)
        data=pd.read_sql_query('SELECT m.*, c.month,c.weekday,c.is_weekend,c.iso_week,c.season FROM measurement m JOIN calendar_day c USING(date) ORDER BY interval_start_utc',con)
    return data,daily


def block_test(x, block_length=4, repetitions=20000):
    """Einseitiger, unter H0 zentrierter zirkulärer Block-Bootstrap.

    H0: mittlere Differenz <= 0; H1: > 0. Wochen sind die Beobachtungseinheit.
    B zusammenhängende Wochen je Block; Ziehen mit Zurücklegen.
    Das Resampling unter H0 zentriert x auf Mittelwert null. Die Korrektur
    (Treffer+1)/(B+1) verhindert den irreführenden empirischen p-Wert 0.
    95%-Perzentilintervall aus unzentrierten Bootstrap-Mittelwerten.
    Annahme: annähernd stationäre Differenzen, hinreichend kurze Abhängigkeit.
    """
    x=np.asarray(x,dtype=float)
    if len(x)<2*block_length or not np.isfinite(x).all():
        raise ValueError('Zu wenige oder ungültige Wochendifferenzen')
    rng=np.random.default_rng(SEED+block_length)
    n=len(x)
    starts=rng.integers(0,n,size=(repetitions,int(np.ceil(n/block_length))))
    indices=(starts[:,:,None]+np.arange(block_length))%n
    indices=indices.reshape(repetitions,-1)[:,:n]
    means=x[indices].mean(axis=1)
    observed=float(x.mean())
    p=float((np.sum(means-observed>=observed)+1)/(repetitions+1))
    lo,hi=np.quantile(means,[.025,.975])
    return dict(n_weeks=n,mean_difference_mw=observed,ci95_low_mw=float(lo),ci95_high_mw=float(hi),
                p_one_sided=p,p_bonferroni=min(1.,2*p),block_length=block_length,
                repetitions=repetitions,seed=SEED+block_length,
                lag1_autocorrelation=float(pd.Series(x).autocorr(1)) if np.std(x)>0 else 0.)


def run():
    data,daily=read_data()
    result=ROOT/'results'; result.mkdir(exist_ok=True)
    # Vollständige ISO-Wochen: Randtage 30./31.12. bleiben in Jahresstatistiken,
    # aber werden für den gepaarten Wochenvergleich ausgeschlossen.
    week_counts=daily.groupby('iso_week').size()
    full_weeks=week_counts[week_counts==7].index
    complete=daily[daily.iso_week.isin(full_weeks)].copy()
    h1=complete.groupby(['iso_week','is_weekend']).mean_end_use_mw.mean().unstack()
    h1.columns=['mon_fri_mw','sat_sun_mw']
    h1['difference_mw']=h1.mon_fri_mw-h1.sat_sun_mw
    h1.to_csv(result/'h1_weekly_pairs.csv')
    # Gleich lange Lastfenster sind nicht nötig: MW ist die mittlere Leistung.
    # Tag 08:00–20:00 (12 h), Nacht 00:00–06:00 (normal 6 h).
    day=data[data.hour.between(8,19)].groupby('date').end_use_mw.mean()
    night=data[data.hour.between(0,5)].groupby('date').end_use_mw.mean()
    pairs=pd.DataFrame({'day_mw':day,'night_mw':night}).join(daily.set_index('date')[['iso_week']])
    pairs['difference_mw']=pairs.day_mw-pairs.night_mw
    h2=pairs[pairs.iso_week.isin(full_weeks)].groupby('iso_week')[['day_mw','night_mw','difference_mw']].mean()
    h2.to_csv(result/'h2_weekly_pairs.csv')
    tests={label:{str(k):block_test(frame.difference_mw,k) for k in [2,4,8]}
           for label,frame in [('H1',h1),('H2',h2)]}
    # Sensitivität: drei fest definierte Feiertage; dies ist kein vollständiger
    # kantonaler Feiertagskalender. Ganze Wochen weglassen, Paarung erhalten.
    holiday_weeks=daily[daily.date.isin(['2024-01-01','2024-08-01','2024-12-25'])].iso_week.tolist()
    tests['H1_without_three_holiday_weeks']=block_test(h1.loc[~h1.index.isin(holiday_weeks),'difference_mw'])
    # Auch Gesamtverbrauch auswerten, um die Wahl des Zielmerkmals zu prüfen.
    total_pairs=complete.groupby(['iso_week','is_weekend']).mean_total_use_mw.mean().unstack()
    tests['H1_total_consumption']=block_test(total_pairs[0]-total_pairs[1])
    monthly=data.groupby('month').agg(end_use_kwh=('end_use_kwh','sum'),mean_end_use_mw=('end_use_mw','mean'),total_use_kwh=('total_use_kwh','sum'),intervals=('end_use_kwh','size'))
    monthly['end_use_gwh']=monthly.end_use_kwh/1e6
    weekday=daily.groupby('weekday').agg(mean_mw=('mean_end_use_mw','mean'),days=('date','size'))
    hourly=data.groupby(['hour','is_weekend']).end_use_mw.mean().unstack()
    hourly.columns=['Mo–Fr','Sa–So']
    seasonal=data.groupby('season').agg(mean_mw=('end_use_mw','mean'),end_use_kwh=('end_use_kwh','sum'),intervals=('end_use_kwh','size')).reindex(['Winter','Frühling','Sommer','Herbst'])
    seasonal['hours']=seasonal.intervals*.25
    peak=data.loc[data.end_use_mw.idxmax()]
    summary=dict(year=2024,rows=len(data),days=len(daily),full_weeks=len(full_weeks),
                 end_use_twh=float(data.end_use_kwh.sum()/1e9),total_use_twh=float(data.total_use_kwh.sum()/1e9),
                 mean_end_use_mw=float(data.end_use_mw.mean()),peak_mw=float(peak.end_use_mw),peak_interval_start=peak.interval_start_local,
                 h1_relative_percent=float(h1.difference_mw.mean()/h1.sat_sun_mw.mean()*100),
                 h2_relative_percent=float(h2.difference_mw.mean()/h2.night_mw.mean()*100),
                 winter_summer_difference_percent=float((seasonal.loc['Winter','mean_mw']/seasonal.loc['Sommer','mean_mw']-1)*100),
                 excluded_holiday_weeks=holiday_weeks,
                 source_sha256=data.source_sha256.iloc[0])
    for name,frame in [('daily',daily),('monthly',monthly),('weekday',weekday),('hourly',hourly),('seasonal',seasonal)]:
        frame.to_csv(result/f'{name}.csv',index=name!='daily')
    (result/'hypothesis_tests.json').write_text(json.dumps(tests,indent=2,ensure_ascii=False),encoding='utf-8')
    (result/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    charts=dict(months=monthly.index.tolist(),monthly_gwh=monthly.end_use_gwh.tolist(),monthly_mw=monthly.mean_end_use_mw.tolist(),
                weekdays=['Mo','Di','Mi','Do','Fr','Sa','So'],weekday_mw=weekday.mean_mw.tolist(),
                hours=[f'{h:02d}' for h in hourly.index],hourly_weekday=hourly.iloc[:,0].tolist(),hourly_weekend=hourly.iloc[:,1].tolist(),
                seasons=seasonal.index.tolist(),seasonal_mw=seasonal.mean_mw.tolist())
    (result/'chart_data.json').write_text(json.dumps(charts,indent=2,ensure_ascii=False),encoding='utf-8')
    make_figures(data,daily,monthly,weekday,hourly,seasonal,h1,h2)
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    print('H1 / H2 (4-Wochen-Blöcke):')
    print(json.dumps({k:tests[k]['4'] for k in ['H1','H2']},indent=2,ensure_ascii=False))
    return summary, tests


def make_figures(data,daily,monthly,weekday,hourly,seasonal,h1,h2):
    """Wissenschaftliche Abbildungen, alle Werte aus SQLite abgeleitet."""
    out=ROOT/'results/figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140})
    teal='#087E8B'; blue='#284B63'; orange='#D87935'
    def save(name):
        plt.tight_layout();plt.savefig(out/f'{name}.png',bbox_inches='tight');plt.close()
    fig,ax=plt.subplots(figsize=(10,4.6))
    dates=pd.to_datetime(daily.date)
    ax.plot(dates,daily.mean_end_use_mw,color=teal,lw=1,label='Tagesmittel')
    ax.plot(dates,daily.mean_end_use_mw.rolling(7,center=True).mean(),color=blue,lw=2,label='7-Tage-Mittel')
    ax.set(ylabel='Mittlere Leistung (MW)',title='Endverbrauch im Regelblock Schweiz 2024');ax.legend();save('01_jahresverlauf')
    fig,ax=plt.subplots(figsize=(9,4.5)); ax.bar(['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez'],monthly.end_use_gwh,color=teal)
    ax.set(ylabel='Endverbrauch (GWh)',title='Monatliche Energiemengen 2024');save('02_monate')
    fig,ax=plt.subplots(figsize=(9,4.5));ax.bar(['Mo','Di','Mi','Do','Fr','Sa','So'],weekday.mean_mw,color=[teal]*5+[orange]*2)
    ax.set(ylabel='Mittlere Leistung pro Tag (MW)',title='Lastniveau nach Wochentag');save('03_wochentage')
    fig,ax=plt.subplots(figsize=(9,4.5));ax.plot(hourly.index,hourly.iloc[:,0],color=teal,lw=2,label='Mo–Fr');ax.plot(hourly.index,hourly.iloc[:,1],color=orange,lw=2,label='Sa–So')
    ax.set(xlabel='Stunde des Intervallbeginns (Europe/Zurich)',ylabel='Mittlere Leistung (MW)',title='Tagesprofil des Endverbrauchs');ax.set_xticks(range(0,24,2));ax.legend();save('04_tagesprofil')
    fig,ax=plt.subplots(figsize=(9,4.5));ax.bar(seasonal.index,seasonal.mean_mw,color=teal);ax.set(ylabel='Mittlere Leistung (MW)',title='Saisonvergleich bei unterschiedlicher Periodenlänge');save('05_saison')
    fig,ax=plt.subplots(figsize=(10,4.5));ax.plot(range(1,len(h1)+1),h1.difference_mw,label='H1: Mo–Fr minus Sa–So',color=teal);ax.plot(range(1,len(h2)+1),h2.difference_mw,label='H2: Tag minus Nacht',color=orange)
    ax.axhline(0,color='grey',ls='--');ax.set(xlabel='Vollständige Kalenderwoche 2024',ylabel='Differenz (MW)',title='Wochendifferenzen für die Hypothesentests');ax.legend();save('06_wochendifferenzen')


if __name__=='__main__':run()

"""Auswertungen zu Kennzahl (F1) und Feiertagsbehandlung (F2).

Schreibt teil2/results/auswertung.json sowie zwei CSV mit den Einzelwerten.
Alle Zahlen in Folien und Bericht stammen aus diesen Dateien.

Aufruf:  python -m teil2.analyse
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

import csv
from datetime import date, timedelta
import json
from statistics import mean, median

from teil2 import config, queries
from teil2.kennzahl import day_type_without_holidays, expected_values, windows
from teil2.statistik import exact_sign_flip_test, percentile, spearman_permutation

WEEKDAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def neighbour_reference(day: dict, by_date: dict[str, dict]) -> tuple[float, list[str]] | None:
    """Referenz fuer einen Mo-Fr-Tag: gleicher Wochentag 1 und 2 Wochen davor und danach.

    Nur Tage ohne jeden kantonalen Feiertag zaehlen. Mindestens zwei Nachbarn.
    Dieselbe Regel gilt fuer Feiertage und fuer die gewoehnlichen Werktage der
    Vergleichsverteilung.
    """
    current = date.fromisoformat(day["date"])
    neighbours = []
    for offset in (-14, -7, 7, 14):
        other = by_date.get((current + timedelta(days=offset)).isoformat())
        if other and other["weekday"] < 5 and other["holiday_share"] == 0:
            neighbours.append(other)
    if len(neighbours) < 2:
        return None
    return mean(n["mean_mw"] for n in neighbours), [n["date"] for n in neighbours]


def kennzahl_auswertung(days: list[dict]) -> dict:
    """F1: Was zeigt die Kennzahl, und was aendert die Feiertagsbehandlung an ihr?"""
    valid = [d for d in days if d["deviation_pct"] is not None]
    absolute = [abs(d["deviation_pct"]) for d in valid]
    sensitivity = []
    for threshold in (5.0, 7.5, 10.0, 12.5, 15.0):
        found = windows(days, threshold)
        sensitivity.append({"threshold_pct": threshold,
                            "flagged_days": sum(w["days"] for w in found), "windows": len(found)})
    # Vergleich: dieselbe Kennzahl ohne Feiertagsbehandlung (Stand Teil 1).
    plain = expected_values([dict(d, day_type=day_type_without_holidays(d["weekday"])) for d in days])
    holiday_dates = {d["date"] for d in days if d["holiday_share"] >= config.HOLIDAY_THRESHOLD}

    def ranking(rows: list[dict], top: int = 10) -> list[dict]:
        ordered = sorted((r for r in rows if r["deviation_pct"] is not None),
                         key=lambda r: abs(r["deviation_pct"]), reverse=True)[:top]
        return [{"date": r["date"], "weekday": WEEKDAYS[r["weekday"]], "deviation_pct": r["deviation_pct"],
                 "holiday": r["holiday_name"] if r["date"] in holiday_dates else None} for r in ordered]

    def flagged(rows: list[dict]) -> list[dict]:
        return [r for r in rows if r["deviation_pct"] is not None and abs(r["deviation_pct"]) >= config.FLAG_THRESHOLD_PCT]

    top_with, top_without = ranking(days), ranking(plain)
    found = windows(days, config.FLAG_THRESHOLD_PCT)
    return {
        "days_with_expected_value": len(valid),
        "abs_deviation_pct": {"median": median(absolute), "p75": percentile(absolute, .75),
                              "p90": percentile(absolute, .90), "max": max(absolute)},
        "default_threshold_pct": config.FLAG_THRESHOLD_PCT,
        "threshold_sensitivity": sensitivity,
        "windows_at_default": found,
        "without_holiday_handling": {
            "flagged_days": len(flagged(plain)),
            "flagged_days_that_are_holidays": sum(r["date"] in holiday_dates for r in flagged(plain)),
            "top10": top_without, "top10_holidays": sum(1 for r in top_without if r["holiday"])},
        "with_holiday_handling": {
            "flagged_days": len(flagged(days)),
            "flagged_days_that_are_holidays": sum(r["date"] in holiday_dates for r in flagged(days)),
            "top10": top_with, "top10_holidays": sum(1 for r in top_with if r["holiday"])},
        "holidays_against_sundays": [
            {"date": d["date"], "name": d["holiday_name"], "deviation_pct": d["deviation_pct"]}
            for d in days if d["date"] in holiday_dates and d["weekday"] < 5],
    }


def feiertags_auswertung(days: list[dict]) -> tuple[dict, list[dict], list[dict]]:
    """F2: Hypothesentest, Zusammenhang mit dem Feiertagsanteil, Wirkung auf Profile."""
    by_date = {d["date"]: d for d in days}
    pairs, placebo, partial = [], [], []
    for day in days:
        if day["weekday"] >= 5:
            continue
        reference = neighbour_reference(day, by_date)
        if reference is None:
            continue
        expected, used = reference
        row = {"date": day["date"], "weekday": WEEKDAYS[day["weekday"]], "name": day["holiday_name"] or "",
               "holiday_share": day["holiday_share"], "mean_mw": day["mean_mw"], "reference_mw": expected,
               "difference_mw": day["mean_mw"] - expected,
               "difference_pct": (day["mean_mw"] - expected) / expected * 100,
               "reference_days": " ".join(used)}
        if day["holiday_share"] >= config.HOLIDAY_THRESHOLD:
            pairs.append(row)
        elif day["holiday_share"] == 0:
            placebo.append(row)
        if day["holiday_share"] > 0:
            partial.append(row)

    test = exact_sign_flip_test([p["difference_mw"] for p in pairs])
    placebo_pct = [p["difference_pct"] for p in placebo]
    weakest_holiday = max(p["difference_pct"] for p in pairs)
    dose = spearman_permutation([p["holiday_share"] for p in partial], [p["difference_pct"] for p in partial])

    # Wirkung auf das "typische Werktagsprofil": Mo-Fr mit und ohne Feiertage.
    start, end = days[0]["date"], days[-1]["date"]
    profile = {(r["day_type"], r["hour"]): r for r in queries.hourly_profile(start, end)}
    holiday_set = {p["date"] for p in pairs}
    con = queries.read_only(config.SERVING_DB)
    try:
        holiday_hours = {row[0]: (row[1], row[2]) for row in con.execute(
            f"SELECT hour, SUM(end_use_mwh), SUM(intervals) FROM serving_day_hour WHERE date IN "
            f"({','.join('?' * len(holiday_set))}) GROUP BY hour", sorted(holiday_set))}
    finally:
        con.close()
    hourly = []
    for hour in range(24):
        work = profile[("Werktag", hour)]
        energy_h, intervals_h = holiday_hours[hour]
        work_energy = work["mean_mw"] * work["intervals"] * 0.25
        including = (work_energy + energy_h) / ((work["intervals"] + intervals_h) * 0.25)
        hourly.append({"hour": hour, "werktag_ohne_feiertage_mw": work["mean_mw"],
                       "mo_fr_mit_feiertagen_mw": including,
                       "feiertage_mw": energy_h / (intervals_h * 0.25),
                       "sonn_feiertag_mw": profile[("Sonn-/Feiertag", hour)]["mean_mw"],
                       "samstag_mw": profile[("Samstag", hour)]["mean_mw"],
                       "difference_pct": (including - work["mean_mw"]) / work["mean_mw"] * 100})
    monthly = []
    for month in range(1, 13):
        rows = [d for d in days if d["month"] == month and d["weekday"] < 5]
        clean = [d for d in rows if d["date"] not in holiday_set]
        level_all = sum(d["end_use_mwh"] for d in rows) / sum(d["hours"] for d in rows)
        level_clean = sum(d["end_use_mwh"] for d in clean) / sum(d["hours"] for d in clean)
        monthly.append({"month": month, "holidays": len(rows) - len(clean), "mo_fr_days": len(rows),
                        "mo_fr_mit_feiertagen_mw": level_all, "werktag_ohne_feiertage_mw": level_clean,
                        "difference_pct": (level_all - level_clean) / level_clean * 100})
    # Sensitivitaet der Schwelle: wie viele Mo-Fr-Tage wechseln die Tagesart?
    thresholds = [{"threshold": t, "mo_fr_days_as_holiday": sum(1 for d in days if d["weekday"] < 5 and d["holiday_share"] >= t)}
                  for t in (0.25, 0.5, 0.9)]
    result = {
        "hypothesis": {
            "h0": "Die mittlere Differenz Feiertag minus vergleichbare Werktage ist >= 0 MW.",
            "h1": "Die mittlere Differenz ist < 0 MW.",
            "rule": f"Mo-Fr-Tage mit gesetzlichem Feiertag fuer >= {config.HOLIDAY_THRESHOLD:.0%} der Bevoelkerung; "
                    "Referenz: gleicher Wochentag +/- 1 und +/- 2 Wochen ohne kantonalen Feiertag, mindestens 2 Tage.",
            "test": "Exakter Vorzeichen-Permutationstest, einseitig", "alpha": 0.05, **test,
            "mean_difference_pct": mean(p["difference_pct"] for p in pairs),
            "min_difference_pct": min(p["difference_pct"] for p in pairs),
            "max_difference_pct": weakest_holiday,
            "decision": "H0 verworfen" if test["p_one_sided"] < 0.05 else "H0 nicht verworfen"},
        "ordinary_weekdays_same_construction": {
            "n": len(placebo), "median_pct": median(placebo_pct),
            "p05_pct": percentile(placebo_pct, .05), "p95_pct": percentile(placebo_pct, .95),
            "min_pct": min(placebo_pct),
            "share_at_or_below_weakest_holiday": sum(v <= weakest_holiday for v in placebo_pct) / len(placebo_pct),
            "count_at_or_below_weakest_holiday": sum(v <= weakest_holiday for v in placebo_pct)},
        "holiday_share_relation": {**dose, "note": "Alle Mo-Fr-Tage mit Feiertagsanteil > 0. Explorativ."},
        "weekday_profile_year": {
            "max_abs_difference_pct": max(abs(h["difference_pct"]) for h in hourly),
            "mean_difference_pct": mean(h["difference_pct"] for h in hourly), "hours": hourly},
        "weekday_level_by_month": monthly,
        "threshold_sensitivity": thresholds,
    }
    return result, pairs, partial


def robustheit(days: list[dict], pairs: list[dict]) -> dict:
    """Wie stark haengen die Aussagen zu F1 und F2 an einzelnen Entscheiden?

    Ergaenzt nach der Review-Runde vom 8.12.2026 (reviews/ZUSAMMENFUEHRUNG.md, Befunde 6 bis 8).
    Alle Werte sind zusaetzliche Pruefungen. Sie aendern weder Kennzahl noch Haupttest.
    """
    first, last = date.fromisoformat(days[0]["date"]), date.fromisoformat(days[-1]["date"])
    by_date = {d["date"]: d for d in days}
    holiday_set = {p["date"] for p in pairs}

    # 1. Haupttest ohne Jahresrand: Reicht das Referenzfenster (+/- 14 Tage) ueber die Daten hinaus,
    #    stehen nur Vergleichstage auf einer Seite zur Verfuegung.
    def at_edge(row: dict) -> bool:
        current = date.fromisoformat(row["date"])
        return current - timedelta(days=14) < first or current + timedelta(days=14) > last

    def blocks(rows: list[dict]) -> list[float]:
        """Feiertage mit hoechstens drei Tagen Abstand (Ostern, Weihnachten) als ein Wert."""
        groups: list[list[dict]] = []
        for row in sorted(rows, key=lambda r: r["date"]):
            if groups and (date.fromisoformat(row["date"]) - date.fromisoformat(groups[-1][-1]["date"])).days <= 3:
                groups[-1].append(row)
            else:
                groups.append([row])
        return [mean(r["difference_mw"] for r in group) for group in groups]

    inner = [p for p in pairs if not at_edge(p)]
    variants = {}
    for name, rows, values in (
            ("ohne_jahresrand", inner, [p["difference_mw"] for p in inner]),
            ("benachbarte_feiertage_als_block", pairs, blocks(pairs)),
            ("ohne_jahresrand_und_als_block", inner, blocks(inner))):
        variants[name] = {**exact_sign_flip_test(values),
                          "mean_difference_pct_of_days": mean(r["difference_pct"] for r in rows)}
    edge = {"excluded": [{"date": p["date"], "name": p["name"], "reference_days": len(p["reference_days"].split())}
                         for p in pairs if at_edge(p)],
            "reference_days_per_holiday": {p["date"]: len(p["reference_days"].split()) for p in pairs}}

    # 2. Feiertage gegen reine Sonntage (die Tagesart "Sonn-/Feiertag" enthaelt die Feiertage selbst).
    against_sundays = []
    for row in pairs:
        current = date.fromisoformat(row["date"])
        sundays = [other["mean_mw"] for offset in range(-config.WINDOW_DAYS, config.WINDOW_DAYS + 1) if offset
                   for other in [by_date.get((current + timedelta(days=offset)).isoformat())]
                   if other and other["weekday"] == 6]
        against_sundays.append({"date": row["date"], "name": row["name"], "sundays": len(sundays),
                                "deviation_vs_sundays_pct": (by_date[row["date"]]["mean_mw"] / median(sundays) - 1) * 100,
                                "deviation_vs_day_type_pct": by_date[row["date"]]["deviation_pct"]})
    con = queries.read_only(config.SERVING_DB)
    try:
        def profile(where: str, arguments: list = []) -> dict[int, float]:
            return {row[0]: row[1] / (row[2] * 0.25) for row in con.execute(
                "SELECT h.hour, SUM(h.end_use_mwh), SUM(h.intervals) FROM serving_day_hour h "
                f"JOIN serving_day d ON d.date=h.date WHERE {where} GROUP BY h.hour", arguments)}
        marks = ",".join("?" * len(holiday_set))
        holidays = profile(f"h.date IN ({marks})", sorted(holiday_set))
        distance = lambda other: mean(abs(holidays[hour] - other[hour]) / other[hour] * 100 for hour in range(24))
        profile_distance = {
            "sonntage_pct": distance(profile("d.weekday=6")),
            "sonn_feiertag_pct": distance(profile("d.day_type='Sonn-/Feiertag'")),
            "werktag_pct": distance(profile("d.day_type='Werktag'"))}
    finally:
        con.close()

    # 3. Breite des Vergleichsfensters der Kennzahl (Festlegung: +/- 28 Tage).
    window_sensitivity = []
    for width in (21, 28, 35):
        rows = expected_values([dict(d) for d in days], window_days=width)
        found = windows(rows, config.FLAG_THRESHOLD_PCT)
        new_year = next(r for r in rows if r["date"] == days[0]["date"])
        window_sensitivity.append({
            "window_days": width, "windows": len(found), "flagged_days": sum(w["days"] for w in found),
            "days_without_value": sum(r["deviation_pct"] is None for r in rows),
            "first_day_deviation_pct": new_year["deviation_pct"], "first_day_comparable_days": new_year["comparable_days"]})
    return {"note": "Zusaetzliche Pruefungen nach der Review-Runde vom 8.12.2026. Explorativ.",
            "test_variants": variants, "year_edge": edge,
            "holidays_against_pure_sundays": against_sundays,
            "max_abs_deviation_vs_sundays_without_first_day_pct":
                max(abs(r["deviation_vs_sundays_pct"]) for r in against_sundays if r["date"] != days[0]["date"]),
            "hourly_profile_mean_abs_distance": profile_distance,
            "window_sensitivity": window_sensitivity}


def run() -> dict:
    days = queries.daily("2024-01-01", "2024-12-31")
    metadata = queries.metadata()
    holiday_result, pairs, partial = feiertags_auswertung(days)
    report = {"source": {key: metadata[key] for key in ("core_db_sha256", "contract_version", "first_date", "last_date",
                                                         "holiday_threshold", "window_days")},
              "kennzahl": kennzahl_auswertung(days), "feiertage": holiday_result,
              "robustheit": robustheit(days, pairs)}
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    (config.RESULTS / "auswertung.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for name, rows in (("feiertage_paare.csv", pairs), ("feiertage_anteil.csv", partial)):
        with (config.RESULTS / name).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return report


if __name__ == "__main__":
    report = run()
    h = report["feiertage"]["hypothesis"]
    print(f"F2: n={h['n']}, mittlere Differenz {h['mean_difference']:.0f} MW ({h['mean_difference_pct']:.1f} %), "
          f"p={h['p_one_sided']:.4f} -> {h['decision']}")
    k = report["kennzahl"]
    print(f"F1: {len(k['windows_at_default'])} Zeitfenster bei {k['default_threshold_pct']:.0f} %; "
          f"Top 10 ohne Feiertagsbehandlung enthalten {k['without_holiday_handling']['top10_holidays']} Feiertage, "
          f"mit {k['with_holiday_handling']['top10_holidays']}.")

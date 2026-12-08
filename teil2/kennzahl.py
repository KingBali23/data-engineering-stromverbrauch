"""Kennzahl des Dashboards: Abweichung vom Erwartungswert (Feedback-Frage 1).

Idee in einem Satz: Ein Tag ist interessant, wenn seine mittlere Leistung
deutlich vom Median vergleichbarer Tage abweicht. Vergleichbar heisst: gleiche
Tagesart (Werktag, Samstag, Sonn-/Feiertag) innerhalb von +/- vier Wochen.

Der Median ist robust gegen einzelne Extremtage (Kursfolien Transformation,
PDF-S. 86, Tukey-Boxplot). Feiertage und Kaeltewellen sind valide Extremfaelle und
kein Noise (ebd., PDF-S. 4): sie werden markiert, nie geloescht. Die Funktionen sind
reine Python-Funktionen ohne Datenbankzugriff, damit sie einzeln testbar bleiben.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from datetime import date
from statistics import median

from teil2.config import FLAG_THRESHOLD_PCT, HOLIDAY_THRESHOLD, MIN_COMPARABLE, WINDOW_DAYS


def day_type(weekday: int, holiday_share: float, threshold: float = HOLIDAY_THRESHOLD) -> str:
    """Tagesart aus Wochentag (0 = Montag) und Feiertagsanteil der Bevoelkerung."""
    if weekday == 6 or holiday_share >= threshold:
        return "Sonn-/Feiertag"
    if weekday == 5:
        return "Samstag"
    return "Werktag"


def day_type_without_holidays(weekday: int) -> str:
    """Stand von Teil 1 als Vergleich: Feiertage bleiben in Mo-Fr enthalten."""
    return "Sonn-/Feiertag" if weekday == 6 else "Samstag" if weekday == 5 else "Werktag"


def expected_values(days: list[dict], window_days: int = WINDOW_DAYS,
                    min_comparable: int = MIN_COMPARABLE) -> list[dict]:
    """Erwartungswert und Abweichung je Tag ergaenzen.

    days: chronologisch sortiert, je Eintrag date (ISO), day_type, mean_mw, hours.
    Der Tag selbst gehoert nie zu seinen Vergleichstagen. An den Raendern des
    Datenbestands ist das Fenster einseitig; dort kann ein saisonaler Trend den
    Erwartungswert verschieben (dokumentierte Grenze).
    """
    ordinals = [date.fromisoformat(d["date"]).toordinal() for d in days]
    by_type: dict[str, list[int]] = {}
    for index, day in enumerate(days):
        by_type.setdefault(day["day_type"], []).append(index)
    type_ordinals = {name: [ordinals[j] for j in members] for name, members in by_type.items()}
    result = []
    for index, day in enumerate(days):
        members, member_ordinals = by_type[day["day_type"]], type_ordinals[day["day_type"]]
        # Die Tage sind sortiert: das Fenster ist ein zusammenhaengender Ausschnitt der Liste.
        low = bisect_left(member_ordinals, ordinals[index] - window_days)
        high = bisect_right(member_ordinals, ordinals[index] + window_days)
        comparable = [days[j]["mean_mw"] for j in members[low:high] if j != index]
        row = dict(day)
        if len(comparable) >= min_comparable:
            expected = median(comparable)
            row["expected_mw"] = expected
            row["comparable_days"] = len(comparable)
            row["deviation_pct"] = (day["mean_mw"] - expected) / expected * 100
            # Mehr- oder Minderenergie gegenueber dem Erwartungswert, in GWh.
            row["energy_gap_gwh"] = (day["mean_mw"] - expected) * day["hours"] / 1000
        else:
            row.update(expected_mw=None, comparable_days=len(comparable), deviation_pct=None, energy_gap_gwh=None)
        result.append(row)
    return result


def windows(days: list[dict], threshold_pct: float = FLAG_THRESHOLD_PCT) -> list[dict]:
    """Aufeinanderfolgende auffaellige Tage mit gleichem Vorzeichen zu Zeitfenstern buendeln.

    Ein Tag ist auffaellig, wenn |Abweichung| >= Schwelle. Sortierung nach dem
    Betrag der Energiedifferenz: grosse Fenster zuerst.
    """
    if threshold_pct <= 0:
        raise ValueError("Die Schwelle muss groesser als 0 sein.")
    found: list[dict] = []
    current: list[dict] = []

    def close() -> None:
        if not current:
            return
        deviations = [d["deviation_pct"] for d in current]
        holidays = [f"{d['holiday_name']} ({d['holiday_share']:.0%})" for d in current if d.get("holiday_name")]
        found.append({
            "start": current[0]["date"], "end": current[-1]["date"], "days": len(current),
            "direction": "über Erwartung" if deviations[0] > 0 else "unter Erwartung",
            "mean_deviation_pct": sum(deviations) / len(deviations),
            "max_abs_deviation_pct": max(deviations, key=abs),
            "energy_gap_gwh": sum(d["energy_gap_gwh"] for d in current),
            "day_types": sorted({d["day_type"] for d in current}),
            "holidays": holidays,
        })
        current.clear()

    previous_ordinal = None
    for day in days:
        deviation = day.get("deviation_pct")
        ordinal = date.fromisoformat(day["date"]).toordinal()
        flagged = deviation is not None and abs(deviation) >= threshold_pct
        if flagged and current and previous_ordinal == ordinal - 1 and (current[-1]["deviation_pct"] > 0) == (deviation > 0):
            current.append(day)
        else:
            close()
            if flagged:
                current.append(day)
        previous_ordinal = ordinal
    close()
    found.sort(key=lambda w: abs(w["energy_gap_gwh"]), reverse=True)
    return found

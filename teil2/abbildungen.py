"""Abbildungen fuer Bericht und Folien, ausschliesslich aus den Ergebnisdateien.

Aufruf:  python -m teil2.abbildungen      (nach analyse und benchmark_speicher)
Benoetigt matplotlib (requirements.txt; Quelle: Hunter, 2007, docs/QUELLEN_TEIL2.md). Farben: fuer Farbsehschwaechen gepruefte
Reihenfolge Blau, Orange, Aqua; Abweichungen blau (unter) und rot (ueber).
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

import csv
from datetime import date
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from teil2 import config, queries

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
UNDER, OVER, NEUTRAL, INK, MUTED, GRID = "#1b64be", "#dc3c3d", "#c4c8ce", "#191919", "#5f6368", "#e3e6ea"
MONTHS = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "figure.dpi": 260, "savefig.bbox": "tight", "legend.frameon": False})


def swiss(value: float, digits: int = 0) -> str:
    return f"{value:,.{digits}f}".replace(",", "’")


def save(name: str) -> None:
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    plt.savefig(config.FIGURES / name)
    plt.close()


def kennzahl_jahr(report: dict) -> None:
    days = [d for d in queries.daily("2024-01-01", "2024-12-31") if d["deviation_pct"] is not None]
    threshold = report["kennzahl"]["default_threshold_pct"]
    fig, ax = plt.subplots(figsize=(9.2, 3.8))
    for label, color, test in (("unter Erwartung", UNDER, lambda v: v <= -threshold), ("über Erwartung", OVER, lambda v: v >= threshold),
                               ("innerhalb der Schwelle", NEUTRAL, lambda v: abs(v) < threshold)):
        part = [d for d in days if test(d["deviation_pct"])]
        ax.bar([date.fromisoformat(d["date"]) for d in part], [d["deviation_pct"] for d in part], width=0.9, color=color, label=label)
    for level in (threshold, -threshold):
        ax.axhline(level, color=MUTED, lw=1, ls=(0, (2, 3)))
    for number, window in enumerate(report["kennzahl"]["windows_at_default"][:5], start=1):
        start, end = date.fromisoformat(window["start"]), date.fromisoformat(window["end"])
        middle = start + (end - start) / 2
        extreme = window["max_abs_deviation_pct"]
        ax.annotate(str(number), (middle, extreme + (1.4 if extreme > 0 else -1.4)), ha="center", va="center", fontsize=11,
                    color="white", fontweight="bold", bbox=dict(boxstyle="circle,pad=0.25", fc=INK, ec="none"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: MONTHS[mdates.num2date(x).month - 1]))
    ax.set_xlim(date(2023, 12, 30), date(2025, 1, 2))
    ax.set_ylim(-26, 25)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:+.0f} %" if v else "0 %"))
    ax.set_ylabel("Abweichung vom Erwartungswert")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
    save("01_kennzahl_jahr.png")


def feiertage_paare() -> None:
    with (config.RESULTS / "feiertage_paare.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))[::-1]
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    for index, row in enumerate(rows):
        actual, reference = float(row["mean_mw"]), float(row["reference_mw"])
        ax.plot([actual, reference], [index, index], color=NEUTRAL, lw=3, solid_capstyle="round", zorder=1)
        ax.scatter([reference], [index], s=90, color=MUTED, zorder=2, label="Vergleichbare Werktage" if index == 0 else None)
        ax.scatter([actual], [index], s=90, color=BLUE, zorder=3, label="Feiertag" if index == 0 else None)
        ax.text(actual - 130, index, f"{float(row['difference_pct']):+.1f} %".replace("-", "−"), ha="right", va="center", fontsize=11, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['name']} ({r['weekday']} {r['date'][8:10]}.{r['date'][5:7]}.)" for r in rows], color=INK)
    ax.set_xlabel("Mittlere Tagesleistung (MW)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: swiss(v)))
    ax.set_xlim(3300, 8400)
    ax.grid(axis="y", visible=False)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.13))
    save("02_feiertage_paare.png")


def feiertagsanteil(report: dict) -> None:
    with (config.RESULTS / "feiertage_anteil.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    threshold = float(report["source"]["holiday_threshold"]) * 100
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    ax.axvline(threshold, color=MUTED, lw=1, ls=(0, (2, 3)))
    ax.text(threshold + 1, 3.6, f"Schwelle {threshold:.0f} %", color=MUTED, fontsize=10, va="top")
    ax.axhline(0, color=GRID, lw=1.2)
    for row in rows:
        share, difference = float(row["holiday_share"]) * 100, float(row["difference_pct"])
        ax.scatter([share], [difference], s=80, color=BLUE if share >= threshold else ORANGE, edgecolor="white", linewidth=1.5, zorder=3)
    labels = {"2024-01-02": (-2, 0, "right"), "2024-05-01": (-2, 0, "right"), "2024-11-01": (2, 1.3, "left"),
              "2024-05-30": (2, 1.7, "left"), "2024-01-01": (-2, 0, "right"), "2024-12-26": (0, 2.3, "center"),
              "2024-03-29": (-2, 1.9, "right"), "2024-05-09": (-2, 0, "right")}
    for row in rows:
        if row["date"] in labels:
            dx, dy, align = labels[row["date"]]
            ax.text(float(row["holiday_share"]) * 100 + dx, float(row["difference_pct"]) + dy, row["name"], ha=align, va="center", fontsize=10, color=INK)
    ax.scatter([], [], s=80, color=ORANGE, label="unter der Schwelle: bleibt Werktag")
    ax.scatter([], [], s=80, color=BLUE, label="ab der Schwelle: Feiertag")
    ax.set_xlabel("Bevölkerungsanteil mit gesetzlichem Feiertag")
    ax.set_ylabel("Differenz zu vergleichbaren Werktagen")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: (f"{v:+.0f} %" if v else "0 %").replace("-", "−")))
    ax.set_xlim(-3, 108)
    ax.set_ylim(-31, 5)
    ax.legend(loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.13))
    save("03_feiertagsanteil.png")


def profile(report: dict) -> None:
    hours = report["feiertage"]["weekday_profile_year"]["hours"]
    x = [h["hour"] for h in hours]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    series = [("Werktag", "werktag_ohne_feiertage_mw", BLUE, "-"), ("Samstag", "samstag_mw", ORANGE, "-"),
              ("Sonn-/Feiertag", "sonn_feiertag_mw", AQUA, "-"), ("nur die 8 Feiertage Mo–Fr", "feiertage_mw", INK, (0, (4, 2)))]
    ends = []
    for label, key, color, dash in series:
        y = [h[key] for h in hours]
        ax.plot(x, y, color=color, lw=2.2, ls=dash)
        ends.append([y[-1], label])
    # Direkte Beschriftung am Linienende; Mindestabstand, damit sich die Namen nicht ueberdecken.
    ends.sort()
    for index in range(1, len(ends)):
        ends[index][0] = max(ends[index][0], ends[index - 1][0] + 160)
    for position, label in ends:
        ax.text(23.4, position, label, color=INK, fontsize=10.5, va="center")
    ax.set_xticks(range(0, 24, 6))
    ax.set_xticklabels([f"{h} Uhr" for h in range(0, 24, 6)])
    ax.set_xlim(-0.3, 34.5)
    ax.set_ylabel("Mittlere Leistung (MW)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: swiss(v)))
    save("04_tagesprofile.png")


def speichertest() -> None:
    report = json.loads((config.RESULTS / "speichertest.json").read_text(encoding="utf-8"))
    slo = report["design"]["slo_ms"]
    names = [q["query"] for q in report["scales"][0]["queries"] if q["variant"] == "Serving-Tabellen" and "ein Jahr" not in q["query"]]
    years = [s["years"] for s in report["scales"]]
    top = max(q["p95_ms"] for s in report["scales"] for q in s["queries"]) * 1.08
    fig, axes = plt.subplots(2, 3, figsize=(10.2, 5.4), sharey=True)
    for ax, name in zip(axes.flat, names):
        for variant, color in (("Direkt aus Viertelstunden", ORANGE), ("Serving-Tabellen", BLUE)):
            values = [next((q["p95_ms"] for q in s["queries"] if q["query"] == name and q["variant"] == variant), None) for s in report["scales"]]
            if values[0] is None:
                continue
            ax.plot(years, values, color=color, lw=2.2, marker="o", ms=6, label=variant)
            ax.text(years[-1] + 0.5, values[-1], swiss(values[-1]), color=INK, fontsize=10, va="center")
        ax.axhline(slo, color=MUTED, lw=1, ls=(0, (2, 3)))
        ax.set_title(name.replace(" (gesamter Bestand)", ""), fontsize=11.5, color=INK, loc="left")
        ax.set_xticks(years)
        ax.set_xlim(0, 21.5)
        ax.set_ylim(0, top)
        ax.grid(axis="x", visible=False)
    for ax in axes[1]:
        ax.set_xlabel("Jahre im Bestand")
    for ax in axes[:, 0]:
        ax.set_ylabel("p95 der Abfragezeit (ms)")
    axes[0, 0].text(0.4, slo + top * 0.02, f"Ziel {slo:.0f} ms", color=MUTED, fontsize=10)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles[::-1], labels[::-1], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save("05_speichertest.png")


def run() -> None:
    style()
    report = json.loads((config.RESULTS / "auswertung.json").read_text(encoding="utf-8"))
    kennzahl_jahr(report)
    feiertage_paare()
    feiertagsanteil(report)
    profile(report)
    if (config.RESULTS / "speichertest.json").exists():
        speichertest()
    print("Abbildungen geschrieben nach", config.FIGURES)


if __name__ == "__main__":
    run()

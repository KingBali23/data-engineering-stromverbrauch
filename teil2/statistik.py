"""Kleine, nachvollziehbare Testverfahren ohne Zusatzpakete.

Exakter Vorzeichen-Permutationstest fuer gepaarte Differenzen (Fisher, 1935;
Good, 2005, Kap. 3): Unter H0 "kein Unterschied" ist das Vorzeichen jeder
Differenz zufaellig. Es werden alle 2^n Vorzeichenkombinationen ausgezaehlt.
Der p-Wert ist der Anteil der Kombinationen, deren Mittelwert mindestens so
extrem ist wie der beobachtete. Keine Verteilungsannahme, exakt auch fuer
kleine n. Kleinster moeglicher einseitiger p-Wert: 1 / 2^n.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from __future__ import annotations

from itertools import product
import random


def exact_sign_flip_test(differences: list[float]) -> dict:
    """Einseitig, H1: mittlere Differenz < 0. Exakt fuer n <= 20."""
    n = len(differences)
    if not 2 <= n <= 20:
        raise ValueError("Der exakte Test ist fuer 2 bis 20 Paare vorgesehen.")
    observed = sum(differences) / n
    magnitudes = [abs(d) for d in differences]
    as_extreme = 0
    for signs in product((1, -1), repeat=n):
        mean = sum(s * m for s, m in zip(signs, magnitudes)) / n
        if mean <= observed + 1e-12:
            as_extreme += 1
    return {"n": n, "mean_difference": observed, "combinations": 2 ** n,
            "as_extreme": as_extreme, "p_one_sided": as_extreme / 2 ** n,
            "smallest_possible_p": 1 / 2 ** n}


def ranks(values: list[float]) -> list[float]:
    """Raenge mit Mittelrang bei Bindungen."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    position = 0
    while position < len(order):
        last = position
        while last + 1 < len(order) and values[order[last + 1]] == values[order[position]]:
            last += 1
        for k in range(position, last + 1):
            result[order[k]] = (position + last) / 2 + 1
        position = last + 1
    return result


def pearson(x: list[float], y: list[float]) -> float:
    n = len(x)
    mean_x, mean_y = sum(x) / n, sum(y) / n
    covariance = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    spread = (sum((a - mean_x) ** 2 for a in x) * sum((b - mean_y) ** 2 for b in y)) ** 0.5
    return covariance / spread if spread else 0.0


def spearman_permutation(x: list[float], y: list[float], repetitions: int = 100_000, seed: int = 20261205) -> dict:
    """Rangkorrelation nach Spearman, einseitig H1: rho < 0, Monte-Carlo-Permutation.

    Die +1-Korrektur verhindert einen p-Wert von exakt 0 (Phipson & Smyth, 2010).
    """
    rank_x, rank_y = ranks(x), ranks(y)
    observed = pearson(rank_x, rank_y)
    generator = random.Random(seed)
    shuffled = rank_y[:]
    hits = 0
    for _ in range(repetitions):
        generator.shuffle(shuffled)
        if pearson(rank_x, shuffled) <= observed + 1e-12:
            hits += 1
    return {"n": len(x), "rho": observed, "repetitions": repetitions, "seed": seed,
            "p_one_sided": (hits + 1) / (repetitions + 1)}


def percentile(values: list[float], q: float) -> float:
    """Lineare Interpolation zwischen den Rangplaetzen (wie numpy-Standard)."""
    ordered = sorted(values)
    if not ordered:
        raise ValueError("Keine Werte")
    position = (len(ordered) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)

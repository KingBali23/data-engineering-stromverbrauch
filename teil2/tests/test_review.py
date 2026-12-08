"""Tests aus der Review-Runde vom 8.12.2026 (reviews/ZUSAMMENFUEHRUNG.md).

Grundlage: Vorschlag aus dem Review Schwerpunkt B (reviews/REVIEW_Kashif_Claude.md, Anhang B),
ergaenzt um die Zusatzpruefungen aus Schwerpunkt A und den Fall "Vertrag verletzt" in der Anwendung.

Aufruf:  python -m unittest discover -s teil2/tests -t . -v
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from pathlib import Path
import tempfile
import unittest

from teil2 import analyse, config, queries
from teil2.benchmark_speicher import direct, direct_windows, synthetic_core, template_values
from teil2.build_serving import build, check_current, read_only

try:
    from teil2.app import create_app
except ImportError:                                       # Flask fehlt: Web-Test wird uebersprungen
    create_app = None

YEAR = ("2024-01-01", "2024-12-31")


class KernzahlenTests(unittest.TestCase):
    """Die Zahlen aus Bericht und Folien entstehen aus Daten und Code (analyse.py war ungetestet)."""

    @classmethod
    def setUpClass(cls):
        check_current()                                   # analyse.py liest die Standard-Serving-Datenbank
        cls.days = queries.daily(*YEAR)
        cls.holidays, cls.pairs, _ = analyse.feiertags_auswertung(cls.days)

    def test_report_numbers(self):
        kennzahl = analyse.kennzahl_auswertung(self.days)
        found = kennzahl["windows_at_default"]
        self.assertEqual((len(found), sum(w["days"] for w in found)), (11, 29))
        self.assertEqual((found[0]["start"], found[0]["end"]), ("2024-01-09", "2024-01-14"))
        self.assertAlmostEqual(found[0]["energy_gap_gwh"], 134.6, delta=0.05)
        self.assertEqual(kennzahl["without_holiday_handling"]["top10_holidays"], 6)
        self.assertEqual(kennzahl["with_holiday_handling"]["top10_holidays"], 0)
        self.assertEqual(self.holidays["hypothesis"]["n"], 8)
        self.assertEqual(self.holidays["hypothesis"]["p_one_sided"], 1 / 256)
        self.assertAlmostEqual(self.holidays["hypothesis"]["mean_difference"], -1207.1, delta=0.05)
        self.assertEqual(self.holidays["ordinary_weekdays_same_construction"]["n"], 242)

    def test_robustness_checks(self):
        result = analyse.robustheit(self.days, self.pairs)
        # Ohne Neujahr, Weihnachten und Stephanstag bleiben fuenf Feiertage, alle unter der Referenz.
        self.assertEqual([row["date"] for row in result["year_edge"]["excluded"]], ["2024-01-01", "2024-12-25", "2024-12-26"])
        inner = result["test_variants"]["ohne_jahresrand"]
        self.assertEqual((inner["n"], inner["p_one_sided"]), (5, 1 / 32))
        self.assertEqual(result["test_variants"]["benachbarte_feiertage_als_block"]["n"], 6)
        self.assertEqual(result["test_variants"]["ohne_jahresrand_und_als_block"]["p_one_sided"], 1 / 16)
        # Die Festlegung +/- 28 Tage ergibt dieselben Zahlen wie die Kennzahl selbst.
        default = next(row for row in result["window_sensitivity"] if row["window_days"] == config.WINDOW_DAYS)
        self.assertEqual((default["windows"], default["flagged_days"], default["days_without_value"]), (11, 29, 0))
        self.assertLess(result["max_abs_deviation_vs_sundays_without_first_day_pct"], 5.0)


class VertragUndMehrjahrTests(unittest.TestCase):
    """Veraltete Serving-Tabellen und Jahre ohne Feiertagsdaten muessen auffallen (Review B-04, B-05)."""

    def test_changed_rules_are_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "serving.sqlite"
            build(destination=database)
            check_current(serving_db=database)
            original = config.WINDOW_DAYS
            config.WINDOW_DAYS = 21                       # Festlegung geaendert, Tabellen nicht neu gebaut
            try:
                with self.assertRaises(ValueError):
                    check_current(serving_db=database)
            finally:
                config.WINDOW_DAYS = original

    def test_year_without_holiday_data_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            core = Path(folder) / "core.sqlite"
            synthetic_core(core, 2024, 2025, template_values(config.CORE_DB))
            with self.assertRaises(ValueError):
                build(core, Path(folder) / "serving.sqlite")
            build(core, Path(folder) / "serving.sqlite", allow_missing_holidays=True)   # nur fuer den Volumentest

    @unittest.skipIf(create_app is None, "Flask ist nicht installiert (requirements-teil2.txt)")
    def test_app_reports_broken_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            empty = Path(folder) / "leer.sqlite"
            empty.write_bytes(b"")                        # leere Datei statt Serving-Datenbank
            client = create_app(serving_db=empty).test_client()
            response = client.get("/health")
            self.assertEqual(response.status_code, 503)
            self.assertFalse(response.get_json()["ok"])


class SpeichertestGrundlagenTests(unittest.TestCase):
    """Der Speichertest vergleicht, was er zu vergleichen vorgibt."""

    def test_direct_and_serving_agree(self):
        serving, plain = queries.daily(*YEAR), direct(config.CORE_DB, "A1 Tagesverlauf", *YEAR)
        self.assertEqual(len(serving), len(plain))
        for a, b in zip(serving, plain):
            self.assertAlmostEqual(a["mean_mw"], b["mean_mw"], places=6)
        total, plain_total = queries.summary(*YEAR), direct(config.CORE_DB, "A2 Zeitraumkennzahlen", *YEAR)[0]
        self.assertAlmostEqual(total["energy_gwh"], plain_total["energy_gwh"], places=6)
        for a, b in zip(queries.monthly(*YEAR), direct(config.CORE_DB, "A6 Monatswerte", *YEAR)):
            self.assertAlmostEqual(a["energy_gwh"], b["energy_gwh"], places=6)
        # Bekannter Unterschied, hier festgehalten: A4 direkt kennt keine Feiertage (13 statt 11 Fenster).
        self.assertEqual(len(direct_windows(config.CORE_DB, *YEAR)), 13)

    def test_synthetic_years_have_real_time_axis(self):
        with tempfile.TemporaryDirectory() as folder:
            core = Path(folder) / "core.sqlite"
            self.assertEqual(synthetic_core(core, 2023, 2024, template_values(config.CORE_DB)), 35040 + 35136)
            connection = read_only(core)
            try:
                odd = dict(connection.execute("SELECT date, COUNT(*) FROM measurement GROUP BY date HAVING COUNT(*)<>96"))
            finally:
                connection.close()
            self.assertEqual(odd, {"2023-03-26": 92, "2023-10-29": 100, "2024-03-31": 92, "2024-10-27": 100})


if __name__ == "__main__":
    unittest.main()

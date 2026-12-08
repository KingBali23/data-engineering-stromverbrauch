"""Fachliche Tests fuer Teil 2. Die Datenbank von Teil 1 wird nur gelesen.

Aufruf:  python -m unittest discover -s teil2/tests -t . -v
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from teil2 import config, queries
from teil2.build_serving import build, check_current, file_hash
from teil2.kennzahl import day_type, expected_values, windows
from teil2.referenzdaten import holiday_shares, load_population
from teil2.statistik import exact_sign_flip_test, percentile, ranks

YEAR = ("2024-01-01", "2024-12-31")


class ServingBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.db = Path(cls.folder.name) / "serving.sqlite"
        cls.core_hash = file_hash(config.CORE_DB)
        cls.info = build(destination=cls.db)

    @classmethod
    def tearDownClass(cls):
        unchanged = file_hash(config.CORE_DB) == cls.core_hash
        cls.folder.cleanup()
        if not unchanged:
            raise AssertionError("Die Datenbank von Teil 1 wurde veraendert.")

    def test_energy_and_intervals_are_preserved(self):
        """Kontrollsumme aus dem Swissgrid-Blatt Uebersicht, Zelle C14 (MWh)."""
        total = queries.summary(*YEAR, serving_db=self.db)
        self.assertEqual(total["days"], 366)
        self.assertEqual(total["hours"], 8784)
        self.assertAlmostEqual(total["energy_gwh"] * 1000, 53369088.86451619, delta=0.001)
        profile = queries.hourly_profile(*YEAR, serving_db=self.db)
        self.assertEqual(sum(row["intervals"] for row in profile), 35136)
        self.assertEqual(len(profile), 72)                      # 3 Tagesarten x 24 Stunden

    def test_dst_days_keep_real_duration(self):
        for day, hours in (("2024-03-31", 23), ("2024-10-27", 25)):
            row = queries.daily(day, day, serving_db=self.db)[0]
            self.assertEqual(row["hours"], hours)
            self.assertAlmostEqual(row["mean_mw"], row["end_use_mwh"] / hours, places=9)

    def test_period_power_is_weighted_by_duration(self):
        """Mittel ueber den 23-Stunden-Tag und den Folgetag: Energie durch 47 Stunden."""
        days = queries.daily("2024-03-31", "2024-04-01", serving_db=self.db)
        total = queries.summary("2024-03-31", "2024-04-01", serving_db=self.db)
        self.assertAlmostEqual(total["mean_mw"], sum(d["end_use_mwh"] for d in days) / 47, places=9)
        self.assertNotAlmostEqual(total["mean_mw"], sum(d["mean_mw"] for d in days) / 2, places=3)

    def test_day_types(self):
        by_date = {d["date"]: d for d in queries.daily(*YEAR, serving_db=self.db)}
        self.assertEqual(by_date["2024-08-01"]["day_type"], "Sonn-/Feiertag")    # Donnerstag, 100 %
        self.assertEqual(by_date["2024-05-01"]["day_type"], "Werktag")           # Mittwoch, unter 50 %
        self.assertEqual(by_date["2024-05-04"]["day_type"], "Samstag")
        self.assertEqual(self.info["day_types"], {"Werktag": 254, "Samstag": 52, "Sonn-/Feiertag": 60})

    def test_empty_selection_and_invalid_input(self):
        empty = queries.summary("2024-01-01", "2024-01-01", "Samstag", serving_db=self.db)
        self.assertEqual(empty["days"], 0)
        self.assertIsNone(empty["mean_mw"])
        comparison = queries.compare("2024-01-01", "2024-01-01", "2024-07-01", "2024-07-31", "Samstag", self.db)
        self.assertIsNone(comparison["difference_mw"])
        for first, last in (("2024-07-01", "2024-01-01"), ("kein Datum", "2024-01-01")):
            with self.assertRaises(ValueError):
                queries.daily(first, last, serving_db=self.db)
        with self.assertRaises(ValueError):
            queries.daily(*YEAR, day_type="Feiertag", serving_db=self.db)

    def test_day_detail_links_to_source_rows(self):
        detail = queries.day_detail("2024-10-27", serving_db=self.db)
        self.assertEqual(len(detail["quarter_hours"]), 100)
        self.assertEqual(len(detail["expected_profile"]), 24)
        self.assertTrue(all(q["source_row"] >= 3 for q in detail["quarter_hours"]))
        self.assertEqual(queries.day_detail("2023-01-01", serving_db=self.db)["quarter_hours"], [])

    def test_rebuild_is_idempotent(self):
        before = queries.daily(*YEAR, serving_db=self.db)
        build(destination=self.db)
        self.assertEqual(before, queries.daily(*YEAR, serving_db=self.db))

    def test_stale_or_wrong_contract_is_rejected(self):
        check_current(serving_db=self.db)
        stale = Path(self.folder.name) / "stale.sqlite"
        build(destination=stale)
        for key in ("core_db_sha256", "contract_version"):
            with closing(sqlite3.connect(stale)) as connection:
                connection.execute("UPDATE serving_metadata SET value='anders' WHERE key=?", (key,))
                connection.commit()
            with self.assertRaises(ValueError):
                check_current(serving_db=stale)
            build(destination=stale)

    def test_schema_rejects_impossible_values(self):
        with closing(sqlite3.connect(":memory:")) as connection:
            connection.executescript((config.ROOT / "teil2/sql/serving_schema.sql").read_text(encoding="utf-8"))
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("INSERT INTO serving_day VALUES ('2024-01-01',2024,1,0,96,24,100,4.2,5,NULL,1.5,'Werktag',NULL,0,NULL,NULL)")


class ReferenceDataTests(unittest.TestCase):
    def test_population_total_matches_bfs_table(self):
        self.assertEqual(sum(load_population().values()), 8962258)      # BFS, Tabelle T2, Total Schweiz

    def test_holiday_shares(self):
        shares = holiday_shares()
        self.assertEqual(shares["2024-08-01"]["share"], 1.0)
        self.assertEqual(shares["2024-08-01"]["cantons"], 26)
        population = load_population()
        without = 1 - (population["TI"] + population["VS"] + population["GR"]) / sum(population.values())
        self.assertAlmostEqual(shares["2024-03-29"]["share"], without, places=5)   # Karfreitag
        self.assertLess(shares["2024-05-01"]["share"], 0.5)
        self.assertNotIn("2024-07-15", shares)


class KennzahlTests(unittest.TestCase):
    def test_day_type_rules(self):
        self.assertEqual(day_type(2, 0.0), "Werktag")
        self.assertEqual(day_type(2, 0.49), "Werktag")
        self.assertEqual(day_type(2, 0.5), "Sonn-/Feiertag")
        self.assertEqual(day_type(5, 0.0), "Samstag")
        self.assertEqual(day_type(6, 0.0), "Sonn-/Feiertag")

    @staticmethod
    def series(values):
        return [{"date": f"2024-01-{i + 1:02d}", "day_type": "Werktag", "mean_mw": v, "hours": 24,
                 "holiday_name": None, "holiday_share": 0.0} for i, v in enumerate(values)]

    def test_expected_value_excludes_the_day_itself(self):
        rows = expected_values(self.series([100, 100, 100, 100, 100, 150]))
        self.assertEqual(rows[-1]["expected_mw"], 100)
        self.assertAlmostEqual(rows[-1]["deviation_pct"], 50)
        self.assertAlmostEqual(rows[-1]["energy_gap_gwh"], 50 * 24 / 1000)
        self.assertEqual(rows[0]["comparable_days"], 5)

    def test_too_few_comparable_days_give_no_value(self):
        rows = expected_values(self.series([100, 110, 120]))
        self.assertTrue(all(r["deviation_pct"] is None for r in rows))

    def test_windows_merge_consecutive_days_with_same_sign(self):
        rows = expected_values(self.series([100] * 8 + [120, 125, 80] + [100] * 8))
        found = windows(rows, 10)
        self.assertEqual([(w["start"], w["end"], w["days"]) for w in found],
                         [("2024-01-09", "2024-01-10", 2), ("2024-01-11", "2024-01-11", 1)])
        self.assertEqual(found[0]["direction"], "über Erwartung")
        with self.assertRaises(ValueError):
            windows(rows, 0)


class StatisticsTests(unittest.TestCase):
    def test_exact_sign_flip(self):
        result = exact_sign_flip_test([-1, -2, -3, -4])
        self.assertEqual(result["p_one_sided"], 1 / 16)          # nur eine von 16 Kombinationen ist so extrem
        self.assertEqual(exact_sign_flip_test([1, 2, 3, 4])["p_one_sided"], 1.0)
        mixed = exact_sign_flip_test([-3, 1, -2])                # Mittel -4/3: Kombinationen mit Summe <= -4
        self.assertEqual(mixed["as_extreme"], 2)

    def test_ranks_and_percentile(self):
        self.assertEqual(ranks([10, 30, 20, 20]), [1.0, 4.0, 2.5, 2.5])
        self.assertEqual(percentile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertAlmostEqual(percentile([0, 10], 0.95), 9.5)


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from teil2.app import create_app
        except ModuleNotFoundError as missing:                    # Flask nicht installiert
            raise unittest.SkipTest(f"Web-Tests uebersprungen: {missing}")
        cls.folder = tempfile.TemporaryDirectory()
        database = Path(cls.folder.name) / "serving.sqlite"
        build(destination=database)
        cls.client = create_app(serving_db=database).test_client()

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_pages_and_health(self):
        self.assertEqual(self.client.get("/health").get_json()["status"], "ok")
        for url in ("/", "/static/app.js"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            response.close()

    def test_api_answers_typical_queries(self):
        period = "start=2024-01-01&end=2024-12-31"
        self.assertEqual(len(self.client.get(f"/api/daily?{period}").get_json()["data"]), 366)
        self.assertEqual(len(self.client.get(f"/api/profile?{period}").get_json()["data"]), 72)
        self.assertEqual(len(self.client.get(f"/api/monthly?{period}").get_json()["data"]), 12)
        found = self.client.get(f"/api/windows?{period}&threshold=10").get_json()
        self.assertGreater(len(found["data"]), 0)
        self.assertIn("query_ms", found["meta"])
        self.assertEqual(len(self.client.get("/api/day?date=2024-03-31").get_json()["data"]["quarter_hours"]), 92)

    def test_api_rejects_invalid_input(self):
        for url in ("/api/daily?start=2024-07-01&end=2024-01-01", "/api/daily?start=x&end=y", "/api/summary",
                    "/api/windows?start=2024-01-01&end=2024-12-31&threshold=abc",
                    "/api/windows?start=2024-01-01&end=2024-12-31&threshold=0",
                    "/api/daily?start=2024-01-01&end=2024-12-31&day_type=Feiertag", "/api/day?date=31.12.2024"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 400, url)
            self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()

"""Gezielte Regressionstests für Datenintegrität, Einheiten und Zeitgrenzen."""
from pathlib import Path
import sqlite3
import sys
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from analysis import block_test

class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con=sqlite3.connect(ROOT/'data/processed/electricity.sqlite')

    @classmethod
    def tearDownClass(cls):cls.con.close()

    def test_complete_utc_axis(self):
        rows=self.con.execute('SELECT interval_start_utc FROM measurement ORDER BY interval_start_utc').fetchall()
        actual=pd.DatetimeIndex(pd.to_datetime([r[0] for r in rows],utc=True))
        expected=pd.date_range('2023-12-31 23:00Z','2024-12-31 23:00Z',freq='15min',inclusive='left')
        self.assertTrue(actual.equals(expected))

    def test_dst_days(self):
        rows=dict(self.con.execute("SELECT date,intervals FROM daily_consumption WHERE intervals!=96"))
        self.assertEqual(rows,{'2024-03-31':92,'2024-10-27':100})

    def test_last_interval_belongs_to_2024(self):
        row=self.con.execute('SELECT date,interval_start_local FROM measurement ORDER BY interval_start_utc DESC LIMIT 1').fetchone()
        self.assertEqual(row,('2024-12-31','2024-12-31T23:45:00+01:00'))

    def test_units_and_aggregation(self):
        energy,power=self.con.execute('SELECT SUM(end_use_kwh),SUM(end_use_mw)*0.25*1000 FROM measurement').fetchone()
        self.assertAlmostEqual(energy/1e9,power/1e9,places=9)
        daily=self.con.execute('SELECT SUM(end_use_mwh) FROM daily_consumption').fetchone()[0]
        self.assertAlmostEqual(energy/1000,daily,places=5)

    def test_original_control_total(self):
        # Unabhängig aus dem mitgelieferten Originalblatt Uebersicht, Zelle C14.
        source_mwh=53369088.86451619
        actual=self.con.execute('SELECT SUM(end_use_kwh)/1000 FROM measurement').fetchone()[0]
        self.assertLess(abs(actual-source_mwh),.001)

    def test_database_constraints(self):
        self.assertEqual(self.con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        self.assertEqual(self.con.execute('PRAGMA foreign_key_check').fetchall(),[])
        # Nur In-Memory-Kopie ändern, um die abgegebene Datenbank zu schützen.
        with sqlite3.connect(':memory:') as copy:
            self.con.backup(copy)
            with self.assertRaises(sqlite3.IntegrityError):
                copy.execute('UPDATE measurement SET end_use_kwh=-1 WHERE source_row=3')

    def test_bootstrap_direction(self):
        positive=block_test(np.ones(52)*100,repetitions=1000)
        negative=block_test(np.ones(52)*-100,repetitions=1000)
        self.assertEqual(positive['mean_difference_mw'],100)
        self.assertLess(positive['p_one_sided'],.01)
        self.assertEqual(negative['p_one_sided'],1)

    def test_bootstrap_reproducibility(self):
        x=np.arange(52,dtype=float)-10
        self.assertEqual(block_test(x,repetitions=1000),block_test(x,repetitions=1000))

if __name__=='__main__':unittest.main()

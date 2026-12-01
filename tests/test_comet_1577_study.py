"""Check the historical motion calculation and the conversion to horizontal parallax."""

import csv
import importlib.util
import os
from pathlib import Path
import sqlite3
import sys
import unittest
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires the analysis extra")
class CometTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import comet_1577

        cls.study = comet_1577
        with comet_1577.INPUT.open(encoding="utf-8", newline="") as source:
            cls.rows = list(csv.DictReader(source))

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked release")
    def test_released_rows_reproduce_input(self):
        with sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True) as db:
            selected = self.study.select(db)
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in selected], self.rows)

    def test_motion_and_third_star_geometry(self):
        s = self.study
        records = s.series(self.rows, s.NIGHT, s.MOUTH, "sextant")
        first, last = records[0], records[-1]
        self.assertEqual(len(records), 5)
        self.assertEqual(
            Fraction(last["clock_seconds"]) - Fraction(first["clock_seconds"]), 185 * 60
        )
        self.assertEqual(
            Fraction(first["separation_arcsec"]) - Fraction(last["separation_arcsec"]), 12 * 60
        )
        solutions = list(s.sensitivity(self.rows, records, 5))
        self.assertEqual(len(solutions), 2)
        primary, secondary = sorted(solutions, key=lambda item: abs(item[1]))
        self.assertLess(abs(primary[1]), 0.2)
        self.assertGreater(abs(secondary[1]), 9.0)
        self.assertAlmostEqual(primary[2], 0.241, places=3)
        self.assertAlmostEqual(primary[3], 14.2, places=1)
        self.assertAlmostEqual(primary[4], 27.1, places=1)

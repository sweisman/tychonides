"""Check the historical opposition arithmetic and the printed data behind it."""

import csv
import importlib.util
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(
    importlib.util.find_spec("scipy"), "the historical solar calculation uses SciPy"
)
class MarsReductionTests(unittest.TestCase):
    def test_published_outputs_and_mean_sun_checks(self):
        import mars_opposition_reductions as m

        groups = m.inputs()
        rows = m.oppositions(groups)
        for name, results in (
            ("mars-opposition-reductions", rows),
            ("mars-opposition-stellar-steps", m.stellar_steps(groups)),
        ):
            with (ROOT / "docs/figures" / (name + ".csv")).open(encoding="utf-8") as f:
                for actual, saved in zip(results, csv.DictReader(f), strict=True):
                    self.assertEqual(actual.keys(), saved.keys())
                    for key, cell in actual.items():
                        if cell and key.endswith(
                            ("_minutes", "_arcminutes", "_arcseconds", "_degrees", "_start", "_day")
                        ):
                            self.assertAlmostEqual(float(cell), float(saved[key]), delta=0.001)
                        else:
                            self.assertEqual(cell, saved[key])
        by_case = {row["case"]: row for row in rows}
        self.assertEqual(len({row["table_row"] for row in rows}), 10)
        self.assertEqual(by_case["1580"]["mean_crossing_days_from_start"], "")
        self.assertEqual(by_case["1595"]["computed_minus_reported_mean_time_minutes"], "")
        # The 1582 leaf changes both Mars endpoints by 2 arcminutes.
        self.assertEqual(groups["1582 inserted leaf"]["mars"] - groups["1582"]["mars"], 120)
        self.assertEqual(groups["1582 inserted leaf"]["mars_end"] - groups["1582"]["mars_end"], 120)
        self.assertAlmostEqual(
            float(by_case["1600"]["two_night_rate_arcseconds_per_day"]),
            float(Fraction(4 * 3600 + 21 * 60, 11)),
            places=3,
        )
        self.assertLess(abs(float(by_case["1591"]["computed_minus_reported_mars_arcseconds"])), 1)
        self.assertLess(float(by_case["1593"]["mean_crossing_days_from_start"]), 0)
        self.assertAlmostEqual(m.ra_offset(10, 0, 0), 10)
        self.assertAlmostEqual(m.ecliptic(90, 23.5, 23.5)[1], 0)

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released catalog")
    def test_source_records(self):
        import mars_opposition_reductions as m

        path = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri()
        with closing(sqlite3.connect(f"{path}?mode=ro", uri=True)) as db:
            groups = m.inputs(db)
        self.assertEqual(sum(map(len, groups.values())), 99)

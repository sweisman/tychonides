"""Independent checks of the scale predictions for February 2027."""

import importlib.util
import unittest
import sys
from pathlib import Path
from datetime import date
from math import sin, radians

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import mars_2027 as plan


class Planning(unittest.TestCase):
    def test_noon(self):
        self.assertEqual(plan.noon(date(2000, 1, 1)), 2451545)
        self.assertEqual(plan.noon(date(2027, 2, 19)), 2461456)

    def test_scale_changes_distance_only(self):
        rows = list(plan.forecasts(date(2027, 2, 19)))
        self.assertEqual(len(rows), 12)
        for row in rows:
            self.assertAlmostEqual(row["mars_radii"] * sin(radians(row["mars_parallax"] / 3600)), 1)
            self.assertAlmostEqual(row["mars_radii"] / row["mean_sun"], row["ratio"])
        main = [r for r in rows if r["path"] == "as directed"]
        self.assertEqual(len({r["ratio"] for r in main}), 1)
        self.assertEqual({r["mean_sun"] for r in main if r["source"]}, {1142, 1150, 1288})
        self.assertAlmostEqual(
            max(r["mars_radii"] for r in main)
            / next(r["mars_radii"] for r in main if r["mean_sun"] == 1150),
            20,
        )

"""Independent checks of the six-scale Mars example."""

import importlib.util
import unittest
import sys
from pathlib import Path
import csv
from math import sin, radians

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import mars_six_scales as scales


class SixScales(unittest.TestCase):
    def test_published_example(self):
        path = Path(__file__).resolve().parents[1] / "docs/figures/optical/mars-six-scales.csv"
        with path.open(encoding="utf8", newline="") as stream:
            for published, row in zip(csv.DictReader(stream), scales.comparison(), strict=True):
                self.assertEqual(published["scale"], row["scale"])
                self.assertEqual(float(published["ratio"]), 0.69)
                self.assertAlmostEqual(
                    float(published["split_half_radius"]), row["mars_parallax"] / 2
                )

    def test_scale_changes_distance_only(self):
        rows = list(scales.comparison())
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertAlmostEqual(row["mars_radii"] * sin(radians(row["mars_parallax"] / 3600)), 1)
            self.assertAlmostEqual(row["mars_radii"] / row["mean_sun"], row["ratio"])
        self.assertEqual({r["ratio"] for r in rows}, {0.69})
        self.assertEqual({r["mean_sun"] for r in rows if r["source"]}, {1142, 1150, 1288})
        self.assertAlmostEqual(
            max(r["mars_radii"] for r in rows)
            / next(r["mars_radii"] for r in rows if r["mean_sun"] == 1150),
            20,
        )

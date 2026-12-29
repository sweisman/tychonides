"""Tests for the historical comparisons and signed projections."""

import importlib.util
from pathlib import Path
import sys
import unittest
from datetime import date

if not all(importlib.util.find_spec(name) for name in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import bradley_refraction as study


class Bradley(unittest.TestCase):
    def test_calendar_and_signs(self):
        rows = list(study.sights())
        self.assertEqual([len([r for r in rows if r["page"] == p]) for p in (656, 658)], [15, 14])
        values = {r["star"]: r["north"] for r in rows if r["day"] == "1728-06-05"}
        self.assertEqual(values, {"gamma Dra": -18.5, "eta UMa": 32})
        self.assertLess(abs(np.sin(study.noon(date(1728, 3, 9)))), 0.01)

    def test_projection(self):
        ra, dec = study.geometry(87833)
        v, p = study.factors(ra, dec, 0)
        self.assertLess(v, -0.9)
        self.assertAlmostEqual(study.factors(ra, dec, np.pi / 2)[0], p)
        self.assertAlmostEqual(study.factors(ra, dec, np.pi)[0], -v)

    def test_source_predictions_do_not_enter_fit(self):
        rows = list(study.sights())
        before = list(study.compare(rows))
        for r in rows:
            r["printed_north"] = r["printed"] = 0
        self.assertEqual(before, list(study.compare(rows)))
        shared = {r["model"]: r for r in before if r["train"] == "both"}
        self.assertAlmostEqual(shared["tangent"]["coefficient_1"], 20.057, places=3)
        self.assertLess(shared["calendar_clock"]["fit_rms"], 0.8)
        capella = list(study.ranges(before))[-1]
        self.assertEqual(capella["approximate"], 1)
        self.assertAlmostEqual(capella["projected"], 16.18, places=2)
        self.assertAlmostEqual(capella["calendar_clock"], 23.90, places=2)

    def test_water_column(self):
        rows = list(study.water())
        self.assertEqual(len(rows), 25)
        values = [
            np.mean([r["north"] for r in rows if r["season"] == k]) for k in ("spring", "autumn")
        ]
        self.assertAlmostEqual(values[1] - values[0], 37.5214, places=4)
        self.assertLess(
            study.weather(6.25, study.rt.COLD) - study.weather(6.25, study.rt.WARM), 0.9
        )

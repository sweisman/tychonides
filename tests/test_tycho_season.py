"""Historical-only check using the original five meridian series."""

import csv
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Needs NumPy and SciPy")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import tycho_season as test


class Hven(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (
            patch.object(test.prior, "select", side_effect=AssertionError),
            patch.object(test.log, "kepler_place", side_effect=AssertionError),
        ):
            cls.rows = list(test.sights())

    def test_same_sights(self):
        with (ROOT / "docs/figures/stellar-aberration-rows.csv").open() as f:
            ids = {r["id"] for r in csv.DictReader(f) if float(r["max_phase_separation_deg"]) >= 90}
        self.assertEqual(len(self.rows), 41)
        self.assertEqual({r["id"] for r in self.rows}, ids)
        self.assertEqual(len({r["date"] for r in self.rows}), 25)
        self.assertTrue(all(r["Tycho"] == r["readings"] == 0 for r in self.rows))

    def test_projection_and_annual_injection(self):
        for r in self.rows:
            lon = np.deg2rad(r["sun_deg"])
            tangent = test.log.ecliptic(np.rad2deg(lon) - 90, 0)
            ra, dec = np.deg2rad([r["ra_deg"], r["dec_deg"]])
            north = np.array([-np.cos(ra) * np.sin(dec), -np.sin(ra) * np.sin(dec), np.cos(dec)])
            self.assertAlmostEqual(r["factor"], tangent @ north)
        rows = [dict(r, residual=20 * r["factor"] + 9 * r["daily_sin"] + 123) for r in self.rows]
        result = test.fit(rows, "daily", "none")
        self.assertAlmostEqual(result["amplitude"], 20)
        self.assertAlmostEqual(result["date_se"], 0)

    def test_weather_and_offset(self):
        for r in self.rows:
            self.assertLess(r["warm"], r["Bennett"])
            self.assertGreater(r["cold"], r["Bennett"])
        a = test.fit(self.rows, "offsets", "Bennett")
        b = test.fit(
            [dict(r, residual=r["residual"] + int(r["hip"]) * 0.1) for r in self.rows],
            "offsets",
            "Bennett",
        )
        self.assertAlmostEqual(a["amplitude"], b["amplitude"])

    def test_mimic_uses_geometry(self):
        trial = [dict(r, residual=20 * r["factor"], Bennett=0.0) for r in self.rows]
        for model in ("daily", "season", "air", "year and season", "daily and season"):
            result = test.fit(trial, model, "none")
            observed = test.fit(self.rows, model, "Bennett")
            self.assertAlmostEqual(result["rms_without"], observed["remaining_20_rms"])
            self.assertAlmostEqual(result["rms_with"], 0, places=5)
            self.assertAlmostEqual(result["amplitude"], 20)

"""Independent checks of the worksheet geometry and the held-out samples."""

import csv
import sqlite3
import sys
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "downloads/tychonides.sqlite"
with patch.object(sys, "path", [str(ROOT / "examples"), *sys.path]):
    import jupiter_orb as orb


class Jupiter(unittest.TestCase):
    def test_star_geometry_and_signs(self):
        places = orb.worksheets()
        self.assertEqual(orb.seconds("-0:38:50"), -2330)
        self.assertAlmostEqual(orb.rotate(90 * 3600, 84690)[1], 0)
        self.assertEqual(
            [r["date"] for r in places if r["latitude"] * r["computed_lat_arcsec"] < 0],
            ["1596-01-26", "1596-01-29", "1596-07-25", "1596-10-22"],
        )
        rows = orb.star_tests(places)
        self.assertLess(abs(rows[0]["delta_ra_arcsec"]), 1)
        dec = [r for r in rows if r["date"] == "1596-12-12"]
        self.assertEqual([r["distance_arcsec"] for r in dec], [168810, 168690, 120960])
        a, b, c = (r["computed_ra"] for r in dec)
        self.assertGreater(a - c, 110)
        self.assertLess(abs(b - c), 12)
        self.assertAlmostEqual(orb.rates(places)[2]["retrograde_arcsec_day"], 3490 / 7, places=3)

    def test_primary_and_solar_scales(self):
        eq, items = orb.solar.inputs()
        sun = orb.solar.Model(items, eq)
        case = dict(degrees=0.0, jd_ut=orb.EPOCH)
        for row in orb.geometry(sun, [case]):
            k = orb.SCALES[row["scale"]]
            m, offset = orb.sun_terms(sun, orb.EPOCH)
            planet = np.exp(1j * row["primary_deg"] * orb.DEG)
            self.assertAlmostEqual((planet + k * m).imag, 0, places=7)
            self.assertAlmostEqual(
                row["combined_arcmin"],
                row["radius_arcmin"] + row["direction_arcmin"],
                delta=0.00011,
            )
            self.assertAlmostEqual(
                orb.difference(planet - (-k * (m + offset)), 1),
                row["combined_arcmin"],
                delta=0.0002,
            )

    def test_compound_apsides(self):
        pos = orb.vector(np.array([0, np.pi / 2, np.pi]), [0, 1, 0.09, 0, 0.2], True)
        np.testing.assert_allclose(pos, [1.06, 0.12 + 1j, -0.94], atol=1e-12)

    @unittest.skipUnless(CATALOG.exists(), "Local release required")
    def test_complete_log_and_no_training_on_1596(self):
        with closing(sqlite3.connect(CATALOG.as_uri() + "?mode=ro", uri=True)) as db:
            ledger = orb.screen(db)
        self.assertEqual(len({r["id"] for r in ledger}), 62)
        rows = orb.sample(ledger, orb.worksheets())
        self.assertEqual(Counter(r["sample"] for r in rows), dict(fit=38, test=22))
        weights = Counter()
        for row in rows:
            weights[row["date"]] += row["weight"]
        self.assertEqual(len(weights), 46)
        self.assertTrue(all(abs(v - 1) < 1e-12 for v in weights.values()))
        eq, items = orb.solar.inputs()
        sun = orb.solar.Model(items, eq)
        models, _ = orb.solve(sun, rows)
        with (ROOT / "docs/figures/jupiter-models.csv").open() as f:
            saved = list(csv.DictReader(f))
        for r, s in zip(models, saved, strict=True):
            self.assertAlmostEqual(r["test_rms_arcmin"], float(s["test_rms_arcmin"]), places=3)
        self.assertEqual(models[0]["test_rms_arcmin"], models[1]["test_rms_arcmin"])
        for row in rows:
            if row["sample"] == "test":
                row["degrees"] += 12
        changed, _ = orb.solve(sun, rows)
        for r, s in zip(models, changed, strict=True):
            self.assertEqual(r["k"], s["k"])
            self.assertEqual(r["fit_rms_arcmin"], s["fit_rms_arcmin"])
            self.assertNotEqual(r["test_rms_arcmin"], s["test_rms_arcmin"])

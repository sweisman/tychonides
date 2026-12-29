"""Check vertical geometry, matching limits and the published 1594 audit."""

from contextlib import closing
import importlib.util
from math import radians
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import hven_reductions as study


class HvenTests(unittest.TestCase):
    def test_vertical(self):
        # At upper culmination in the south an apparent increase in declination
        # gives the same increase in height.
        self.assertAlmostEqual(study.lift(26, -9, -9.125, radians(55)), 450, places=3)

    def test_sides_and_limit(self):
        rows = [dict(h=h) for h in [5, 6, 8, 9]]
        self.assertEqual(study.bracketing(rows, 7), (rows[1], rows[2]))
        self.assertIsNone(study.bracketing(rows, 7, 0.5))
        self.assertIsNone(study.bracketing(rows, 4))
        self.assertEqual(study.bracketing(rows, 5), (rows[0], rows[0]))

    def test_arc(self):
        self.assertAlmostEqual(study.separation(0, 35, 0), 35)
        self.assertAlmostEqual(study.separation(400, 0, 120), 120)
        record = dict(
            lat1=1590,
            lat2=1230,
            lon1=66375,
            lon2=66690,
            net=460,
            east=315,
            south=360,
            air=570,
            parallax=110,
        )
        r = study.audit(record)
        self.assertAlmostEqual(r["stated_minus_net"], 18.35169, places=4)
        self.assertAlmostEqual(study.separation(1590, 315, r["south_for_exact_arc"]), 460)
        self.assertAlmostEqual(r["air_east"] + r["parallax_east"], 315)
        self.assertAlmostEqual(r["air_south"] + r["parallax_south"], 360)

    def test_matched_differences(self):
        folder = ROOT / "docs/figures/optical"
        rows = study.csv_rows(folder / "hven-reductions-gradients.csv")
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(abs(float(r["log"]) - float(r["book"])) < 1.32 for r in rows))
        trials = study.csv_rows(folder / "hven-reductions-trials.csv")
        for r in trials:
            self.assertAlmostEqual(
                float(r["air"]) - float(r["parallax"]), float(r["net"]), places=5
            )

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "Needs the released catalog")
    def test_published(self):
        path = Path(os.environ["TYCHONIDES_CATALOG"]).resolve()
        with (
            TemporaryDirectory() as tmp,
            closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db,
        ):
            study.write(db, Path(tmp))
            for kind in ("steps", "stars", "comparison", "gradients", "trials"):
                name = f"hven-reductions-{kind}.csv"
                self.assertEqual(
                    (Path(tmp) / name).read_bytes(),
                    (ROOT / "docs/figures/optical" / name).read_bytes(),
                )

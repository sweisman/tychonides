"""Synthetic atmospheric and detector checks before the two-site Mars campaign."""

import importlib.util
from pathlib import Path
import sys
import unittest

if not all(importlib.util.find_spec(name) for name in ("numpy", "scipy")):
    raise unittest.SkipTest("Requires NumPy and SciPy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import mars_rehearsal as mr


class Rehearsal(unittest.TestCase):
    def test_truth_and_registration(self):
        for case in ("null", "near", "far"):
            sites, rays = mr.scene(30, case)
            sky = mr.image(sites, rays, ("none", "none"))
            self.assertAlmostEqual(sky["registered"], sky["vacuum"], places=6)
            self.assertAlmostEqual(sky["cross"], 0, places=6)
            if case != "null":
                estimate = mr.ob.intersect(sites, rays)
                self.assertAlmostEqual(
                    estimate["distance"], float(mr.forecast()[case, 19]["mars_radii"]), places=5
                )

    def test_low_field(self):
        sites, rays = mr.scene(13, "near")
        for law, expected in (
            ("Tycho", 6.97),
            ("Flamsteed", 22.84),
            ("Bennett", 1.14),
            ("readings", 45.81),
        ):
            row = mr.image(sites, rays, (law, law))
            self.assertAlmostEqual(row["direct"], expected, places=2)
            self.assertLess(abs(row["registered"] - row["vacuum"]), 0.5)

    def test_differential_lift(self):
        sites, rays = mr.scene(10, "near")
        ref = mr.image(sites, rays, ("Bennett", "Bennett"))
        test = mr.image(sites, rays, ("Bennett", "Bennett"), extra=0.01)
        self.assertAlmostEqual(ref["star_rms_a"], test["star_rms_a"])
        self.assertAlmostEqual(ref["registered"] - test["registered"], 1.64, places=2)

    def test_detector_reversal(self):
        setup = (*mr.scene(30, "null"), ("Bennett", "Bennett"))
        clean = mr.image(*setup)
        fwd, side, rev = [mr.image(*setup, bias=6.5, turn=a) for a in (0, 90, 180)]
        self.assertAlmostEqual(fwd["registered"], 6.506, places=3)
        self.assertAlmostEqual(side["cross"], -6.507, places=3)
        self.assertAlmostEqual(rev["registered"], -6.499, places=3)
        self.assertAlmostEqual(
            (fwd["registered"] + rev["registered"]) / 2, clean["registered"], places=5
        )
        self.assertEqual(clean["star_rms_a"], fwd["star_rms_a"])

    def test_error_budget(self):
        cases = {(r["start"], r["end"]): r for r in mr.thresholds() if r["baseline"] == 0.5}
        row = cases["near", "far"]
        self.assertAlmostEqual(row["change"], -123.64, places=2)
        self.assertAlmostEqual(row["change"], -cases["far", "near"]["change"])
        self.assertAlmostEqual(row["rate_log"], -30 / 3150)
        self.assertAlmostEqual(row["seconds_danish"], 7381, delta=1)
        self.assertIsNone(cases["null", "far"]["scale_factor"])

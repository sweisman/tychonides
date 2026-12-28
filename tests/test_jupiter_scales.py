"""Only printed clocks and historical angles may enter the forecast."""

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import jupiter_scales as study


class JupiterScales(unittest.TestCase):
    def test_inputs(self):
        ratios = study.ratios()
        self.assertEqual(len(ratios), 7)
        self.assertAlmostEqual(ratios["1150"], 1150 / 3990)
        self.assertAlmostEqual(ratios["Riccioli solar scale"], 7300 / 37266)
        self.assertAlmostEqual(1150 / ratios["disk"], 6000, delta=2)
        self.assertAlmostEqual(study.minutes("second", 45), 9 + 56 / 60)
        self.assertAlmostEqual(study.minutes("second", 135), -9 - 56 / 60)
        # The 30 Pisces cell has no complete reading. The two neighbors set the trial.
        self.assertNotIn(360, study.full_table())
        self.assertEqual(study.minutes("full", 358), -1)
        self.assertEqual(study.minutes("full", 2), 0)
        self.assertEqual(study.minutes("full", 0), -0.5)
        self.assertEqual(study.minutes("full", 180), 16)

    def test_holdout(self):
        with (
            patch.object(study.orb.solar, "equation_of_time", side_effect=AssertionError),
            patch.object(study.orb.solar, "load_ephemeris", side_effect=AssertionError),
            patch.object(study.eot, "sun_longitude", side_effect=AssertionError),
        ):
            sun, rows = study.clocks("full")
            self.assertEqual(sum(r["sample"] == "test" for r in rows), 22)
            self.assertEqual(sum(r["sample"] == "fit" for r in rows), 38)
            before = study.solve(sun, rows)
            disk = next(m for m in before if m["scale"] == "disk" and m["sun"] == "eccentric")
            self.assertAlmostEqual(disk["test_rms_arcmin"], 12.507, places=2)
            for row in rows:
                if row["sample"] == "test":
                    row["degrees"] += 3
            after = study.solve(sun, rows)
            self.assertEqual(len(before), 16)
            for r, s in zip(before, after, strict=True):
                self.assertEqual(r["fit_rms_arcmin"], s["fit_rms_arcmin"])
                self.assertEqual(r["k"], s["k"])
                self.assertNotEqual(r["test_rms_arcmin"], s["test_rms_arcmin"])

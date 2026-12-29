"""Confirm the weights, held predictions and known artificial controls."""

from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

if not all(find_spec(m) for m in ("numpy", "scipy", "astronomy")):
    raise unittest.SkipTest("Uses the project analysis dependencies.")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import numpy as np
import stellar_sampling as sample


class Sampling(unittest.TestCase):
    def test_equal_initial_weight_per_pair(self):
        pair = np.array([1, 7, 1, 7, 1, 2])
        w = sample.weights(pair)
        np.testing.assert_allclose([w[pair == j].sum() for j in (1, 2, 7)], 1)
        x = np.array([1, 1, 2, 2, 3, 3])[:, None]
        y = np.array([4, 34, 2, 2, 4, 4])
        np.testing.assert_allclose(sample.robust(x, y, np.ones(len(x))), sample.air.robust(x, y))
        with self.assertRaises(ValueError):
            sample.robust(np.column_stack((x, x)), y, w)

    def test_geometry_separation(self):
        # Of 11 pairs only the top two get through. Reobserving the top
        # pair cannot win it a second slot.
        p = np.array([0, 0, *range(1, 11)])
        self.assertEqual(sample.rank_cases(p, np.array([12, -20, *range(1, 11)])), [1, 11])

    @staticmethod
    def synthetic(channel):
        rng = np.random.default_rng(1859)
        design = {key: rng.normal(size=120) for key in (*sample.BASE, *sample.DAILY, "signal")}
        design["pair"] = np.arange(120) % 19
        design["channel"] = channel
        design["rows"] = [dict(star="A", day="1859-07-17", z=0, hour=0, id=k) for k in range(480)]
        design["ids"] = np.arange(480).reshape(-1, 4)
        design["fold"] = np.arange(120) % 2
        design["short"] = np.arange(120) % 3 > 0
        design["raw"] = 20 * design["signal"] + 3 * design["air_s"]
        return design

    def test_no_held_readings_in_selection_or_predictions(self):
        src = self.synthetic("GT")
        dst = self.synthetic("PC")
        _, before = sample.compare(src, dst, 0, True)
        for table in src, dst:
            table["raw"][table["fold"] == 0] += 37
        _, after = sample.compare(src, dst, 0, True)
        for a, b in zip(before, after, strict=True):
            self.assertAlmostEqual(a["annual"], a["observed"])
            self.assertAlmostEqual(a["scale"], 20)
            self.assertAlmostEqual(b.pop("observed") - a.pop("observed"), 37)
            self.assertEqual(a, b)

    def test_exact_recovery_with_controls(self):
        for c in ("GT", "PC"):
            outputs = {
                r["input"]: r for r in sample.simulations(self.synthetic(c)) if not r["scatter"]
            }
            for name, truth in (("zero", 0), ("seasonal", 0), ("annual", 20), ("reversed", -20)):
                self.assertAlmostEqual(outputs[name]["annual"], truth)
            self.assertAlmostEqual(outputs["daily"]["joint"], 0)

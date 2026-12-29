"""Flamsteed's repeated angles, preserving disagreements and untimed settings."""

import importlib.util
import sys
import unittest
from pathlib import Path

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import bootes_controls as study


class BootesControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(study.settings())
        cls.index = {r["line"]: r for r in cls.rows}
        cls.steps = {(r["first"], r["last"]): r for r in study.changes(cls.rows)}

    def test_dates(self):
        self.assertEqual(len(self.index), 11)
        self.assertEqual(self.index[7465]["screen"], "1681-05-15")
        self.assertEqual(self.index[7465]["day"], "1682-05-15")
        self.assertEqual(self.index[5687]["seconds"], 17 * 3600 + 32 * 60)
        self.assertIsNone(self.index[7416]["seconds"])
        self.assertNotIn("annual", self.index[7416])
        self.assertEqual(len(self.steps), 9)
        self.assertFalse(any(7416 in key for key in self.steps))

    def test_distinct_scales_and_labels(self):
        for s in self.steps.values():
            self.assertEqual(s["screw_arc"] - s["diagonal"], s["gap"])
            self.assertLessEqual(abs(s["annual"]), self.index[s["first"]]["max_annual_change"])
        for i, j, a, b in (
            (5687, 5741, -4860, -4850),
            (5688, 5740, -20, -18),
            (5693, 5739, -25, -32),
        ):
            self.assertEqual((self.steps[i, j]["diagonal"], self.steps[i, j]["screw_arc"]), (a, b))
        self.assertAlmostEqual(self.steps[5688, 5740]["Flamsteed"], -31.07, places=2)
        self.assertAlmostEqual(self.steps[5693, 5739]["readings"], -72.11, places=2)

    def test_alternative_endpoint(self):
        for i, j, shift in [(5687, 5741, -4828), (5688, 5740, -4583), (5693, 5739, -4615)]:
            self.assertEqual(
                round(self.index[j]["vacuum"] - self.index[i]["epsilon_vacuum"]), shift
            )

    def test_spica(self):
        for line in [4165, 4166]:
            row = self.steps[7415, line]
            self.assertEqual(row["diagonal"], 15)
            self.assertLess(abs(row["Bennett"]), 0.02)
            self.assertLess(abs(row["Flamsteed"]), 0.02)
            self.assertAlmostEqual(row["annual"], 16.31, places=2)
        self.assertEqual(self.steps[7415, 4165]["screw_arc"], 17)
        self.assertEqual(self.steps[7415, 4166]["screw_arc"], 20)
        self.assertAlmostEqual(self.steps[7415, 7465]["annual"], 19.73, places=2)

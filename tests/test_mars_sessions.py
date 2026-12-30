"""Predict the recorded angles without the target session."""

import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import mars_sessions as study


class Sessions(unittest.TestCase):
    def test_average_moments_and_no_leakage(self):
        groups = [[0], [1, 1.5], [2, 2.25, 2.5], [3], [4]]
        y = np.array([np.mean([4 + t + 2 * t**2 for t in times]) for times in groups])
        fits = list(study.weights(groups, 2))
        self.assertEqual([inside for _, inside in fits], [False, True, True, True, False])
        for i, (w, _) in enumerate(fits):
            self.assertEqual(w[i], 0)
            self.assertAlmostEqual(w @ y, y[i])
        changed = y.copy()
        changed[2] += 200
        self.assertAlmostEqual(fits[2][0] @ changed, y[2])
        with self.assertRaises(ValueError):
            list(study.weights([[0], [1], [2]], 2))
        with self.assertRaises(ValueError):
            list(study.weights([[0], [0], [1]], 1))

    def test_equal_block_scores(self):
        # Two groups of the first star share the same underlying contrast.
        rows = [
            dict(night="a", hip="1", start="a", tycho=6, x20=1, noise_gain=2),
            dict(night="b", hip="1", start="a", tycho=-9, x20=1, noise_gain=3),
            dict(night="b", hip="2", start="b", tycho=-4, x20=9, noise_gain=1),
        ]
        summary = list(study.scores({("test", "interior", "printed"): rows}))
        self.assertAlmostEqual(summary[0]["equal_block_rms"], np.sqrt((9 + 16) / 2))
        self.assertEqual(summary[1]["nights_below_tycho"], 2)

    def test_scales(self):
        surface = study.scales.spatial_ratio({"seen_distance": study.scales.orb(), "latitude": 60})
        self.assertAlmostEqual(surface, 2)
        distances = study.angles(surface)
        self.assertEqual(distances["zero"], 0)
        self.assertAlmostEqual(np.sin(distances["tycho"] / study.sky.ARCSECONDS), 1 / 2300)
        self.assertAlmostEqual(np.sin(distances["x20"] / study.sky.ARCSECONDS), 1 / 46000)

    def test_campaign_selection(self):
        with (
            patch.object(study.sky.Sky, "__init__", side_effect=AssertionError),
            patch.object(study.log, "kepler_place", side_effect=AssertionError),
        ):
            laws = {"Tycho": study.ref.models()["Tycho"]}
            for campaign, total, count, interior, repeats in (
                ("1582-83", 152, 58, 38, 9),
                ("1587", 31, 7, 3, 0),
            ):
                rows = study.selected(campaign)
                self.assertEqual(len(rows), total)
                self.assertEqual(len(list(study.repeats(rows))), repeats)
                fits = list(study.uraniborg(rows, campaign, laws))
                self.assertEqual(len(fits), count)
                self.assertEqual(sum(r["interior"] for r in fits), interior)
                self.assertEqual(sum(r["count"] for r in fits), total)
                self.assertTrue(all(np.isfinite(r["x20"]) for r in fits))
                inside = [r for r in fits if r["interior"]]
                scores = list(study.scores({(campaign, "interior", "Tycho"): inside}))
                score = {r["trial"]: r["rms"] for r in scores}
                self.assertEqual(score["tycho"] < score["x20"], campaign == "1587")
                self.assertAlmostEqual(
                    score["tycho"], 241.9 if campaign == "1587" else 183.6, delta=0.06
                )
            green = list(study.greenwich(laws))
            self.assertEqual(len(green), 12)
            for field in ("screw_arc", "diagonal"):
                self.assertEqual(sum(r["count"] for r in green if r["field"] == field), 30)

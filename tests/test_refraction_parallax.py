"""Historical angles and refraction, with no modern positions."""

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import refraction_parallax as ref


class Refraction(unittest.TestCase):
    def test_tychos_own_spica(self):
        with patch.object(ref.rl, "star_place", side_effect=AssertionError):
            data = list(ref.spica())
        self.assertEqual(len(data), 41)
        self.assertEqual(len({d["day"] for d in data}), 6)
        self.assertTrue(all(4 <= d["height"] < 18 for d in data))
        for d in data:
            self.assertAlmostEqual(
                d["observed"],
                ref.rl.declination_component(d["height"], ref.rl.LOG_DECLINATION, d["lift"]),
                places=5,
            )

    def test_sight_envelope_signs(self):
        w = np.array([1.0, -2.0, 1.0])
        residuals = np.array([[3, 2, 1], [1, 3, 2]])
        self.assertEqual(ref.envelope(w, residuals), (-4, 1))
        self.assertEqual(ref.envelope(w, residuals[:1]), (0, 0))

    def test_raw_spica_and_shared_zero(self):
        rows = list(ref.spica())
        knots = list(ref.spica_bands(rows))
        self.assertEqual(sum(r["count"] for r in knots), 41)
        self.assertEqual(len(knots), 5)
        law = ref.models()["readings"][0]
        for r in knots:
            self.assertAlmostEqual(law(r["height"]), r["lift"])
        models = ref.models()
        before = list(ref.spica_tests(rows, models))
        after = list(ref.spica_tests([dict(r, observed=r["observed"] + 70) for r in rows], models))
        for a, b in zip(before, after, strict=True):
            self.assertAlmostEqual(a["centered_rms"], b["centered_rms"])
            self.assertAlmostEqual(a["mean"] + 70, b["mean"])

    def test_june_recalibrates_noon(self):
        result = list(ref.june())
        sample = [
            r
            for r in result
            if r["height"] == 7
            and r["method"] == "first_declination"
            and r["series"] == "Log June 11 afternoon"
        ]
        self.assertEqual(len(sample), 1)
        r = sample[0]
        self.assertAlmostEqual(r["tycho"], 311.16, delta=0.02)
        self.assertLess(abs(r["p180"] - r["p0"]), 160)
        self.assertNotAlmostEqual(r["p180"], r["p0"])
        self.assertEqual(len(result), 132)

    def test_synthetic_trend_and_refraction(self):
        trend = np.column_stack((np.ones(6), np.arange(6)))
        signal = np.array([1, 0, 4, 3, 2, 1])
        air = np.array([3, 5, 3, 1, 4, 9])
        y = 7 + 2 * np.arange(6) + 0.7 * air + 25 * signal
        res = ref.free_air(y, trend, signal, air, 25)
        self.assertAlmostEqual(res["multiplier"], 0.7)
        self.assertAlmostEqual(res["rms"], 0)
        self.assertAlmostEqual(res["joint_parallax"], 25)
        with self.assertRaises(ValueError):
            ref.free_air(y, trend, signal, signal, 25)

    def test_later_campaign(self):
        with patch.object(ref.dm.fp, "positions", side_effect=AssertionError):
            fits = {row["law"]: row for row in ref.mars_1587(ref.models())}
        self.assertEqual(len(fits), 10)
        self.assertTrue(all(row["count"] == 31 and row["blocks"] == 2 for row in fits.values()))
        self.assertEqual(round(fits["Tycho"]["parallax"]), 127)
        self.assertGreater(fits["Tycho"]["session_error"], 1200)
        self.assertEqual(round(fits["none"]["parallax"]), -83)
        self.assertEqual(round(fits["Bennett"]["parallax"]), 76)
        self.assertAlmostEqual(fits["readings"]["parallax"], 78.6952, places=3)
        favored_large = {name for name, row in fits.items() if row["rms302"] < row["rms25"]}
        self.assertEqual(favored_large, {"midpoint", "solar"})
        self.assertTrue(all(row["session_error"] > 302 - 25 for row in fits.values()))

    def test_mars_reproduction(self):
        with (
            patch.object(ref.dm.fp, "positions", side_effect=AssertionError),
            patch.object(ref.rl, "Sun", side_effect=AssertionError),
        ):
            models = ref.models()
            fits, free, inputs = ref.mars(models)
            green = list(ref.greenwich(models))

        def pick(rule, cut=0):
            return next(r for r in fits if r["law"] == rule and r["floor"] == cut)

        self.assertEqual(pick("Tycho")["count"], 152)
        self.assertAlmostEqual(pick("Tycho")["parallax"], -37.1113, places=3)
        self.assertAlmostEqual(pick("none", 20)["parallax"], pick("Tycho", 20)["parallax"])
        self.assertLess(pick("Tycho", 30)["count"], 152)
        self.assertTrue(all(x["floor"] in (0, 20, 30) for x in free))
        self.assertEqual(len(inputs), 152)
        self.assertEqual(len(fits), 30)
        self.assertEqual(len(free), 9)
        self.assertTrue(all(r["rms25"] < r["rms286"] for r in fits))
        self.assertTrue(all(r["all_high"] < 0 for r in free if r["assumed"] == 286))
        questioned = [r for r in inputs if r["wind_warning"]]
        self.assertEqual(sorted(r["observed"] for r in questioned), [28980, 29100, 29130, 29280])
        self.assertEqual({r["night"] for r in questioned}, {"1583-01-18"})
        self.assertTrue(all(pick(rule)["without_flagged_count"] == 148 for rule in models))
        self.assertAlmostEqual(pick("Tycho")["without_flagged_parallax"], -37.5574, places=3)
        self.assertAlmostEqual(pick("Tycho")["without_flagged_session_error"], 65.4347, places=3)
        flam = [r for r in green if r["law"] == "Flamsteed"]
        self.assertEqual(sorted(round(r["solar"], 1) for r in flam), [5.6, 21.0])
        self.assertTrue(all(r["intervals"] == 6 for r in green))

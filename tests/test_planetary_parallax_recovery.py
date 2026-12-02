"""Checks on the six historical triangles and signal recovery at the actual epochs."""

import csv
import importlib.util
import math
import os
from pathlib import Path
import sqlite3
import sys
import unittest
from collections import Counter
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


def published(name):
    with (ROOT / "docs" / "figures" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the studies need NumPy")
class ParallaxResearchTests(unittest.TestCase):
    def test_worksheet_branches_epochs_and_motion(self):
        import mars_parallax_worksheets as ws

        rows = ws.study(ws.inputs())
        values = {(r["case"], r["step"]): float(r["computed"]) for r in rows}
        self.assertAlmostEqual(values["dec26", "north latitude"], 14470.4, delta=0.1)
        self.assertAlmostEqual(values["dec26", "alternative north latitude"], 14400.9, delta=0.1)
        self.assertAlmostEqual(values["dec27", "longitude within Cancer"], 62831.7, delta=0.1)
        self.assertEqual(values["jan_other", "log minus worksheet evening Regulus clock"], 900)
        self.assertEqual(values["jan_other", "change in shoulder distance"], 480)
        for case, expected in (
            ("dec_night", 412),
            ("jan_foot_night", 139),
            ("jan_heart_night", 222),
        ):
            self.assertEqual(values[case, "westward motion with printed corrections"], expected)
        corrections = [
            abs(float(r["computed_minus_printed"]))
            for r in rows
            if r["step"] == "altitude parallax"
        ]
        self.assertEqual(len(corrections), 6)
        self.assertLess(max(corrections), 0.3)
        self.compare_table(rows, "mars-parallax-worksheets.csv", {"case", "step", "unit"})

    def compare_table(self, rows, file, text_fields):
        saved = published(file)
        self.assertEqual(len(saved), len(rows))
        for expected, actual in zip(saved, rows, strict=True):
            self.assertEqual(expected.keys(), actual.keys())
            for k, v in actual.items():
                if k in text_fields or v == "":
                    self.assertEqual(str(v), expected[k], k)
                else:
                    self.assertTrue(
                        math.isclose(float(v), float(expected[k]), rel_tol=1e-10, abs_tol=1e-6),
                        (k, v, expected[k]),
                    )

    def test_recovery_distinguishes_shared_noise_and_projection(self):
        import planetary_parallax_recovery as rec

        design, results = rec.study()
        self.assertEqual(
            Counter(r["campaign"] for r in design),
            {"Mars 1582-83": 117, "Mars 1587": 48, "Venus 1590": 7},
        )
        self.assertEqual(len({r["id"] for r in design}), len(design))
        lookup = {(r["campaign"], r["scenario"], r["injection"]): r for r in results}
        for campaign, low, high in (
            ("Mars 1582-83", 64, 66),
            ("Mars 1587", 118, 120),
            ("Venus calibrated", 665, 667),
        ):
            shared = lookup[campaign, "shared setup", "zero"]
            self.assertLess(low, float(shared["linear_power80_horizontal_arcsec"]))
            self.assertLess(float(shared["linear_power80_horizontal_arcsec"]), high)
            self.assertAlmostEqual(float(shared["coverage_95"]), 0.95, delta=0.012)
            ignored = lookup[campaign, "shared setup ignored", "zero"]
            self.assertGreater(
                float(ignored["false_positive_at_zero"]), float(shared["false_positive_at_zero"])
            )
        self.assertEqual(
            float(lookup["Venus free zero", "evening zero +30", "zero"]["expected_bias"]), 0
        )
        for r in results:
            self.assertAlmostEqual(
                float(r["expected_positive_detection"]), float(r["positive_detection"]), delta=0.026
            )
        self.compare_table(
            design, "planetary-parallax-design.csv", {"campaign", "id", "day", "offset", "setup"}
        )
        self.compare_table(
            results, "planetary-parallax-recovery.csv", {"campaign", "scenario", "injection"}
        )

    def test_recover_known_shift_after_fitting_night_offsets(self):
        import numpy as np
        import planetary_parallax_recovery as rec

        x = np.array([-0.4, 0.2, 0.3, -0.4, 0.6])
        groups = ["a", "a", "a", "b", "b"]
        w = rec.weights(x, groups)
        signal = 73 * x + [500, 500, 500, -22, -22]
        self.assertAlmostEqual(float(w @ signal), 73)
        with self.assertRaises(ValueError):
            rec.weights([0.1, 0.1, -0.3, -0.3], ["a", "a", "b", "b"])

    def test_eleven_venus_pairs_preserve_alternatives_and_recover_injected_signal(self):
        import numpy as np
        import venus_parallax_recovery_1590 as venus

        data, results = venus.study()
        seven = [r for r in data if r["basis"] == "printed recap"]
        daily = [r for r in data if r["basis"] == "daily log"]
        self.assertEqual([r["day"] for r in seven], [4, 11, 15, 18, 19, 21, 26])
        self.assertEqual(Counter(r["day"] for r in daily), dict.fromkeys(range(27, 31), 4))
        lookup = {(r["late_instruments"], r["fitted_offsets"]): r for r in results}
        self.assertEqual(len(lookup), 15)
        self.assertAlmostEqual(
            lookup["recap only", 0]["linear_horizontal_power80"], 666.31, delta=0.01
        )
        self.assertAlmostEqual(
            lookup["recap only", 1]["linear_horizontal_power80"], 12517.74, delta=0.02
        )
        for r in results:
            self.assertAlmostEqual(r["trial_power_at_linear_power80"], 0.8, delta=0.013)
            self.assertAlmostEqual(r["trial_coverage"], 0.95, delta=0.013)
            for field in ("dated_modern", "historical_850"):
                self.assertAlmostEqual(
                    r[field + "_trial_detection"], r[field + "_gaussian_detection"], delta=0.013
                )
        # Independent simultaneous least-squares fit with a separate zero on each side
        # of the adjustment, allowing the four late heights to change independently.
        for instrument in {r["instruments"] for r in daily}:
            rows = seven + [r for r in daily if r["instruments"] == instrument]
            x = np.asarray([[r["factor"], int(r["day"] < 16), int(r["day"] > 17)] for r in rows])
            y = np.asarray([r["altitude_change"] - r["motion"] - r["refraction"] for r in rows])
            fit, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
            self.assertEqual(rank, 3)
            record = lookup[instrument, 2]
            self.assertEqual(record["nights"], 11)
            self.assertAlmostEqual(fit[0], record["altitude_horizontal_fit"], delta=1e-6)
            formal_se = venus.PAIR_SD * np.sqrt(np.linalg.inv(x.T @ x)[0, 0])
            self.assertAlmostEqual(formal_se, record["horizontal_se"], delta=1e-6)
        self.assertLess(lookup["portable mean", 0]["altitude_horizontal_fit"], 0)
        self.assertGreater(
            lookup["mural meridian and portable evening", 0]["altitude_horizontal_fit"], 0
        )
        self.compare_table(data, "venus-1590-parallax-design.csv", {"basis", "instruments"})
        self.compare_table(
            results, "venus-1590-parallax-recovery.csv", {"late_instruments", "calibration"}
        )

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to verify the source rows")
    def test_worksheet_inputs_against_catalog(self):
        import mars_parallax_worksheets as ws

        with closing(
            sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            cases = ws.inputs(db)
        self.assertEqual(sum(map(len, cases.values())), 94)

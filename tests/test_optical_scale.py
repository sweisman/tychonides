"""Tests of the optical distance investigations."""

import csv
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
if not all(importlib.util.find_spec(name) for name in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")
import optical_scale as scale


class OpticalScale(unittest.TestCase):
    def test_reproduce_without_modern_reference_data(self):
        # Neighboring studies have separate reference paths. Make them unavailable here.
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(scale.fp.hv, "STARS", {}),
            patch.object(scale.fp, "positions", side_effect=AssertionError),
            patch.object(scale.fp, "prediction", side_effect=AssertionError),
            patch.object(scale.log, "modern_parallax", side_effect=AssertionError),
            patch.object(scale.sky, "AU_IN_EARTH_RADII", None),
            patch.object(scale.dm, "TRIAL", None),
        ):
            out = Path(temp)
            scale.write_tables(out, scale.read_pairs(), scale.read_derby())
            self.assertLess(scale.frame_test(), 1e-6)
            self.assertEqual(len(list(out.glob("*.csv"))), 15)
            for name in ("table-control", "control", "reviewed", "offsets"):
                table = out / (name + ".csv")
                self.assertEqual(
                    table.read_bytes(), (ROOT / "docs/figures/optical" / table.name).read_bytes()
                )
            for name, field in [
                ("tycho", "parallax"),
                ("prediction", "rms"),
                ("star-tests", "solar"),
                ("february", "parallax"),
            ]:
                actual = scale.read(out / (name + ".csv"), {})
                prior = scale.read(ROOT / "docs/figures/optical" / (name + ".csv"), {})
                for row, expected in zip(actual, prior, strict=True):
                    if not expected[field]:
                        self.assertEqual(row[field], "")
                    else:
                        self.assertAlmostEqual(float(row[field]), float(expected[field]), places=4)

    def test_whole_date_withheld_and_no_planet_training(self):
        rows = [
            dict(day=d, body=obj, degree=10, gap=v)
            for d, obj, v in [
                ("a", "Fixed stars", 20),
                ("a", "Fixed stars", 30),
                ("b", "Fixed stars", 2),
                ("b", "Mars", 600),
                ("c", "Moon", 100),
            ]
        ]
        self.assertEqual(scale.predict(rows, rows[0]), 2)
        self.assertEqual(scale.predict(rows, rows[3]), 25)
        self.assertIsNone(scale.predict(rows, dict(rows[0], degree=30)))

    def test_printed_year_changes_preserve_catalog_claims(self):
        pairs = scale.read_pairs()
        corrected = [r for r in pairs if r["printed"]]
        self.assertEqual(len(corrected), 237)
        self.assertEqual({r["body"] for r in corrected}, {"Fixed stars"})
        self.assertTrue(
            all(r["claim"][4:] == r["day"][4:] and r["claim"] != r["day"] for r in corrected)
        )
        years = {r["line"]: r["day"] for r in corrected}
        self.assertEqual(years[3067], "1678-01-22")
        self.assertEqual(years[3084], "1679-02-17")
        self.assertEqual(years[4216], "1680-02-09")
        self.assertEqual(years[4366], "1681-05-28")
        self.assertEqual(years[7396], "1679-06-23")
        scale.check_headings(pairs)
        with self.assertRaises(ValueError):
            scale.check_headings([r for r in pairs if r["line"] != 4366])

    def test_table_only_check(self):
        rows = [
            dict(table=1, day="", degree=5, body="Fixed stars", line=1, gap=4),
            dict(table=2, day="", degree=5, body="Fixed stars", line=2, gap=10),
        ]
        self.assertEqual([v["predicted"] for v in scale.controls(rows, dated=False)], [10, 4])
        self.assertEqual(list(scale.controls(rows)), [])

    def test_drift_requires_two_on_each_side(self):
        rows = [
            dict(day="a", body="Mars", gap=v, side=s)
            for s, v in [("early", 2), ("early", 4), ("late", 10), ("late", 20), ("", 100)]
        ]
        self.assertEqual(next(scale.drifts(rows))["change"], 12)
        self.assertEqual(list(scale.drifts(rows[1:])), [])

    def test_february_extensions_are_separate(self):
        cases = list(scale.february())
        self.assertEqual([r["readings"] for r in cases], [8, 9, 11])
        self.assertEqual([r["degree"] for r in cases], [1, 1, 2])
        self.assertEqual([len(r["extra_ids"].split()) for r in cases], [2, 3, 5])

    def test_comparison_star_limits(self):
        intervals = list(scale.comparison_stars())
        self.assertEqual(len(intervals), 21)
        self.assertEqual(len({(r["day"], r["star"]) for r in intervals}), 21)
        cases = list(scale.interval_tests(intervals))
        self.assertEqual(len(cases), 8)
        full = [r for r in cases if r["rule"] == "all"]
        self.assertEqual([r["settings"] for r in full], [92, 32])
        self.assertAlmostEqual(full[0]["solar"], -31.424375, places=5)
        self.assertAlmostEqual(full[1]["solar"], -49.647303, places=5)
        for r in cases:
            self.assertEqual(r["nights"] < 2, r["omit_low"] == "")
            self.assertEqual(r["intervals"] == 0, r["solar"] == "")

    def test_frame_invariance_and_recovery(self):
        self.assertLess(scale.frame_test(), 1e-6)
        for p in (0, 10, 180):
            self.assertAlmostEqual(scale.tycho_injection(p), p, places=6)

    def test_calibration_and_sessions(self):
        rates = list(scale.micrometer(scale.read_derby()))
        self.assertEqual(rates[-1]["difference"], "")
        self.assertEqual(sum(abs(r["difference"]) > 2 for r in rates[:-1]), 2)
        groups = list(scale.reviewed_sessions(scale.read_pairs()))
        self.assertEqual([row["change"] for row in groups], [54, 42, -9])
        self.assertTrue(
            all(
                r["test"] + r["train"] == 30
                for r in scale.loading_tests(list(scale.gravity(scale.read_pairs())))
            )
        )

    def test_synthetic_trials_and_archive(self):
        trials = list(scale.recovery())
        self.assertAlmostEqual(trials[0]["low"], trials[-1]["low"] - 286)
        self.assertLess(trials[0]["positive"], 0.06)
        self.assertGreater(trials[-1]["positive"], 0.95)
        self.assertEqual(
            [r["duration"] for r in scale.contacts()], [21194, 21199, 20724, 20243, 19804]
        )
        self.assertAlmostEqual(scale.cassini()["projected"], 25.38, delta=0.03)

    def test_reading_scales_stay_separate(self):
        data = scale.read_pairs()
        with (ROOT / "docs/figures/flamsteed/offsets.csv").open() as stream:
            prior = list(csv.DictReader(stream))
        offsets = {r["line"]: r["gap"] for r in data}
        for old in prior:
            self.assertEqual(offsets[int(old["line"])], float(old["difference"]))
        self.assertEqual(len(offsets), len(data))
        self.assertGreater(len(data), 3000)

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs database")
    def test_reselect(self):
        pairs, derby = scale.select(Path(os.environ["TYCHONIDES_CATALOG"]))
        self.assertEqual(pairs, scale.read_pairs())
        self.assertEqual(derby, scale.read_derby())

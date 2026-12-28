"""Checks on the dated reductions from Historia Coelestis I."""

import csv
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
if not all(importlib.util.find_spec(name) for name in ("numpy", "scipy")):
    raise unittest.SkipTest("The parallax study uses NumPy and SciPy")

import flamsteed_parallax as fp


def read(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class GreenwichComparisons(unittest.TestCase):
    def setUp(self):
        self.inputs = read(fp.INPUTS)
        self.data = fp.settings(self.inputs)

    def test_hour_survives_uncertain_minutes(self):
        times = {r["line"]: r["seconds"] for r in fp.observations(self.data)}
        self.assertNotIn(9871, times)
        self.assertNotIn(9873, times)
        self.assertEqual(times[9885], 17 * 3600 + 22 * 60 + 48)
        self.assertEqual(times[10030], 16 * 3600 + 72)
        self.assertEqual(times[10032], 16 * 3600 + 420)
        self.assertEqual(times[9874], 8 * 3600 + 1350)
        self.assertEqual(times[10031], 16 * 3600 + 260)
        del self.data[9871]["written_hour"]
        with self.assertRaisesRegex(ValueError, "clock continuity"):
            list(fp.observations(self.data))

    def test_identity_and_complete_limb_pairs(self):
        self.assertEqual(len(set(r["id"] for r in self.inputs)), len(self.inputs))
        with self.assertRaises(ValueError):
            fp.settings(self.inputs + self.inputs[:1])
        obs = list(fp.observations(self.data))
        lunar = [r for r in obs if r["body"] == "Moon"]
        self.assertEqual(len(list(fp.intervals(lunar))), 4)
        self.assertFalse(list(fp.intervals(r for r in lunar if r["limb"] == -1)))

    def test_same_settings_do_not_reconcile_the_scales(self):
        paired = fp.paired_settings(fp.observations(self.data))
        rows = [r for r in fp.intervals(paired) if r["day"] == "1679-01-14"]
        for field, expected in (("screw_arc", 34.09), ("diagonal", -2.05)):
            sample = [r for r in rows if r["field"] == field]
            self.assertEqual(len(sample), 3)
            self.assertAlmostEqual(fp.fit(sample)[0], expected, places=2)
            with self.assertRaises(ValueError):
                fp.fit(sample[:1])

    def test_remote_limb_and_contact_conventions(self):
        rows = list(fp.other_comparisons(self.data))
        self.assertEqual([r["result"] for r in rows if r["lines"] == "1087"], [722])
        self.assertEqual(
            [r["result"] for r in rows if r["comparison"] == "implied adjustment"],
            [39, -11, -354, -957],
        )
        self.assertEqual(
            [r["result"] for r in rows if r["lines"] == "1128–1129"], [12 * 60, 17 * 60]
        )

    def test_summary_reductions_keep_their_own_epochs_and_uncertainty(self):
        rows = list(fp.other_comparisons(self.data))

        def results(name):
            return [r["result"] for r in rows if r["comparison"] == name]

        self.assertEqual(results("Dichotomy"), [60, 3600, 5400])
        self.assertEqual(results("Mars in the places table"), [505, 480, 470, 470, 500, 510])
        self.assertEqual(results("Limb minus center"), [960, 960])
        self.assertEqual(self.data[25387]["comparison_epoch"][0], 8 * 3600 + 42 * 60)
        self.assertEqual(self.data[25390]["comparison_epoch"][0], 16 * 3600 + 41 * 60)

    def test_screw_example_and_journal_differ(self):
        rows = {r["line"]: r for r in fp.conversions(self.data)}
        self.assertEqual(rows[8263]["delta_parts"], 12)
        self.assertEqual(rows[8263]["recomputed"], 29 * 3600 + 18 * 60 + 18)
        self.assertEqual(rows[8263]["difference"], -2)
        self.assertEqual(rows[9870]["difference"], 9.5)
        self.assertEqual(fp.lookup(10 * 60), (24476, 2))
        self.assertEqual(fp.lookup(40 * 60 + 37), (24653, 18))
        self.assertEqual(fp.lookup(61 * 60 + 5), (24761, 20))
        self.assertIsNone(fp.lookup(61 * 60 + 6))
        self.assertEqual(rows[9871]["difference"], 0.5)
        self.assertEqual(rows[9872]["difference"], 0)
        self.data[24828]["screw:209"] = (701.44, "altered")
        with self.assertRaisesRegex(ValueError, "Saturn"):
            list(fp.conversions(self.data))

    def test_difference_of_the_two_scales_by_session(self):
        from statistics import median

        rows = list(fp.scale_offsets(self.data, fp.observations(self.data)))
        for sample, count, center in [
            ("Fixed stars", 28, 4),
            ("Mars evening", 8, -18),
            ("Mars morning", 8, 36),
        ]:
            offsets = [row["difference"] for row in rows if row["sample"] == sample]
            self.assertEqual(len(offsets), count)
            self.assertEqual(median(offsets), center)

    def test_clock_sensitivity_preserves_the_queried_minute(self):
        self.assertIsNone(self.data[9873]["apparent"][0])
        estimates = read(ROOT / "docs/figures/flamsteed/fits.csv")
        trials = [r for r in estimates if r["scenario"].startswith("gamma at ")]
        self.assertEqual(len(trials), 4)
        for r in trials:
            self.assertEqual(r["day"], "1679-01-14")
            self.assertAlmostEqual(
                float(r["arcsec"]), 34.24 if r["field"] == "screw_arc" else -1.54, delta=0.05
            )

    def test_tables_reproduce_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            fp.main(None, Path(directory))
            for name in ("settings", "intervals", "comparisons", "fits", "conversion", "offsets"):
                filename = name + ".csv"
                actual = read(Path(directory) / filename)
                expected = read(ROOT / "docs/figures/flamsteed" / filename)
                self.assertEqual(len(actual), len(expected))
                for a, b in zip(actual, expected, strict=True):
                    self.assertEqual(a.keys(), b.keys())
                    for key in a:
                        if a[key] != b[key]:
                            self.assertAlmostEqual(float(a[key]), float(b[key]), delta=1e-5)

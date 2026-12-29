"""Optical studies, exercise data and failure cases."""

import csv
import importlib.util
import json
import os
import sqlite3
import sys
import unittest
from collections import Counter
from contextlib import closing
from io import StringIO
from pathlib import Path
from statistics import median

if any(importlib.util.find_spec(n) is None for n in ("numpy", "scipy")):
    raise unittest.SkipTest("Study dependencies required")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import blind_mars as blind
import blind_rehearsal as demo
import observational_checks as obs


class Blind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fields, cls.key = demo.exercise()
        cls.frozen = blind.freeze(cls.fields, 1)
        cls.results = json.loads(cls.frozen)["groups"]

    def test_defects_and_signs(self):
        r = self.results
        self.assertEqual(len(r), 12)
        self.assertAlmostEqual(r["F04"]["along"], 0, places=6)
        self.assertEqual(r["F08"]["status"], "invalid")
        self.assertEqual(r["F12"]["status"], "invalid")
        self.assertEqual(r["F09"]["reason"], "worst_check")
        self.assertEqual(r["F11"]["reason"], "cross")
        self.assertIn("rms", r["F07"]["reason"])
        self.assertAlmostEqual(r["F02"]["along"], 6.5, places=5)
        self.assertAlmostEqual(r["F05"]["along"], -6.5, places=5)
        self.assertEqual(r["F06"]["status"], "pass")
        self.assertAlmostEqual((r["F06"]["along"] + r["F10"]["along"]) / 2, 130.18, places=2)

    def test_freeze_and_reveal(self):
        receipt = blind.digest(self.frozen)
        self.assertNotIn(b'"near"', self.frozen)
        with self.assertRaises(ValueError):
            blind.reveal(self.frozen + b" ", receipt, self.key)
        with self.assertRaises(ValueError):
            blind.reveal(self.frozen, receipt, self.key.rsplit(b"\n", 2)[0])
        with self.assertRaises(ValueError):
            blind.reveal(self.frozen, receipt, self.key + b"F01,near,999\n")
        rows = list(csv.DictReader(StringIO(blind.reveal(self.frozen, receipt, self.key).decode())))
        self.assertEqual(len(rows), 36)
        self.assertTrue(all(not row["residual"] for row in rows if row["status"] == "invalid"))
        checked = obs.load("blind-results")
        self.assertEqual(len(checked), len(rows))
        for actual, expected in zip(rows, checked, strict=True):
            for key in ["status", "group", "model", "reason"]:
                self.assertEqual(actual[key], expected[key])
            if actual["residual"]:
                self.assertAlmostEqual(
                    float(actual["residual"]), float(expected["residual"]), places=5
                )

    def test_bad_fields(self):
        for limit in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                blind.measure(self.fields, limit)
        with self.assertRaises(ValueError):
            blind.measure(self.fields.replace(b"epoch", b"predicted"), 1)
        rows = list(csv.DictReader(StringIO(self.fields.decode())))
        rows = [r for r in rows if r["group"] == "F01"]
        with self.assertRaisesRegex(ValueError, "Repeated"):
            blind.field([*rows, rows[0]])
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            blind.field(rows[:-1])
        rows[0]["u"] = "nan"
        with self.assertRaisesRegex(ValueError, "Nonfinite"):
            blind.field(rows)


class Evidence(unittest.TestCase):
    def test_worksheet_links(self):
        pairs = list(obs.worksheets())
        self.assertEqual(len(pairs), 18)
        self.assertEqual(len({p[k] for p in pairs for k in ("summary", "other")}), 36)
        self.assertEqual(
            Counter(p["difference_arcsec"] for p in pairs), {0: 14, 1: 1, 2: 1, 3: 1, -4: 1}
        )
        fits = list(obs.refits())
        self.assertEqual([r["n"] for r in fits], [111, 111, 100, 93, 93, 75])
        self.assertEqual(fits[0]["original_clock_matches"], 6)
        self.assertAlmostEqual(fits[1]["apogee_arcmin"], 8.80852, places=4)

    def test_star_controls(self):
        sights = list(obs.aries())
        self.assertEqual(len(sights), 24)
        self.assertEqual(sum(r["screen"] != r["day"] for r in sights), 6)
        self.assertTrue(all(abs(r["readings"]) < 1e-5 for r in sights))
        predictions = list(obs.predictions(sights))
        self.assertEqual(len(predictions), 280)
        scores = list(obs.sensitivity(sights))
        self.assertEqual(len(scores), 160)
        for trial in ("full", "shared", "1680-02-07", "1680-02-17"):
            best = min(
                (r for r in scores if r["scale"] == "screw" and r["sample"] == trial),
                key=lambda r: r["median_abs"],
            )
            self.assertEqual(best["annual"], int(trial in ("full", "shared")))
        self.assertTrue(
            all(r["n_train"] == (5 if r["star"] == "alpha" else 3) for r in predictions)
        )
        for scale, expected in [("diagonal", 6.88), ("screw", 21.85)]:
            self.assertAlmostEqual(
                median(
                    abs(r["error"])
                    for r in predictions
                    if r["rule"] == "Flamsteed" and not r["annual"] and r["scale"] == scale
                ),
                expected,
                places=2,
            )

    def test_noons_and_parallax(self):
        windows = list(obs.noons())
        self.assertEqual(len(windows), 1358)
        self.assertAlmostEqual(max(abs(r["difference"]) for r in windows), 189.30125, places=4)
        by_name = {r["label"]: r for r in obs.distances()}
        self.assertEqual(by_name["Newton third edition"]["arcsec"], 10.5)
        self.assertAlmostEqual(by_name["Twentyfold trial"]["arcsec"], 8.968035, places=5)

    @unittest.skipUnless(
        os.getenv("TYCHONIDES_CATALOG"), "Set TYCHONIDES_CATALOG to run catalog checks"
    )
    def test_published_checks(self):
        url = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            clocks = obs.sun_clocks(db)
            self.assertEqual((len(clocks), sum(r["rows"] for r in clocks)), (20, 49))
            self.assertEqual(len(list(obs.comparisons(db))), 13)
            fitted = list(obs.clock_stress(db))
            self.assertEqual(len(fitted), 20)
            gt, pt = [r for r in fitted if r["stage"] == "first" and r["tabular_fields"] == "none"]
            self.assertEqual((gt["comparisons"], gt["rank"], gt["arcsec"]), (14, 6, None))
            self.assertEqual((pt["comparisons"], pt["omissions"]), (22, 8))
            self.assertLess(pt["minimum"], 0)
            self.assertGreater(pt["maximum"], 0)

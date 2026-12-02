"""Contact sensitivity and the supplementary source expressions for 1584."""

import csv
import importlib.util
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the geometry needs NumPy")
class EclipseContactTests(unittest.TestCase):
    def test_edges_durations_and_partial_to_total(self):
        import eclipse_contact_times as study

        rows, durations = study.circumstances()
        self.assertEqual(len(rows), 30)
        for group in durations.values():
            self.assertLess(group["zero"]["whole"], group["dated modern"]["whole"])
            self.assertLess(group["dated modern"]["whole"], group["Tycho 3 arcminutes"]["whole"])
        april = durations["1642-04-14"]
        self.assertAlmostEqual(
            april["dated modern"]["whole"] - april["zero"]["whole"], 34.1, delta=0.1
        )
        self.assertAlmostEqual(
            april["dated modern"]["total"] - april["zero"]["total"], 35.5, delta=0.1
        )
        event = [r for r in rows if r["eclipse"] == "1598-02-09"]
        self.assertEqual([r["immersion_from_greatest_s"] == "" for r in event], [True, True, False])
        self.assertAlmostEqual(float(event[-1]["total_s"]), 3050.7, delta=0.2)
        for r in rows:
            self.assertAlmostEqual(
                float(r["end_from_greatest_s"]) - float(r["beginning_from_greatest_s"]),
                float(r["whole_s"]),
                delta=0.02,
            )
        observations = study.reports(durations)
        extra = {
            (r["site_or_observer"], r["interval"]): Fraction(r["measured_seconds_exact"])
            for r in observations
            if r["status"] == "additional reduction"
        }
        self.assertEqual(
            extra,
            {("Hven", "total"): 6120, ("Rostock", "total"): 6008, ("Rostock", "whole"): 13592},
        )
        self.assertEqual(
            sum(r["status"] == "included" and r["eclipse"] == "1642-04-14" for r in observations),
            25,
        )
        for name, new in (("scenarios", rows), ("observations", observations)):
            with (ROOT / "docs/figures" / f"eclipse-contact-{name}.csv").open(
                newline="", encoding="utf-8"
            ) as f:
                saved = list(csv.DictReader(f))
            self.assertEqual(len(saved), len(new))
            for before, after in zip(saved, new, strict=True):
                self.assertEqual(before.keys(), after.keys())
                for key, val in after.items():
                    if val and (key.endswith(("_s", "_arcsec")) or key == "greatest_jd_ut"):
                        self.assertAlmostEqual(
                            float(val),
                            float(before[key]),
                            delta=0.012 if key.endswith("_s") else 1e-7,
                        )
                    else:
                        self.assertEqual(val, before[key])

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "set TYCHONIDES_CATALOG")
    def test_1584_expression_witnesses(self):
        import eclipse_contact_times as study

        url = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            self.assertEqual(sum(map(len, study.supplement(db).values())), 5)

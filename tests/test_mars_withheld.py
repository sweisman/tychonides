"""Whole-campaign separation, source coverage, and numerical reproduction of the Mars refits."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("scipy"), "the Mars refit uses SciPy")
class WithheldMarsTests(unittest.TestCase):
    def test_selection_and_weights(self):
        import mars_withheld as m

        rows, excluded = m.select()
        self.assertEqual(len(rows), 65)
        self.assertEqual(len({r["julian_date"] for r in rows}), 55)
        self.assertEqual(len({r["longitude_id"] for r in rows + excluded}), 149)
        self.assertEqual(len(excluded), 84)
        tenth = [r for r in rows if r["opposition"] == "X"]
        self.assertEqual(len(tenth), 6)
        self.assertEqual(tenth[-1]["julian_date"], "1600-03-06")
        self.assertIn("Gregorian", tenth[-1]["time_basis"])
        self.assertNotIn(m.BEFORE_PARALLAX, {r["longitude_id"] for r in rows})
        sums = Counter()
        for r, w in zip(rows, m.weights(rows), strict=True):
            sums[r["opposition"]] += w
        self.assertEqual(set(sums), set(m.CAMPAIGNS))
        for total in sums.values():
            self.assertAlmostEqual(total, 1)
        dates = {r["julian_date"] for r in rows if r["opposition"] == "III"}
        for d in dates:
            self.assertAlmostEqual(
                sum(w for r, w in zip(rows, m.weights(rows), strict=True) if r["julian_date"] == d),
                1 / len(dates),
            )

    def test_fit_is_independent_of_withheld_longitudes(self):
        import mars_withheld as m

        rows, _ = m.select()
        summary, original = m.fold(rows, "VIII")
        for r in rows:
            if r["opposition"] == "VIII":
                r["observed"] += 1
        changed, predictions = m.fold(rows, "VIII")
        self.assertEqual(
            summary["mean_longitude_shift_arcmin"], changed["mean_longitude_shift_arcmin"]
        )
        self.assertEqual(summary["apogee_shift_arcmin"], changed["apogee_shift_arcmin"])
        self.assertGreater(changed["withheld_refitted_rms_arcmin"], 50)
        for a, b in zip(original, predictions, strict=True):
            self.assertEqual(a["refitted_longitude_deg"], b["refitted_longitude_deg"])
            self.assertAlmostEqual(
                a["refitted_minus_log_arcmin"] - b["refitted_minus_log_arcmin"], 60
            )
        # A second start in the allowed neighborhood finds the same interior solution.
        delta, condition = m.fit([r for r in rows if r["opposition"] != "VIII"], start=(2, -2))
        self.assertLess(condition, 15)
        for estimate, key in zip(
            delta, ("mean_longitude_shift_arcmin", "apogee_shift_arcmin"), strict=True
        ):
            self.assertAlmostEqual(60 * estimate, summary[key], delta=0.002)

    def test_reproduce_outputs_and_reference_studies(self):
        import mars_withheld as m

        with tempfile.TemporaryDirectory() as temp:
            folds, predictions = m.write_tables(Path(temp))
            for part in ("folds", "predictions", "exclusions"):
                filename = f"mars-withheld-{part}.csv"
                with (
                    (m.FIGURES / filename).open(encoding="utf-8") as committed,
                    (Path(temp) / filename).open(encoding="utf-8") as new,
                ):
                    for kept, made in zip(
                        csv.DictReader(committed), csv.DictReader(new), strict=True
                    ):
                        self.assertEqual(kept.keys(), made.keys())
                        for k in kept:
                            if k.endswith(("_arcmin", "_deg")) or k == "jacobian_condition":
                                self.assertAlmostEqual(float(kept[k]), float(made[k]), delta=0.0005)
                            else:
                                self.assertEqual(kept[k], made[k])
        with (m.FIGURES / "longomontanus-mars-rows.csv").open(encoding="utf-8") as f:
            parent = {r["longitude_id"]: r for r in csv.DictReader(f)}
        with (m.FIGURES / "mars-1600.csv").open(encoding="utf-8") as f:
            tenth = {
                r["longitude_id"]: r for r in csv.DictReader(f) if r["scenario"] == "source reading"
            }
        for r in predictions:
            key = r["longitude_id"]
            if r["opposition"] == "X":
                saved = tenth[key]
                self.assertAlmostEqual(r["jd_ut"], float(saved["jd_mid"]), delta=5.1e-7)
                self.assertAlmostEqual(
                    r["de441_minus_log_arcmin"],
                    float(saved["de441_minus_log_mid_arcmin"]),
                    delta=0.00051,
                )
            else:
                saved = parent[key]
                self.assertAlmostEqual(
                    r["printed_minus_log_arcmin"],
                    float(saved["theory_minus_log_arcmin"]),
                    delta=0.0051,
                )
                self.assertAlmostEqual(
                    r["de441_minus_log_arcmin"],
                    float(saved["de441_minus_log_arcmin"]),
                    delta=0.0051,
                )
        self.assertEqual(len(folds), 10)
        self.assertTrue(all(r["jacobian_condition"] < 15 for r in folds))

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released SQLite catalog")
    def test_catalog_selection(self):
        import mars_withheld as m

        url = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        kept, excluded = m.select()
        with closing(sqlite3.connect(url, uri=True)) as db:
            m.verify_catalog(db, kept + excluded)

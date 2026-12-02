"""Check the reconstruction of Ursus's tables, observing method, and Mars wheel."""

import csv
import importlib.util
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the polar triangles use NumPy")
class UrsusTests(unittest.TestCase):
    def test_printed_examples_and_reductions(self):
        import ursus

        v = ursus.inputs()
        synodic, sidereal = ursus.mars_periods(v)
        self.assertEqual(synodic / sidereal, Fraction(83, 73))
        self.assertAlmostEqual(float(synodic), 780.518219, places=6)
        self.assertIsNone(v["hesse_numerals"])
        self.assertEqual(v["hesse_words"] - v["star_end1585"], 375)
        self.assertIsNone(v["venus_night_dec_prose"])
        star_rows = ursus.aldebaran(v)
        self.assertAlmostEqual(float(star_rows[-1]["computed_minus_printed_arcseconds"]), -1.1, 2)
        sine_rows = ursus.sines()
        self.assertEqual(len(sine_rows), 3)
        for r in sine_rows:
            self.assertAlmostEqual(float(r["reconstructed_sine"]), float(r["direct_sine"]), 12)
        mars_rows = ursus.oppositions(synodic)
        self.assertEqual(len(mars_rows), 9)
        self.assertEqual(mars_rows[-1]["end_date_basis"], "month from the mean-longitude column")
        self.assertAlmostEqual(
            mean(float(r["tabulated_interval_days"]) for r in mars_rows), 777.836, 3
        )
        for name, rows in (
            ("sines", sine_rows),
            ("aldebaran", star_rows),
            ("oppositions", mars_rows),
        ):
            with (ROOT / "docs" / "figures" / f"ursus-{name}.csv").open(encoding="utf-8") as f:
                for saved, row in zip(csv.DictReader(f), rows, strict=True):
                    self.assertEqual(saved.keys(), row.keys())
                    for field, cell in row.items():
                        if field.endswith(("_arcseconds", "_sine", "_days")):
                            self.assertAlmostEqual(float(cell), float(saved[field]), delta=1e-8)
                        else:
                            self.assertEqual(str(cell), saved[field])

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released catalog")
    def test_selected_source_quantities(self):
        import ursus

        uri = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri()
        with closing(sqlite3.connect(uri + "?mode=ro", uri=True)) as db:
            self.assertEqual(ursus.inputs(db), ursus.inputs())
            count = db.execute(
                "SELECT count(*) FROM catalogue WHERE source_id='ursus-fundamentum-astronomicum'"
            ).fetchone()[0]
            self.assertEqual(count, 43)

"""Keep the two printed observations and the separately printed excess distinguishable."""

import csv
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))

import san_petronio as study


class SanPetronioTests(unittest.TestCase):
    def test_ten_noons_and_the_two_september_readings(self):
        sessions = study.inputs()
        results = [study.reduce_day(day, fields) for day, fields in sorted(sessions.items())]
        self.assertEqual(len(results), 10)
        self.assertEqual(sum(len(fields) for fields in sessions.values()), 102)
        self.assertEqual(
            [row["prediction_minus_summary_arcsec"] for row in results],
            [-4, -33, -45, -34, 33, 15, 21, 72, -53, 3],
        )
        for row in results:
            self.assertEqual(
                row["prediction_minus_ch8_arcsec"], row["signed_printed_difference_arcsec"]
            )
        self.assertEqual(results[7]["date"], "1656-09-24")
        self.assertEqual(results[7]["prediction_minus_ch8_arcsec"], 32)
        self.assertEqual(results[7]["summary_minus_ch8_arcsec"], -40)
        self.assertAlmostEqual(
            results[7]["longitude_from_printed_declination_minus_ch8_arcsec"], -8.41, places=2
        )
        self.assertEqual(results[0]["printed_center_minus_midpoint_arcsec"], Fraction(-3, 4))
        self.assertEqual(results[2]["declination_from_adopted_center_minus_printed_arcsec"], -540)
        with study.OUTPUT.open(encoding="utf-8", newline="") as stream:
            for saved, result in zip(csv.DictReader(stream), results, strict=True):
                self.assertEqual(saved, {key: str(value) for key, value in result.items()})

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "requires the released database")
    def test_source_rows_in_the_release(self):
        uri = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            self.assertEqual(study.inputs(db), study.inputs())

import csv
import os
import sqlite3
import sys
import unittest
from collections import Counter
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import riccioli_almanacs as almanacs


class RiccioliAlmanacTests(unittest.TestCase):
    def test_table_13_example_uses_the_same_zodiac_column_at_both_epochs(self):
        with almanacs.OUTPUT.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        cells = {(int(r["year"]), r["zodiac_sign"], int(r["degree"])): r for r in rows}
        self.assertEqual(len(rows), 744)
        self.assertEqual(len(cells), 744)
        self.assertEqual(len({r["quantity_id"] for r in rows}), 744)
        self.assertEqual(
            Counter(r["year"] for r in rows if r["inline_marker"]), {"1504": 4, "1736": 4}
        )
        first, last = [int(cells[y, "Taurus", 16]["adopted_signed_seconds"]) for y in (1504, 1736)]
        self.assertEqual((first, last), (-408, -395))
        self.assertEqual(cells[1736, "Gemini", 16]["adopted_signed_seconds"], "-185")
        self.assertEqual(round(almanacs.interpolate(-408, -185, 1650), 2), Fraction(-26766, 100))
        self.assertEqual(cells[1504, "Gemini", 28]["operation"], "S")
        self.assertEqual(cells[1504, "Gemini", 29]["operation"], "A")
        correction = almanacs.interpolate(first, last, 1650)
        self.assertEqual(correction, Fraction(-46379, 116))
        self.assertEqual(round(19200 + correction), 5 * 3600 + 13 * 60 + 20)
        self.assertEqual((19200 + correction) - correction, 19200)
        end = cells[1736, "Sagittarius", 30]
        self.assertEqual(
            (
                end["printed_signed_seconds"],
                end["adopted_signed_seconds"],
                end["reconstructed_seconds"],
            ),
            ("-8", "-42", "-42"),
        )
        self.assertEqual(
            cells[1504, "Scorpio", 13]["adopted_minus_reconstructed_seconds"], "5381/30"
        )

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "requires the released catalog")
    def test_every_output_and_component_matches_the_catalog(self):
        uri = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with (
            closing(sqlite3.connect(uri, uri=True)) as db,
            almanacs.OUTPUT.open(newline="", encoding="utf-8") as stream,
        ):
            self.assertEqual(
                [{k: str(v) for k, v in r.items()} for r in almanacs.study(db)],
                list(csv.DictReader(stream)),
            )

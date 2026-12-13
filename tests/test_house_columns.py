"""Check Origanus's worked proportions and the scope of the different columns."""

import sqlite3
from contextlib import closing
import unittest

from examples import house_columns as h

DB = h.HERE.parent / "downloads" / "tychonides.sqlite"


class Proportions(unittest.TestCase):
    def test_wrap_and_missing_sign(self):
        self.assertEqual(h.arc(21591, 12), 21)
        self.assertEqual(h.arc(12, 21591), -21)
        self.assertIsNone(h.angle("600", "", False))
        self.assertEqual(h.angle("600", "", True), 10)
        self.assertIsNone(h.arc(None, 0))

    def test_one_time_two_ways(self):
        self.assertEqual(h.lookup(246, 77, 242), (59, 76, 76))
        self.assertEqual(h.lookup(246, 77, 239), (58, 74, 75))
        self.assertEqual(h.nearest(15, 2), 8)

    def test_column_layout(self):
        self.assertEqual(len(list(h.columns(299))), 15)
        self.assertEqual(len(list(h.columns(348))), 5)
        self.assertIn((7, "30", "22", 60), h.columns(312))
        self.assertIn((13, "51", "Ascendant", 1), h.columns(345))


@unittest.skipUnless(DB.is_file(), "requires local catalog")
class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            cls.data = h.study(db)

    def test_worked_examples(self):
        self.assertEqual([r["gemini_arcmin"] for r in self.data["example"]], [525, 523])
        self.assertEqual(
            [r["calculated_arcmin"] for r in self.data["proportions"]], [168, 165, 1361]
        )

    def test_inventory(self):
        self.assertEqual(sum(r["entries"] for r in self.data["other"]), 1960)
        self.assertEqual(
            sum(r["entries"] for r in self.data["other"] if r["printed_page"] is None), 785
        )
        self.assertEqual(len(self.data["steps"]), 28800)
        self.assertEqual(sum(r["tested"] for r in self.data["summary"]), 7110)
        self.assertEqual(sum(r["all_60"] for r in self.data["summary"]), 2227)
        self.assertEqual(sum(r["equal_difference"] for r in self.data["summary"]), 1742)
        self.assertEqual(
            sum(r["printed_difference_arcmin"] is not None for r in self.data["steps"]), 1796
        )

    def test_between_latitudes(self):
        tests = [r for r in self.data["latitude"] if not r["with_single_panel"]]
        self.assertEqual(len(tests), 13 * 360)
        self.assertEqual(sum(r["printed_minus_prediction_arcmin"] is not None for r in tests), 4660)
        row = next(
            r for r in tests if r["latitude_arcmin"] == 960 and r["longitude_degrees"] == 189
        )
        self.assertEqual(row["printed_minus_prediction_arcmin"], -10791)
        self.assertEqual(row["revised_minus_prediction_arcmin"], 9)

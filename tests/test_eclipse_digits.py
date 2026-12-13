"""Tests for the two distinct measures of eclipse magnitude."""

import math
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from examples import eclipse_digits as digits

CATALOG = Path(__file__).resolve().parents[1] / "downloads/tychonides.sqlite"


class DiameterTests(unittest.TestCase):
    def test_equal_radii_and_containment(self):
        arc, area = digits.from_width(6, 1)
        self.assertAlmostEqual(arc, 120)
        self.assertAlmostEqual(area, 2 / 3 - math.sqrt(3) / (2 * math.pi))
        self.assertEqual(digits.from_width(9, 0.75), (0, 0.5625))
        self.assertEqual(digits.from_width(12, 3), (360, 1))
        with self.assertRaises(ValueError):
            digits.from_width(12, 0.97)

    def test_chord(self):
        for arc in range(1, 180):
            width = digits.from_arc(arc, 3)
            self.assertAlmostEqual(digits.from_width(width, 3)[0], arc)
        self.assertAlmostEqual(160 * digits.from_arc(60, 3), 168.897, places=3)

    @unittest.skipUnless(CATALOG.exists(), "Local catalog required")
    def test_all_dated_summaries(self):
        with closing(sqlite3.connect(CATALOG.as_uri() + "?mode=ro", uri=True)) as db:
            results = digits.reports(db)
        self.assertEqual(len({r["id"] for r in results}), 14)
        self.assertEqual(len(digits.SOLAR), 9)
        self.assertEqual(results[-1]["date_as_listed"], "1600-06-30")

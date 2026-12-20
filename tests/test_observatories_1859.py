from contextlib import closing, redirect_stdout
from datetime import date
from fractions import Fraction
from io import StringIO
import os
from pathlib import Path
import sqlite3
import unittest

from examples.observatories_1859 import GREENWICH, NAMES, PARIS, compare, overlap, report


class ObservatoryChecks(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the release database")
    def test_published_registers(self):
        uri = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        output = StringIO()
        with closing(sqlite3.connect(uri, uri=True)) as db, redirect_stdout(output):
            report(db)
        lines = output.getvalue().splitlines()
        counts = f"Spica\t{NAMES['Spica']}\t42\t27\t60\t20\tmonths\t5\t6\t7\t8\t11\t12"
        self.assertIn(counts, lines)
        self.assertIn("162 settings, 78 pairs, 18 groups", lines)
        self.assertEqual(
            [line for line in lines if "Main minus Greenwich" in line],
            [
                "1859-03-08 Main minus Greenwich -0.030″",
                "1859-06-16 Main minus Greenwich +0.385″",
            ],
        )
        self.assertIn("Group 96 Table II 102.85″ Table I mean 102.05″", lines)

    def test_different_days_same_month(self):
        days = {
            (site, name, register): {date(1859, 5, day), date(1859, day, 1)}
            for day, (site, name, register) in enumerate(
                [
                    (s, n, r)
                    for s, n in [(GREENWICH, "Spica"), (PARIS, NAMES["Spica"])]
                    for r in ("transit", "circle")
                ],
                1,
            )
        }
        results = {g: (counts, months) for g, p, counts, months in overlap(days)}
        self.assertEqual(results["Spica"], ([2, 2, 2, 2], [5]))
        self.assertEqual(results["Arcturus"], ([0, 0, 0, 0], []))

    def test_mean_does_not_replace_reading(self):
        d = date(1859, 3, 1)
        settings = {"a": (d, Fraction(1), "Left"), "b": (d, Fraction(3), "Right")}
        readings = {"c": (d, Fraction(5), ["a", "b"])}
        groups = {1: (Fraction(7), ["c"])}
        differences, means, singles = compare(settings, readings, groups)
        self.assertEqual((differences, means, singles), ([(d, 3)], [(1, 7, 5)], []))
        with self.assertRaises(ValueError):
            compare(settings, readings, {1: (Fraction(5), ["c", "c"])})
        settings["b"] = (d, Fraction(9), "Left")
        with self.assertRaises(ValueError):
            compare(settings, readings, groups)
        settings["b"] = (date(1859, 3, 2), Fraction(9), "Right")
        with self.assertRaises(ValueError):
            compare(settings, readings, groups)

    def test_older_catalog(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE sources (id TEXT)")
        with self.assertRaisesRegex(ValueError, "catalog lacks"):
            report(db)

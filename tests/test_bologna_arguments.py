"""Keep the observational reductions independent of trial solar longitudes."""

import csv
import sqlite3
from contextlib import closing
import unittest

from examples import bologna_arguments as a

DB = a.b.FIGURES.parents[1] / "downloads" / "tychonides.sqlite"


@unittest.skipUnless(DB.is_file(), "needs local catalog")
class BolognaArguments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            cls.rows, cls.obs = a.study(db)

    def test_observed_longitudes_and_declinations(self):
        one, two = self.obs
        self.assertEqual([r["declination_arcsec"] for r in self.obs], [5700, 5101])
        self.assertEqual(one["implied_declination_arcsec"], two["declination_arcsec"])
        self.assertEqual(one["printed_longitude_arcsec"], two["printed_longitude_arcsec"])
        self.assertAlmostEqual(two["from_declination_arcsec"], 12796.558)

    def test_published_calculation(self):
        with (a.b.FIGURES / "bologna-noons.csv").open(encoding="utf-8", newline="") as src:
            prev = {
                (r["date"], r["form"]): r for r in csv.DictReader(src) if r["group"] == "control"
            }
        checks = [r for r in self.rows if r["trial"] == a.CLOCKS[0]]
        self.assertEqual(len(checks), 20)
        for r in checks:
            old = prev[r["date"], r["form"]]
            self.assertAlmostEqual(
                r["calculated_arcsec"], float(old["prediction_arcsec"]), delta=0.001
            )
            self.assertEqual(r["seconds_from_noon"], int(old["equal_minus_apparent_seconds"]))

    def test_time_and_anomaly_trials(self):
        cases = {
            r["trial"]: r for r in self.rows if r["date"] == a.FOCUS and r["form"] == "circular"
        }
        self.assertEqual(len(cases), 9)
        self.assertEqual(cases["No time adjustment"]["seconds_from_noon"], 0)
        self.assertEqual(cases["Reverse adjustment"]["seconds_from_noon"], -174)
        self.assertAlmostEqual(
            cases["Common year"]["mean_before_clock_arcsec"],
            cases[a.CLOCKS[0]]["mean_before_clock_arcsec"] - 3549,
        )
        self.assertEqual(cases["Lower folded degree"]["signed_equation_arcsec"], 7107)
        self.assertEqual(cases["Upper folded degree"]["signed_equation_arcsec"], 7088)
        self.assertTrue(all(c["calculation_minus_printed_arcsec"] < -70 for c in cases.values()))

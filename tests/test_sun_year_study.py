"""The tables of the Sun's noon altitude through the year regenerate from their inputs."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


class SunYearSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import sun_year_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, excluded = sun_year_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("sun-year-altitudes.csv", sun_year_select.FIELDS, rows),
                ("sun-year-altitudes-excluded.csv", sun_year_select.EXCLUDED_FIELDS, excluded),
            ):
                sun_year_select.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_every_date_of_the_years_on_hven_is_filed_under_its_month(self):
        import sun_year_select

        self.assertEqual(sun_year_select.month(date(1588, 3, 10)), "March")
        self.assertEqual(sun_year_select.month(date(1596, 12, 31)), "December")
        # Tycho left Hven in 1597, and a later altitude belongs to another latitude.
        self.assertIsNone(sun_year_select.month(date(1597, 1, 1)))
        self.assertIsNone(sun_year_select.month(date(1599, 2, 17)))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SunYearStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import sun_year

        with tempfile.TemporaryDirectory() as scratch:
            sun_year.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(produced, sorted(path.name for path in FIGURES.glob("sun-year-*.csv")))
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_an_altitude_belongs_to_the_band_that_holds_it(self):
        import sun_year

        self.assertEqual(sun_year.band(34.6), 30)
        self.assertEqual(sun_year.band(10.0), 10)
        self.assertEqual(sun_year.band(59.99), 55)

    def test_the_lift_a_reading_needs_is_the_true_altitude_less_the_observed(self):
        import sun_year

        # On the equator the Sun's center stands at the colatitude.
        self.assertAlmostEqual(sun_year.needed_lift(34.0, 0.0, 56.0), 0.0)
        self.assertAlmostEqual(sun_year.needed_lift(34.0 + 1 / 60, 0.0, 56.0), -60.0)
        self.assertAlmostEqual(sun_year.needed_lift(34.0, 0.5, 56.0), 1800.0)

    def test_tychos_lift_is_his_parallax_less_his_solar_refraction(self):
        import numpy as np
        import sun_year

        # His table of solar refraction has 5″ at 45° and nothing above it.
        self.assertAlmostEqual(sun_year.tycho_lift(50.0), 180 * np.cos(np.deg2rad(50)), places=6)
        self.assertAlmostEqual(
            sun_year.tycho_lift(45.0), 180 * np.cos(np.deg2rad(45)) - 5, places=6
        )

    def test_the_modern_lift_lowers_the_sun(self):
        import sun_year

        # Refraction of 88″ at 34° outweighs a parallax of 7″.
        self.assertAlmostEqual(sun_year.modern_lift(34.0), -81.0, delta=0.2)

    def test_the_sun_rises_from_the_winter_solstice_to_the_summer_one(self):
        import sun_year

        self.assertEqual(sun_year.half(0.0), "rising")
        self.assertEqual(sun_year.half(280.0), "rising")
        self.assertEqual(sun_year.half(100.0), "falling")
        self.assertEqual(sun_year.half(180.0), "falling")

    def test_the_noon_sun_climbs_fastest_at_the_vernal_equinox(self):
        import sun_year

        # Arcminutes of declination a day at the vernal equinox and the summer solstice of 1588.
        self.assertAlmostEqual(sun_year.daily_change(2301143.97), 23.7, delta=0.3)
        self.assertAlmostEqual(sun_year.daily_change(2301237.9), 0.0, delta=0.6)

    def test_the_error_of_a_median_comes_from_the_spread_about_it(self):
        import sun_year

        # 1.2533 times the robust scatter of 1.4826, over the root of five values.
        self.assertAlmostEqual(sun_year.median_error([1.0, 2.0, 3.0, 4.0, 100.0]), 0.8310, 4)
        self.assertIsNone(sun_year.median_error([2.8]))

    def test_every_cached_instant_is_one_the_study_asks_for(self):
        import sun_year

        self.assertEqual(sorted(sun_year.load_ephemeris()), sun_year.instants())


if __name__ == "__main__":
    unittest.main()

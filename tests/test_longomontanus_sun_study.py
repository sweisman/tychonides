"""Longomontanus's solar theory: its inputs match the catalog and its tables regenerate."""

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


def arcseconds(degrees, minutes=0, seconds=0):
    return degrees * 3600 + minutes * 60 + seconds


class LongomontanusSunSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import longomontanus_sun_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, items = chosen.select(db)
        self.assertEqual(len(rows), 36)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("longomontanus-sun-altitudes.csv", chosen.ROW_FIELDS, rows),
                ("longomontanus-sun-inputs.csv", chosen.ITEM_FIELDS, items),
            ):
                chosen.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_printed_difference_names_its_sign(self):
        import longomontanus_sun_select as chosen

        self.assertEqual(chosen.sign("¾ +"), "+")
        self.assertEqual(chosen.sign("1½ —"), "-")
        self.assertEqual(chosen.sign("(none)"), "")
        self.assertEqual(chosen.sign("[?]"), "")

    def test_a_row_takes_its_place_and_month_from_the_printed_month(self):
        import longomontanus_sun_select as chosen

        self.assertEqual(chosen.MONTHS["Martii"], ("vernal equinox", 3))
        self.assertEqual(chosen.MONTHS["Septembr."], ("autumnal equinox", 9))
        self.assertEqual(chosen.MONTHS["April."], ("middle of Taurus", 4))
        self.assertEqual(chosen.MONTHS["Iulii"], ("middle of Leo", 7))

    def test_a_cell_is_named_by_the_printed_columns_it_stands_in(self):
        import longomontanus_sun_select as chosen

        columns = {"reduced_degrees": 3, "reduced_minutes": 4, "reported_observed_degrees": 5}
        self.assertEqual(chosen.column_kind(columns, [3, 4]), "reduced")
        self.assertEqual(chosen.column_kind(columns, [5, 6]), "observed")
        with self.assertRaises(ValueError):
            chosen.column_kind(columns, [9])


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class LongomontanusSunStudyTests(unittest.TestCase):
    def test_mean_year_comparison_retains_both_printed_precisions(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        _, found = study.equinoxes(theory)
        elements = {row["element"]: row for row in study.elements(theory, found)}
        years = elements["mean year"]
        self.assertEqual(round(float(years["tycho"]) * 86400), 31556925)
        self.assertEqual(round((float(years["longomontanus"]) - float(years["tycho"])) * 86400), 10)
        rounded = elements["tropical year at minute precision (Tycho, p. 12)"]
        self.assertEqual((rounded["tycho"], rounded["unit"]), ("525949", "minute of time"))

    def test_published_tables_regenerate_from_committed_inputs(self):
        import longomontanus_sun as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("longomontanus-sun-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_cached_ephemeris_covers_exactly_the_instants_the_study_uses(self):
        import longomontanus_sun as study

        cached = [row[0] for row in table(EXAMPLES / "longomontanus-sun-ephemeris.csv")[1:]]
        self.assertEqual(cached, study.instants())

    def test_the_epoch_is_noon_on_the_first_of_january_of_the_year_one(self):
        import longomontanus_sun as study

        # His example counts 1,595 whole years, the 60 days of January and February
        # in a leap year, and 10 days of March to noon on March 11, 1596.
        elapsed = study.day_count(date(1596, 3, 11))
        self.assertEqual(elapsed, 1595 * 365 + 398 + 60 + 10)

    def test_a_row_of_his_table_gives_the_daily_motion(self):
        import longomontanus_sun as study

        # A row for 4 Julian years that prints 10° beyond whole circles, with a stated
        # motion near 0.9856° a day, holds 4 circles and 10° in 1,461 days.
        self.assertAlmostEqual(study.tabled_rate(10.0, 4, 0.9856), 1450 / 1461, places=12)
        # A motion printed just short of a circle counts one circle fewer.
        self.assertAlmostEqual(study.tabled_rate(350.0, 4, 0.9856), 1430 / 1461, places=12)

    def test_a_row_far_from_the_sun_of_its_day_enters_no_mean(self):
        import longomontanus_sun as study

        line = dict.fromkeys(study.ROW_FIELDS, "1")
        line["place"] = "middle of Leo"
        far = dict(line, altitude_set_aside="yes", observed_minus_de441_arcmin="90")
        near = dict(line, altitude_set_aside="")
        (place, everything) = study.by_place([near, far])
        self.assertEqual((place["rows"], place["kept"]), (2, 1))
        self.assertEqual(place["observed_minus_de441_arcmin"], "1.00")
        self.assertEqual(everything["place"], "all")

    def test_an_altitude_below_the_equator_gives_no_place_north_of_it(self):
        import longomontanus_sun as study

        row = {"observed_arcsec": "51000"}
        self.assertIsNone(study.repeated(row, 30.0, "middle of Leo", None))
        self.assertIsNotNone(study.repeated(row, 30.0, "autumnal equinox", None))
        self.assertIsNone(study.repeated({"observed_arcsec": ""}, 50.0, "middle of Leo", None))

    def test_the_apogee_he_deduces_for_each_author_is_reproduced(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        # He sets the apogee 95½° from the true equinox at the year 5,554 of the world,
        # and prints 65° 16′ for Hipparchus at 3,810 and 70° 3′ for Ptolemy at 4,099.
        self.assertAlmostEqual(study.apogee_by_rule(theory, 5554), 95.5, places=9)
        self.assertAlmostEqual(study.apogee_by_rule(theory, 3810) * 60, 65 * 60 + 16, delta=2)
        self.assertAlmostEqual(study.apogee_by_rule(theory, 4099) * 60, 70 * 60 + 3, delta=2)

    def test_the_mean_motions_of_his_first_example_are_reproduced(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        longitude, anomaly = theory.mean(study.day_count(date(1596, 3, 11)))
        # He prints 11 signs 28° 59′ 30″ and 8 signs 23° 29′ 18″. The example enters
        # the anomaly of the epoch as 7 signs 0° 30′ 40″ where his table prints 44″.
        self.assertAlmostEqual(longitude * 3600, arcseconds(358, 59, 30), delta=2)
        self.assertAlmostEqual(anomaly * 3600, arcseconds(263, 29, 18) + 4, delta=2)

    def test_the_equation_of_the_sun_is_that_of_an_epicycle_of_one_part_in_28(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        # He finds 2° 2′ 28″ to add at an anomaly of 8 signs 23° 29′ 18″.
        self.assertAlmostEqual(
            theory.center(263 + 29 / 60 + 18 / 3600) * 3600, arcseconds(2, 2, 28), delta=3
        )
        # In the first half of the anomaly the equation is taken away, and at 24° he
        # works out 0° 48′ 20″.
        self.assertAlmostEqual(theory.center(24.0) * 3600, -arcseconds(0, 48, 20), delta=2)

    def test_the_equation_of_the_equinox_follows_his_spherical_triangle(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        # He adds 7′ 38″ for March 11, 1596.
        self.assertAlmostEqual(
            theory.equinox(study.day_count(date(1596, 3, 11))) * 3600, 7 * 60 + 38, delta=5
        )

    def test_the_place_of_his_first_example_is_reproduced(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        # He finds 1° 9′ 36″ of Aries from the true equinox.
        found = theory.longitude(study.day_count(date(1596, 3, 11)))
        self.assertAlmostEqual(found * 3600, arcseconds(1, 9, 36), delta=6)

    def test_the_theory_reaches_a_longitude_at_the_instant_asked_for(self):
        import longomontanus_sun as study

        theory = study.Theory(study.items())
        start = study.day_count(date(1588, 3, 9))
        instant = theory.arrival(0.0, start)
        self.assertLess(abs(instant - start), 3)
        gap = (theory.longitude(instant) + 180) % 360 - 180
        self.assertAlmostEqual(gap * 3600, 0, delta=0.01)

    def test_his_reduction_of_the_worked_altitude_is_reproduced(self):
        import longomontanus_sun as study

        # March 14, 1583: an altitude of 35° 22′ 30″ gives a declination of 1° 18′ 53″
        # and a place of 3° 17⅔′ of Aries.
        declination, longitude = study.reduced(35 + 22 / 60 + 30 / 3600, "vernal equinox")
        self.assertAlmostEqual(declination * 3600, arcseconds(1, 18, 53), delta=3)
        self.assertAlmostEqual(longitude * 3600, arcseconds(3, 17, 40), delta=8)

    def test_a_place_past_a_solstice_is_counted_back_from_the_equinox(self):
        import longomontanus_sun as study

        import numpy as np

        # A declination that puts the Sun 10° from an equinox lies at 170° in autumn
        # and at 350° before the vernal equinox.
        tilt = 23.525
        north = float(np.rad2deg(np.arcsin(np.sin(np.deg2rad(tilt)) * np.sin(np.deg2rad(10)))))
        self.assertAlmostEqual(study.longitude_of(north, "autumnal equinox", tilt), 170.0, places=6)
        self.assertAlmostEqual(study.longitude_of(-north, "vernal equinox", tilt), 350.0, places=6)
        self.assertAlmostEqual(study.longitude_of(north, "middle of Taurus", tilt), 10.0, places=6)

    def test_a_longitude_is_compared_within_its_sign(self):
        import longomontanus_sun as study

        self.assertAlmostEqual(study.in_sign(359.9), 29.9 * 3600, places=6)
        # A printed 29° 54′ 43″ of Pisces stands 6′ 17″ behind a Sun at 0° 1′ of Aries.
        self.assertAlmostEqual(study.gap(arcseconds(29, 54, 43), 1 / 60), -377.0, places=6)

    def test_a_printed_difference_is_set_beside_the_two_columns_it_compares(self):
        import longomontanus_sun as study

        row = {
            "observed_arcsec": "10095",
            "table_arcsec": "10185",
            "difference_arcsec": "90",
            "difference_sign": "-",
        }
        # The table stands 90″ ahead of the observed place and the print gives 1½ —.
        self.assertEqual(study.printed_against_columns(row), (90.0, -90.0, "sign"))
        row["difference_sign"] = "+"
        self.assertEqual(study.printed_against_columns(row), (90.0, 90.0, "agrees"))
        row["difference_arcsec"] = "20"
        self.assertEqual(study.printed_against_columns(row), (90.0, 20.0, "size"))
        row["observed_arcsec"] = ""
        self.assertEqual(study.printed_against_columns(row), (None, 20.0, "no value"))

    def test_the_modern_apogee_and_eccentricity_follow_the_year(self):
        import longomontanus_sun as study

        apogee, eccentricity = study.modern_orbit(1588.0)
        self.assertAlmostEqual(apogee, 95.86, places=1)
        self.assertAlmostEqual(2 * eccentricity, 0.03376, places=4)


if __name__ == "__main__":
    unittest.main()

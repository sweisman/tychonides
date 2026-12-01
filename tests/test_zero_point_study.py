"""The zero point of Tycho's right ascensions: inputs match the catalog and tables regenerate."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))

FILES = ("results", "stars", "circuits", "sun")
TABLES = ("results", "stars", "circuits", "sums", "sun", "investigations", "summary")
THETA_PERSEI = {  # Meeus, Astronomical Algorithms, chapter 21: the place and motion at J2000.
    "ra_degrees": "41.0499417",
    "dec_degrees": "49.2284667",
    "pm_ra_mas_per_year": str(0.03425 * 15000 * np.cos(np.deg2rad(49.2284667))),
    "pm_dec_mas_per_year": "-89.5",
}


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class ZeroPointSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import zero_point_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name in FILES:
                file = f"zero-point-{name}.csv"
                chosen.write(Path(scratch) / file, chosen.FIELDS[name], found[name])
                self.assertEqual(table(Path(scratch) / file), table(EXAMPLES / file), file)

    def test_a_sign_is_read_from_its_name_or_its_symbol(self):
        import zero_point_select as chosen

        self.assertEqual(chosen.sign_of("9° 33′ 19″ of Aries [♈]"), 0)
        self.assertEqual(chosen.sign_of("Capricorn 29° 7′ 26″ [♑]"), 9)
        self.assertEqual(chosen.sign_of("14° 17′ 2″ ♒"), 10)
        self.assertEqual(chosen.sign_of("24° 50′ 28″ in Pisces [♓]"), 11)
        self.assertEqual(chosen.sign_of("7° 47′ 10″ of Libra ♎"), 6)
        self.assertIsNone(chosen.sign_of("18° 51′ 22″"))
        # Two signs offered for one place settle neither.
        self.assertIsNone(chosen.sign_of("13° 9′ 19″ ⟦♍/♏⟧"))

    def test_an_unsettled_sign_is_the_one_that_gives_the_printed_right_ascension(self):
        import zero_point_select as chosen

        self.assertEqual(chosen.sign_from_ascension(18.8561, 349.763), 11)
        self.assertEqual(chosen.sign_from_ascension(13.1553, 220.685), 7)
        self.assertEqual(chosen.sign_from_ascension(9.5553, 8.78), 0)
        # A right ascension that no sign gives within half a degree settles nothing.
        self.assertIsNone(chosen.sign_from_ascension(13.1553, 200.0))

    def test_a_clock_counts_from_noon_after_noon_and_from_midnight_before_it(self):
        import zero_point_select as chosen

        self.assertAlmostEqual(chosen.hours("after_noon", 8700), 12 + 2 + 25 / 60)
        self.assertAlmostEqual(chosen.hours("morning", 27120), 7 + 32 / 60)
        self.assertAlmostEqual(chosen.hours("before_noon", 24900), 6 + 55 / 60)
        self.assertAlmostEqual(chosen.hours("after_midnight", 19800), 5.5)

    def test_the_selected_rows_are_those_the_book_prints(self):
        results = records(EXAMPLES / "zero-point-results.csv")
        self.assertEqual(len(results), 15)
        self.assertEqual([row["investigation"] for row in results], [str(n) for n in range(1, 16)])
        self.assertEqual(results[0]["expression"], "26° 0′ 44″")
        self.assertEqual(results[12]["expression"], "26° 0′ 4″")
        stars = {row["hip"]: row for row in records(EXAMPLES / "zero-point-stars.csv")}
        self.assertEqual(len(stars), 9)
        self.assertEqual(stars["9884"]["right_ascension_arcseconds_exact"], "93630")
        self.assertEqual(stars["65474"]["declination_arcseconds_exact"], "-32180")
        self.assertEqual(stars["79593"]["declination_arcseconds_exact"], "-9195")
        circuits = records(EXAMPLES / "zero-point-circuits.csv")
        self.assertEqual(
            {
                circuit: sum(row["circuit"] == circuit for row in circuits)
                for circuit in ("four", "six", "eight")
            },
            {"four": 4, "six": 6, "eight": 8},
        )
        sun = records(EXAMPLES / "zero-point-sun.csv")
        self.assertEqual(len(sun), 27)
        counts = [sum(row["investigation"] == str(n) for row in sun) for n in range(1, 16)]
        self.assertEqual(counts, [1, 1, 1] + [2] * 12)
        for row in sun:
            self.assertTrue(0 <= float(row["tycho_longitude_degrees"]) < 360)
            self.assertIn(row["sign_from"], ("the text", "the printed right ascension"))


class ZeroPointGeometryTests(unittest.TestCase):
    def test_an_angle_at_the_pole_follows_from_three_sides(self):
        import zero_point as study

        # Tycho's first triangle: 68° 31½′, 74° 23¾′, and 35° 32⅛′ give 37° 3¼′.
        angle = study.polar_angle(21 + 28.5 / 60, 15 + 36.25 / 60, 35 + 32.125 / 60)
        self.assertAlmostEqual(angle, 37 + 3.25 / 60, delta=10 / 3600)
        # Two stars on the equator are apart by their difference of right ascension.
        self.assertAlmostEqual(study.polar_angle(0.0, 0.0, 40.0), 40.0, places=9)

    def test_a_mean_place_of_date_is_precessed_from_j2000(self):
        import zero_point as study

        # Meeus, example 21.b: theta Persei at 2028 November 13.19.
        ascension, declination = study.mean_place(THETA_PERSEI, 2462088.69)
        self.assertAlmostEqual(ascension, 41.547214, delta=1 / 3600)
        self.assertAlmostEqual(declination, 49.348483, delta=1 / 3600)

    def test_an_apparent_right_ascension_adds_nutation_and_aberration(self):
        import zero_point as study

        # Meeus, example 23.a: the star is then seen at 2h 46m 14.390s.
        seen = study.apparent_ascension(THETA_PERSEI, 2462088.69)
        self.assertAlmostEqual(seen, 41.559958, delta=2 / 3600)
        self.assertGreater(seen - study.mean_place(THETA_PERSEI, 2462088.69)[0], 40 / 3600)

    def test_a_right_ascension_follows_from_longitude_latitude_and_obliquity(self):
        import zero_point as study

        self.assertAlmostEqual(study.ascension(90.0, 0.0, 23.5), 90.0, places=9)
        # Tycho's Sun of p. 165: 18° 51′ 22″ of Pisces gives 349° 45′ 47″ within a quarter minute.
        self.assertAlmostEqual(
            study.ascension(348.8561, 0.0, study.TYCHO_OBLIQUITY),
            349 + 45 / 60 + 47 / 3600,
            delta=15 / 3600,
        )

    def test_an_instant_is_apparent_time_at_uraniborg(self):
        import mars_model as mm
        import zero_point as study
        from datetime import date
        from solar_theory import equation_of_time

        day, hours = date(1582, 3, 20), 14 + 25 / 60
        mean = mm.jd_ut(day, hours)
        self.assertAlmostEqual(
            study.instant("1582-03-20", hours), mean - equation_of_time(mean), places=9
        )


class ZeroPointStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import zero_point as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in TABLES:
                file = f"zero-point-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_the_modern_differences_of_a_circuit_close_the_circle(self):
        sums = {row["circuit"]: row for row in records(FIGURES / "zero-point-sums.csv")}
        self.assertEqual(set(sums), {"four", "six", "eight"})
        for row in sums.values():
            self.assertAlmostEqual(float(row["modern_sum_degrees"]), 360.0, places=6)
        # The book sums the eight differences to 359° 59′ 56″.
        self.assertAlmostEqual(
            float(sums["eight"]["printed_sum_degrees"]), 360 - 4 / 3600, places=6
        )

    def test_every_day_observation_is_accounted_for(self):
        import zero_point as study

        rows = records(EXAMPLES / "zero-point-sun.csv")
        lines = records(FIGURES / "zero-point-sun.csv")
        self.assertEqual([line["id"] for line in lines], [row["id"] for row in rows])
        for line in lines:
            gap = float(line["longitude_minus_de441_arcsec"])
            self.assertEqual(line["status"] == "kept", abs(gap) <= study.GATE_ARCSEC)

    def test_an_investigation_takes_the_mean_of_its_day_observations(self):
        import zero_point as study

        def line(investigation, gap, status="kept"):
            return {
                "investigation": investigation,
                "status": status,
                "ascension_minus_de441_arcsec": str(gap),
                "longitude_minus_de441_arcsec": str(gap),
            }

        lines = [
            line("1", 30.0),
            line("4", 10.0),
            line("4", 50.0),
            line("5", 20.0),
            line("5", 9000.0, "set aside"),
        ]
        found = study.by_investigation(lines)
        self.assertEqual(found["1"], 30.0)
        self.assertEqual(found["4"], 30.0)
        # An investigation that has lost one of its two days is not averaged.
        self.assertNotIn("5", found)


if __name__ == "__main__":
    unittest.main()

"""The stars on the meridian: inputs match the catalog and tables regenerate."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))

PLACES = {  # Hipparcos number: right ascension and declination at J2000, to a tenth of a degree.
    65474: (201.3, -11.2),
    49669: (152.1, 12.0),
    21421: (69.0, 16.5),
    37826: (116.3, 28.0),
    69673: (213.9, 19.2),
    80763: (247.4, -26.4),
    24608: (79.2, 46.0),
    106278: (322.9, -5.6),
    25336: (81.3, 6.3),
    74785: (229.3, -9.4),
    677: (2.1, 29.1),
    57632: (177.3, 14.6),
    63608: (195.5, 11.0),
    9884: (31.8, 23.5),
    31681: (99.4, 16.4),
    14576: (47.0, 41.0),
    107315: (326.0, 9.9),
    102098: (310.4, 45.3),
    97649: (297.7, 8.9),
    91262: (279.2, 38.8),
    100453: (305.6, 40.3),
    24436: (78.6, -8.2),
    27989: (88.8, 7.4),
    11767: (37.9, 89.3),
    15863: (51.1, 49.9),
}


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class MeridianStarsSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import meridian_stars_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, excluded = chosen.select(db)
            items = chosen.printed(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("meridian-stars-altitudes.csv", chosen.ROW_FIELDS, rows),
                ("meridian-stars-excluded.csv", chosen.EXCLUDED_FIELDS, excluded),
                ("meridian-stars-inputs.csv", chosen.ITEM_FIELDS, items),
            ):
                chosen.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_star_is_known_by_the_catalogs_name_or_by_a_heading_that_names_it_in_full(self):
        import meridian_stars_select as chosen

        self.assertEqual(chosen.star("Spica", "Meridian altitude of Spica"), 65474)
        self.assertEqual(chosen.star("eye of Taurus", "Meridian altitude of the eye of ♉"), 21421)
        self.assertEqual(chosen.star("Aldebaran", "Meridian altitude of Aldebaran"), 21421)
        self.assertEqual(
            chosen.star("fixed star", "Meridian altitude of the northern scale-pan of ♎"), 74785
        )
        self.assertEqual(chosen.star("fixed star", "Altitude of Capella in the meridian"), 24608)
        self.assertEqual(
            chosen.star(
                "fixed star", "Meridian altitude of the left shoulder of Orion, by the sextant"
            ),
            25336,
        )
        self.assertEqual(chosen.star("fixed star", "Of the pole star, maximum altitude"), 11767)
        self.assertIsNone(chosen.star("fixed star", "Meridian altitude of the bright"))
        self.assertIsNone(chosen.star("fixed star", "Meridian altitude of the heel of the foot"))
        self.assertIsNone(chosen.star("Praesepe", "Meridian altitude of Praesepe ♋"))
        # Sirius, Procyon, and Castor move in orbits that a present-day proper motion does not hold.
        self.assertIsNone(chosen.star("Canis Major", "Meridian altitude of Canis Major"))
        self.assertIsNone(chosen.star("Canis Minor", "Meridian altitude of Canis Minor"))
        self.assertIsNone(
            chosen.star("upper head of Gemini", "Meridian altitude of the upper head")
        )

    def test_a_heading_says_which_crossing_of_the_meridian_it_is(self):
        import meridian_stars_select as chosen

        self.assertEqual(chosen.culmination("Meridian altitude of Spica"), "upper")
        self.assertEqual(chosen.culmination("Of the pole star, maximum"), "upper")
        self.assertEqual(chosen.culmination("Of the pole star, minimum"), "lower")
        self.assertEqual(
            chosen.culmination("Minimum meridian altitude of the tail of the Swan"), "lower"
        )

    def test_a_heading_is_of_the_meridian_or_of_a_greatest_or_least_altitude(self):
        import meridian_stars_select as chosen

        self.assertTrue(chosen.on_meridian("Meridian altitude of Spica"))
        self.assertTrue(chosen.on_meridian("Altitude of the same by the quadrant in the meridian"))
        self.assertTrue(chosen.on_meridian("Of the pole star, maximum altitude"))
        self.assertFalse(chosen.on_meridian("Altitude of Spica"))
        self.assertFalse(chosen.on_meridian("Altitude of cor ♏ about the meridian"))

    def test_a_heading_that_names_another_star_is_not_the_catalogs_star(self):
        import meridian_stars_select as chosen

        self.assertIsNone(
            chosen.star("eye of Taurus", "Meridian altitude of the northern eye of ♉")
        )
        self.assertIsNone(
            chosen.star(
                "Vulture",
                "Meridian altitude of the lowest of the three in the Vulture in a straight line",
            )
        )
        self.assertEqual(chosen.star("Vulture", "Meridian altitude of the Vulture"), 97649)

    def test_a_heading_that_times_one_star_by_another_is_told_apart(self):
        import meridian_stars_select as chosen

        self.assertTrue(
            chosen.timed(
                "The eye of ♉, east, 23° 59′, the right shoulder of Perseus, meridian altitude"
            )
        )
        self.assertTrue(chosen.timed("Spica ♍, west, 33° 36′, meridian altitude of the bright"))
        self.assertFalse(
            chosen.timed(
                "Meridian altitude of Spica ♍, with the Moon shining; by the steel instrument"
            )
        )

    def test_a_heading_names_its_instrument_in_full_or_in_short(self):
        import meridian_stars_select as chosen

        for heading, name in (
            ("Meridian altitude of Spica ♍ by the steel", "steel instrument"),
            ("Meridian altitude of Arcturus by the revolving", "revolving quadrant"),
            ("The head of Andromeda Meridian altitude by the quadrant", "quadrant"),
            (
                "Meridian altitude of the eye of ♉ by the Tychonic quadrant, with both pinnules",
                "Tychonic quadrant",
            ),
            ("Meridian altitude of the left shoulder of Orion, by the sextant", "sextant"),
            (
                "Meridian altitude of the eye of ♉, by the steel instrument; by the revolving quadrant",
                "revolving quadrant",
            ),
            (
                "Meridian altitude of Spica ♍; by the steel instrument and the revolving quadrant",
                "steel instrument and revolving quadrant",
            ),
            ("Meridian altitude of Spica ♍", ""),
        ):
            self.assertEqual(chosen.tool(heading), name, heading)

    def test_printed_items_are_tychos_statement_about_spica(self):
        items = {row["item"]: row for row in records(EXAMPLES / "meridian-stars-inputs.csv")}
        self.assertEqual(set(items), {"spica_altitude", "pole_altitude", "spica_declination"})
        for name, expression, exact in (
            ("spica_altitude", "25° 8′ 55″", "90535"),
            ("pole_altitude", "55° 54′ 45″", "201285"),
            ("spica_declination", "8° 56′ 20″", "32180"),
        ):
            self.assertEqual(items[name]["expression"], expression)
            self.assertEqual(items[name]["arcseconds_exact"], exact)
            self.assertEqual(items[name]["printed_page"], "218")

    def test_every_row_has_a_date_a_star_and_a_crossing(self):
        rows = records(EXAMPLES / "meridian-stars-altitudes.csv")
        self.assertEqual(len(rows), 178)
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        for row in rows:
            self.assertLessEqual(date.fromisoformat(row["julian_date"]).year, 1596)
            self.assertIn(int(row["hip"]), PLACES)
            self.assertIn(row["culmination"], {"upper", "lower"})
            self.assertIn(row["role"], {"recorded_reading", "repeated_reading"})

    def test_frombork_and_armillary_readings_have_their_own_source_roles(self):
        chosen = {r["id"] for r in records(EXAMPLES / "meridian-stars-altitudes.csv")}
        review = records(EXAMPLES / "meridian-stars-reviewed.csv")
        (quoted,) = [r for r in review if r["site"] == "Frombork"]
        self.assertEqual(
            (quoted["quoted_year"], quoted["date"], quoted["log_date"], quoted["quoted_observer"]),
            ("1525", "", "1586-11-08", "Nicolaus Copernicus"),
        )
        self.assertNotIn(quoted["id"], chosen)
        armillary = [
            r for r in review if r["previously_selected"] == "yes" and r["kind"] == "declination"
        ]
        self.assertEqual(len(armillary), 7)
        self.assertTrue(chosen.isdisjoint(r["id"] for r in armillary))

    def test_modern_places_are_those_of_the_named_stars(self):
        import meridian_stars_select as chosen

        stars = {int(row["hip"]): row for row in records(EXAMPLES / "meridian-stars-catalog.csv")}
        self.assertEqual(set(stars), set(chosen.HIPPARCOS.values()))
        self.assertEqual(set(stars), set(PLACES))
        for hip, (ascension, declination) in PLACES.items():
            self.assertAlmostEqual(float(stars[hip]["ra_degrees"]), ascension, delta=0.1, msg=hip)
            self.assertAlmostEqual(
                float(stars[hip]["dec_degrees"]), declination, delta=0.1, msg=hip
            )


class MeridianStarsGeometryTests(unittest.TestCase):
    def test_nutation_follows_the_worked_example(self):
        import meridian_stars as study

        # Meeus, Astronomical Algorithms, example 22.a: 1987 April 10, 0h TD.
        longitude, obliquity = study.nutation(2446895.5)
        self.assertAlmostEqual(longitude, -3.788, delta=0.5)
        self.assertAlmostEqual(obliquity, 9.443, delta=0.1)

    def test_the_declination_of_date_follows_the_worked_example(self):
        import meridian_stars as study

        # Meeus, examples 21.b and 23.a: theta Persei on 2028 November 13.19 TD.
        star = {
            "ra_degrees": str((2 + 44 / 60 + 11.986 / 3600) * 15),
            "dec_degrees": str(49 + 13 / 60 + 42.48 / 3600),
            "pm_ra_mas_per_year": str(0.03425 * 15 * 1000 * np.cos(np.deg2rad(49.2285))),
            "pm_dec_mas_per_year": "-89.5",
        }
        found = study.declination(star, 2462088.69)
        self.assertAlmostEqual(found, 49 + 21 / 60 + 7.45 / 3600, delta=0.5 / 3600)

    def test_a_star_crosses_the_meridian_south_or_north_of_the_zenith_or_below_the_pole(self):
        import meridian_stars as study

        latitude = np.rad2deg(study.LATITUDE)
        self.assertEqual(study.crossing(-10.0, "upper"), ("south", 90 - latitude - 10.0))
        north = study.crossing(87.0, "upper")
        self.assertEqual(north[0], "north")
        self.assertAlmostEqual(north[1], 90 + latitude - 87.0)
        below = study.crossing(87.0, "lower")
        self.assertEqual(below[0], "below the pole")
        self.assertAlmostEqual(below[1], latitude + 87.0 - 90)

    def test_an_altitude_gives_a_latitude_with_the_stars_declination(self):
        import meridian_stars as study

        latitude = np.rad2deg(study.LATITUDE)
        for declination, culmination in ((-10.0, "upper"), (87.0, "upper"), (87.0, "lower")):
            side, true = study.crossing(declination, culmination)
            seen, _ = study.refracted(true)
            self.assertAlmostEqual(study.latitude_from(seen, declination, side), latitude, places=6)
            # A reading one arcminute high moves the latitude a minute, south or north.
            shift = study.latitude_from(seen + 1 / 60, declination, side) - latitude
            self.assertAlmostEqual(abs(shift) * 60, 1.0, delta=0.01)
            self.assertEqual(shift < 0, side == "south")

    def test_a_latitude_can_be_found_with_tychos_table_of_the_stars_refraction(self):
        import meridian_stars as study

        # His table for the fixed stars ends at 20°, so a reading above it stands as it is.
        self.assertEqual(study.tycho_refraction(20.0), 0.0)
        self.assertEqual(study.tycho_refraction(58.8), 0.0)
        self.assertEqual(study.tycho_refraction(5.0), 600.0)
        found = study.latitude_from(58.8, 87.1, "north", study.tycho_refraction)
        self.assertAlmostEqual(found, 58.8 - 90 + 87.1)
        low = study.latitude_from(5.0, -29.0, "south", study.tycho_refraction)
        self.assertAlmostEqual(low, 90 - 29.0 - (5.0 - 600 / 3600))

    def test_two_crossings_of_a_star_give_the_latitude_without_its_declination(self):
        import meridian_stars as study

        # Above the pole a star stands at the latitude plus its polar distance, below it at the
        # latitude less that distance. Only the change of the distance between the dates is needed.
        latitude, upper_distance, lower_distance = 55.9, 2.90, 2.91
        found = study.pair_latitude(
            latitude + upper_distance,
            latitude - lower_distance,
            90 - upper_distance,
            90 - lower_distance,
            lambda altitude: 0.0,
        )
        self.assertAlmostEqual(found, latitude)
        lifted = study.pair_latitude(
            latitude + upper_distance + 36 / 3600,
            latitude - lower_distance + 44 / 3600,
            90 - upper_distance,
            90 - lower_distance,
            lambda altitude: 36.0 if altitude > 56 else 44.0,
        )
        self.assertAlmostEqual(lifted, latitude)


class MeridianStarsStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import meridian_stars as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in ("rows", "summary", "stars", "sun", "shifts", "spica", "latitude", "low"):
                file = f"meridian-stars-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_every_selected_row_is_accounted_for(self):
        import meridian_stars as study

        rows = records(EXAMPLES / "meridian-stars-altitudes.csv")
        lines = records(FIGURES / "meridian-stars-rows.csv")
        self.assertEqual([line["id"] for line in lines], [row["id"] for row in rows])
        self.assertTrue(all(line["status"] == "kept" for line in lines))
        # A changed altitude alters the difference without changing its source selection.
        shifted = dict(rows[0], altitude_arcseconds_exact="180000")
        (result,) = study.row_records([shifted])
        self.assertGreater(abs(float(result["log_minus_modern_arcsec"])), 600)
        self.assertEqual(result["status"], "kept")

    def test_summary_counts_rows_stars_and_dates(self):
        import meridian_stars as study

        lines = [
            {
                "status": "kept",
                "hip": "65474",
                "julian_date": "1586-03-01",
                "log_minus_modern_arcsec": "-20.0",
            },
            {
                "status": "kept",
                "hip": "65474",
                "julian_date": "1586-03-02",
                "log_minus_modern_arcsec": "10.0",
            },
            {
                "status": "kept",
                "hip": "49669",
                "julian_date": "1586-03-02",
                "log_minus_modern_arcsec": "40.0",
            },
            {
                "status": "set aside",
                "hip": "49669",
                "julian_date": "1586-03-03",
                "log_minus_modern_arcsec": "9000.0",
            },
        ]
        found = study.measure("every kept row", lines)
        self.assertEqual((found["rows"], found["stars"], found["dates"]), (3, 2, 2))
        self.assertEqual(found["median_arcsec"], "10.0")
        self.assertEqual(found["mean_arcsec"], "10.0")
        self.assertEqual(found["within_30_arcsec"], 2)
        self.assertEqual(found["within_60_arcsec"], 3)
        # The mean over the stars weighs each star once: Spica at -5 and the heart of Leo at 40.
        self.assertEqual(found["mean_of_stars_arcsec"], "17.5")
        # A star on a night counts once in the error: three nights at -20, 10, and 40.
        self.assertEqual(found["nights"], 3)
        self.assertEqual(found["error_arcsec"], "17.3")

    def test_readings_of_a_star_on_one_night_are_one_value(self):
        import meridian_stars as study

        lines = [
            {
                "status": "kept",
                "hip": "1",
                "julian_date": "1589-01-07",
                "log_minus_modern_arcsec": "-30.0",
            },
            {
                "status": "kept",
                "hip": "1",
                "julian_date": "1589-01-07",
                "log_minus_modern_arcsec": "-20.0",
            },
            {
                "status": "kept",
                "hip": "2",
                "julian_date": "1589-01-07",
                "log_minus_modern_arcsec": "4.0",
            },
            {
                "status": "set aside",
                "hip": "2",
                "julian_date": "1589-01-07",
                "log_minus_modern_arcsec": "900.0",
            },
        ]
        self.assertEqual(
            study.nights(lines), {("1", "1589-01-07"): -25.0, ("2", "1589-01-07"): 4.0}
        )
        # The summary of a set is of its nights: -25 and 4, not the three rows.
        found = study.measure("two nights", lines)
        self.assertEqual((found["rows"], found["nights"]), (3, 2))
        self.assertEqual(found["mean_arcsec"], "-10.5")
        self.assertEqual(found["median_arcsec"], "-10.5")
        self.assertEqual(found["within_30_arcsec"], 2)

    def test_the_summary_sets_the_named_instruments_apart_by_year(self):
        import meridian_stars as study

        def line(day, tool, gap):
            return {
                "status": "kept",
                "hip": "65474",
                "julian_date": day,
                "side": "south",
                "instrument": tool,
                "altitude_degrees": "25.1",
                "log_minus_modern_arcsec": str(gap),
                "latitude_seconds": "40.0",
            }

        lines = [
            line("1589-02-12", "steel instrument", -20.0),
            line("1590-01-05", "steel instrument", 2.0),
            line("1590-01-05", "revolving quadrant", -18.0),
            line("1590-01-06", "", -5.0),
        ]
        found = {row["set"]: row for row in study.summary_rows(lines)}
        self.assertEqual(found["by the steel instrument"]["nights"], 2)
        self.assertEqual(found["by the steel instrument, 1590"]["mean_arcsec"], "2.0")
        self.assertEqual(found["by the revolving quadrant, 1590"]["mean_arcsec"], "-18.0")
        self.assertNotIn("by the revolving quadrant, 1589", found)
        self.assertEqual(found["instrument not named"]["rows"], 1)

    def test_stars_and_the_sun_are_set_side_by_side_by_altitude_and_year(self):
        import meridian_stars as study

        def line(hip, day, altitude, gap, side="south"):
            return {
                "status": "kept",
                "hip": hip,
                "julian_date": day,
                "side": side,
                "altitude_degrees": str(altitude),
                "log_minus_modern_arcsec": str(gap),
            }

        lines = [
            line("1", "1588-02-01", 30.0, -40.0),
            line("1", "1588-02-02", 30.0, -20.0),
            line("2", "1588-02-02", 50.0, -10.0),
            line("1", "1589-02-01", 30.0, -10.0),
            line("2", "1589-02-01", 50.0, 10.0),
            line("3", "1589-02-01", 53.0, -500.0, side="below the pole"),
        ]
        days = [
            {
                "julian_date": "1588-06-01",
                "altitude_degrees": "52.0",
                "log_minus_de441_arcsec": "-30.0",
            },
            {
                "julian_date": "1588-11-01",
                "altitude_degrees": "30.0",
                "log_minus_de441_arcsec": "-50.0",
            },
            {
                "julian_date": "1589-06-01",
                "altitude_degrees": "52.0",
                "log_minus_de441_arcsec": "0.0",
            },
            {
                "julian_date": "1589-11-01",
                "altitude_degrees": "30.0",
                "log_minus_de441_arcsec": "-10.0",
            },
        ]
        found = {row["set"]: row for row in study.sun_rows(lines, days)}
        middle = found["25° to 45°"]
        self.assertEqual((middle["star_nights"], middle["sun_days"]), (3, 2))
        self.assertEqual(
            (middle["star_median_arcsec"], middle["sun_median_arcsec"]), ("-20.0", "-30.0")
        )
        high = found["45° to 60°"]
        self.assertEqual((high["star_nights"], high["sun_days"]), (2, 2))
        self.assertEqual((high["star_median_arcsec"], high["sun_median_arcsec"]), ("0.0", "-15.0"))
        self.assertEqual(found["1588"]["star_median_arcsec"], "-20.0")
        self.assertEqual(found["1589"]["sun_median_arcsec"], "-5.0")
        self.assertNotIn("above 60°", found)

        shifts = study.shift_rows(lines, days)
        self.assertEqual(len(shifts), 1)
        shift = shifts[0]
        self.assertEqual((shift["years"], shift["stars_shared"]), ("1588 to 1589", 2))
        # Star 1 moves from -30 to -10 and star 2 from -10 to 10; the Sun from -40 to -5.
        self.assertEqual(shift["star_shift_arcsec"], "20.0")
        self.assertEqual(shift["sun_shift_arcsec"], "35.0")

    def test_tychos_declination_of_spica_differs_from_the_modern_one_by_three_stated_parts(self):
        rows = {row["quantity"]: row for row in records(FIGURES / "meridian-stars-spica.csv")}

        def gap(name):
            return float(rows[name]["tycho_minus_modern_arcsec"])

        # A declination is the altitude, less the refraction, less the height of the equator.
        parts = (
            gap("meridian altitude of Spica") + gap("pole altitude") - gap("refraction taken off")
        )
        self.assertAlmostEqual(gap("declination of Spica"), parts, delta=0.2)
        self.assertEqual(rows["refraction taken off"]["tycho_arcsec"], "0.0")
        self.assertEqual(rows["declination of Spica"]["tycho_arcsec"], "-32180.0")
        self.assertEqual(rows["meridian altitude of Spica"]["tycho_arcsec"], "90535.0")
        logged = [
            float(line["altitude_degrees"]) * 3600
            for line in records(FIGURES / "meridian-stars-rows.csv")
            if line["status"] == "kept"
            and line["hip"] == "65474"
            and line["julian_date"] < "1586-03"
        ]
        self.assertEqual(int(rows["meridian altitude of Spica"]["log_rows"]), len(logged))
        self.assertAlmostEqual(
            float(rows["meridian altitude of Spica"]["log_arcsec"]), np.mean(logged), delta=0.1
        )

    def test_rows_below_twenty_degrees_show_a_refraction(self):
        import meridian_stars as study

        low = records(FIGURES / "meridian-stars-low.csv")
        self.assertGreater(len(low), 3)
        for row in low:
            altitude = float(row["altitude_degrees"])
            self.assertLess(altitude, 20)
            self.assertAlmostEqual(
                float(row["tycho_table_arcsec"]), study.tycho_refraction(altitude), delta=0.1
            )
            self.assertAlmostEqual(
                float(row["shown_refraction_arcsec"]) - float(row["modern_refraction_arcsec"]),
                float(row["log_minus_modern_arcsec"]),
                delta=0.2,
            )


if __name__ == "__main__":
    unittest.main()

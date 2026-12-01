"""Distances between fixed stars: inputs match the catalog and tables regenerate."""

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
    21421: (69.0, 16.5),
    9884: (31.8, 23.5),
    65474: (201.3, -11.2),
    49669: (152.1, 12.0),
    31681: (99.4, 16.4),
    69673: (213.9, 19.2),
    57632: (177.3, 14.6),
    37826: (116.3, 28.0),
    25336: (81.3, 6.3),
    27989: (88.8, 7.4),
    80763: (247.4, -26.4),
    74785: (229.3, -9.4),
    97649: (297.7, 8.9),
    107315: (326.0, 9.9),
    15863: (51.1, 49.9),
    14576: (47.0, 41.0),
    25428: (81.6, 28.6),
    26451: (84.4, 21.1),
    86032: (263.7, 12.6),
    14135: (45.6, 4.1),
    113963: (346.2, 15.2),
    30343: (95.7, 22.5),
    79593: (243.6, -3.7),
    106278: (322.9, -5.6),
}


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def direction(azimuth, altitude):
    azimuth, altitude = np.deg2rad(azimuth), np.deg2rad(altitude)
    return np.array(
        [np.cos(altitude) * np.cos(azimuth), np.cos(altitude) * np.sin(azimuth), np.sin(altitude)]
    )


class StarDistancesSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import star_distances_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, printed, excluded = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("star-distances-readings.csv", chosen.ROW_FIELDS, rows),
                ("star-distances-printed.csv", chosen.PRINTED_FIELDS, printed),
                ("star-distances-excluded.csv", chosen.EXCLUDED_FIELDS, excluded),
            ):
                chosen.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_star_is_known_by_the_catalogs_name(self):
        import star_distances_select as chosen

        self.assertEqual(chosen.star("Aldebaran"), 21421)
        self.assertEqual(chosen.star("eye of Taurus"), 21421)
        self.assertEqual(chosen.star("bright star of Aries"), 9884)
        self.assertEqual(chosen.star("lower foot of Erichthonius"), 25428)
        self.assertEqual(chosen.star("northern horn of Taurus"), 25428)
        self.assertEqual(chosen.star("first star in wing of Pegasus"), 113963)
        self.assertEqual(chosen.star("heel of foot of Gemini"), 30343)
        self.assertEqual(chosen.star("northern star of left hand of Ophiuchus"), 79593)
        self.assertIsNone(chosen.star("small star of Draco near ecliptic pole"))
        self.assertIsNone(chosen.star("fixed star"))
        self.assertIsNone(chosen.star("one head of Gemini"))
        self.assertIsNone(chosen.star("Canis Minor"))
        self.assertIsNone(chosen.star("Mars"))
        self.assertIsNone(chosen.star(None))

    def test_a_date_falls_before_on_or_after_hven(self):
        import star_distances_select as chosen

        self.assertEqual(chosen.period(date(1570, 3, 3)), "before Hven")
        self.assertEqual(chosen.period(date(1587, 8, 18)), "Hven")
        self.assertEqual(chosen.period(date(1596, 3, 14)), "Hven")
        self.assertEqual(chosen.period(date(1597, 10, 21)), "after Hven")

    def test_every_row_has_two_stars_a_date_and_a_role(self):
        import star_distances_select as chosen

        rows = records(EXAMPLES / "star-distances-readings.csv")
        self.assertGreater(len(rows), 50)
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        for row in rows:
            self.assertIn(int(row["first_hip"]), PLACES)
            self.assertIn(int(row["second_hip"]), PLACES)
            self.assertLess(int(row["first_hip"]), int(row["second_hip"]))
            self.assertIn(row["role"], chosen.ROLES)
            self.assertEqual(row["period"], chosen.period(date.fromisoformat(row["julian_date"])))

    def test_a_body_that_moves_is_not_a_fixed_star(self):
        import star_distances_select as chosen

        for name in ("Mars", "Moon", "eastern limb of the Moon", "comet", "new star", None, ""):
            self.assertFalse(chosen.fixed(name), name)
        for name in ("Aldebaran", "fixed star", "heart of Leo", "Canis Minor"):
            self.assertTrue(chosen.fixed(name), name)

    def test_drawing_targets_and_directly_named_standards_keep_their_source_roles(self):
        excluded = {r["id"]: r for r in records(EXAMPLES / "star-distances-excluded.csv")}
        campaign = records(EXAMPLES / "star-distances-campaign.csv")
        self.assertEqual(len(campaign), 126)
        for reading in campaign:
            row = excluded[reading["id"]]
            self.assertIn(row["role"], {"recorded_reading", "repeated_reading"})
            self.assertEqual(row["reason"], "star not on the list")

        rows = records(EXAMPLES / "star-distances-readings.csv")
        january = {r["id"]: r for r in rows if r["julian_date"] == "1587-01-14"}
        standards = [
            r for r in records(EXAMPLES / "star-distances-standard.csv") if r["day"] == "1587-01-14"
        ]
        self.assertEqual(set(january), {r["id"] for r in standards if r["role"] == "calibration"})
        for standard in standards:
            if standard["role"] == "calibration":
                self.assertEqual(
                    january[standard["id"]]["separation_arcseconds_exact"], standard["arcseconds"]
                )
            else:
                self.assertEqual(excluded[standard["id"]]["role"], "adopted_value")

    def test_every_printed_row_has_two_stars_and_a_page_of_the_book(self):
        import star_distances_select as chosen

        rows = records(EXAMPLES / "star-distances-printed.csv")
        self.assertGreater(len(rows), 30)
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        for row in rows:
            self.assertIn(int(row["first_hip"]), PLACES)
            self.assertIn(int(row["second_hip"]), PLACES)
            self.assertLess(int(row["first_hip"]), int(row["second_hip"]))
            self.assertTrue(chosen.PAGES[0] <= int(row["printed_page"]) <= chosen.PAGES[1])

    def test_modern_places_are_those_of_the_named_stars(self):
        import star_distances_select as chosen

        stars = {int(row["hip"]): row for row in records(EXAMPLES / "star-distances-catalog.csv")}
        self.assertEqual(set(stars), set(chosen.NAMES.values()))
        self.assertEqual(set(stars), set(PLACES))
        for hip, (ascension, declination) in PLACES.items():
            self.assertAlmostEqual(float(stars[hip]["ra_degrees"]), ascension, delta=0.1, msg=hip)
            self.assertAlmostEqual(
                float(stars[hip]["dec_degrees"]), declination, delta=0.1, msg=hip
            )


class StarDistancesGeometryTests(unittest.TestCase):
    def test_a_modern_separation_is_the_angle_between_the_two_places(self):
        import star_distances as study

        stars = study.stars()
        first, second = stars["9884"], stars["21421"]
        ascensions = np.deg2rad([float(first["ra_degrees"]), float(second["ra_degrees"])])
        declinations = np.deg2rad([float(first["dec_degrees"]), float(second["dec_degrees"])])
        cosine = np.sin(declinations[0]) * np.sin(declinations[1]) + np.cos(
            declinations[0]
        ) * np.cos(declinations[1]) * np.cos(ascensions[1] - ascensions[0])
        expected = float(np.rad2deg(np.arccos(cosine)))
        # At J2000 with no proper motion to add; aberration moves the pair by at most a few seconds.
        self.assertAlmostEqual(
            study.separation("9884", "21421", 2451545.0), expected, delta=15 / 3600
        )
        # Four centuries of proper motion change this distance by less than two minutes of arc.
        then = study.separation("9884", "21421", 2300000.0)
        self.assertLess(abs(then - expected), 2 / 60)
        self.assertGreater(abs(then - expected), 5 / 3600)

    def test_refraction_shortens_a_distance_by_what_the_two_altitudes_fix(self):
        import star_distances as study

        for first_height, second_height, distance in (
            (50.0, 50.0, 35.0),
            (30.0, 60.0, 40.0),
            (25.0, 40.0, 54.0),
        ):
            cosine = (
                np.cos(np.deg2rad(distance))
                - np.sin(np.deg2rad(first_height)) * np.sin(np.deg2rad(second_height))
            ) / (np.cos(np.deg2rad(first_height)) * np.cos(np.deg2rad(second_height)))
            apart = float(np.rad2deg(np.arccos(cosine)))
            lifted = [
                height + study.K / 3600 / np.tan(np.deg2rad(height))
                for height in (first_height, second_height)
            ]
            seen = direction(0.0, lifted[0]) @ direction(apart, lifted[1])
            shortened = (distance - float(np.rad2deg(np.arccos(seen)))) * 3600
            self.assertAlmostEqual(
                study.contraction(first_height, second_height, distance), shortened, delta=0.5
            )

    def test_the_least_refraction_is_that_of_two_stars_at_one_altitude(self):
        import star_distances as study

        least = study.least_refraction(35.5)
        self.assertAlmostEqual(least, 2 * study.K * np.tan(np.deg2rad(35.5 / 2)), places=6)
        for height in (30.0, 50.0, 70.0):
            self.assertAlmostEqual(study.contraction(height, height, 35.5), least, places=6)
        self.assertGreater(study.contraction(30.0, 55.0, 35.5), least + 10)

    def test_the_refraction_at_forty_five_degrees_sets_the_scale(self):
        import star_distances as study
        from refraction_tables import bennett

        self.assertAlmostEqual(study.K, float(bennett(45.0)))
        self.assertAlmostEqual(study.K, 59.7, delta=0.5)


class StarDistancesStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import star_distances as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in ("rows", "printed", "summary", "pairs"):
                file = f"star-distances-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_every_selected_row_is_accounted_for(self):
        import star_distances as study

        rows = records(EXAMPLES / "star-distances-readings.csv")
        lines = records(FIGURES / "star-distances-rows.csv")
        self.assertEqual([line["id"] for line in lines], [row["id"] for row in rows])
        for line in lines:
            gap = float(line["minus_modern_arcsec"])
            self.assertEqual(line["status"] == "kept", abs(gap) <= study.GATE_ARCSEC)
            self.assertAlmostEqual(
                float(line["after_least_refraction_arcsec"]),
                gap + float(line["least_refraction_arcsec"]),
                delta=0.15,
            )

    def test_a_pair_on_one_night_is_one_value(self):
        import star_distances as study

        def line(pair, day, gap, least, status="kept"):
            return {
                "status": status,
                "pair": pair,
                "julian_date": day,
                "minus_modern_arcsec": str(gap),
                "least_refraction_arcsec": str(least),
                "after_least_refraction_arcsec": str(gap + least),
            }

        lines = [
            line("a", "1587-08-18", -10.0, 38.0),
            line("a", "1587-08-18", -30.0, 38.0),
            line("a", "1591-02-18", 0.0, 38.0),
            line("b", "1587-03-10", -100.0, 60.0),
            line("b", "1587-03-11", 9000.0, 60.0, status="set aside"),
        ]
        found = study.measure("all", lines)
        self.assertEqual((found["readings"], found["nights"], found["pairs"]), (4, 3, 2))
        # The nights stand at -20, 0, and -100 from the modern distance.
        self.assertEqual(found["median_arcsec"], "-20.0")
        self.assertEqual(found["mean_arcsec"], "-40.0")
        # After the least refraction they stand at 18, 38, and -40.
        self.assertEqual(found["median_after_least_arcsec"], "18.0")
        self.assertEqual(found["longer_than_least"], 2)
        # Counted by pair, pair a stands at -10 and pair b at -100.
        paired = study.measure("all", lines, by_night=False)
        self.assertEqual((paired["readings"], paired["nights"], paired["pairs"]), (4, "", 2))
        self.assertEqual(paired["mean_arcsec"], "-55.0")

    def test_every_printed_row_is_in_one_printed_line(self):
        import star_distances as study

        rows = records(EXAMPLES / "star-distances-printed.csv")
        lines = records(FIGURES / "star-distances-printed.csv")
        self.assertEqual(sum(int(line["catalog_rows"]) for line in lines), len(rows))
        self.assertEqual(
            len({(line["pair"], line["printed_arcsec"]) for line in lines}), len(lines)
        )
        for line in lines:
            gap = float(line["minus_modern_arcsec"])
            self.assertEqual(line["status"] == "kept", abs(gap) <= study.GATE_ARCSEC)
            self.assertLessEqual(float(line["aberration_low_arcsec"]), 0.0)
            self.assertGreaterEqual(float(line["aberration_high_arcsec"]), 0.0)

    def test_an_angle_is_written_in_degrees_minutes_and_seconds(self):
        import star_distances as study

        self.assertEqual(study.dms(35 * 3600 + 32 * 60 + 10), "35° 32′ 10″")
        self.assertEqual(study.dms(97 * 3600 + 50 * 60), "97° 50′ 0″")
        self.assertEqual(study.dms(35 * 3600 + 32 * 60 + 7.5), "35° 32′ 7.5″")
        self.assertEqual(study.dms(54 * 3600 + 59.96), "54° 1′ 0″")


if __name__ == "__main__":
    unittest.main()

"""The new star of 1572: inputs match the catalog and tables regenerate."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))

FILES = ("distances", "series", "stars", "places", "altitudes", "table")
TABLES = ("distances", "series", "stars", "places", "altitudes", "table", "summary")
J2000 = 2451545.0


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def star(ascension, declination):
    return {
        "ra_degrees": str(ascension),
        "dec_degrees": str(declination),
        "pm_ra_mas_per_year": "0",
        "pm_dec_mas_per_year": "0",
    }


class NewStarSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import new_star_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name in FILES:
                file = f"new-star-{name}.csv"
                chosen.write(Path(scratch) / file, chosen.FIELDS[name], found[name])
                self.assertEqual(table(Path(scratch) / file), table(EXAMPLES / file), file)

    def test_a_star_is_known_by_the_name_the_catalog_gives_it(self):
        import new_star_select as chosen

        self.assertEqual(chosen.key_of("Cassiopeia plate star 12"), "12")
        self.assertEqual(chosen.key_of("bend of Cassiopeia"), "4")
        self.assertEqual(chosen.key_of("topmost star of the Chair"), "12")
        self.assertEqual(chosen.key_of("Schedir"), "2")
        self.assertEqual(chosen.key_of("pole star"), "pole star")
        self.assertEqual(chosen.key_of("Pole Star"), "pole star")
        # The zenith and the pole of the sky are not stars.
        self.assertIsNone(chosen.key_of("zenith"))
        self.assertIsNone(chosen.key_of("celestial pole"))

    def test_the_nine_distances_stand_in_the_order_of_the_table(self):
        rows = records(EXAMPLES / "new-star-distances.csv")
        self.assertEqual(
            [row["star"] for row in rows],
            ["1", "2", "3", "4", "5", "6", "7", "11", "12", "pole star"],
        )
        self.assertEqual(rows[0]["expression"], "10° 22′")
        self.assertEqual(rows[8]["distance_arcseconds_exact"], "19140")
        self.assertEqual(rows[9]["distance_arcseconds_exact"], "90840")
        self.assertEqual(rows[9]["printed_page"], "344")
        self.assertIn("416", rows[9]["repeat_pages"].split())
        # Each of the nine is printed again later in the book.
        self.assertTrue(all(int(row["repeats"]) >= 1 for row in rows[:9]))

    def test_every_other_series_has_the_rows_its_rule_gives(self):
        rows = records(EXAMPLES / "new-star-series.csv")
        self.assertEqual(
            Counter(row["series"] for row in rows),
            {
                "Tycho, booklet of 1573": 3,
                "Tycho, log of May 10, 1573, larger figure": 3,
                "Tycho, log of May 10, 1573, smaller figure": 3,
                "Tycho, log of August 14, 1573": 1,
                "Hagecius, first version": 6,
                "Hagecius, revised": 4,
                "Gemma, first paper": 4,
                "Gemma, later account": 9,
                "Muñoz": 4,
                "Digges": 6,
            },
        )
        # No row of another observer repeats Tycho's own figure under another name.
        own = {
            row["star"]: row["distance_arcseconds_exact"]
            for row in records(EXAMPLES / "new-star-distances.csv")
        }
        digges = [row for row in rows if row["series"] == "Digges"]
        self.assertTrue(all(row["distance_arcseconds_exact"] != own[row["star"]] for row in digges))

    def test_places_altitudes_and_table_are_complete(self):
        self.assertEqual(len(records(EXAMPLES / "new-star-stars.csv")), 9)
        places = records(EXAMPLES / "new-star-places.csv")
        self.assertEqual(
            Counter(row["kind"] for row in places),
            {"determination": 6, "adopted": 1, "table input": 1},
        )
        self.assertEqual({row["sign"] for row in places if row["kind"] != "table input"}, {"1"})
        heights = records(EXAMPLES / "new-star-altitudes.csv")
        self.assertEqual(
            Counter(row["kind"] for row in heights),
            {"upper": 4, "lower": 5, "adopted upper": 1, "adopted lower": 1, "pole": 1},
        )
        rows = records(EXAMPLES / "new-star-table.csv")
        self.assertEqual(
            [row["star"] for row in rows],
            ["celestial pole", "pole star", "11", "4", "12", "3", "2", "1"],
        )
        self.assertEqual(rows[5]["moon_below_arcseconds_exact"], str(6 * 3600 + 60 + 38))


class NewStarGeometryTests(unittest.TestCase):
    def test_a_distance_between_two_stars_is_the_angle_between_them(self):
        import new_star as study

        # Meeus, Astronomical Algorithms, example 17.a: Arcturus and Spica, 32.7930 degrees.
        arcturus, spica = star(213.9154, 19.1825), star(201.2983, -11.1614)
        self.assertAlmostEqual(study.separation(arcturus, spica, J2000), 32.7930, delta=0.005)
        self.assertAlmostEqual(study.separation(spica, spica, J2000), 0.0, delta=1e-6)

    def test_a_place_is_carried_to_the_ecliptic_of_its_date(self):
        import new_star as study

        # Meeus, example 13.a: Pollux, longitude 113.215630 and latitude 6.684170 at J2000.
        longitude, latitude = study.ecliptic(star(116.328942, 28.026183), J2000)
        self.assertAlmostEqual(longitude, 113.215630, delta=2e-5)
        self.assertAlmostEqual(latitude, 6.684170, delta=2e-5)

    def test_a_place_is_recovered_from_its_distances_to_known_stars(self):
        import mars_parallax_1587 as base
        import new_star as study

        known = [
            base.unit(np.deg2rad(ascension), np.deg2rad(declination))
            for ascension, declination in ((2.0, 59.0), (10.0, 56.5), (14.0, 60.7), (21.0, 60.2))
        ]
        target = base.unit(np.deg2rad(6.3), np.deg2rad(64.1))
        distances = [float(np.rad2deg(np.arccos(target @ direction))) for direction in known]
        start = base.unit(np.deg2rad(7.5), np.deg2rad(63.6))
        found, residuals, excess = study.fit(distances, known, start)
        self.assertLess(float(np.rad2deg(np.arccos(np.clip(found @ target, -1, 1)))) * 3600, 0.01)
        self.assertLess(max(abs(value) for value in residuals), 0.01)
        self.assertEqual(excess, 0.0)

    def test_a_common_excess_of_the_distances_is_recovered_with_the_place(self):
        import mars_parallax_1587 as base
        import new_star as study

        known = [
            base.unit(np.deg2rad(ascension), np.deg2rad(declination))
            for ascension, declination in (
                (2.0, 59.0),
                (10.0, 56.5),
                (14.0, 60.7),
                (21.0, 60.2),
                (37.0, 67.4),
                (38.0, 89.3),
            )
        ]
        target = base.unit(np.deg2rad(6.3), np.deg2rad(64.1))
        distances = [float(np.rad2deg(np.arccos(target @ direction))) + 0.03 for direction in known]
        start = base.unit(np.deg2rad(7.5), np.deg2rad(63.6))
        found, residuals, excess = study.fit(distances, known, start, common=True)
        self.assertLess(float(np.rad2deg(np.arccos(np.clip(found @ target, -1, 1)))) * 3600, 0.01)
        self.assertAlmostEqual(excess, 108.0, delta=0.01)
        self.assertLess(max(abs(value) for value in residuals), 0.01)

    def test_a_parallax_follows_from_a_distance_in_radii_of_the_earth(self):
        import new_star as study

        # Tycho's own figure for 52 radii at the star's lowest altitude of 27° 45′: 58′ 31″.
        self.assertAlmostEqual(study.parallax(52, 90 - 27.75) * 3600, 3511, delta=1.0)
        self.assertAlmostEqual(study.parallax(1e9, 60.0), 0.0, delta=1e-6)

    def test_a_third_side_follows_from_two_sides_and_the_angle_between_them(self):
        import new_star as study

        self.assertAlmostEqual(study.side(90, 90, 60), 60.0, places=9)
        self.assertAlmostEqual(study.side(30, 50, 0), 20.0, places=6)
        self.assertAlmostEqual(study.side(30, 50, 180), 80.0, places=6)

    def test_a_parallax_is_recovered_from_the_two_culminations(self):
        import new_star as study

        pole, polar, sought = 48.35, 28.22, 0.4  # Degrees; the parallax is at the horizon.
        upper, lower = pole + polar, pole - polar
        seen_upper = upper - sought * np.cos(np.deg2rad(upper))
        seen_lower = lower - sought * np.cos(np.deg2rad(lower))
        found = study.horizontal_parallax(seen_upper - polar, seen_lower + polar, upper, lower)
        self.assertAlmostEqual(found, sought, delta=0.002)


class NewStarTableTests(unittest.TestCase):
    def test_tables_regenerate(self):
        import new_star as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in TABLES:
                file = f"new-star-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_every_distance_stands_beside_the_modern_one_and_tychos_own(self):
        rows = records(FIGURES / "new-star-distances.csv")
        self.assertEqual(len(rows), 10 + 43)
        own = {row["star"]: row for row in rows if row["series"] == "Tycho, Progymnasmata"}
        self.assertEqual(len(own), 10)
        for row in rows:
            gap = float(row["distance_arcsec"]) - float(row["modern_arcsec"])
            self.assertAlmostEqual(gap, float(row["minus_modern_arcsec"]), delta=0.06)
            if row["star"] in own and row["series"] != "Tycho, Progymnasmata":
                against = float(row["distance_arcsec"]) - float(own[row["star"]]["distance_arcsec"])
                self.assertAlmostEqual(against, float(row["minus_tycho_arcsec"]), delta=0.06)

    def test_the_fitted_place_gives_the_nine_distances_better_than_any_other(self):
        places = {row["place"]: row for row in records(FIGURES / "new-star-places.csv")}
        fitted = places["from the nine distances and modern star places"]
        rows = [
            row
            for row in records(FIGURES / "new-star-distances.csv")
            if row["series"] == "Tycho, Progymnasmata" and row["star"] != "pole star"
        ]
        about_remnant = np.sqrt(np.mean([float(row["minus_modern_arcsec"]) ** 2 for row in rows]))
        about_fit = np.sqrt(np.mean([float(row["minus_fitted_arcsec"]) ** 2 for row in rows]))
        self.assertLessEqual(about_fit, about_remnant + 0.05)
        self.assertAlmostEqual(about_fit, float(fitted["rms_of_distances_arcsec"]), delta=0.06)

    def test_the_parallax_of_the_altitudes_is_the_gap_between_the_two_pole_altitudes(self):
        rows = records(FIGURES / "new-star-altitudes.csv")
        summary = {
            row["quantity"]: row["value"] for row in records(FIGURES / "new-star-summary.csv")
        }
        upper = [row for row in rows if row["kind"] == "upper"]
        lower = [row for row in rows if row["kind"] == "lower"]
        self.assertEqual((len(upper), len(lower)), (4, 5))
        gap = np.mean([float(row["pole_altitude_arcsec"]) for row in upper]) - np.mean(
            [float(row["pole_altitude_arcsec"]) for row in lower]
        )
        lever = np.mean(
            [np.cos(np.deg2rad(float(row["altitude_degrees"]))) for row in lower]
        ) - np.mean([np.cos(np.deg2rad(float(row["altitude_degrees"]))) for row in upper])
        self.assertAlmostEqual(
            gap / lever, float(summary["horizontal parallax from the altitudes"]), delta=0.6
        )

    def test_the_printed_table_is_set_beside_its_recomputation(self):
        rows = records(FIGURES / "new-star-table.csv")
        self.assertEqual(len(rows), 8 * 4)
        for row in rows:
            gap = float(row["printed_arcsec"]) - float(row["recomputed_arcsec"])
            self.assertAlmostEqual(gap, float(row["printed_minus_recomputed_arcsec"]), delta=0.06)


if __name__ == "__main__":
    unittest.main()

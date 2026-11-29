"""The solstice-altitude tables regenerate from their committed inputs."""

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


class SolsticeSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import solstice_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, excluded = solstice_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("solstice-altitudes.csv", solstice_select.FIELDS, rows),
                ("solstice-altitudes-excluded.csv", solstice_select.EXCLUDED_FIELDS, excluded),
            ):
                solstice_select.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_only_a_label_that_names_the_meridian_is_taken(self):
        import solstice_select

        self.assertTrue(solstice_select.meridian("Meridian altitude of ⊙"))
        self.assertTrue(
            solstice_select.meridian("the meridian altitude of the Sun was; by the mural quadrant")
        )
        self.assertFalse(solstice_select.meridian("Altitude of the Sun; by the steel instrument"))
        self.assertFalse(solstice_select.meridian(""))

    def test_the_instrument_is_the_last_one_a_label_names(self):
        import solstice_select

        label = "Meridian altitude of the Sun by the steel instrument; by the revolving quadrant"
        self.assertEqual(solstice_select.instrument(label), "revolving quadrant")
        self.assertEqual(
            solstice_select.instrument("Meridian altitude, by the revolving azimuthal quadrant"),
            "revolving azimuthal quadrant",
        )
        self.assertEqual(solstice_select.instrument("Meridian altitude of ⊙"), "")

    def test_the_window_holds_ten_days_on_either_side_of_each_solstice(self):
        import solstice_select

        self.assertEqual(solstice_select.season(date(1590, 6, 2)), "summer")
        self.assertEqual(solstice_select.season(date(1590, 6, 22)), "summer")
        self.assertEqual(solstice_select.season(date(1590, 12, 22)), "winter")
        self.assertIsNone(solstice_select.season(date(1590, 6, 1)))
        self.assertIsNone(solstice_select.season(date(1590, 12, 23)))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SolsticeStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import solstice_altitudes

        with tempfile.TemporaryDirectory() as scratch:
            solstice_altitudes.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("solstice-altitudes-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_cached_ephemeris_covers_exactly_the_days_the_study_uses(self):
        import solstice_altitudes

        cached = [row[0] for row in table(EXAMPLES / "solstice-ephemeris.csv")[1:]]
        self.assertEqual(cached, solstice_altitudes.instants())

    def test_a_day_takes_the_median_of_its_readings(self):
        import solstice_altitudes

        readings = [
            {"julian_date": "1588-12-05", "season": "winter", "value_exact": value}
            for value in ("38960", "38990", "39370")
        ]
        (day,) = solstice_altitudes.days(readings)
        # One reading 6′ from the other two does not move the day's value.
        self.assertAlmostEqual(day["altitude"], 38990 / 3600, places=12)
        self.assertEqual(day["readings"], 3)

    def test_the_reduction_to_the_solstice_recovers_the_obliquity(self):
        import numpy as np
        import solstice_altitudes

        for longitude in (80.0, 97.5, 262.0, 279.0):
            declination = np.rad2deg(
                np.arcsin(np.sin(np.deg2rad(23.5)) * np.sin(np.deg2rad(longitude)))
            )
            self.assertAlmostEqual(
                solstice_altitudes.obliquity(declination, longitude), 23.5, places=9
            )

    def test_what_is_seen_reduces_back_to_the_true_altitude(self):
        import solstice_altitudes

        corrections = solstice_altitudes.Corrections(solstice_altitudes.air(), 180.0, 55.9)
        for true in (10.6, 57.6):
            seen = solstice_altitudes.seen(true, corrections)
            self.assertAlmostEqual(corrections.declination(seen), true - (90 - 55.9), places=9)

    def test_the_two_solstices_recover_a_known_parallax(self):
        import numpy as np
        import solstice_altitudes

        # A Sun with an obliquity of 23.5° and a horizontal parallax of 100″, seen from a pole
        # altitude of 55.9° through standard air on four days of each season.
        truth = solstice_altitudes.Corrections(solstice_altitudes.air(), 100.0, 55.9)
        rows, ephemeris = [], {}
        for index, longitude in enumerate((82.0, 88.0, 91.0, 99.0, 262.0, 268.0, 271.0, 279.0)):
            declination = np.rad2deg(
                np.arcsin(np.sin(np.deg2rad(23.5)) * np.sin(np.deg2rad(longitude)))
            )
            rows.append(
                {
                    "jd": str(index),
                    "season": "summer" if longitude < 180 else "winter",
                    "altitude": solstice_altitudes.seen(90 - 55.9 + declination, truth),
                }
            )
            ephemeris[str(index)] = (longitude, 0.0, declination)
        found = solstice_altitudes.solve_parallax(rows, ephemeris, solstice_altitudes.air(), 55.9)
        self.assertAlmostEqual(found["parallax"], 100.0, places=4)
        self.assertAlmostEqual(found["obliquity"], 23.5, places=7)


if __name__ == "__main__":
    unittest.main()

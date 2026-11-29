"""The tables of the solar theory rebuilt from logged noon altitudes regenerate from their inputs."""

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


class SunSeasonsSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import sun_seasons_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows, excluded = sun_seasons_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, found in (
                ("sun-seasons-altitudes.csv", sun_seasons_select.FIELDS, rows),
                (
                    "sun-seasons-altitudes-excluded.csv",
                    sun_seasons_select.EXCLUDED_FIELDS,
                    excluded,
                ),
            ):
                sun_seasons_select.write(Path(scratch) / name, fields, found)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_date_belongs_to_the_place_whose_window_holds_it(self):
        import sun_seasons_select

        self.assertEqual(sun_seasons_select.place(date(1588, 3, 10)), "vernal equinox")
        self.assertEqual(sun_seasons_select.place(date(1588, 4, 30)), "15 Taurus")
        self.assertEqual(sun_seasons_select.place(date(1588, 8, 7)), "15 Leo")
        self.assertEqual(sun_seasons_select.place(date(1588, 9, 3)), "autumnal equinox")
        self.assertIsNone(sun_seasons_select.place(date(1588, 6, 12)))
        self.assertIsNone(sun_seasons_select.place(date(1588, 3, 21)))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SunSeasonsStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import sun_seasons

        with tempfile.TemporaryDirectory() as scratch:
            sun_seasons.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("sun-seasons-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_a_declination_gives_the_longitude_on_the_side_of_its_place(self):
        import numpy as np
        import sun_seasons

        obliquity = 23.5
        octant = float(np.rad2deg(np.arcsin(np.sin(np.deg2rad(obliquity)) * np.sin(np.pi / 4))))
        found = sun_seasons.longitude_from_declination
        self.assertAlmostEqual(found(octant, obliquity, "15 Taurus"), 45.0)
        self.assertAlmostEqual(found(octant, obliquity, "15 Leo"), 135.0)
        self.assertAlmostEqual(found(0.0, obliquity, "autumnal equinox"), 180.0)
        # South of the equator the Sun is before the vernal equinox and past the autumnal one.
        self.assertLess(found(-1.0, obliquity, "vernal equinox"), 0.0)
        self.assertGreater(found(-1.0, obliquity, "autumnal equinox"), 180.0)

    def test_a_sun_that_is_ahead_arrives_early(self):
        import sun_seasons

        # Half a degree ahead at one degree a day is twelve hours early.
        self.assertAlmostEqual(sun_seasons.lag_hours(45.5, 45.0, 1.0), -12.0)
        self.assertAlmostEqual(sun_seasons.lag_hours(0.25, 359.75, 1.0), -12.0)

    def test_one_stray_day_does_not_move_the_arrival_of_a_window(self):
        import sun_seasons

        self.assertAlmostEqual(sun_seasons.arrival([2.8, 2.9, -20.8]), 2.8)
        # The scatter is 1.4826 times the median distance from the median.
        self.assertAlmostEqual(sun_seasons.scatter([1.0, 2.0, 3.0, 4.0, 100.0]), 1.4826)
        self.assertIsNone(sun_seasons.scatter([2.8]))

    def test_the_obliquity_of_date_matches_the_cached_sun_at_mid_season(self):
        import numpy as np
        import sun_seasons

        checked = 0
        for jd, (longitude, declination) in sun_seasons.load_ephemeris().items():
            if abs(np.sin(np.deg2rad(longitude))) < 0.6:
                continue
            ratio = np.sin(np.deg2rad(declination)) / np.sin(np.deg2rad(longitude))
            found = float(np.rad2deg(np.arcsin(ratio)))
            self.assertAlmostEqual(found, sun_seasons.true_obliquity(float(jd)), delta=2 / 3600)
            checked += 1
        self.assertGreater(checked, 100)

    def test_the_daily_motion_of_the_sun_is_about_a_degree(self):
        import sun_seasons

        # The Sun is slowest in early July and fastest in early January.
        self.assertAlmostEqual(sun_seasons.daily_motion(2301950.0), 0.9856, delta=0.035)

    def test_every_cached_instant_is_one_the_study_asks_for(self):
        import sun_seasons

        self.assertEqual(sorted(sun_seasons.load_ephemeris()), sun_seasons.instants())


if __name__ == "__main__":
    unittest.main()

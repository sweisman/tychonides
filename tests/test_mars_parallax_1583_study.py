"""The 1582-83 Mars parallax tables regenerate from their committed inputs."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from collections import defaultdict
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


def records(name):
    with (EXAMPLES / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class MarsParallax1583SelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import mars_parallax_1583_select as selection

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            selected, excluded, altitudes = selection.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, rows in (
                ("mars-parallax-1583-readings.csv", selection.FIELDS, selected),
                ("mars-parallax-1583-excluded.csv", selection.EXCLUDED_FIELDS, excluded),
                ("mars-parallax-1583-altitudes.csv", selection.ALTITUDE_FIELDS, altitudes),
            ):
                selection.write(Path(scratch) / name, fields, rows)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_a_morning_entry_belongs_to_the_night_before(self):
        import mars_parallax_1583_select as selection

        night, start, basis = selection.origin(date(1582, 11, 26), "morning", "11470", 175)
        self.assertEqual((night, start), (date(1582, 11, 25), "midnight"))
        self.assertTrue(basis)
        night, start, _ = selection.origin(date(1583, 1, 17), "after_midnight", "14400", 243)
        self.assertEqual((night, start), (date(1583, 1, 16), "midnight"))
        night, start, _ = selection.origin(date(1582, 11, 25), "evening", "30420", 175)
        self.assertEqual((night, start), (date(1582, 11, 25), "noon"))

    def test_a_morning_clock_past_twelve_counts_from_the_noon_before(self):
        import mars_parallax_1583_select as selection

        clock = str(12 * 3600 + 23 * 60)
        night, start, _ = selection.origin(date(1583, 2, 9), "morning", clock, 248)
        self.assertEqual((night, start), (date(1583, 2, 8), "noon"))

    def test_an_unmarked_entry_takes_its_origin_from_the_words_of_the_page(self):
        import mars_parallax_1583_select as selection

        self.assertEqual(selection.origin(date(1582, 12, 17), "", "24380", 176), (None, "", ""))
        night, start, basis = selection.origin(date(1583, 1, 17), "", str(3 * 3600), 244)
        self.assertEqual((night, start), (date(1583, 1, 17), "midnight"))
        self.assertIn("west", basis)
        past_twelve = str(12 * 3600 + 360)
        self.assertEqual(selection.origin(date(1583, 1, 17), "", past_twelve, 244)[1], "noon")

    def test_the_same_hour_of_one_date_is_told_apart_by_its_page(self):
        import mars_parallax_1583_select as selection

        # January 17 has clocks between 5 and 6 in the evening on p. 243 and, in the run
        # toward the west, before dawn on p. 244.
        clock = str(5 * 3600 + 180)
        self.assertEqual(selection.origin(date(1583, 1, 17), "", clock, 243)[1], "noon")
        self.assertEqual(selection.origin(date(1583, 1, 17), "", clock, 244)[1], "midnight")

    def test_a_session_ends_after_two_hours_without_a_reading(self):
        import mars_parallax_1583_select as selection

        self.assertEqual(
            selection.sessions([7.5, 8.0, 8.33, 10.5, 11.0, 16.0]),
            ["first", "first", "first", "second", "second", "third"],
        )
        self.assertEqual(selection.sessions([10.0, 5.0, 6.9]), ["second", "first", "first"])

    def test_every_selected_star_is_measured_in_two_sessions_of_its_night(self):
        rows = records("mars-parallax-1583-readings.csv")
        self.assertTrue(rows)
        held = defaultdict(set)
        for row in rows:
            self.assertIn(row["clock_origin"], ("noon", "midnight"))
            self.assertTrue(row["origin_basis"])
            self.assertGreaterEqual(float(row["clock_seconds"]), 3600)
            held[(row["night"], row["hip"])].add(row["session"])
        for group, sessions in held.items():
            self.assertGreaterEqual(len(sessions), 2, group)

    def test_a_row_that_prints_minutes_alone_takes_the_hour_the_catalog_carries(self):
        rows = [
            row
            for row in records("mars-parallax-1583-readings.csv")
            if row["night"] == "1582-11-25" and row["clock_expression"] == "5 56"
        ]
        self.assertEqual([row["clock_seconds"] for row in rows], ["32756"])

    def test_the_star_both_parallax_studies_share_has_one_position(self):
        # The 1587 file came from SIMBAD and this one from the Hipparcos new reduction.
        ours = {row["hip"]: row for row in records("mars-parallax-1583-stars.csv")}
        theirs = {row["hip"]: row for row in records("mars-parallax-stars.csv")}
        self.assertEqual(sorted(ours), ["25428", "36850", "37826", "49669"])
        for field in ("ra_degrees", "dec_degrees", "pm_ra_mas_per_year", "pm_dec_mas_per_year"):
            self.assertAlmostEqual(
                float(ours["49669"][field]), float(theirs["49669"][field]), places=7
            )


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class MarsParallax1583StudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import mars_parallax_1583 as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("mars-parallax-1583-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_cached_ephemeris_covers_the_hours_of_every_night(self):
        import mars_parallax_1583 as study

        cached = [row[0] for row in table(EXAMPLES / "mars-parallax-1583-ephemeris.csv")[1:]]
        self.assertEqual(cached, study.grid())

    def test_a_morning_reading_follows_the_evening_of_its_night(self):
        import mars_parallax_1583 as study

        evening = {"night": "1582-11-25", "clock_origin": "noon", "clock_seconds": "32400"}
        morning = {"night": "1582-11-25", "clock_origin": "midnight", "clock_seconds": "10800"}
        hours = (study.instant(morning) - study.instant(evening)) * 24
        self.assertAlmostEqual(hours, 6, places=2)

    def test_the_track_of_mars_interpolates_between_cached_hours(self):
        import mars_parallax_1583 as study
        import numpy as np

        night = study.read("mars-parallax-1583-ephemeris.csv")[:20]
        whole, coarse = study.Track(night), study.Track(night[::2], step_hours=2)
        for row in night[3:16:2]:
            jd = float(row["jd_ut"])
            (exact, far), (found, distance) = whole.at(jd), coarse.at(jd)
            self.assertLess(np.linalg.norm(np.cross(exact, found)) * 206264.8, 0.05)
            self.assertAlmostEqual(distance / far, 1, places=7)
        with self.assertRaises(KeyError):
            whole.at(float(night[0]["jd_ut"]) - 1)

    def test_the_fit_recovers_a_parallax_put_into_the_distances(self):
        import mars_parallax_1583 as study

        sky, rows = study.Sky(), study.read("mars-parallax-1583-readings.csv")
        for row in rows:
            row["separation_arcseconds_exact"] = repr(
                sky.distance(study.instant(row), row["hip"], 150.0)
            )
        parallax, _, _ = study.base.implied(study.evaluate(sky, rows))
        self.assertAlmostEqual(parallax, 150, delta=0.5)

    def test_computed_meridian_altitude_matches_the_log(self):
        import mars_parallax_1583 as study

        # The log has Mars cross the meridian on January 17 at 10h 3m 5s, 61° 16½′ high by the
        # mural quadrant (Opera Omnia X p. 243).
        passage = {
            "night": "1583-01-17",
            "clock_origin": "noon",
            "clock_seconds": str(10 * 3600 + 3 * 60 + 5),
        }
        height = study.Sky().mars_altitude(study.instant(passage))
        self.assertAlmostEqual(height, 61 + 16.5 / 60, delta=3 / 60)

    def test_the_stars_stand_as_far_apart_as_the_log_measured_them(self):
        import mars_parallax_1583 as study

        # The evening of January 17: the heads of Gemini 4° 31½′ apart, and the lower head
        # 30° 34′ from the foot of Erichthonius (Opera Omnia X p. 243).
        sky = study.Sky()
        jd = study.instant(
            {"night": "1583-01-17", "clock_origin": "noon", "clock_seconds": "21600"}
        )
        self.assertAlmostEqual(sky.between(jd, "36850", "37826") / 60, 271.5, delta=1.5)
        self.assertAlmostEqual(sky.between(jd, "37826", "25428") / 60, 1834, delta=2)

    def test_altitudes_taken_seven_minutes_late_show_a_clock_seven_minutes_behind(self):
        import mars_parallax_1583 as study

        sky, rows = study.Sky(), study.read("mars-parallax-1583-altitudes.csv")
        for row in rows:
            late = study.instant(row) + 7 / 1440
            row["altitude_arcseconds_exact"] = repr(sky.mars_altitude(late) * 3600)
        checks, lines = study.clock_checks(sky, rows)
        self.assertTrue(checks)
        for check in checks:
            self.assertAlmostEqual(float(check["clock_offset_minutes"]), 7, delta=0.3)
        shift = study.clock_shift(lines)
        for row in study.read("mars-parallax-1583-readings.csv"):
            self.assertAlmostEqual(shift(row, None), 7, delta=0.3)


if __name__ == "__main__":
    unittest.main()

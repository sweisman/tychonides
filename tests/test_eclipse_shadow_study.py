"""The tables of the shadow measured in lunar eclipses regenerate from their committed inputs."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


class EclipseShadowSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import eclipse_shadow_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = eclipse_shadow_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            name = "eclipse-shadow-inputs.csv"
            eclipse_shadow_select.write(Path(scratch) / name, eclipse_shadow_select.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class EclipseShadowStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import eclipse_shadow

        with tempfile.TemporaryDirectory() as scratch:
            eclipse_shadow.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("eclipse-shadow-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_every_printed_observer_has_a_name(self):
        import eclipse_shadow

        rows = table(EXAMPLES / "eclipse-shadow-inputs.csv")[1:]
        printed = {row[1] for row in rows if row[0] == "eclipse of 1642"}
        self.assertEqual(printed - set(eclipse_shadow.OBSERVERS), set())

    def test_digits_and_the_least_separation_give_the_shadow(self):
        import eclipse_shadow

        # Half the Moon is covered when the edge of the shadow passes through its centre.
        self.assertAlmostEqual(eclipse_shadow.shadow_from_digits(6, 2000, 900), 2000)
        self.assertAlmostEqual(eclipse_shadow.digits_for_shadow(2000, 2000, 900), 6)
        self.assertAlmostEqual(eclipse_shadow.digits_for_shadow(2900, 2000, 900), 12)

    def test_a_duration_gives_the_shadow_on_a_straight_track(self):
        import eclipse_shadow
        import numpy as np

        # The Moon passes 1000″ from the axis at 0.5″ a second, with a semidiameter of 900″.
        seconds = np.arange(-9000.0, 9001.0)
        separation = np.hypot(0.5 * seconds, 1000.0)
        moon = np.full_like(seconds, 900.0)
        outer = eclipse_shadow.shadow_for_duration(seconds, separation, moon, 7200, outer=True)
        self.assertAlmostEqual(outer, np.hypot(1000, 1800) - 900, delta=0.05)
        inner = eclipse_shadow.shadow_for_duration(seconds, separation, moon, 3600, outer=False)
        self.assertAlmostEqual(inner, np.hypot(1000, 900) + 900, delta=0.05)

    def test_the_two_contacts_of_a_phase_are_found_on_a_straight_track(self):
        import eclipse_shadow
        import numpy as np

        seconds = np.arange(-9000.0, 9001.0)
        edge = np.hypot(0.5 * seconds, 1000.0) - 900.0
        start, stop = eclipse_shadow.crossings(seconds, edge, np.hypot(1000, 1800) - 900)
        self.assertAlmostEqual(start, -3600, delta=0.5)
        self.assertAlmostEqual(stop, 3600, delta=0.5)
        self.assertIsNone(eclipse_shadow.crossings(seconds, edge, 50.0))

    def test_the_moon_is_placed_against_the_axis_of_the_shadow(self):
        import eclipse_shadow

        along, across = eclipse_shadow.offset(180.1, 0.2, 0.0, 0.0)
        self.assertAlmostEqual(along, 360.0, delta=0.01)
        self.assertAlmostEqual(across, 720.0)
        # The axis lies opposite the Sun in latitude as well as in longitude.
        self.assertAlmostEqual(eclipse_shadow.offset(180.0, 0.2, 0.0, 0.1)[1], 1080.0)

    def test_the_fitted_tracks_follow_the_cached_positions(self):
        import eclipse_shadow

        paths = eclipse_shadow.tracks()
        self.assertEqual(sorted(paths), [key for key, _ in eclipse_shadow.eclipses()])
        for key, track in paths.items():
            # Largest departure of the fitted path from a cached position, in arcseconds.
            self.assertLess(track.misfit, 0.2, key)

    def test_the_modern_shadow_gives_the_length_of_each_phase(self):
        import eclipse_shadow

        track = eclipse_shadow.tracks()[eclipse_shadow.TIMED]
        partial, total = track.lengths(track.modern)
        again = eclipse_shadow.shadow_for_duration(
            track.seconds, track.separation, track.moon, partial, outer=True
        )
        self.assertAlmostEqual(again, track.modern, delta=0.05)
        self.assertGreater(partial, total)

    def test_a_listed_clock_time_is_set_against_the_middle_in_universal_time(self):
        import eclipse_shadow

        # 9h 16m after noon of September 6, 1587 (Julian), against a middle six hours after noon.
        lead = eclipse_shadow.clock_lead("1587-09-06", 33360, 2300958.25)
        self.assertAlmostEqual(lead, 196.0, places=3)

    def test_a_length_is_counted_on_a_twelve_hour_dial(self):
        import eclipse_shadow

        # From 12h 28m after noon to 2h 16m after midnight, and within one count of the hours.
        self.assertEqual(eclipse_shadow.length(44880, 8160), 6480)
        self.assertEqual(eclipse_shadow.length(25500, 38700), 13200)

    def test_the_accounts_of_the_logs_give_their_times_in_seconds(self):
        import eclipse_shadow

        accounts = eclipse_shadow.accounts()
        self.assertEqual(
            accounts[("1584-11-07", "first beginning and final end")],
            {"place": "", "beginning": 40500.0, "end": 54180.0},
        )
        self.assertEqual(
            accounts[("1580-01-31", "report from Iceland")]["place"], "in southern Iceland"
        )

    def test_an_eclipse_of_the_logs_counts_once_whatever_its_accounts(self):
        import eclipse_shadow

        _circumstances, _digits, _timed, logged, rows = eclipse_shadow.study()
        samples = {row["sample"]: int(row["measurements"]) for row in rows}
        partial = {row["eclipse"] for row in logged if row["partial_minutes"]}
        total = {row["eclipse"] for row in logged if row["total_minutes"]}
        self.assertEqual(samples["Tycho's logs, length of the partial eclipse"], len(partial))
        self.assertEqual(samples["Tycho's logs, length of the total phase"], len(total))
        self.assertLess(len(partial), sum(bool(row["partial_minutes"]) for row in logged))

    def test_an_account_struck_out_on_the_page_is_listed_and_not_counted(self):
        import eclipse_shadow

        _circumstances, _digits, _timed, logged, _rows = eclipse_shadow.study()
        struck = [row for row in logged if row["counted"] != "yes"]
        self.assertEqual(
            [(row["eclipse"], row["partial_minutes"]) for row in struck], [("1578-09-15", "108.0")]
        )

    def test_a_table_is_read_by_the_anomaly_on_either_side_of_the_apogee(self):
        import eclipse_shadow

        column = {0: 10.0, 6: 16.0}
        self.assertAlmostEqual(eclipse_shadow.interpolate(column, 3), 13.0)
        self.assertAlmostEqual(eclipse_shadow.interpolate(column, 357), 13.0)


if __name__ == "__main__":
    unittest.main()

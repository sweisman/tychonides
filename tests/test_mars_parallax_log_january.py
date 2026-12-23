"""Tests for the study of the stars of January 16 to 19, 1583."""

import csv
import json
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

TABLES = ("cases", "agreement", "sessions", "clock")
INPUTS = "mars-parallax-log-january-inputs.csv"


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


class JanuarySelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import mars_parallax_log_january_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            chosen.write(Path(scratch) / INPUTS, chosen.FIELDS, found)
            self.assertEqual(table(Path(scratch) / INPUTS), table(EXAMPLES / INPUTS))

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_catalog_names_an_instrument_for_these_four_alone(self):
        nights = {
            row[1]
            for row in table(FIGURES / "mars-parallax-log-readings.csv")[1:]
            if "1583-01-16" <= row[2] <= "1583-01-19"
        }
        self.assertEqual(len(nights), 78)
        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            labelled = {
                key
                for key, metadata in db.execute(
                    "select id, scientific_metadata_json from quantities where source_id = ?",
                    ("tycho-oo-10",),
                )
                if key in nights and json.loads(metadata).get("source_instrument_label")
            }
        named = {row[1] for row in table(EXAMPLES / INPUTS)[1:] if row[0] == "instrument"}
        self.assertEqual(labelled, named)

    def test_named_instruments_are_readings_of_the_study(self):
        readings = {
            row[1]
            for row in table(FIGURES / "mars-parallax-log-readings.csv")[1:]
            if row[2] >= "1583-01-16"
        }
        named = [row[1] for row in table(EXAMPLES / INPUTS)[1:] if row[0] == "instrument"]
        self.assertEqual(len(named), 4)
        self.assertLessEqual(set(named), readings)


class JanuaryStarsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import mars_parallax_log_january

        cls.study = mars_parallax_log_january
        cls.tables = mars_parallax_log_january.study()

    def lines(self, name, **wanted):
        return [
            line
            for line in self.tables[name][1]
            if all(str(line[field]) == value for field, value in wanted.items())
        ]

    def value(self, case, star):
        return float(self.lines("cases", case=case, star=star)[0]["implied_parallax_arcsec"])

    def test_published_tables_match_the_calculation(self):
        for name in TABLES:
            fields, lines = self.tables[name]
            printed = [fields] + [[str(line[field]) for field in fields] for line in lines]
            self.assertEqual(
                printed, table(FIGURES / f"mars-parallax-log-january-{name}.csv"), name
            )

    def test_first_case_is_the_block_table_of_the_study(self):
        blocks = {
            (row[1], row[2]): (row[8], row[9])
            for row in table(FIGURES / "mars-parallax-log-blocks.csv")[1:]
        }
        for line in self.lines("cases", case="as published"):
            night = "1583-01-17" if "armpit" in line["star"] else "1583-01-16"
            self.assertEqual(
                (str(line["implied_parallax_arcsec"]), str(line["fit_error_arcsec"])),
                blocks[line["star"], night],
                line["star"],
            )

    def test_stated_clock_errors_move_no_star_by_twenty_arcseconds(self):
        for case in (
            "clock errors stated at noon",
            "clock errors stated at noon, the first night as the second",
        ):
            for line in self.lines("cases", case=case):
                moved = float(line["implied_parallax_arcsec"]) - self.value(
                    "as published", line["star"]
                )
                self.assertLess(abs(moved), 20, (case, line["star"]))

    def test_the_radius_moves_the_lower_head_by_less_than_ten_arcseconds(self):
        case, star = "without the three distances with the radius", self.study.LOWER
        self.assertEqual(self.lines("cases", case=case, star=star)[0]["readings"], 15)
        self.assertLess(abs(self.value(case, star) - self.value("as published", star)), 10)

    def test_each_head_rests_on_the_session_before_sunrise_on_january_19(self):
        night, session = self.study.DAWN
        for star in (self.study.LOWER, self.study.UPPER):
            lines = self.lines("sessions", star=star)
            self.assertLess(self.value("as published", star), -100)
            for line in lines:
                without = float(line["parallax_without_session_arcsec"])
                if (line["night"], line["session"]) == (night, session):
                    self.assertGreater(without, 0, star)
                else:
                    self.assertLess(without, 0, (star, line["night"], line["session"]))

    def test_session_errors_leave_the_four_stars_within_two_errors(self):
        line = self.lines("agreement", case="as published")[0]
        difference = float(line["leo_less_heads_arcsec"])
        self.assertGreater(difference, 150)
        self.assertLess(difference / float(line["difference_error_arcsec"]), 2)
        # 7.81 is the 95 percent point of chi-square on three degrees of freedom.
        self.assertLess(float(line["squared_differences"]), 7.81)

    def test_a_computed_crossing_puts_the_star_on_the_meridian(self):
        log = self.study.log
        sky = log.LogSky(self.study.CAMPAIGN)
        _every, rows = self.study.campaign_rows()
        for hip in sorted(self.study.names(rows)):
            for start in (2299264.3, 2299266.45):
                moment = self.study.crossing(sky, hip, start)
                star, up = sky.star(hip, moment), sky.up(moment)
                turn = np.arctan2(star[1], star[0]) - np.arctan2(up[1], up[0])
                self.assertAlmostEqual(float(np.sin(turn)), 0.0, places=7)
                self.assertGreater(float(np.cos(turn)), 0.0)
                self.assertLess(abs(moment - start), 0.51)

    def test_the_transits_agree_with_the_noon_check_that_followed(self):
        ahead = [
            float(line["clock_ahead_seconds"])
            for line in self.lines("clock", kind="transit", night="1583-01-18")
        ]
        stated = float(table(EXAMPLES / INPUTS)[2][6])
        self.assertEqual(stated, 140)
        for seconds in ahead:
            self.assertLess(abs(seconds - stated), 30)


if __name__ == "__main__":
    unittest.main()

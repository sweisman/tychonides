"""The parallax of Mars from Tycho's logs without a modern ephemeris."""

import csv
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

TABLES = ("summary", "blocks", "trial", "readings")


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


class NeighborSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import mars_parallax_log_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            file = "mars-parallax-log-neighbors.csv"
            chosen.write(Path(scratch) / file, chosen.FIELDS, found)
            self.assertEqual(table(Path(scratch) / file), table(EXAMPLES / file))

    def test_neighbors_are_not_selected_readings(self):
        neighbors = {row[1] for row in table(EXAMPLES / "mars-parallax-log-neighbors.csv")[1:]}
        self.assertEqual(len(neighbors), 52)
        for file in ("mars-parallax-1583-readings.csv", "mars-parallax-readings.csv"):
            chosen = {row[0] for row in table(EXAMPLES / file)[1:]}
            self.assertFalse(neighbors & chosen, file)


class LogParallaxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import mars_parallax_log

        cls.log = mars_parallax_log
        cls.tables = mars_parallax_log.study()

    def lines(self, name, **wanted):
        return [
            line
            for line in self.tables[name][1]
            if all(str(line[field]) == value for field, value in wanted.items())
        ]

    def test_published_tables_match_the_calculation(self):
        for name in TABLES:
            fields, lines = self.tables[name]
            printed = [fields] + [[str(line[field]) for field in fields] for line in lines]
            self.assertEqual(printed, table(FIGURES / f"mars-parallax-log-{name}.csv"), name)

    def test_trial_recovers_an_injected_parallax_in_1582(self):
        found = self.lines(
            "trial", campaign="1582-83", estimate="readings alone", case="same refraction"
        )
        self.assertEqual([line["injected_arcsec"] for line in found], list(self.log.INJECTED))
        for line in found:
            self.assertLess(abs(float(line["difference_arcsec"])), 2.0, line["injected_arcsec"])

    def test_readings_alone(self):
        case = "refractions from the log's table"
        early = self.lines("summary", campaign="1582-83", estimate="readings alone", case=case)[0]
        self.assertEqual(early["implied_parallax_arcsec"], "-37")
        self.assertEqual(early["session_error_arcsec"], "48")
        self.assertEqual((early["readings"], early["blocks"]), (152, 10))
        late = self.lines("summary", campaign="1587", estimate="readings alone", case=case)[0]
        self.assertGreater(float(late["session_error_arcsec"]), 1000)
        alone = self.lines("summary", campaign="1587", case="without the neighboring readings")[0]
        self.assertEqual(alone["implied_parallax_arcsec"], "")

    def test_a_block_needs_two_nights(self):
        for line in self.tables["blocks"][1]:
            self.assertGreaterEqual(line["nights"], 2)
            self.assertEqual(line["trend"], "line" if line["nights"] == 2 else "parabola")

    def test_parallax_lowers_mars_and_nothing_else(self):
        sky = self.log.LogSky("1582-83")
        row = self.log.readings("1582-83")[0]
        moment = self.log.local(row)
        up = sky.up(moment)
        plain = sky.planet(moment)[0]
        self.assertAlmostEqual(
            sky.distance(moment, row["hip"]), sky.distance(moment, row["hip"], 0.0)
        )
        shifted = plain / 1e-3 - up
        self.assertLess(shifted @ up / (shifted @ shifted) ** 0.5, plain @ up)
        longitude, latitude = self.log.tycho_places()["49669"]
        self.assertAlmostEqual(longitude, 144 + 17 / 60, places=6)
        self.assertAlmostEqual(latitude, 26.5 / 60, places=6)


if __name__ == "__main__":
    unittest.main()

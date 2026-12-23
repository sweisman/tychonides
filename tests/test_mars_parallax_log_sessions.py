"""Tests for the study of sessions in the blocks of 1582 and 1583."""

import csv
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
sys.path.insert(0, str(EXAMPLES))

TABLES = ("blocks", "left-out", "agreement", "estimates")
LOG = 286  # The horizontal parallax of the log's computation, in arcseconds.


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class BlockSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import mars_parallax_log_sessions

        cls.study = mars_parallax_log_sessions
        cls.tables = mars_parallax_log_sessions.study()
        cls.blocks = cls.tables["blocks"][1]

    def test_published_tables_match_the_calculation(self):
        for name in TABLES:
            fields, lines = self.tables[name]
            printed = [fields] + [[str(line[field]) for field in fields] for line in lines]
            self.assertEqual(
                printed, table(FIGURES / f"mars-parallax-log-sessions-{name}.csv"), name
            )

    def test_blocks_are_those_of_the_block_table(self):
        published = [
            row
            for row in records(FIGURES / "mars-parallax-log-blocks.csv")
            if row["campaign"] == self.study.CAMPAIGN
        ]
        self.assertEqual(len(self.blocks), 10)
        for line, row in zip(self.blocks, published, strict=True):
            for field in ("star", "first_night", "nights", "sessions", "readings", "trend"):
                self.assertEqual(str(line[field]), row[field])
            self.assertEqual(
                int(line["implied_parallax_arcsec"]), int(row["implied_parallax_arcsec"])
            )
            self.assertEqual(int(line["fit_error_arcsec"]), int(row["standard_error_arcsec"]))

    def test_january_blocks_match_the_january_study(self):
        january = {
            row["star"]: row
            for row in records(FIGURES / "mars-parallax-log-january-cases.csv")
            if row["case"] == "as published"
        }
        checked = 0
        for line in self.blocks:
            if "1583-01-16" <= line["first_night"] <= "1583-01-17":
                row = january[line["star"]]
                for field in ("implied_parallax_arcsec", "session_error_arcsec"):
                    self.assertEqual(str(line[field]), row[field])
                checked += 1
        self.assertEqual(checked, 5)

    def test_share_of_the_heaviest_session_lies_within_its_bounds(self):
        given = Counter(
            (line["star"], line["first_night"])
            for line in self.tables["left-out"][1]
            if line["parallax_without_session_arcsec"] != ""
        )
        for line in self.blocks:
            count = given[line["star"], line["first_night"]]
            share = float(line["heaviest_share"])
            self.assertGreaterEqual(share, 1 / count - 0.005)
            self.assertLessEqual(share, (count - 1) / count + 0.005)

    def test_four_blocks_rest_on_one_session(self):
        verdicts = Counter(line["rests_on_one_session"] for line in self.blocks)
        self.assertEqual(verdicts, {"yes": 4, "no": 5, "too few sessions": 1})
        resting = {
            (line["star"], line["first_night"])
            for line in self.blocks
            if line["rests_on_one_session"] == "yes"
        }
        self.assertEqual(
            resting,
            {
                ("lower head of Gemini", "1582-12-26"),
                ("lower head of Gemini", "1583-01-16"),
                ("heart of Leo", "1583-02-06"),
                ("star in armpit of lower Gemini", "1583-01-17"),
            },
        )

    def test_the_foot_of_erichthonius_rests_on_no_session(self):
        shares = [
            float(line["heaviest_share"])
            for line in self.blocks
            if line["star"] == "bright foot of Erichthonius"
        ]
        self.assertEqual(len(shares), 3)
        self.assertLess(max(shares), self.study.HALF)

    def test_session_errors_exceed_fit_errors_in_nine_blocks(self):
        larger = [
            int(line["session_error_arcsec"]) > int(line["fit_error_arcsec"])
            for line in self.blocks
        ]
        self.assertEqual(sum(larger), 9)

    def test_the_blocks_agree_by_session_errors(self):
        fits, sessions, steady = self.tables["agreement"][1]
        self.assertGreater(float(fits["squared_differences"]), fits["degrees_of_freedom"])
        self.assertLess(float(sessions["squared_differences"]), sessions["degrees_of_freedom"])
        self.assertLess(float(steady["squared_differences"]), steady["degrees_of_freedom"])
        self.assertEqual((fits["blocks"], sessions["blocks"], steady["blocks"]), (10, 10, 5))

    def test_estimates(self):
        every, steady = self.tables["estimates"][1]
        published = next(
            row
            for row in records(FIGURES / "mars-parallax-log-summary.csv")
            if row["campaign"] == self.study.CAMPAIGN
        )
        for field in ("readings", "blocks", "implied_parallax_arcsec", "session_error_arcsec"):
            self.assertEqual(str(every[field]), published[field])
        self.assertEqual((steady["blocks"], steady["readings"]), (5, 88))
        value, error = int(steady["implied_parallax_arcsec"]), int(steady["session_error_arcsec"])
        self.assertLess(abs(value), error)
        self.assertGreater(LOG - value, 7 * error)


if __name__ == "__main__":
    unittest.main()

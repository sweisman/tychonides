"""The obliquity tables regenerate from their committed inputs."""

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


class ObliquitySelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import obliquity_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = obliquity_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            name = "obliquity-history-inputs.csv"
            obliquity_select.write(Path(scratch) / name, obliquity_select.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name))

    def test_a_row_without_a_year_takes_the_year_printed_for_its_author(self):
        import obliquity_select

        rows = [
            {"author": "Eratosthenes", "printed_year": "*Ante Chr.*", "era": "BC"},
            {"author": "Eratosthenes", "printed_year": "230", "era": "BC"},
            {"author": "Eratosthenes", "printed_year": "*Anni Chr.*", "era": ""},
            {"author": "Copernicus", "printed_year": "1525", "era": ""},
            {"author": "Copernicus", "printed_year": "", "era": ""},
            {"author": "Achilles Tatius", "printed_year": "*Christum*", "era": ""},
        ]
        dated = obliquity_select.years(rows)
        self.assertEqual(
            [(row["year"], row["year_basis"]) for row in dated],
            [
                ("230 BC", "row below"),
                ("230 BC", "printed"),
                ("230 BC", "row above"),
                ("1525", "printed"),
                ("1525", "row above"),
                ("", "none"),
            ],
        )

    def test_every_correction_stands_beside_a_value_under_its_author(self):
        rows = table(EXAMPLES / "obliquity-history-inputs.csv")
        records = [dict(zip(rows[0], row, strict=True)) for row in rows[1:]]
        named = {(row["author"], row["year"]) for row in records if row["series"] == "author"}
        for row in records:
            if row["series"] == "corrected":
                self.assertIn((row["author"], row["year"]), named, row["label"])


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class ObliquityStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import obliquity_history

        with tempfile.TemporaryDirectory() as scratch:
            obliquity_history.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("obliquity-history-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_the_modern_obliquity_is_the_standard_value_at_1900_and_2000(self):
        import obliquity_history

        self.assertAlmostEqual(obliquity_history.mean_obliquity(2000), 84381.448)
        # Newcomb's value for 1900 is 23° 27′ 8.26″.
        self.assertAlmostEqual(obliquity_history.mean_obliquity(1900), 84428.26, delta=0.01)

    def test_a_year_before_christ_counts_from_the_year_one(self):
        import obliquity_history

        self.assertEqual(obliquity_history.astronomical("324 BC"), -323)
        self.assertEqual(obliquity_history.astronomical("1587"), 1587)

    def test_a_line_recovers_a_known_decline(self):
        import obliquity_history

        years = [900, 1100, 1300, 1500, 1700]
        values = [84900 - 0.47 * (year - 900) for year in years]
        fit = obliquity_history.line(years, values)
        self.assertAlmostEqual(fit["slope"], -47.0)
        self.assertAlmostEqual(fit["scatter"], 0.0, places=6)

    def test_the_scatter_about_a_reference_is_a_root_mean_square(self):
        import obliquity_history

        self.assertAlmostEqual(obliquity_history.rms([84603, 84597], [84600, 84600]), 3.0)


if __name__ == "__main__":
    unittest.main()

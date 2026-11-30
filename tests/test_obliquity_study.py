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

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_earlier_input_file_matches_the_catalog(self):
        import obliquity_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = obliquity_select.select_earlier(db)
        self.assertEqual(len(rows), 36)
        # Two rows print no label and the same value. Their years tell them apart.
        blank = [(row["year"], row["author"]) for row in rows if not row["label"]]
        self.assertEqual(
            blank, [("1587", "Tycho"), ("1589", "Tycho"), ("1593", "Tycho"), ("1646", "Riccioli")]
        )
        with tempfile.TemporaryDirectory() as scratch:
            name = "obliquity-earlier-inputs.csv"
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

    def test_values_under_one_author_in_both_tables_stand_side_by_side(self):
        import obliquity_history

        earlier = [
            {"author": "Copernicus", "series": "author", "year": "1525", "printed": 84504.0},
            {"author": "Copernicus", "series": "corrected", "year": "1525", "printed": 84647.0},
            {"author": "Aristarchus", "series": "author", "year": "280 BC", "printed": 86400.0},
            {"author": "Tycho", "series": "second", "year": "1586", "printed": 84636.0},
            {"author": "Tycho", "series": "second", "year": "1587", "printed": 84570.0},
        ]
        later = [
            {"author": "Kepler", "series": "author", "year": "1627", "printed": 84630.0},
            {"author": "Copernicus", "series": "author", "year": "1525", "printed": 84510.0},
            {"author": "Copernicus", "series": "corrected", "year": "1525", "printed": 84605.0},
            {"author": "Tycho", "series": "corrected", "year": "1587", "printed": 84627.0},
        ]
        pairs = obliquity_history.both(earlier, later)
        self.assertEqual(
            [
                (
                    pair["author"],
                    pair["series"],
                    pair["earlier_year"],
                    pair["later_year"],
                    pair["earlier"],
                    pair["later"],
                    pair["later_minus_earlier_arcsec"],
                )
                for pair in pairs
            ],
            [
                ("Copernicus", "author", "1525", "1525", "23° 28′ 24″", "23° 28′ 30″", "6"),
                ("Copernicus", "corrected", "1525", "1525", "23° 30′ 47″", "23° 30′ 05″", "-42"),
            ],
        )

    def test_the_earlier_table_is_measured_against_the_value_its_book_adopts(self):
        import obliquity_history

        _values, fits, _corrections = obliquity_history.study(*obliquity_history.EARLIER)
        whole = fits[0]
        self.assertEqual(whole["sample"], "Every dated value under an author's name")
        self.assertEqual(whole["values"], 25)
        # Riccioli's own value in the table of 1651 is 23° 30′ 0″.
        printed = [
            float(row["printed_arcsec"])
            for row in _values
            if row["series"] == "author" and row["year"]
        ]
        self.assertAlmostEqual(
            float(whole["scatter_about_constant_arcsec"]),
            obliquity_history.rms(printed, 84600),
            delta=0.05,
        )

    def test_the_scatter_about_a_reference_is_a_root_mean_square(self):
        import obliquity_history

        self.assertAlmostEqual(obliquity_history.rms([84603, 84597], [84600, 84600]), 3.0)


if __name__ == "__main__":
    unittest.main()

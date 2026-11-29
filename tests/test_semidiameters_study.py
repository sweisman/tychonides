"""The semidiameter tables regenerate from their committed inputs."""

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


class SemidiameterSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import semidiameters_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = semidiameters_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            name = "semidiameters-inputs.csv"
            semidiameters_select.write(Path(scratch) / name, semidiameters_select.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name))

    def test_a_row_takes_its_anomaly_from_the_right_hand_argument(self):
        import semidiameters_select

        last = "| 6 | 0 | 16 | 0 | 18 | 0 | 14 | 24 | 47 | 0 | 56 | 6 | 0 |"
        self.assertEqual(semidiameters_select.anomaly(last), 180)
        first = "| 0 | 0 | 15 | 0 | 16 | 0 | 12 | 48 | 43 | 0 | 0 | 12 | 0 |"
        self.assertEqual(semidiameters_select.anomaly(first), 0)
        # The left-hand argument of this row is queried in the edition, and the right is not.
        queried = "| 0 [?] | 6 | 15 | 0 | 16 | 0 | 12 | 48 | 43 | 1 | 0 | 11 | 24 |"
        self.assertEqual(semidiameters_select.anomaly(queried), 6)

    def test_cells_without_a_row_take_their_rows_in_increasing_order(self):
        import semidiameters_select

        cells = [("b", "900"), ("c", "5419/6"), ("a", "900")]
        self.assertEqual(semidiameters_select.ranked(cells, 6), [(0, "a"), (6, "b"), (12, "c")])

    def test_the_inputs_hold_the_shadow_longomontanus_reports_as_observed(self):
        rows = table(EXAMPLES / "semidiameters-inputs.csv")
        observed = [row for row in rows if row[0] == "Longomontanus, shadow observed in Denmark"]
        # Printed page and exact value in arcseconds of his 1° 29 1/2′.
        self.assertEqual([(row[5], row[8]) for row in observed], [("294", "5370")])


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SemidiameterStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import semidiameters

        with tempfile.TemporaryDirectory() as scratch:
            semidiameters.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("semidiameters-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_a_distance_of_sixty_radii_gives_the_parallax_tycho_tabulates(self):
        import semidiameters

        # His table of lunar parallaxes prints 57′ 18″ at the horizon for 60 radii.
        self.assertAlmostEqual(semidiameters.horizontal(60), 57 * 60 + 18, delta=0.5)

    def test_the_cone_and_the_parallax_it_implies_are_inverse(self):
        import semidiameters

        shadow = semidiameters.cone(3549.0, 180.0, 900.0)
        self.assertAlmostEqual(shadow, 2829.0)
        self.assertAlmostEqual(semidiameters.implied_parallax(shadow, 3549.0, 900.0), 180.0)

    def test_an_eccentric_circle_swells_the_sun_by_its_whole_eccentricity(self):
        import semidiameters

        # At an eccentricity of 0.03 the Sun stands at 1.03 and 0.97 of its mean distance.
        self.assertAlmostEqual(semidiameters.swell(0.03), 1.03 / 0.97)

    def test_tychos_column_for_copernicus_holds_the_distances_of_his_book(self):
        import semidiameters

        moon = {
            (row["model"], row["disposition"]): float(row["distance_radii"])
            for row in semidiameters.study()[2]
        }
        book = semidiameters.COPERNICUS
        self.assertAlmostEqual(moon["Copernicus", "most remote"], book["moon most remote"], 4)
        self.assertAlmostEqual(moon["Copernicus", "nearest"], book["moon nearest"], 4)

    def test_copernicus_shadows_follow_his_ratio_to_the_moon(self):
        import semidiameters

        book = semidiameters.COPERNICUS
        # The shadow is to the Moon as 403 to 150, and the Moon is 30′ and 35′ 38″ across.
        self.assertAlmostEqual(book["shadow ratio"] * 1800 / 2, book["shadow most remote"])
        self.assertAlmostEqual(book["shadow ratio"] * 2138 / 2, book["shadow nearest"], delta=0.1)

    def test_the_shadow_of_copernicus_demonstration_is_the_cone(self):
        import semidiameters

        shadow = {row["case"]: row for row in semidiameters.study()[3]}
        self.assertEqual(shadow["Copernicus, Moon most remote"]["shadow_arcsec"], "2418.0")
        self.assertEqual(shadow["Copernicus, Moon nearest"]["shadow_arcsec"], "2872.0")
        row = shadow["Copernicus, Moon at 62 radii"]
        self.assertEqual(row["sun_parallax_arcsec"], "175.0")
        self.assertLess(abs(float(row["shadow_minus_cone_arcsec"])), 5)

    def test_two_columns_are_compared_only_where_both_have_a_value(self):
        import semidiameters

        first = {0: 900.0, 6: 900.0, 12: None}
        second = {0: 900.0, 6: 901.0, 12: 903.0}
        self.assertEqual(
            semidiameters.compare(first, second), {"compared": 2, "equal": 1, "largest": 1.0}
        )


if __name__ == "__main__":
    unittest.main()

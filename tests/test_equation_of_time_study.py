"""The equation-of-time study regenerates from its committed inputs."""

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


class EquationOfTimeSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import equation_of_time_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            name = "equation-of-time-inputs.csv"
            chosen.write(Path(scratch) / name, chosen.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name))

    def test_a_cell_takes_the_operation_of_its_column_until_the_column_changes_it(self):
        from equation_of_time_select import operation

        column = {
            "record_type": "historical_time_correction_column",
            "header_operation": "subtract",
        }
        change = {
            "record_type": "historical_time_correction_operation_change",
            "operation": "add",
            "degree_start": 20,
            "scope_end_degree": 30,
        }
        self.assertEqual(operation([column], 18), "subtract")
        self.assertEqual(operation([column, change], 18), "subtract")
        self.assertEqual(operation([column, change], 20), "add")
        self.assertEqual(operation([column, change], 30), "add")


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class EquationOfTimeStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import equation_of_time

        with tempfile.TemporaryDirectory() as scratch:
            equation_of_time.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("equation-of-time-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_the_modern_equation_of_time_matches_a_worked_example(self):
        from equation_of_time import modern_equation

        # Meeus, Astronomical Algorithms, example 28.a: 1992 October 13 at 0h, +13 m 42.6 s.
        self.assertAlmostEqual(modern_equation(2448908.5), 13.71, delta=0.05)

    def test_the_sun_dial_runs_ahead_in_november_and_behind_in_february(self):
        from equation_of_time import modern_equation

        self.assertAlmostEqual(modern_equation(2451851.5), 16.4, delta=0.1)  # 2000 November 3
        self.assertAlmostEqual(modern_equation(2451585.5), -14.2, delta=0.1)  # 2000 February 11

    def test_a_time_to_subtract_from_the_sun_dial_is_counted_as_the_dial_running_ahead(self):
        from equation_of_time import signed

        self.assertEqual(signed("subtract", 24.0), 24.0)
        self.assertEqual(signed("add", 8.0), -8.0)

    def test_the_printed_table_is_read_between_its_rows_and_around_the_circle(self):
        from equation_of_time import printed_equation

        cells = {282.0: 2.0, 288.0: 0.0, 290.0: -1.0, 360.0: -0.5, 2.0: 0.0}
        self.assertAlmostEqual(printed_equation(cells, 289.0), -0.5)
        self.assertAlmostEqual(printed_equation(cells, 285.0), 1.0)
        self.assertAlmostEqual(printed_equation(cells, 1.0), -0.25)
        self.assertAlmostEqual(printed_equation(cells, 361.0), -0.25)

    def test_a_line_through_points_gives_its_slope_and_what_is_left_over(self):
        from equation_of_time import line

        slope, intercept, error, scatter = line([0.0, 1.0, 2.0, 3.0], [50.0, 51.0, 52.0, 53.0])
        self.assertAlmostEqual(slope, 1.0)
        self.assertAlmostEqual(intercept, 50.0)
        self.assertAlmostEqual(error, 0.0)
        self.assertAlmostEqual(scatter, 0.0)

    def test_a_clock_east_of_greenwich_reads_later_by_its_longitude(self):
        from equation_of_time import HVEN_EAST_LONGITUDE, longitude_minutes

        self.assertAlmostEqual(longitude_minutes(15.0), 60.0)
        self.assertAlmostEqual(longitude_minutes(HVEN_EAST_LONGITUDE), 50.8, delta=0.05)


if __name__ == "__main__":
    unittest.main()

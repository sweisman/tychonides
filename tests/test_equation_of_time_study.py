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

    def test_a_cell_of_the_second_table_is_named_by_the_sign_at_its_head(self):
        from equation_of_time_select import headed

        about = [
            {
                "record_type": "historical_table_column",
                "head_signs": ["Taurus", "Scorpio"],
                "head_operation": "subtract",
                "foot_signs": ["Aquarius", "Leo"],
                "foot_operation": "add",
            },
            {"record_type": "historical_time_equation_row", "head_degree": 19, "foot_degree": 11},
        ]
        self.assertEqual(headed(about, "the cell"), ("Taurus 19", "subtract"))

    def test_a_cell_of_longomontanus_is_named_by_the_printed_columns_it_stands_in(self):
        from equation_of_time_select import columned

        about = [
            {
                "record_type": "source_table_row",
                "top_degree_argument": "19",
                "bottom_degree_argument": "11",
            }
        ]
        self.assertEqual(columned(about, [4, 5], "the cell"), "Taurus 19")
        with self.assertRaises(ValueError):
            columned(about, [8, 9], "the cell")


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

    def test_a_printed_hour_is_set_against_a_modern_instant_on_a_twelve_hour_dial(self):
        from equation_of_time import dial_lead

        # A Julian date turns at noon. Eight hours on the dial against seven hours after noon.
        self.assertAlmostEqual(dial_lead(8 * 3600, 2298537 + 7 / 24), 60.0, places=4)
        # 26 minutes after midnight against half past eleven in the evening.
        self.assertAlmostEqual(dial_lead(26 * 60, 2297680 + 11.5 / 24), 56.0, places=4)
        # A time before the modern instant counts as negative.
        self.assertAlmostEqual(dial_lead(7 * 3600, 2298537 + 7.25 / 24), -15.0, places=4)

    def test_a_time_of_the_logs_is_placed_by_its_printed_words(self):
        from equation_of_time import station

        time = {"eclipse": "1577-04-02", "account": "", "place": "", "label": "Last end"}
        self.assertEqual(station(time), "Hven")
        self.assertEqual(station({**time, "place": "in meridiano Huenenſi"}), "Hven")
        self.assertEqual(station({**time, "place": "At Sorø in Zealand"}), "another place or year")
        self.assertEqual(station({**time, "eclipse": "1573-12-08"}), "another place or year")
        self.assertEqual(
            station({**time, "label": "The equated middle"}), "set aside: given in even time"
        )
        self.assertEqual(
            station({**time, "label": "would have begun at"}), "set aside: inferred afterwards"
        )
        struck = {
            **time,
            "eclipse": "1578-09-15",
            "account": "time rectified by the star, struck out",
        }
        self.assertEqual(station(struck), "set aside: struck out on the page")

    def test_a_corrected_time_is_taken_before_the_reading_of_the_clock(self):
        from equation_of_time import counted

        clock = {"quantity": "recorded_clock", "sample": "Hven"}
        corrected = {"quantity": "annotated_time", "sample": "Hven"}
        self.assertEqual(counted([clock, corrected]), [corrected])
        self.assertEqual(counted([clock]), [clock])

    def test_a_time_struck_out_or_from_another_place_is_not_counted(self):
        from equation_of_time import counted

        struck = {"quantity": "calculation_epoch", "sample": "set aside: struck out on the page"}
        away = {"quantity": "annotated_time", "sample": "another place or year"}
        self.assertEqual(counted([struck, away]), [])

    def test_each_phase_of_the_logs_is_set_against_its_own_modern_instant(self):
        import equation_of_time

        rows = equation_of_time.phases()
        self.assertEqual(
            len(rows),
            sum(
                row["body"] == "Moon" for row in equation_of_time.read("eclipse-phases-inputs.csv")
            ),
        )
        by_phase = {}
        for row in rows:
            if row["eclipse"] == "1581-01-19" and row["modern_phase_jd_ut"]:
                by_phase[row["phase"]] = float(row["modern_phase_jd_ut"])
        self.assertLess(by_phase["beginning"], by_phase["immersion"])
        self.assertLess(by_phase["immersion"], by_phase["emersion"])
        self.assertLess(by_phase["emersion"], by_phase["end"])

    def test_every_time_of_a_struck_out_table_is_set_aside(self):
        import equation_of_time

        struck = [
            row["phase"]
            for row in equation_of_time.phases()
            if row["sample"] == "set aside: struck out on the page"
        ]
        self.assertEqual(sorted(struck), ["beginning", "end", "middle"])

    def test_values_scatter_about_the_mean_of_their_own_group(self):
        from equation_of_time import spread_within

        # Two values one unit from their mean and two values two units from theirs.
        spread = spread_within([("a", 1.0), ("a", 3.0), ("b", 10.0), ("b", 14.0)])
        self.assertAlmostEqual(spread, (10 / 2) ** 0.5)

    def test_leaving_out_each_group_in_turn_gives_the_standard_error_of_a_mean(self):
        import statistics

        from equation_of_time import jackknife

        values = {"a": 1.0, "b": 2.0, "c": 4.0, "d": 7.0}
        error = jackknife(
            sorted(values), lambda kept: statistics.fmean(values[key] for key in kept)
        )
        self.assertAlmostEqual(error, statistics.stdev(values.values()) / 2)

    def test_the_middle_of_the_list_is_set_beside_the_middle_of_the_logs(self):
        import equation_of_time

        rows = {row["eclipse"]: row for row in equation_of_time.middles(equation_of_time.phases())}
        # 13h 12m in the list against 13h 11m in the log.
        self.assertEqual(rows["1584-11-07"]["list_less_logs_minutes"], "1.0")
        # 20h 29m on October 7 in the list against 8h 34m and 8h 26m on October 8 in the log.
        self.assertEqual(rows["1595-10-08"]["listed_as"], "1595-10-07")
        self.assertEqual(rows["1595-10-08"]["list_less_logs_minutes"], "-1.0")
        # The list's row for 1585 names no eclipse, so the log's eclipse of 1588 has no partner.
        self.assertNotIn("1588-03-02", rows)

    def test_the_part_from_the_slant_of_the_ecliptic_follows_the_right_ascension(self):
        import math

        from equation_of_time import oblique_part

        # At 45 degrees with an obliquity of 23.5 the right ascension is 42.523 degrees.
        ascension = math.degrees(math.atan(math.cos(math.radians(23.5))))
        self.assertAlmostEqual(oblique_part(45.0, 23.5), 4 * (45 - ascension))
        self.assertAlmostEqual(oblique_part(135.0, 23.5), -oblique_part(45.0, 23.5))
        self.assertAlmostEqual(oblique_part(225.0, 23.5), oblique_part(45.0, 23.5))
        self.assertAlmostEqual(oblique_part(90.0, 23.5), 0.0)

    def test_the_two_parts_make_up_the_modern_equation_of_time(self):
        from equation_of_time import modern_equation, modern_parts, when_sun_at

        for place in (10.0, 100.0, 200.0, 300.0):
            julian = when_sun_at(place)
            unequal, oblique = modern_parts(julian)
            self.assertAlmostEqual(unequal + oblique, modern_equation(julian), places=6)
        # The Sun moved fastest at 276 degrees in 1590, and there that part changes sign.
        self.assertLess(abs(modern_parts(when_sun_at(276.0))[0]), 0.5)

    def test_a_table_of_one_quadrant_is_read_around_the_whole_circle(self):
        from equation_of_time import quadrant

        cells = {0: 0.0, 45: 10.0, 80: 3.0, 90: 0.0}
        self.assertAlmostEqual(quadrant(cells, 45.0), 10.0)
        self.assertAlmostEqual(quadrant(cells, 100.0), -3.0)
        self.assertAlmostEqual(quadrant(cells, 225.0), 10.0)
        self.assertAlmostEqual(quadrant(cells, 315.0), -10.0)

    def test_what_the_second_table_leaves_is_set_against_the_part_it_omits(self):
        from equation_of_time import omitted_slope

        def point(eclipse, phase, offset, unequal, oblique):
            # A clock that keeps the whole equation of time, read against a table of one part.
            return {
                "eclipse": eclipse,
                "phase": phase,
                "equation": unequal + oblique,
                "oblique": oblique,
                "second": oblique,
                "lead": offset + unequal + oblique,
            }

        points = [
            point("a", "beginning", -4.0, -7.0, 3.0),
            point("b", "beginning", -4.0, 5.0, -9.0),
            point("c", "beginning", -4.0, 2.0, 6.0),
            point("a", "end", 6.0, -7.0, 3.0),
            point("b", "end", 6.0, 5.0, -9.0),
            point("d", "end", 6.0, 0.0, 1.0),
        ]
        slope, error = omitted_slope(points)
        self.assertAlmostEqual(slope, 1.0)
        self.assertAlmostEqual(error, 0.0)

    def test_the_second_table_and_longomontanus_are_set_cell_by_cell(self):
        import equation_of_time

        rows = equation_of_time.oblique_tables()
        self.assertEqual(len(rows), 93)
        cell = next(row for row in rows if (row["sign"], row["degree"]) == ("Taurus", 19))
        self.assertEqual(cell["tycho_minutes"], "9.88")
        self.assertEqual(cell["longomontanus_minutes"], "9.88")

    def test_offsets_by_phase_and_a_slope_are_recovered_together(self):
        from equation_of_time import phase_fit

        points = [
            ("beginning", -10.0, -4.0 - 10.0),
            ("beginning", 10.0, -4.0 + 10.0),
            ("end", -5.0, 6.0 - 5.0),
            ("end", 15.0, 6.0 + 15.0),
            ("end", 0.0, 6.0),
        ]
        slope, offsets = phase_fit(points)
        self.assertAlmostEqual(slope, 1.0)
        self.assertAlmostEqual(offsets["beginning"], -4.0)
        self.assertAlmostEqual(offsets["end"], 6.0)


if __name__ == "__main__":
    unittest.main()

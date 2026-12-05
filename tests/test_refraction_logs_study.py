"""The study of refraction in Tycho's logs regenerates from its committed inputs."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from fractions import Fraction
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


def clock(hours, minutes, seconds=0):
    return hours * 3600 + minutes * 60 + seconds


class EarlyDiaryComparisonTests(unittest.TestCase):
    def test_same_altitude_pairs_and_upper_culmination(self):
        import refraction_diaries as diary

        sights = diary.read(EXAMPLES / "refraction-diary-sights.csv")
        db = Path(CATALOG) if CATALOG else None
        if db:
            diary.verify_solar_events(sights, db)
        rows = diary.calculate(sights, diary.read(diary.CACHE), diary.inputs(db))
        self.assertEqual(len(rows), 78)
        matched = [r for r in rows if r.get("star")]
        self.assertEqual((len(matched), len({r["star"] for r in matched})), (9, 4))
        example = next(
            r for r in matched if r["julian_date"] == "1586-02-03" and r["altitude_expr"] == "5°20′"
        )
        self.assertEqual(example["star"], "head of Medusa")
        self.assertAlmostEqual(float(example["reference_declination_degrees"]), -13.32, delta=0.03)
        self.assertAlmostEqual(float(example["solar_refraction_arcmin"]), 9.373, places=2)
        self.assertAlmostEqual(float(example["sun_minus_star_arcmin"]), 0.040, places=2)
        self.assertAlmostEqual(
            float(example["sun_minus_star_tycho_parallax_arcmin"]), 2.881, places=2
        )
        self.assertEqual([r["sight"] for r in rows if r["note"] == "other sight"], ["5", "9"])
        published = diary.read(FIGURES / "refraction-diary-comparison.csv")
        self.assertEqual(len(rows), len(published))
        for row, saved in zip(rows, published, strict=True):
            for field, value in saved.items():
                if field.endswith(("_arcmin", "_degrees")) and value:
                    self.assertAlmostEqual(float(row[field]), float(value), delta=0.001)
                else:
                    self.assertEqual(row.get(field, ""), value)


class RefractionLogsSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_files_match_the_catalog(self):
        import refraction_logs_select as selection

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            sun, spica, printed = selection.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            for name, fields, rows in (
                ("refraction-logs-sun.csv", selection.SUN_FIELDS, sun),
                ("refraction-logs-spica.csv", selection.SPICA_FIELDS, spica),
                ("refraction-logs-table.csv", selection.TABLE_FIELDS, printed),
            ):
                selection.write(Path(scratch) / name, fields, rows)
                self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name), name)

    def test_components_reproduce_the_distinct_printed_reductions(self):
        import refraction_components as study

        rows = list(study.comparisons(study.inputs()))
        stars = [values for name, _, *values in rows if name == "Meridian stars"]
        self.assertEqual(len(stars), 7)
        for _, reconstructed, printed, *_ in stars:
            self.assertEqual(reconstructed, printed)
        mercury = {
            case: (dist, dec)
            for name, case, dist, dec, *_ in rows
            if name == "Mercury distance and declination"
        }
        self.assertEqual(len(mercury), 7)
        self.assertEqual(
            {case: v for case, v in mercury.items() if any(v)},
            {"Mercury, January 15, pair 1": (-1, 0)},
        )

    def test_declinations_after_the_printed_divider_are_north(self):
        import refraction_logs_select as selection

        south = "Declination of ⊙, south"
        day = date(1587, 3, 10)
        self.assertEqual(selection.side(day, clock(5, 39, 35), south)[0], "south")
        self.assertEqual(selection.side(day, clock(5, 40, 40), south)[0], "north")
        self.assertEqual(
            selection.side(day, clock(5, 48, 59), "with the other pinnule")[0], "north"
        )
        self.assertEqual(selection.side(date(1587, 3, 3), clock(5, 44, 42), south)[0], "south")
        self.assertEqual(
            selection.side(date(1587, 3, 11), clock(6, 18), "Declination, north")[0], "north"
        )
        self.assertTrue(selection.side(day, clock(5, 40, 40), south)[1])

    def test_the_catalog_sign_is_reported_beside_the_printed_side(self):
        rows = [row for row in records("refraction-logs-sun.csv") if row["declination_side"]]
        after = [
            row
            for row in rows
            if row["julian_date"] == "1587-03-10" and int(row["clock_seconds"]) >= clock(5, 40, 40)
        ]
        self.assertEqual(len(after), 7)
        self.assertEqual({row["declination_side"] for row in after}, {"north"})
        self.assertEqual({row["catalog_side"] for row in after}, {"south"})
        others = [row for row in rows if row not in after and row["catalog_side"]]
        self.assertTrue(all(row["catalog_side"] == row["declination_side"] for row in others))

    def test_the_limited_rows_of_march_11_are_left_out(self):
        rows = [
            row for row in records("refraction-logs-sun.csv") if row["julian_date"] == "1587-03-11"
        ]
        self.assertEqual(len(rows), 5)
        self.assertEqual({row["half"] for row in rows}, {"morning"})
        seconds = {int(row["clock_seconds"]) for row in rows}
        self.assertIn(clock(6, 25), seconds)
        self.assertNotIn(clock(6, 24), seconds)
        first = next(row for row in rows if int(row["clock_seconds"]) == clock(6, 18))
        self.assertEqual(Fraction(first["altitude_arcseconds_exact"]), 3 * 3600 + 19 * 60)

    def test_only_the_low_series_of_the_sun_are_selected(self):
        rows = records("refraction-logs-sun.csv")
        self.assertEqual(
            {row["julian_date"] for row in rows}, {"1587-03-03", "1587-03-10", "1587-03-11"}
        )
        self.assertTrue(all(Fraction(row["altitude_arcseconds_exact"]) < 16 * 3600 for row in rows))
        self.assertTrue(all(row["azimuth_id"] or row["declination_id"] for row in rows))
        self.assertTrue(all(row["clock_seconds"] for row in rows))

    def test_spica_rows_carry_an_altitude_and_a_declination(self):
        rows = [row for row in records("refraction-logs-spica.csv") if row["instrument"] == ""]
        self.assertEqual(len(rows), 45)
        self.assertTrue(all(row["altitude_id"] and row["declination_id"] for row in rows))
        row = next(
            row
            for row in rows
            if row["julian_date"] == "1586-11-02" and row["clock_seconds"] == str(clock(5, 12))
        )
        self.assertEqual(Fraction(row["declination_arcseconds_exact"]), 8 * 3600 + 46 * 60)
        self.assertEqual(Fraction(row["distance_arcseconds_exact"]), 49 * 3600 + 15 * 60)

    def test_distances_are_taken_under_each_heading_the_log_uses(self):
        rows = [row for row in records("refraction-logs-spica.csv") if row["instrument"] == ""]
        first = [row for row in rows if row["julian_date"] == "1586-11-01"]
        self.assertEqual(sum(1 for row in first if row["distance_id"]), 8)
        again = next(row for row in first if row["clock_seconds"] == str(clock(5, 56)))
        self.assertEqual(Fraction(again["distance_arcseconds_exact"]), 49 * 3600 + 18 * 60 + 15)
        loose = next(
            row
            for row in rows
            if row["julian_date"] == "1586-11-11" and row["clock_seconds"] == str(clock(6, 33))
        )
        self.assertEqual(Fraction(loose["distance_arcseconds_exact"]), 49 * 3600 + 19 * 60 + 30)

    def test_the_rows_of_the_fixed_instrument_are_marked(self):
        rows = [row for row in records("refraction-logs-spica.csv") if row["instrument"]]
        self.assertEqual(len(rows), 6)
        self.assertEqual({row["instrument"] for row in rows}, {"fixed"})
        self.assertEqual({row["julian_date"] for row in rows}, {"1586-11-11"})
        self.assertTrue(all(row["distance_id"] and not row["declination_id"] for row in rows))
        last = next(row for row in rows if row["clock_seconds"] == str(clock(6, 40)))
        self.assertEqual(Fraction(last["altitude_arcseconds_exact"]), 17 * 3600 + 18 * 60)
        self.assertEqual(Fraction(last["distance_arcseconds_exact"]), 49 * 3600 + 16 * 60 + 30)

    def test_readings_the_log_qualifies_carry_its_words(self):
        rows = [row for row in records("refraction-logs-spica.csv") if row["qualified"]]
        found = {
            (row["julian_date"], row["clock_seconds"]): (row["qualified"], row["qualification"])
            for row in rows
        }
        self.assertEqual(
            {key: value[0] for key, value in found.items()},
            {
                ("1586-10-31", str(clock(5, 44))): "row",
                ("1586-11-01", str(clock(5, 58, 45))): "distance",
            },
        )
        self.assertIn("more exactly", found[("1586-10-31", str(clock(5, 44)))][1])
        self.assertIn("non tuta", found[("1586-11-01", str(clock(5, 58, 45)))][1])

    def test_the_table_columns_follow_the_printed_heading(self):
        rows = records("refraction-logs-table.csv")
        self.assertEqual([int(row["altitude_degrees"]) for row in rows], list(range(1, 16)))
        self.assertEqual(
            (rows[0]["declination_arcseconds_exact"], rows[0]["ascension_arcseconds_exact"]),
            ("1320", "420"),
        )
        self.assertEqual(
            (rows[14]["declination_arcseconds_exact"], rows[14]["ascension_arcseconds_exact"]),
            ("150", "0"),
        )
        self.assertTrue(all(row["declination_id"] != row["ascension_id"] for row in rows))


class RefractionLogsStudyTests(unittest.TestCase):
    def test_tables_regenerate_from_committed_inputs(self):
        import refraction_logs as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in ("sun", "spica", "bands", "table", "summary", "places", "checks"):
                produced = Path(scratch) / f"refraction-logs-{name}.csv"
                self.assertEqual(
                    table(produced), table(FIGURES / f"refraction-logs-{name}.csv"), name
                )

    def test_the_cached_ephemeris_covers_the_grid(self):
        import refraction_logs as study

        cached = [row["jd_ut"] for row in records("refraction-logs-ephemeris.csv")]
        self.assertEqual(cached, study.grid())

    def test_the_declination_of_the_sun_is_read_between_cached_hours(self):
        import refraction_logs as study

        sun = study.Sun()
        rows = records("refraction-logs-ephemeris.csv")
        first, second = float(rows[0]["jd_ut"]), float(rows[1]["jd_ut"])
        low, high = float(rows[0]["dec_degrees"]), float(rows[1]["dec_degrees"])
        self.assertAlmostEqual(sun.declination(first), low, places=9)
        self.assertAlmostEqual(sun.declination((first + second) / 2), (low + high) / 2, places=6)
        with self.assertRaises(KeyError):
            sun.declination(first - 1)

    def test_the_altitude_from_an_azimuth_inverts_the_azimuth(self):
        import refraction_logs as study

        for declination in (-9.0, 0.2, 23.4):
            for hour_angle in (20.0, 60.0, 85.0):
                height = study.altitude_at(hour_angle, declination)
                bearing = study.azimuth_at(hour_angle, declination)
                self.assertAlmostEqual(
                    study.altitude_from_azimuth(bearing, declination), height, places=9
                )
                self.assertAlmostEqual(
                    study.azimuth_from_declination(height, declination), bearing, places=7
                )

    def test_a_refraction_put_into_the_sun_is_recovered_three_ways(self):
        import refraction_logs as study

        sun = study.Sun()
        rows = [row for row in records("refraction-logs-sun.csv") if row["azimuth_id"]]
        made = [study.synthetic_sun(sun, row, study.STANDARD) for row in rows[:20]]
        for record in study.sun_records(sun, made):
            expected = study.bennett(record["altitude_degrees"], *study.STANDARD)
            for measure in ("by_azimuth", "by_declination", "by_clock"):
                self.assertAlmostEqual(record[measure], expected, delta=1.0, msg=measure)

    def test_a_refraction_put_into_spica_is_recovered(self):
        import refraction_logs as study

        rows = records("refraction-logs-spica.csv")
        made = [study.synthetic_spica(row, study.STANDARD) for row in rows[:20]]
        for record in study.spica_records(made):
            expected = study.bennett(record["altitude_degrees"], *study.STANDARD)
            self.assertAlmostEqual(record["by_declination"], expected, delta=1.0)

    def test_a_clock_set_ahead_is_measured_from_declination_and_altitude(self):
        import refraction_logs as study

        sun = study.Sun()
        rows = records("refraction-logs-sun.csv")
        chosen = [row for row in rows if row["azimuth_id"]][:5] + [
            row for row in rows if row["half"] == "morning"
        ]
        made = [study.synthetic_sun(sun, row, study.STANDARD) for row in chosen]
        for row in made:
            row["clock_seconds"] = str(Fraction(row["clock_seconds"]) + 120)
        for record in study.sun_records(sun, made):
            self.assertAlmostEqual(record["clock_ahead"], 120.0, delta=1.0, msg=record["half"])

    def test_an_azimuth_read_too_far_west_is_measured(self):
        import refraction_logs as study

        sun = study.Sun()
        rows = [row for row in records("refraction-logs-sun.csv") if row["azimuth_id"]][:5]
        made = [study.synthetic_sun(sun, row, study.STANDARD) for row in rows]
        for row in made:
            row["azimuth_arcseconds_exact"] = repr(float(row["azimuth_arcseconds_exact"]) + 600.0)
        for record in study.sun_records(sun, made):
            self.assertAlmostEqual(record["azimuth_ahead"], 600.0, delta=1.0)

    def test_the_lift_in_declination_is_counted_toward_the_north(self):
        import refraction_logs as study

        sun = study.Sun()
        row = next(
            row for row in records("refraction-logs-sun.csv") if row["julian_date"] == "1587-03-11"
        )
        printed = float(Fraction(row["declination_arcseconds_exact"]))
        for side, sign in (("north", 1), ("south", -1)):
            record = study.sun_records(sun, [dict(row) | {"declination_side": side}])[0]
            self.assertAlmostEqual(
                record["declination_lift"],
                sign * printed - record["true_declination"] * 3600,
                places=6,
            )

    def test_the_expected_distance_follows_the_first_order_rule(self):
        import numpy as np
        import refraction_logs as study

        # Refraction R moves a right ascension by R sin(H) cos(latitude) / (cos h cos(declination)).
        day, seen = "1586-11-02", 14.0
        spica, leo = study.star_place(study.SPICA, day), study.star_place(study.REGULUS, day)
        true = seen - study.bennett(seen, *study.STANDARD) / 3600
        tilt = np.radians(spica[1])
        hour = -np.degrees(
            np.arccos(
                (np.sin(np.radians(true)) - np.sin(study.PHI) * np.sin(tilt))
                / (np.cos(study.PHI) * np.cos(tilt))
            )
        )

        def moved(hour_angle, declination):
            height = study.altitude_at(hour_angle, declination)
            lift = study.bennett(height, *study.STANDARD) / 60
            return (
                lift
                * np.sin(np.radians(hour_angle))
                * np.cos(study.PHI)
                / (np.cos(np.radians(height)) * np.cos(np.radians(declination)))
            )

        apart = (spica[0] - leo[0]) % 360
        first_order = moved(hour + apart, leo[1]) - moved(hour, spica[1])
        lack = (apart - study.apparent_distance(seen, day)) * 60
        self.assertGreater(lack, 1.0)
        self.assertAlmostEqual(lack, first_order, delta=0.05)

    def test_the_checks_cover_each_day_of_the_sun_and_the_distances_of_spica(self):
        import refraction_logs as study

        tables, _, starry = study.study()
        fields, rows = tables["checks"]
        self.assertEqual(fields, ["check", "date", "readings", "mean", "scatter", "unit"])
        clocks = {row["date"]: row for row in rows if row["unit"] == "seconds"}
        self.assertEqual(set(clocks), {"March 3, 1587", "March 10, 1587", "March 11, 1587"})
        self.assertEqual(clocks["March 11, 1587"]["readings"], 5)
        loose = "equatorial distance of Spica from the heart of Leo, measured minus expected"
        distances = {row["date"]: row["readings"] for row in rows if row["check"] == loose}
        measured = sum(
            1 for record in starry if record["distance_in_means"] and not record["instrument"]
        )
        self.assertEqual(distances["all days"], measured)

    def test_readings_the_log_qualifies_stay_out_of_the_means(self):
        import refraction_logs as study

        tables, _, _ = study.study()
        counts = {
            (row["case"], row["altitudes_degrees"]): row["readings"] for row in tables["summary"][1]
        }
        self.assertEqual(counts[("Spica, declination and altitude", "4 to 18")], 41)
        self.assertEqual(
            counts[("Spica, October 31, 1586, declination and altitude", "4 to 18")], 4
        )
        checks = {(row["check"], row["date"]): row["readings"] for row in tables["checks"][1]}
        loose = "equatorial distance of Spica from the heart of Leo, measured minus expected"
        self.assertEqual(checks[(loose, "October 31, 1586")], 4)
        self.assertEqual(checks[(loose, "November 1, 1586")], 7)

    def test_the_fixed_instrument_is_checked_apart(self):
        import refraction_logs as study

        tables, _, starry = study.study()
        fixed = [row for row in tables["checks"][1] if "instrument fixed" in row["check"]]
        self.assertEqual(
            [(row["date"], row["readings"]) for row in fixed], [("November 11, 1586", 6)]
        )
        self.assertTrue(
            all(record["by_declination"] is None for record in starry if record["instrument"])
        )

    def test_the_summary_sets_the_sun_beside_the_table_with_its_own_parallax(self):
        import refraction_logs as study

        tables, _, _ = study.study()
        _, rows = tables["summary"]
        for row in rows:
            if row["case"].startswith("Spica"):
                self.assertEqual(row["with_tycho_parallax_minus_tycho_sun_arcmin"], "")
            else:
                raised = float(row["with_tycho_parallax_minus_tycho_sun_arcmin"]) - float(
                    row["minus_tycho_sun_arcmin"]
                )
                self.assertGreater(raised, 2.7)
                self.assertLess(raised, 2.9)

    def test_the_summary_has_one_row_for_each_case_and_range(self):
        import refraction_logs as study

        tables, _, _ = study.study()
        fields, rows = tables["summary"]
        self.assertEqual(fields[:3], ["case", "altitudes_degrees", "readings"])
        cases = {(row["case"], row["altitudes_degrees"]) for row in rows}
        self.assertEqual(len(cases), len(rows))
        self.assertIn(("Spica, declination and altitude", "4 to 18"), cases)
        self.assertIn(("Sun, March 10, 1587, azimuth and altitude", "0 to 4"), cases)

    def test_the_summary_separates_the_two_pinnules_of_march_10(self):
        import refraction_logs as study

        tables, _, _ = study.study()
        _, rows = tables["summary"]
        readings = {
            row["case"].rsplit(", ", 1)[1]: row["readings"]
            for row in rows
            if row["case"].endswith("pinnule") and row["altitudes_degrees"] == "4 to 18"
        }
        self.assertEqual(readings, {"former pinnule": 23, "other pinnule": 8})

    def test_the_places_set_the_log_beside_modern_values(self):
        import refraction_logs as study

        tables, _, _ = study.study()
        _, rows = tables["places"]
        self.assertEqual(len(rows), 4)
        spica = rows[0]
        self.assertEqual(spica["log_arcmin"], "-537.50")
        self.assertAlmostEqual(
            float(spica["modern_arcmin"]) - float(spica["log_arcmin"]),
            float(spica["modern_minus_log_arcmin"]),
            places=2,
        )

    def test_a_component_of_the_printed_table_becomes_a_vertical_refraction(self):
        import refraction_logs as study

        # A lift of 600 arcseconds at 5 degrees shortens Spica's southern declination
        # by a component, and that component returns the lift.
        declination = -(8 + 57.5 / 60)
        component = study.declination_component(5.0, declination, 600.0)
        self.assertGreater(component, 400)
        self.assertLess(component, 600)
        self.assertAlmostEqual(study.vertical(5.0, declination, component), 600.0, delta=0.01)


if __name__ == "__main__":
    unittest.main()

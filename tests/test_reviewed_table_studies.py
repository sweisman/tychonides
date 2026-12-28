"""Checks for the source choices shared by the extended historical comparisons."""

import csv
import json
import sqlite3
import sys
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))


def read(name):
    with (EXAMPLES / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ReviewedTableStudies(unittest.TestCase):
    def test_changed_table_context_cannot_pass_an_exact_quantity_check(self):
        from checked_study_context import check_context, has_study_contexts

        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(
                "CREATE TABLE metadata(key TEXT,value_json TEXT);"
                "CREATE TABLE contexts(context_id TEXT,scope_id TEXT,value_json TEXT);"
                "CREATE TABLE quantity_contexts(id TEXT,context_id TEXT,scope_id TEXT);"
                """INSERT INTO metadata VALUES ('release_id','"tychonides-1.4.9"');"""
                "INSERT INTO quantity_contexts VALUES ('q','c','s');"
            )
            context = {
                "study": "coordinate-tables",
                "review": "study_context",
                "argument_degrees": "172",
            }
            db.execute("INSERT INTO contexts VALUES ('c','s',?)", (json.dumps(context),))
            self.assertTrue(has_study_contexts(db))
            self.assertTrue(
                check_context(db, "q", "coordinate-tables", {"argument_degrees": "172"})
            )
            with self.assertRaisesRegex(ValueError, "argument_degrees"):
                check_context(db, "q", "coordinate-tables", {"argument_degrees": "173"})
            with self.assertRaisesRegex(ValueError, "found 0"):
                check_context(db, "q", "equation-of-time", {})

    def test_uncertain_operations_and_the_two_descension_readings_stay_separate(self):
        from recomputed_tables import rows

        result = list(rows())
        group = [r for r in result if r["table"] == "Origanus Tychonic"]
        self.assertEqual(sum(r["printed_minus_reference"] is None for r in group), 40)
        boundary = [
            r
            for r in result
            if r["table"] == "Longomontanus oblique_descension" and r["argument_degrees"] == 270
        ]
        self.assertEqual(sorted(r["printed"] for r in boundary), [827520, 1187520])
        self.assertEqual(boundary[0]["reference"], boundary[1]["reference"])
        (alternative,) = [r for r in result if r["unamended_minus_reference"] is not None]
        self.assertAlmostEqual(
            alternative["unamended_minus_reference"] - alternative["printed_minus_reference"], 600
        )
        self.assertAlmostEqual(alternative["printed_minus_reference"], 68.78212, places=3)

    def test_danica_sexagesimal_radius_and_alternative_venus_measurement(self):
        from planet_size_comparisons import comparisons

        data = list(comparisons(None))
        radii = {
            r["body"]: r["study_value"]
            for r in data
            if r["measurement"] == "physical radius, Earth radii"
        }
        self.assertEqual(radii, {"Sun": "5807/1000", "Moon": "161/600"})
        self.assertEqual(len(data), 778)
        self.assertEqual(
            sum(r["variant"] == "alternative" and r["body"] == "Venus" for r in data), 1
        )
        (mercury,) = [r for r in data if r["variant"] == "two alternative distances"]
        self.assertEqual(len(mercury["alternative_ratios"].split(" | ")), 2)
        self.assertIsNone(mercury["printed_over_reference"])

    def test_log_qualifiers_and_separate_limb_reads_at_the_meridian(self):
        from fractions import Fraction

        rows = read("lunar-clock-altitudes.csv")
        self.assertEqual(len(rows), 29)
        self.assertEqual(sum(r["part"] == "unspecified" for r in rows), 2)
        armillary = read("lunar-armillary-declinations.csv")
        self.assertEqual(Counter(Counter(r["clock_id"] for r in armillary).values()), {2: 9})
        jan = read("azimuth-january-1596.csv")
        transit = {
            (r["instrument"], r["part"]): Fraction(r["value_exact"])
            for r in jan
            if r["reference"] == "western limb at meridian"
        }
        for part in ("lower limb", "upper limb"):
            self.assertEqual(
                transit["steel instrument", part] - transit["revolving quadrant", part], 30
            )

    def test_ancient_cynosura_is_the_shoulder_and_the_present_pole_star_is_the_tail(self):
        from riccioli_star_distances import INPUT, compare

        cells = read(INPUT.name)
        self.assertEqual({r["second_hip"] for r in cells if r["second"] == "Cynosura"}, {"72607"})
        self.assertEqual(
            {
                r["first_hip"]
                for r in cells
                if r["first"] == "Polaris, now the last star of the Tail"
            },
            {"11767"},
        )
        results = list(compare(cells, None))
        (incomplete,) = [r for r in results if r["status"] != "exact"]
        self.assertTrue(incomplete["first_hip"] and incomplete["second_hip"])
        self.assertIsNone(incomplete["modern_1650_arcmin"])
        self.assertEqual(sum(r["modern_1650_arcmin"] is not None for r in results), 960)

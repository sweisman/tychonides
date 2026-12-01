"""The sizes and distances of the heavenly bodies in the Progymnasmata."""

import csv
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))

TABLES = ("bodies", "summary")
ORDER = [
    "Sun",
    "Moon",
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn",
    "stars of the first magnitude",
    "stars of the second magnitude",
    "stars of the third magnitude",
    "stars of the fourth magnitude",
    "stars of the fifth magnitude",
    "stars of the sixth magnitude",
    "New Star of 1572",
]


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class BodySizesSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import body_sizes_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            file = "body-sizes-bodies.csv"
            chosen.write(Path(scratch) / file, chosen.FIELDS, found)
            self.assertEqual(table(Path(scratch) / file), table(EXAMPLES / file))

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_a_figure_the_catalog_lacks_is_refused(self):
        import body_sizes_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            row = chosen.figure(db, (476, "Jupiter", "distance_in_semidiameters", 3990))
            self.assertEqual(row["expression"], "3990")
            with self.assertRaises(LookupError):
                chosen.figure(db, (476, "Jupiter", "distance_in_semidiameters", 5990))

    def test_the_bodies_stand_in_the_order_of_the_chapter(self):
        rows = records(EXAMPLES / "body-sizes-bodies.csv")
        self.assertEqual([row["body"] for row in rows], ORDER)
        self.assertEqual({row["printed_page"] for row in rows[:7]}, {"472", "474", "475", "476"})

    def test_each_figure_is_the_one_the_book_prints(self):
        rows = {row["body"]: row for row in records(EXAMPLES / "body-sizes-bodies.csv")}
        self.assertEqual(rows["Sun"]["diameter_arcseconds_exact"], "1860")
        self.assertEqual(rows["Sun"]["ratio_exact"], "389/75")
        self.assertEqual(rows["Sun"]["bulk_exact"], "139")
        self.assertEqual(rows["Moon"]["ratio_exact"], "49/170")
        self.assertEqual(rows["Moon"]["bulk_exact"], "1/42")
        self.assertEqual(rows["Venus"]["bulk_exact"], "6/37")
        self.assertEqual(rows["Venus"]["ancient_bulk_exact"], "1/36")
        self.assertEqual(rows["Mars"]["diameter_arcseconds_exact"], "100")
        self.assertEqual(rows["Mars"]["ratio_exact"], "127/300")
        self.assertEqual(rows["Jupiter"]["distance_semidiameters_exact"], "3990")
        self.assertEqual(rows["Saturn"]["ratio_exact"], "31/11")
        self.assertEqual(rows["stars of the first magnitude"]["ratio_exact"], "53/13")
        self.assertEqual(rows["stars of the fourth magnitude"]["bulk_exact"], "")
        self.assertEqual(rows["stars of the sixth magnitude"]["bulk_exact"], "1/3")
        self.assertEqual(rows["New Star of 1572"]["bulk_exact"], "723/2")
        for row in rows.values():
            self.assertTrue(
                row["diameter_id"] and row["distance_id"] and row["ratio_ids"], row["body"]
            )


class BodySizesGeometryTests(unittest.TestCase):
    def test_a_true_diameter_follows_from_an_apparent_one_and_a_distance(self):
        import body_sizes as study

        self.assertAlmostEqual(study.size(1150, 1860), 5.1851, delta=0.0002)
        self.assertAlmostEqual(study.size(60, 1980), 0.28798, delta=0.00002)

    def test_a_distance_follows_from_an_apparent_and_a_true_diameter(self):
        import body_sizes as study

        self.assertAlmostEqual(study.distance_for(study.size(1745, 100), 100), 1745, delta=1e-6)
        self.assertAlmostEqual(study.distance_for(Fraction(12, 5), 165), 6000.4, delta=0.2)

    def test_an_apparent_diameter_follows_from_a_radius_and_a_distance(self):
        import body_sizes as study

        self.assertAlmostEqual(study.apparent(695700.0, 149597870.7), 1918.46, delta=0.05)
        self.assertEqual(study.minutes(1860), "31′")
        self.assertEqual(study.minutes(130), "2′ 10″")
        self.assertEqual(study.minutes(45), "45″")

    def test_a_bulk_is_the_cube_of_a_diameter(self):
        import body_sizes as study

        self.assertAlmostEqual(study.bulk(Fraction(12, 5)), 13.824, delta=1e-9)


class BodySizesTableTests(unittest.TestCase):
    def test_tables_regenerate(self):
        import body_sizes as study

        with tempfile.TemporaryDirectory() as scratch:
            study.write_tables(Path(scratch))
            for name in TABLES:
                file = f"body-sizes-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_every_printed_diameter_stands_beside_its_recomputation(self):
        import body_sizes as study

        rows = records(FIGURES / "body-sizes-bodies.csv")
        self.assertEqual([row["body"] for row in rows], ORDER)
        for row in rows:
            again = study.size(float(row["distance_semidiameters"]), float(row["diameter_arcsec"]))
            self.assertAlmostEqual(
                float(row["recomputed_diameter"]), again, delta=6e-5, msg=row["body"]
            )
            excess = (float(row["printed_diameter"]) / again - 1) * 100
            self.assertAlmostEqual(
                float(row["printed_less_recomputed_percent"]), excess, delta=0.06
            )

    def test_only_jupiter_departs_from_its_own_inputs(self):
        rows = {row["body"]: row for row in records(FIGURES / "body-sizes-bodies.csv")}
        for body, row in rows.items():
            excess = abs(float(row["printed_less_recomputed_percent"]))
            if body == "Jupiter":
                self.assertGreater(excess, 45, body)
            else:
                self.assertLess(excess, 4, body)
        summary = {row["quantity"]: row for row in records(FIGURES / "body-sizes-summary.csv")}
        self.assertAlmostEqual(
            float(summary["distance at which Jupiter's two diameters agree"]["value"]),
            6000,
            delta=1,
        )

    def test_a_true_diameter_differs_as_the_apparent_one_and_the_distance_together(self):
        rows = records(FIGURES / "body-sizes-bodies.csv")[:7]
        for row in rows:
            both = float(row["apparent_over_modern"]) * float(row["distance_over_modern"])
            self.assertAlmostEqual(
                float(row["recomputed_over_modern"]) / both, 1, delta=2e-3, msg=row["body"]
            )


if __name__ == "__main__":
    unittest.main()

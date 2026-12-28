"""The solar and planetary distance scales of Tycho and Longomontanus."""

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

TABLES = ("checks", "sun-table", "parallax-tables", "planets", "solar")


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class DistanceScaleSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import distance_scale_select as chosen

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            found = chosen.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            file = "distance-scale-inputs.csv"
            chosen.write(Path(scratch) / file, chosen.FIELDS, found)
            self.assertEqual(table(Path(scratch) / file), table(EXAMPLES / file))

    def test_selection_counts(self):
        rows = records(EXAMPLES / "distance-scale-inputs.csv")
        counts = {}
        for row in rows:
            counts[row["group"]] = counts.get(row["group"], 0) + 1
        self.assertEqual(
            counts,
            {
                "figure": 52,
                "tycho parallax": 273,
                "tycho distance, parts": 37,
                "tycho distance, radii": 37,
                "longomontanus parallax": 93,
                "solar editorial variant": 1,
            },
        )
        self.assertEqual(len({row["id"] for row in rows}), len(rows))


class DistanceScaleStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import distance_scale

        cls.tables = distance_scale.study()

    def lines(self, name):
        return self.tables[name][1]

    def test_published_tables_match_the_calculation(self):
        import distance_scale

        with tempfile.TemporaryDirectory() as scratch:
            distance_scale.write_tables(Path(scratch))
            for name in TABLES:
                file = f"distance-scale-{name}.csv"
                self.assertEqual(table(Path(scratch) / file), table(FIGURES / file), file)

    def test_december_worksheet_distance(self):
        line = self.lines("planets")[0]
        self.assertEqual(line["case"], "Mars, December 26, 1582")
        self.assertEqual(line["recomputed_radii"], "720.90")
        self.assertEqual(line["proportion"], "0.63127")
        self.assertEqual(line["de441_proportion"], "0.64015")

    def test_proportion_times_each_solar_distance(self):
        for line in self.lines("planets"):
            proportion = float(line["proportion"])
            for scale in (1142, 1150, 1288):
                self.assertAlmostEqual(
                    float(line[f"at_{scale}_radii"]),
                    proportion * scale,
                    delta=0.06,
                    msg=line["case"],
                )

    def test_longomontanus_reduction_follows_tychos_parallax(self):
        found = {line["check"]: float(line["difference"]) for line in self.lines("checks")}
        self.assertLess(abs(found["parallax at 35° 22½′ in Tycho's table, mean distance"]), 0.5)
        self.assertLess(found["parallax at 35° 22½′ and his own 1,288"], -15)

    def test_solar_tables_follow_their_stated_distances(self):
        for line in self.lines("parallax-tables"):
            if line["column"] == "p. 281":
                self.assertAlmostEqual(float(line["greatest_difference_arcsec"]), 4.83)
            else:
                self.assertLess(float(line["greatest_difference_arcsec"]), 2.0, line["column"])
        flagged = [
            line["degrees_from_apogee"]
            for line in self.lines("sun-table")
            if abs(float(line["parts_difference"])) > 1.5
        ]
        self.assertEqual(flagged, [70, 90])

    def test_riccioli_sums(self):
        sums = [line for line in self.lines("checks") if line["author"].endswith("in Riccioli")]
        self.assertEqual(len(sums), 8)
        self.assertEqual(sum(1 for line in sums if float(line["difference"]) == 0), 7)


if __name__ == "__main__":
    unittest.main()

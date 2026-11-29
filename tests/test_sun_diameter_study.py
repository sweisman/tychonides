"""The tables of the Sun's diameter regenerate from their committed inputs."""

import csv
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
CATALOG = os.environ.get("TYCHONIDES_CATALOG")
sys.path.insert(0, str(EXAMPLES))


def table(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source))


class SunDiameterSelectionTests(unittest.TestCase):
    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the unpacked catalog to run")
    def test_input_file_matches_the_catalog(self):
        import sun_diameter_select

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            rows = sun_diameter_select.select(db)
        with tempfile.TemporaryDirectory() as scratch:
            name = "sun-diameter-inputs.csv"
            sun_diameter_select.write(Path(scratch) / name, sun_diameter_select.FIELDS, rows)
            self.assertEqual(table(Path(scratch) / name), table(EXAMPLES / name))

    def test_a_printed_label_drops_the_gloss_of_the_edition(self):
        import sun_diameter_select

        label = sun_diameter_select.label
        self.assertEqual(
            label("Ptolemæus, & Alfraganus [Ptolemy; al-Farghānī]"), "Ptolemæus, & Alfraganus"
        )
        self.assertEqual(label("Nobis (Ourselves)"), "Nobis")
        self.assertEqual(label("— media *(mean eccentricity)*"), "— media")
        self.assertEqual(label("Longomontanus"), "Longomontanus")


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class SunDiameterStudyTests(unittest.TestCase):
    def test_published_tables_regenerate_from_committed_inputs(self):
        import sun_diameter

        with tempfile.TemporaryDirectory() as scratch:
            sun_diameter.write_tables(Path(scratch))
            produced = sorted(path.name for path in Path(scratch).iterdir())
            self.assertEqual(
                produced, sorted(path.name for path in FIGURES.glob("sun-diameter-*.csv"))
            )
            for name in produced:
                self.assertEqual(table(Path(scratch) / name), table(FIGURES / name), name)

    def test_every_printed_row_has_a_name(self):
        import sun_diameter

        rows = table(EXAMPLES / "sun-diameter-inputs.csv")[1:]
        printed = {row[1] for row in rows if row[0] in ("authorities", "gnomon")}
        self.assertEqual(printed - set(sun_diameter.NAMES), set())

    def test_an_image_gives_the_diameter_once_the_aperture_is_taken_off(self):
        import sun_diameter

        # An image of 174 parts through an aperture of 32, on a board 15,700 parts away.
        self.assertAlmostEqual(sun_diameter.pinhole(32, 174, 15700), 1865.56, delta=0.05)

    def test_sizes_at_the_apsides_give_the_eccentricity_of_the_distance(self):
        import sun_diameter

        self.assertAlmostEqual(sun_diameter.eccentricity(1800, 1920), 120 / 3720)

    def test_an_eccentric_circle_is_seen_from_off_its_centre(self):
        import sun_diameter

        self.assertAlmostEqual(sun_diameter.circle_distance(0.03, 0), 0.97)
        self.assertAlmostEqual(sun_diameter.circle_distance(0.03, 180), 1.03)

    def test_local_noon_of_a_gregorian_date_is_a_julian_date(self):
        import sun_diameter

        self.assertEqual(sun_diameter.julian_date(date(2000, 1, 1), 0), 2451545.0)
        self.assertAlmostEqual(sun_diameter.julian_date(date(2000, 1, 1), 15), 2451545.0 - 1 / 24)

    def test_the_suns_distance_matches_a_worked_example(self):
        import sun_diameter

        # Meeus, Astronomical Algorithms, example 25.a: 13 October 1992 at 0h.
        self.assertAlmostEqual(sun_diameter.sun_distance(2448908.5)[0], 0.99766, places=5)


if __name__ == "__main__":
    unittest.main()

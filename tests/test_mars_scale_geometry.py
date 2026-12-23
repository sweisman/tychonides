"""The theory of Mars apart from the size of the system."""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
FIGURES = ROOT / "docs/figures"
sys.path.insert(0, str(EXAMPLES))

TOLERANCE_ARCSEC = 1e-6  # Far below any printed precision and far above rounding.


def records(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class ScaleGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import mars_scale_geometry

        cls.study = mars_scale_geometry
        cls.tables = mars_scale_geometry.study()

    def test_published_tables_match_the_calculation(self):
        for name, lines in self.tables.items():
            printed = [{field: str(value) for field, value in line.items()} for line in lines]
            self.assertEqual(printed, records(FIGURES / f"mars-scale-geometry-{name}.csv"), name)

    def test_a_common_factor_leaves_the_place_of_mars_unchanged(self):
        for line in self.tables["invariance"]:
            for field in (
                "greatest_change_in_longitude_arcsec",
                "greatest_change_in_latitude_arcsec",
                "keplerian_greatest_change_in_longitude_arcsec",
            ):
                self.assertLess(float(line[field]), TOLERANCE_ARCSEC, (line["scale"], field))
            self.assertLess(float(line["greatest_relative_change_in_distance"]), 1e-12)

    def test_parallax_follows_the_scale(self):
        found = {line["scale"]: line for line in self.tables["invariance"]}
        tycho = float(found["Tycho"]["greatest_horizontal_parallax_arcsec"])
        later = float(found["Longomontanus"]["greatest_horizontal_parallax_arcsec"])
        self.assertAlmostEqual(tycho / later, 1288 / 1150, places=3)

    def test_proportions_agree_and_sizes_do_not(self):
        proportions = [float(line["mars_orb_over_suns"]) for line in self.tables["proportions"]]
        sizes = [float(line["sun_in_earth_radii"]) for line in self.tables["proportions"]]
        self.assertLess(max(proportions) / min(proportions), 1.007)
        self.assertGreater(max(sizes) / min(sizes), 20)

    def test_leave_one_out_agrees_with_the_published_study(self):
        published = {
            line["opposition"]: line for line in records(FIGURES / "mars-withheld-folds.csv")
        }
        own = [line for line in self.tables["withheld"] if line["case"] == "as recorded"]
        self.assertEqual(len(own), 11)
        for line in own[:-1]:
            there = published[line["opposition"]]
            for field in ("withheld_printed_rms_arcmin", "withheld_refitted_rms_arcmin"):
                self.assertAlmostEqual(float(line[field]), float(there[field]), delta=0.01)

    def test_the_fitted_proportion_does_not_follow_the_correction(self):
        for sample in self.study.SAMPLES:
            shifts = [
                float(line["annual_orb_shift_percent"])
                for line in self.tables["fits"]
                if line["sample"] == sample and line["annual_orb_shift_percent"]
            ]
            self.assertEqual(len(shifts), 6)
            self.assertLess(max(shifts) - min(shifts), 0.02, sample)

    def test_the_printed_correction_of_1595(self):
        row = next(
            line
            for line in self.tables["rows"]
            if line["longitude_id"] == "assertion-v12-f9acb381e9dd52684f3f"
        )
        self.assertAlmostEqual(float(row["parallax_in_longitude_tycho_arcsec"]), -63.0, delta=0.5)


if __name__ == "__main__":
    unittest.main()

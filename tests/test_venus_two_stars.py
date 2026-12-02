"""Checks on the two circle intersections and the December 12 solar reduction."""

import csv
import importlib.util
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("scipy"), "study needs analysis dependencies")
class VenusTwoStarsTests(unittest.TestCase):
    def test_both_branches_against_the_spherical_cosine_rule(self):
        import venus_two_stars as study

        centers, solutions = study.study()
        self.assertEqual(len(centers), 10)
        self.assertEqual(len(solutions), 10)
        for row in solutions:
            lon, lat = map(math.radians, (row["lon_deg"], row["lat_deg"]))
            stars = [
                s
                for s in centers
                if (s["catalog"], s["star_refraction"]) == (row["catalog"], row["star_refraction"])
            ]
            self.assertEqual(len(stars), 2)
            for s in stars:
                a, b = map(math.radians, (s["star_lon_deg"], s["star_lat_deg"]))
                cosine = math.cos(lat) * math.cos(b) * math.cos(lon - a) + math.sin(lat) * math.sin(
                    b
                )
                self.assertAlmostEqual(math.degrees(math.acos(cosine)), s["reading_deg"], places=9)
            if row["branch"] == "low":
                self.assertLess(row["lat_deg"], -1.4)
                self.assertAlmostEqual(row["altitude_deg"], 15.5, delta=0.1)
            else:
                self.assertGreater(row["altitude_deg"], 66)
                self.assertNotIn("solar_longitude_deg", row)
        self.assertLess(centers[0]["printed_north_minus_reading_arcmin"], -140)
        self.assertLess(centers[1]["printed_north_minus_reading_arcmin"], -100)

    def test_historical_arithmetic_and_exports(self):
        import venus_two_stars as study

        self.assertAlmostEqual(study.danica_epoch()[0] * 60, 8.818, delta=0.001)
        printed = study.solar(study.PRINT_LON, study.PRINT_LAT)
        self.assertAlmostEqual(printed["solar_longitude_deg"], 270 + 43 / 60)
        self.assertAlmostEqual(printed["solar_minus_table_arcmin"], 2 / 3)
        stars, solutions = study.study()
        self.assertAlmostEqual(solutions[0]["solar_minus_table_arcmin"], -0.293, places=3)
        self.assertAlmostEqual(solutions[0]["spherical_minus_table_arcmin"], 0.759, places=3)
        for name, rows in (("stars", stars), ("solutions", solutions)):
            path = ROOT / "docs/figures" / f"venus-1610-two-stars-{name}.csv"
            with path.open(newline="") as stream:
                saved = list(csv.DictReader(stream))
            for new, old in zip(rows, saved, strict=True):
                for k, value in old.items():
                    if k not in new:
                        self.assertEqual(value, "")
                    elif isinstance(new[k], float):
                        self.assertAlmostEqual(float(value), new[k], delta=1e-8)
                    else:
                        self.assertEqual(value, new[k])

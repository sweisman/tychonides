"""Selection, independent projection, recovery, and numerical tables for the Hven altitudes."""

import csv
import importlib.util
import math
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


@unittest.skipUnless(
    importlib.util.find_spec("scipy"), "stellar study needs the analysis dependencies"
)
class AnnualAberrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import stellar_aberration as study

        cls.study = study
        cls.rows, cls.fits, cls.pairs = study.study()
        cls.main = study.nights(cls.rows, 90)

    def test_eligible_dates_and_named_instruments(self):
        self.assertEqual(len(self.rows), 179)
        self.assertEqual(len(self.main), 41)
        self.assertEqual(len(set(r["date"] for r in self.main)), 25)
        self.assertEqual({r["hip"] for r in self.main}, {"65474", "49669"})
        self.assertEqual(len({self.study.group(r) for r in self.main}), 5)
        self.assertEqual(len(self.pairs), 15)
        same_day = [p for p in self.pairs if p["date"] == "1586-11-08" and p["hip"] == "49669"]
        self.assertEqual(len(same_day), 1)
        self.assertAlmostEqual(same_day[0]["difference_arcsec"], -75, delta=0.1)

    def test_independent_declination_projection(self):
        import numpy as np

        s = self.study
        places = {r["hip"]: s.hip_j2000(r) for r in s.read(s.HIP)}
        base = s.meridian.base
        for r in self.main:
            jd = s.logs.jd_ut(date.fromisoformat(r["date"]), 12)
            vec = base.precession(jd) @ base.star_direction(places[r["hip"]], jd)
            ra, dec = math.atan2(vec[1], vec[0]), math.asin(vec[2])
            # Dot product of the tangent toward increasing declination and
            # the observer's unit velocity, both on the equator of date.
            lam, tilt = np.radians([r["solar_longitude_deg"], base.mean_elements(jd)[2]])
            projected = (
                -math.sin(dec) * math.cos(ra) * math.sin(lam)
                + math.sin(dec) * math.sin(ra) * math.cos(lam) * math.cos(tilt)
                - math.cos(dec) * math.cos(lam) * math.sin(tilt)
            )
            self.assertAlmostEqual(projected, r["factor"], delta=0.0002)

    def test_recovers_injected_constant_with_year_and_season(self):
        s = self.study
        problem = []
        for r in self.main:
            zero = 300 * (int(r["year"]) - 1586) + len(r["instrument"]) * 20
            seasonal = 50 * math.sin(math.radians(r["solar_longitude_deg"]))
            problem.append(
                dict(r, residual_without_aberration_arcsec=zero + seasonal + s.K * r["factor"])
            )
        fit = s.fit(problem, "year and season")
        self.assertAlmostEqual(fit["fitted_k_arcsec"], s.K, places=7)
        self.assertLess(fit["date_jackknife_se_arcsec"], 1e-7)

    def test_published_tables_match_with_numeric_tolerance(self):
        labels = {
            "id",
            "volume",
            "page",
            "date",
            "hip",
            "instrument",
            "arcseconds",
            "culmination",
            "case",
            "model",
            "first_ids",
            "second_ids",
            "first_instrument",
            "second_instrument",
        }
        for name, rows in (
            ("rows", self.rows),
            ("fits", self.fits),
            ("instrument-pairs", self.pairs),
        ):
            path = ROOT / "docs" / "figures" / f"stellar-aberration-{name}.csv"
            with path.open(newline="", encoding="utf-8") as f:
                expected = list(csv.DictReader(f))
            self.assertEqual(len(rows), len(expected))
            for actual, saved in zip(rows, expected, strict=True):
                self.assertEqual(actual.keys(), saved.keys())
                for k, v in actual.items():
                    if k in labels:
                        self.assertEqual(str(v), saved[k])
                    else:
                        self.assertAlmostEqual(float(v), float(saved[k]), delta=0.00002)

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to verify source values")
    def test_candidate_readings_against_catalog(self):
        with closing(
            sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            checked = self.study.select(db)
        self.assertEqual({r["id"] for r in checked}, {r["id"] for r in self.rows})

"""Numerical and publication checks for the lunar and stellar comparisons."""

import json
import math
import os
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from datetime import date
from pathlib import Path

from examples import sky_measurements as sky


def published(name):
    return sky.read(sky.FIGURES / f"sky-{name}.csv")


class SkyGeometry(unittest.TestCase):
    def test_tychos_alternatives(self):
        first, *scenarios = sky.latitude_balance()
        self.assertEqual(first["south_declination_arcmin"], 19 * 60 + 7)
        self.assertEqual(first["apparent_latitude_arcmin"], 4 * 60 + 11)
        self.assertEqual(first["inferred_parallax_arcmin"], 47)
        self.assertEqual(first["residual_arcmin"], 14.5)
        for row in scenarios:
            self.assertEqual(row["residual_arcmin"], 0)
            terms = ["predicted_parallax_arcmin", "true_latitude_arcmin", "refraction_arcmin"]
            self.assertEqual(sum(first[k] != row[k] for k in terms), 1)

    def test_true_altitude_parallax(self):
        self.assertAlmostEqual(sky.parallax(0, 52), math.degrees(math.atan(1 / 52)) * 3600)
        self.assertAlmostEqual(sky.parallax(90, 52), 0)
        self.assertGreater(sky.parallax(45, 52), sky.parallax(45, 60))
        rows = published("parallax")
        self.assertEqual(len(rows), 930)
        self.assertEqual(
            Counter(r["distance_earth_radii"] for r in rows),
            {str(d): 93 for d in [1288, *range(52, 61)]},
        )
        alternatives = [
            (
                r["altitude_deg"],
                r["distance_earth_radii"],
                r["printed_arcsec"],
                r["editorial_arcsec"],
                r["conjectural"],
            )
            for r in rows
            if r["editorial_arcsec"]
        ]
        self.assertEqual(
            alternatives,
            [
                ("85", "52", "412", "352", "False"),
                ("86", "1288", "16", "11", "False"),
                ("89", "52", "609", "71", "True"),
            ],
        )
        self.assertEqual(max(abs(float(r["printed_minus_model_arcsec"])) for r in rows), 538.4156)
        for r in rows:
            model = sky.parallax(int(r["altitude_deg"]), int(r["distance_earth_radii"]))
            self.assertAlmostEqual(
                float(r["printed_minus_model_arcsec"]), int(r["printed_arcsec"]) - model, places=4
            )

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "Needs a local catalog")
    def test_catalog_parallax_panels_match_study(self):
        path = Path(os.environ["TYCHONIDES_CATALOG"]).resolve()
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            rows = sky.parallax_rows(db)
        self.assertEqual(
            [{key: str(value) for key, value in row.items()} for row in rows],
            published("parallax"),
        )

    def test_occultation_crossings(self):
        rows = list(sky.occultation())
        rising = [r["minutes_after_noon"] for r in rows if r["branch"] == "rising"]
        setting = [r["minutes_after_noon"] for r in rows if r["branch"] == "setting"]
        self.assertEqual(sorted(rising), rising)
        self.assertEqual(sorted(setting, reverse=True), setting)
        self.assertAlmostEqual(rising[1], 7 * 60 + 5.5, delta=0.1)
        self.assertAlmostEqual(rising[2], 7 * 60 + 54, delta=0.5)

    def test_equal_disk_limits(self):
        self.assertEqual(sky.disk(0), (0, 0))
        self.assertAlmostEqual(sky.disk(6)[0], 1 / 3)
        self.assertAlmostEqual(sky.disk(6)[1], 2 / 3 - math.sqrt(3) / (2 * math.pi))
        self.assertEqual(sky.disk(12), (0.5, 1))

    def test_separate_lunar_routes(self):
        examples = sky.lunar_examples()
        self.assertEqual(
            [r["calculated_arcsec"] - r["comparison_arcsec"] for r in examples],
            [-11, -12, 1657, 1815],
        )
        first, _, third, _ = sky.triangles()
        self.assertEqual(round(first["opposite_side"]), 6541)
        self.assertAlmostEqual(2 * third["derived_arcsec"] / 3600 + third["included_degrees"], 180)

    def test_spherical_direction(self):
        a, b, c = ({"lon": x, "lat": y} for x, y in [(0, 0), (90, 0), (45, 7)])
        self.assertAlmostEqual(sky.cross_track(a, b, c), 7)
        self.assertAlmostEqual(sky.cross_track(b, a, c), -7)
        self.assertLess(sky.altitude_pair(79.5, 23.05, 51 + 16 / 60), 0)
        self.assertGreater(sky.altitude_pair(79.5, 23.05, 51 + 18 / 60), 0)


class SkyPublication(unittest.TestCase):
    def test_dates_and_qualifications(self):
        rows = published("eclipses")
        self.assertEqual(len({r["context_id"] for r in rows}), 502)
        self.assertEqual(
            Counter(r["body"] for r in rows if r["extent_id"]), {"Sun": 135, "Moon": 229}
        )
        self.assertEqual(sum(bool(r["digits"]) for r in rows), 348)
        self.assertEqual(sum(bool(r["clock_id"]) for r in rows), 394)
        self.assertEqual(rows[-1]["year"], "2494")
        previous = {}
        for r in rows:
            body = r["body"]
            if r["calendar"] != "Gregorian" or not r["day"]:
                self.assertEqual(r["since_previous_days"], "")
                previous.pop(body, None)
                continue
            d = date(int(r["year"]), int(r["month"]), int(r["day"]))
            self.assertEqual(
                r["since_previous_days"], str((d - previous[body]).days) if body in previous else ""
            )
            previous[body] = d

    def test_limits(self):
        limits = published("limits")
        self.assertEqual(
            Counter(r["assessment"] for r in limits), {"later": 21, "supports": 16, "unpaired": 1}
        )
        july = [r for r in limits if r["year"] == "1652" and r["month"] == "7"]
        self.assertEqual(july[0]["month_argument_id"], july[1]["month_argument_id"])
        self.assertNotEqual(july[0]["forecast"], july[1]["forecast"])
        self.assertEqual(limits[-1]["report"], ">Aug1")

    def test_star_maps(self):
        places = published("stars")
        compared = [r for r in places if r["author"] == "riccioli" and r["earlier_ordinal"]]
        self.assertEqual(len(compared), 87)
        self.assertEqual(sum(r["same_class"] == "True" for r in compared), 84)
        self.assertEqual(len(published("alignment")), 15)
        content = (sky.FIGURES / "sky-atlas.html").read_text(encoding="utf-8")
        rows = json.loads(content.split("const rows=", 1)[1].split(";\n", 1)[0])
        self.assertEqual([r["lon_id"] for r in rows], [r["lon_id"] for r in places])
        self.assertTrue(all(r["mag"] in "123456" for r in rows))

    def test_separate_measurements_and_claims(self):
        self.assertEqual(len(published("precision")), 42)
        self.assertEqual(len(published("nova")), 6)
        self.assertEqual([r["comparison"] for r in published("fading")][3:-1], list("123456"))
        self.assertEqual(
            [r["gemma_minus_tycho_arcmin"] for r in sky.comet()], [-9.5, 6, 5, 5, 1, 12]
        )
        self.assertEqual(
            [r["candidate_arcmin"] for r in sky.comet() if r["candidate_arcmin"]],
            ["645 646", "743 745 736 738"],
        )

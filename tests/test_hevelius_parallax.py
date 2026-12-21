"""Independent checks of Danzig epochs, signs, exclusions and signal recovery."""

import importlib.util
import os
from pathlib import Path
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


@unittest.skipUnless(
    all(importlib.util.find_spec(p) for p in ("numpy", "scipy")), "analysis extras"
)
class DanzigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import hevelius_parallax as hp

        cls.hp = hp
        cls.rows = hp.read(hp.FIG / "hevelius-parallax-design.csv")
        cls.pos = hp.Positions()

    def test_epochs_and_clock_inversion(self):
        hp = self.hp
        self.assertEqual(hp.midnight("2000-01-01"), 2451544.5)
        for d in hp.DAYS["Venus"]:
            ut = hp.instant(d, 5 * 3600) - hp.midnight(d)
            self.assertEqual(ut < 0.5, d in hp.MORNING)
        d = "1672-11-27"
        raw = hp.instant(d, 7 * 3600 + 38 * 60)
        self.assertAlmostEqual(hp.time_shift(24608, raw, 45 * 3600 + 25 * 60), 697, delta=1)
        self.assertAlmostEqual(
            self.pos.transit("1662-03-21"),
            float(next(r["jd"] for r in self.rows if r["meridian"] == "True")),
            places=7,
        )

    def test_position_cache_and_line_of_sight(self):
        hp = self.hp
        import numpy as np
        from scipy.interpolate import CubicSpline

        for spline in self.pos.splines.values():
            # Predict the central sample without using it.
            x = spline.x
            keep = x != 0.5
            v = CubicSpline(x[keep], spline(x[keep]))(0.5)
            self.assertLess(hp.sky.angle(v, spline(0.5)), 0.01)
        for r in self.rows:
            g = self.pos.predict(r["planet"], r["day"], float(r["jd"]), int(r["hip"]))
            self.assertAlmostEqual(g["base"], float(r["observed"]) - float(r["res"]), places=5)
            self.assertAlmostEqual(
                g["modern"], g["factor"] * hp.ARC / hp.sky.AU_IN_EARTH_RADII / g["au"], delta=0.01
            )
            if not int(r["hip"]):
                self.assertAlmostEqual(g["factor"], -np.cos(np.deg2rad(g["altitude"])), delta=0.005)

    def test_duplicates_and_flags(self):
        self.assertEqual(len({r["id"] for r in self.rows}), 119)
        self.assertEqual(sum(r["same_star"] == "True" for r in self.rows), 59)
        self.assertEqual(sum(r["mars_including_cloud"] == "True" for r in self.rows), 27)
        for d, count in [("1660-11-10", 11), ("1660-11-13", 8)]:
            reg = [r for r in self.rows if r["day"] == d and r["hip"] == "49669"]
            self.assertEqual(len(reg), count)
            self.assertTrue(all(r["clock_id"] for r in reg))
        mars = [r for r in self.rows if r["day"] == "1672-11-27"]
        self.assertEqual(sum(r["cloud"] == "True" for r in mars), 3)
        self.assertFalse(any(r["same_star"] == "True" for r in mars))
        (alternate,) = [r for r in mars if r["alternate_id"]]
        self.assertNotIn(alternate["alternate_id"], {r["id"] for r in self.rows})
        self.assertEqual(float(alternate["alternate"]) - float(alternate["observed"]), -20)
        for hip, distance, sign in [("113963", -290, -1), ("8903", -475, 1)]:
            a = [r for r in mars if r["hip"] == hip]
            self.assertEqual(float(a[-1]["observed"]) - float(a[0]["observed"]), distance)
            self.assertGreater(sign * (float(a[-1]["factor"]) - float(a[0]["factor"])), 0.24)
        pairs = self.hp.read(self.hp.FIG / "hevelius-parallax-venus.csv")
        self.assertEqual(len({r["high"] for r in pairs}), 2)
        self.assertEqual(len({r["low"] for r in pairs}), 14)
        self.assertTrue(all(-4.2 < float(r["modern_dec"]) < -1.7 for r in pairs))

    def test_interval_weights_reproduce_the_fit(self):
        hp = self.hp
        rows = hp.read(hp.FIG / "hevelius-parallax-intervals.csv")
        self.assertEqual(len(rows), 20)
        for planet, expected in (("Mars", 168.44), ("Venus", -514.48)):
            groups = [r for r in rows if r["planet"] == planet]
            ss = hp.array(groups, "factor_ss")
            self.assertAlmostEqual(ss @ hp.array(groups, "all_K") / ss.sum(), expected, delta=0.01)
            if planet == "Mars":
                warned = hp.array([r for r in groups if r["cloud"] == "True"], "factor_ss")
                self.assertAlmostEqual(warned.sum() / ss.sum(), 0.955, delta=0.001)
        for r in rows:
            self.assertAlmostEqual(float(r["base"]) + float(r["res"]), float(r["observed"]))
            self.assertGreaterEqual(float(r["minutes"]), 15)

    def test_offset_projection_and_loss_of_rank(self):
        import numpy as np

        hp = self.hp
        x = np.array([0.2, 0.5, 0.4, -0.1])
        z = hp.columns(["a", "a", "b", "b"])
        w = hp.slope(x, z)
        self.assertAlmostEqual(w @ (x * 25 + z @ [270, -400]), 25)
        self.assertIsNone(hp.slope(np.array([1, 1, 2, 2]), z))
        for name, expected in (("Mars", 847), ("Mars all", 168), ("Venus", -514)):
            rows = [
                r
                for r in self.rows
                if r["planet"] == name.split()[0]
                and r["mars_including_cloud" if name == "Mars all" else "same_star"] == "True"
            ]
            result = hp.fit(name, rows)
            self.assertAlmostEqual(result["K"], expected, delta=0.51)

    def test_positive_detection_and_two_sided_false_positive_rates(self):
        hp = self.hp
        runs = hp.read(hp.FIG / "hevelius-parallax-recovery.csv")
        zero = {r["case"]: r for r in runs if r["signal"] == "0" and r["scenario"] == "60+30"}
        for label, k in [
            ("Tycho Mars 1582-83", 65),
            ("Tycho Mars 1587", 119),
            ("Mars", 3422),
            ("Mars all", 719),
            ("Venus", 1452),
            ("altitude common", 392),
            ("altitude split", 1031),
        ]:
            r = zero[label]
            self.assertAlmostEqual(float(r["threshold80"]), k, delta=0.51)
            self.assertAlmostEqual(float(r["coverage"]), 0.95, delta=0.012)
            self.assertAlmostEqual(float(r["detection"]), 0.025, delta=0.01)
            self.assertAlmostEqual(float(r["false_positive"]) + float(r["coverage"]), 1)
        self.assertTrue(all(float(r["threshold95"]) > float(r["threshold80"]) for r in runs))
        self.assertTrue(
            any(
                r["case"] == "altitude common"
                and r["scenario"] == "drift"
                and float(r["false_if_baseline"]) > 0.8
                for r in runs
            )
        )

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to verify source IDs")
    def test_catalog_keys(self):
        with closing(
            sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            for r in self.rows:
                value, role, event = db.execute(
                    "select value_exact,role,event_id from catalogue where id=? and source_id=?",
                    (r["id"], self.hp.SOURCE),
                ).fetchone()
                self.assertEqual(float(Fraction(value)), float(r["observed"]))
                self.assertEqual(role, r["role"])
                if r["clock_id"]:
                    (clock,) = db.execute(
                        "select value_exact from catalogue where event_id=? and id=?",
                        (event, r["clock_id"]),
                    ).fetchone()
                    self.assertEqual(float(Fraction(clock)), float(r["clock_s"]))

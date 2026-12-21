"""Regression checks for the 1859 experiment with the project's analysis extra."""

import csv
from importlib.util import find_spec
from pathlib import Path
import unittest

ANALYSIS = all(find_spec(k) for k in ("numpy", "astronomy"))
if ANALYSIS:
    import numpy as np
    from examples import aberration_1859 as study


@unittest.skipUnless(ANALYSIS, "requires analysis dependencies")
class AnnualMotion(unittest.TestCase):
    def test_geometry_is_not_an_apparent_place(self):
        for axis in "CTZ":
            self.assertAlmostEqual(study.geometry(0, 51, -12, axis)[0], 0, places=8)
        for t, expected in ((69, -0.956), (263, 0.966)):
            north = study.geometry(t, *study.GAMMA_DIRECTION, "Z")
            south = study.geometry(t, *study.GAMMA_DIRECTION, "C")
            np.testing.assert_allclose(north[:3], -np.array(south[:3]))
            self.assertAlmostEqual(north[1], expected, delta=0.03)

    def test_reversal_cancels_zero(self):
        a = dict(
            micrometer_A_revolutions=78.7,
            micrometer_B_revolutions=4.177,
            level_divisions_1=18.4,
            level_divisions_2=80.7,
            wire_number=16,
        )
        b = dict(a, micrometer_A_revolutions=82.267, level_divisions_2=80.5, wire_number=15)
        _, left = study.micrometer(a)
        _, right = study.micrometer(b)
        for zero in (188.14, 205):
            self.assertAlmostEqual(((left - zero) + (zero - right)) / 2, 78.94, delta=0.005)

    @staticmethod
    def artificial(k):
        rows = []
        for day in range(1, 10):
            for star, lev in enumerate((0.9, 0.6, 1)):
                x = np.sin(day + star)
                rows.append(
                    dict(
                        star=str(star),
                        day=f"1859-01-{day:02}",
                        observer="one",
                        position="direct",
                        channel="PT",
                        lever=lev,
                        t=day + star / 30,
                        dec=0,
                        lon=day,
                        x=x,
                        y=k * x + star * 123 + lev * (65 * np.sin(day) + day * 7),
                    )
                )
        return rows

    def test_joint_solution_and_minute_invariance(self):
        for k in (-17, 0, 23):
            a = self.artificial(k)
            fit = study.fit_sample(a)
            self.assertAlmostEqual(fit["K"], k)
            self.assertEqual(fit["contrasts"], 16)
            for i, r in enumerate(a):
                r["y"] += (i % 5) * 900 * r["lever"]
            ids, x, y = study.pairs(a)
            self.assertEqual(len(ids), 108)
            self.assertAlmostEqual(study.robust(x, y), k)
            y[3] += 36000
            self.assertLess(abs(study.robust(x, y) - k), 0.2)

    def test_no_independent_comparison(self):
        a = self.artificial(5)
        for i, r in enumerate(a):
            r["observer"] = str(i)
        self.assertEqual(len(study.repeats(a)), 0)
        self.assertNotIn("K", study.fit_sample(a))
        self.assertTrue(np.isnan(study.robust(np.zeros(3), np.ones(3))))

    def test_three_stars_remove_changing_rates(self):
        a = self.artificial(-11)
        for i, r in enumerate(a):
            r["y"] += r["lever"] * 900 * (i % 2)
            r["y"] += r["lever"] * 120 * np.sin(int(r["t"])) * (r["t"] % 1)
        ids, x, y = study.triples(a)
        self.assertEqual(len(ids), 36)
        np.testing.assert_allclose(y, -11 * x, atol=1e-8)
        a[2]["t"] += 1
        self.assertEqual(len(study.triples(a)[0]), 28)

    def test_time_and_block_boundaries(self):
        self.assertEqual(study.offset("1859-12-31"), 364)
        for site in "GP":
            t = study.epoch("1859-06-01", 178, site)
            self.assertTrue(151.48 < t < 152.5)
        a = self.artificial(18)
        ids, x, y = study.pairs(a)
        draws = np.ones((2, 26), dtype=int)
        draws[1, 0] = 0
        b = study.resample(a, ids, x, y, draws)
        self.assertAlmostEqual(b[0], 18)
        self.assertTrue(np.isnan(b[1]))

    def test_other_site_scale_only(self):
        a = self.artificial(13)
        ids, x, y = study.pairs(a)
        h = next(study.validate(a, ids, x, y, -13))
        self.assertEqual(h["K"], -13)
        self.assertAlmostEqual(h["rms"], 2 * h["null_rms"])

    def test_public_summary(self):
        path = Path(__file__).resolve().parents[1] / "docs/figures/annual-motion-1859.csv"
        with path.open() as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([r["channel"] for r in rows], list(study.CHANNELS))
        for r in rows:
            self.assertAlmostEqual(float(r["K"]), float(r["slope"]) * study.SPEED)
            self.assertLess(float(r["low"]), float(r["K"]))
            self.assertGreater(float(r["high"]), float(r["K"]))

    def test_selection_by_series(self):
        path = Path(__file__).resolve().parents[1] / "docs/figures/annual-motion-1859-coverage.csv"
        with path.open() as handle:
            rows = list(csv.DictReader(handle))
        common = set(study.NAMES)
        for c in study.CHANNELS:
            eligible = set()
            for r in rows:
                if r["channel"] != c:
                    continue
                self.assertEqual(
                    int(r["count"]), sum(int(r[f"month_{m:02}"]) for m in range(1, 13))
                )
                self.assertEqual(float(r["span"]) >= 90, r["eligible"] == "True")
                if r["eligible"] == "True":
                    eligible.add(r["star"])
            common &= eligible
        self.assertEqual(len(common), 13)

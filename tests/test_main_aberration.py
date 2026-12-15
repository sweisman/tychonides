"""Reproducible checks on Main's published calculation and the 1859 illustration."""

import importlib.util
import unittest
from datetime import date


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires analysis dependencies")
class MainAberrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examples import main_aberration

        cls.main = main_aberration

    def test_printed_solution_and_reconstructed_totals(self):
        k, (_, _, parallax) = self.main.solve(self.main.PRINTED)
        self.assertAlmostEqual(k, 20.335, places=3)
        self.assertAlmostEqual(parallax, -0.242, places=3)
        self.assertAlmostEqual(self.main.solve(self.main.PRINTED, False)[0], 20.342, places=3)
        blocks = self.main.read("main-table-iv-sums.csv")
        self.assertEqual([int(row["included_groups"]) for row in blocks], [27, 32, 32, 14])
        rebuilt = self.main.table_iv()
        self.assertEqual(rebuilt[0][0], 486)
        self.assertAlmostEqual(rebuilt[0][1], 113.430)
        self.assertAlmostEqual(rebuilt[1][3], 23.43641)
        self.assertAlmostEqual(self.main.solve(rebuilt)[0], 20.336939, places=6)

    def test_coverage_and_scale(self):
        import numpy as np

        rows = self.main.read("main-1859-design.csv")
        self.assertEqual([int(r["group"]) for r in rows], list(range(89, 107)))
        dates, weights, signal, fitted = self.main.design()
        self.assertEqual(sum(weights), 78)
        self.assertEqual(dates[np.argmin(signal)], date(1859, 3, 11))
        self.assertEqual(dates[np.argmax(signal)], date(1859, 9, 21))
        self.assertAlmostEqual(np.ptp(signal), 39.39238944)
        self.assertAlmostEqual(
            np.sqrt(np.average((signal - fitted) ** 2, weights=weights)), 0.007583, places=6
        )
        self.assertLess(max(abs(signal - fitted)), 0.025)
        _, _, unit, unit_fit = self.main.design(scale=1)
        np.testing.assert_allclose(signal, self.main.REFERENCE * unit)
        np.testing.assert_allclose(fitted, self.main.REFERENCE * unit_fit)

    def test_fit_uses_solar_longitude_and_group_counts(self):
        import math

        rows = self.main.read("main-1859-design.csv")
        _, weights, signal, fitted = self.main.design()
        angles = [math.radians(float(r["sun_deg"]) + float(r["sun_arcmin"]) / 60) for r in rows]
        for term in (lambda _: 1, math.sin, math.cos):
            projection = sum(
                w * e * term(t) for w, e, t in zip(weights, signal - fitted, angles, strict=True)
            )
            self.assertAlmostEqual(projection, 0, places=9)

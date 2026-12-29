"""Independent checks on the solar-hour alternatives to annual air."""

from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

if not all(find_spec(m) for m in ("numpy", "scipy", "astronomy")):
    raise unittest.SkipTest("Uses the project analysis dependencies.")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import numpy as np
import anomalous_refraction as ar


class SolarHour(unittest.TestCase):
    def test_peak(self):
        self.assertEqual(ar.peak_hour(0, -1), 0)
        self.assertEqual(ar.peak_hour(0, 1), 12)
        self.assertEqual(ar.peak_hour(1, 0), 18)
        self.assertEqual(ar.peak_hour(-1, 0), 6)

    def test_projection(self):
        clock = ar.local_terms(0, 60, 0, 30, True)
        self.assertAlmostEqual(clock["point_c"], 2)
        self.assertAlmostEqual(clock["layer_c"], 2 / np.cos(np.radians(30)))
        circle = ar.local_terms(0, 60, 0, 30, False)
        self.assertAlmostEqual(circle["layer_c"], circle["point_c"])
        self.assertAlmostEqual(circle["slope_c"], -np.tan(np.radians(30)))

    def test_two_daily_coefficients_per_date_reproduce_annual_clock_projection(self):
        e = np.radians(23.45)
        for t in (0, 0.125, 0.25, 0.53, 0.77):
            s, c = np.sin(2 * np.pi * t), np.cos(2 * np.pi * t) * np.cos(e)
            noon = np.arctan2(s * np.cos(e), np.cos(2 * np.pi * t))
            a = -np.cos(noon) * s + np.sin(noon) * c
            b = -np.sin(noon) * s - np.cos(noon) * c
            for ra, dec in [(20, -10), (90, 50), (260, 58)]:
                local = ar.local_terms(ra, dec, t, 51, True)
                self.assertAlmostEqual(
                    a * local["point_s"] + b * local["point_c"],
                    ar.air.geometry(ra, dec, t, 51, True)["signal"],
                )

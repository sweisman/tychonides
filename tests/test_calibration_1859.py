"""Calibration checks use no catalog or ephemeris."""

from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

if not all(find_spec(m) for m in ("numpy", "scipy", "astronomy")):
    raise unittest.SkipTest("Uses the project analysis dependencies.")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import numpy as np
import calibration_1859 as c


class Calibration(unittest.TestCase):
    def test_clock_wrap(self):
        row = dict(day="1859-08-23", observer="Lp", page=116, id="i", event=1, star="Sirius")
        raw, corrected, reference, error = c.transit_fields("PT")
        values = {
            raw: "24.28",
            corrected: "24.72",
            reference: "37.45",
            error: "-27.27",
            "apparent_ra": "57.44",
        }
        seen = {1: dict(values=values, ids={reference: "a", error: "b"})}
        result = c.clock_links("PT", [row], seen)
        self.assertAlmostEqual(result[0]["closure"], -20)
        self.assertAlmostEqual(row["clock"], -27.28 * 15)
        self.assertAlmostEqual(row["instrument"], 0.44 * 15)

    def test_levels(self):
        levels = [
            dict(field="level_direct", value=s, source=c.obs.PARIS, day="1859-01-01")
            for s in ["1/2", "3/2", None]
        ]
        result = next(c.levels(levels))
        self.assertEqual((result["total"], result["numeric"]), (3, 2))
        self.assertAlmostEqual(result["span_arcseconds"], 0.4575)

    def test_annual_phase(self):
        phases = np.arange(12) * 2 * np.pi / 12
        co, _ = c.obs.solve(
            4 + 20 * np.sin(phases) - 3 * np.cos(phases),
            np.sin(phases),
            np.cos(phases),
            np.ones_like(phases),
        )
        np.testing.assert_allclose(co, [4, 20, -3])

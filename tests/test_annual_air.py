"""Independent calendar test of seasonal air in 1859."""

from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

if not all(find_spec(m) for m in ("numpy", "scipy", "astronomy")):
    raise unittest.SkipTest("Uses the project analysis dependencies.")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import numpy as np
import annual_air as air


class AnnualAir(unittest.TestCase):
    def test_calendar_directions(self):
        # At the equinox the reference points toward -y and -z.
        timing = air.geometry(0, 0, 0, 50, True)
        circle = air.geometry(0, 0, 0, 50, False)
        self.assertAlmostEqual(timing["signal"], -np.cos(np.radians(23.45)))
        self.assertAlmostEqual(circle["signal"], np.sin(np.radians(23.45)))
        self.assertAlmostEqual(air.geometry(0, 50, 0, 50, False)["air_c"], 0)
        self.assertAlmostEqual(air.geometry(90, 0, 0.25, 50, True)["signal"], -1)

    def test_clock_and_intercepts(self):
        rows = []
        for t, day, z in [(0, "1859-03-21", 2), (0.25, "1859-06-21", 78)]:
            for name, ra in [("A", 0), ("B", 90)]:
                rows.append(
                    dict(
                        channel="GT",
                        star=name,
                        day=day,
                        observer="Smith",
                        position="",
                        ra=ra,
                        dec=0,
                        t=t,
                        raw=z + ra,
                        period=0,
                    )
                )
        rows[-1]["raw"] += 900
        ids, d = air.contrasts(rows)
        self.assertEqual(len(ids), 1)
        self.assertAlmostEqual(d["raw"][0], 0)
        self.assertAlmostEqual(d["signal"][0], -np.cos(np.radians(23.45)) - 1)

    def test_injections(self):
        rng = np.random.default_rng(123)
        names = air.TREND + air.SEASON + ("signal",)
        d = {k: rng.normal(size=150) for k in names}
        train = np.arange(150) < 100
        for signal in (0, 20, -21):
            y = signal * d["signal"] - 15 * d["air_c"] + 3 * d["curve_s"]
            co, e = air.fit(d, names, y, train, ~train)
            self.assertAlmostEqual(co["signal"], signal)
            np.testing.assert_allclose(e, 0, atol=1e-10)

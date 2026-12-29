"""Mathematical checks on the inverse circle calculation."""

import itertools
from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

if not all(find_spec(m) for m in ("numpy", "scipy", "astronomy")):
    raise unittest.SkipTest("Uses the project analysis dependencies.")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import numpy as np
import required_refraction as inv


class RequiredRefraction(unittest.TestCase):
    def test_identical_heights(self):
        shared, free = inv.capacity(45, 45, 0)
        self.assertAlmostEqual(shared, 0)
        self.assertAlmostEqual(free, 4)
        shared, free = inv.capacity(45, -45, 0)
        self.assertAlmostEqual(shared, 4)
        self.assertAlmostEqual(free, 4)

    def test_rounding_extremes(self):
        for a, b in [(23.1, 19.6), (-13.2, -11.2), (-22.1, 20.5)]:
            shared, free = inv.capacity(a, b)
            for lo, hi, s, t, u, v in itertools.product((-1, 1), repeat=6):
                x, y = np.tan(np.radians([a + 0.05 * lo, b + 0.05 * hi]))
                self.assertLessEqual(abs((s - t) * (x - y)), shared + 1e-14)
                self.assertLessEqual(abs((s - t) * x - (u - v) * y), free + 1e-14)

    def test_blocks(self):
        rows = [dict(day=d, observer="A", position="") for d in (1, 1, 2, 2)]
        ids = np.array([[0, 1, 2, 3]])
        np.testing.assert_array_equal(inv.session_matrix(rows, ids), [[1, -1]])
        rows[2]["observer"] = "B"
        with self.assertRaises(ValueError):
            inv.session_matrix(rows, ids)

    def test_injections(self):
        rng = np.random.default_rng(1859)
        v = rng.normal(size=(90, 15))
        x = np.column_stack([v, v[:, 0], v[:, 4]])
        signal = rng.normal(size=90)
        for scale in [0, -20, 20]:
            recovered, rank, _, _ = inv.free_fit(
                x @ rng.normal(size=17) + scale * signal, signal, x
            )
            self.assertEqual(rank, 15)
            self.assertAlmostEqual(recovered, scale)
        with self.assertRaises(ValueError):
            inv.free_fit(signal, v[:, 0], x)

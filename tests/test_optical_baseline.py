"""Geometry and optical controls with arbitrary distances."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

if not importlib.util.find_spec("numpy"):
    raise unittest.SkipTest("Requires NumPy")
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import optical_baseline as ob


class Baseline(unittest.TestCase):
    def test_rays(self):
        target = np.array([5.0, 10.0, 5000.0])
        sites = np.array([[0.0, 0.0, 1.0], [0.6, 0.0, 0.8], [0.0, 0.6, 0.8]])
        rays = target - sites
        fitted = ob.intersect(sites, rays)
        np.testing.assert_allclose(fitted["point"], target, atol=1e-5, rtol=0)
        self.assertLess(fitted["miss"], 1e-6)
        for broken in (np.ones_like(rays), -rays, np.zeros_like(rays)):
            with self.assertRaises(ValueError):
                ob.intersect(sites, broken)

    def test_signed_pair_and_cross_check(self):
        sites = np.array([[-0.25, 0, 0], [0.25, 0, 0]])
        rays = [np.array([0.25, 0, 20000]), np.array([-0.25, 0, 20000])]
        result = ob.signed_pair(sites, rays)
        self.assertAlmostEqual(result["projected"], 0.5)
        self.assertAlmostEqual(result["parallax"], ob.ARC / 20000, places=6)
        self.assertAlmostEqual(result["cross"], 0.0)
        self.assertAlmostEqual(ob.signed_pair(sites, rays[::-1])["parallax"], -result["parallax"])
        self.assertEqual(ob.signed_pair(sites, [rays[0]] * 2)["parallax"], 0.0)
        self.assertAlmostEqual(ob.signed_pair(sites[::-1], rays[::-1])["along"], result["along"])
        with self.assertRaises(ValueError):
            ob.signed_pair([[0, 0, 0], [0, 0, 1]], rays)

    def test_synchronized_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "sites.csv"
            sample = "group,epoch,x,y,z,dx,dy,dz\na,t,0,0,1,0,0,99\na,t,0.6,0,0.8,-0.6,0,99.2\n"
            file.write_text(sample, encoding="utf8")
            (result,) = ob.reduce_groups(file, "sites")
            self.assertAlmostEqual(result["distance"], 100)
            for wrong in ("a,u,0.6", "a,,0.6"):
                file.write_text(sample.replace("a,t,0.6", wrong), encoding="utf8")
                with self.assertRaises(ValueError):
                    list(ob.reduce_groups(file, "sites"))

    @unittest.skipUnless(importlib.util.find_spec("scipy"), "Uses SciPy")
    def test_plate_recovery(self):
        xy = np.array([[0, 0], [20, 0], [0, 30], [12, 12], [20, 22], [21, 30]])
        sky = ob.unit(np.c_[xy[:, 1] * 0.02, xy[:, 0] * 0.03, np.ones(len(xy))])
        direction, err = ob.plate(xy, sky, [10, 15], [0, 0, 1])
        np.testing.assert_allclose(direction, ob.unit([0.3, 0.3, 1.0]), atol=1e-10)
        self.assertLess(err, 1e-6)
        with self.assertRaises(ValueError):
            ob.plate(xy, sky, [40, 60], [0, 0, 1])
        with self.assertRaises(ValueError):
            ob.plate(xy[:3], sky[:3], [2, 3], [0, 0, 1])

    def test_diurnal(self):
        t = np.arange(-4.0, 5.0)
        x = np.sin(t * 0.28)
        y = 4 + 1.5 * t + 0.1 * t * t + 17 * x
        self.assertAlmostEqual(ob.single(t, x, y)["parallax"], 17)
        with self.assertRaises(ValueError):
            ob.single(t, t, y)

    def test_trials(self):
        for r in ob.trials():
            self.assertAlmostEqual(r["recovered"], r["injected"], places=6)
            self.assertLess(r["miss"], 1e-7)

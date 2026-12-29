"""Dates, held-out star settings and Mars geometry."""

import importlib.util
import sys
import unittest
from pathlib import Path

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import leo_controls as leo
import optical_records


class LeoControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = leo.optical.read_pairs()
        cls.rows, cls.changes = leo.review(cls.source)
        cls.laws = leo.ref.models()
        cls.stars = list(leo.settings(cls.rows, cls.laws))

    def test_reverse_screen(self):
        def stellar(rows, suffix):
            return [r["line"] for r in rows if r["body"] == leo.STARS and r["day"].endswith(suffix)]

        self.assertEqual(len(self.changes), 202)
        self.assertTrue(all(r["screen"][4:] == r["revised"][4:] for r in self.changes))
        self.assertFalse(stellar(self.rows, "-01-14"))
        self.assertEqual(len(stellar(self.source, "-03-09")), 20)
        self.assertEqual(len(stellar(self.source, leo.MARCH)), 13)
        self.assertEqual(stellar(self.rows, leo.MARCH), [5508, *range(6615, 6626)])
        self.assertEqual(len(stellar(self.rows, "1688-03-09")), 8)
        for d, count in (("1679-01", 0), ("1681-03", 47)):
            self.assertEqual(
                sum(r["body"] == leo.STARS and r["day"].startswith(d) for r in self.rows), count
            )

    def test_previous_transfer(self):
        reference = {int(r["line"]): r["remainder"] for r in optical_records.greenwich()}
        self.assertEqual({r["line"]: r["residual"] for r in leo.earlier(self.source)}, reference)
        changes = {(r["test"], r["body"]): r for r in leo.impact(self.source, self.rows)}
        self.assertEqual(changes["earlier", "Mars"]["after"], 210)
        self.assertEqual(changes["earlier", "Mars"]["median_abs_after"], 16)
        self.assertEqual(changes["controls", "Fixed stars"]["changed"], 30)

    def test_clocks_and_holdout(self):
        group = {r["line"]: r for r in self.stars}
        self.assertEqual(group[6625]["seconds"], 30300)
        self.assertEqual(group[5508]["seconds"], 64560)
        self.assertNotIn("Bennett", group[6619])
        self.assertAlmostEqual(group[5508]["annual"] - group[7418]["annual"], -3.806, places=3)
        self.assertAlmostEqual(group[5508]["Bennett"] - group[7418]["Bennett"], 23.491, places=3)
        before = list(leo.predictions(self.stars))
        after = list(
            leo.predictions([dict(r, screw_arc=0) if r["line"] == 5508 else r for r in self.stars])
        )
        self.assertEqual([r["predicted"] for r in before], [r["predicted"] for r in after])
        for r in before:
            if r["law"] == "Bennett" and not r["annual"]:
                self.assertAlmostEqual(
                    r["residual"], 12.08 if r["field"] == "diagonal" else 10.63, places=2
                )

    def test_mars(self):
        rows = list(leo.mars(self.laws))
        self.assertEqual(len(rows), 30)
        march = [r for r in rows if r["day"] == leo.MARCH]
        self.assertEqual(len(march), 14)
        self.assertAlmostEqual(march[-1]["readings"], -142.732, places=3)
        self.assertAlmostEqual(march[-1]["Tycho"], -203.261, places=3)

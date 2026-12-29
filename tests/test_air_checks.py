"""Historical refraction checks, including signs, shared dates and held-out mornings."""

import importlib.util
from pathlib import Path
import sys
import unittest

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import air_checks as air


class AirChecks(unittest.TestCase):
    def test_march(self):
        rows = list(air.march(air.ref.models()))
        for scale, expected in (("tycho", 13.001), ("x20", -208.499)):
            group = [r for r in rows if r["law"] == "Tycho" and r["scale"] == scale]
            self.assertEqual(len(group), 10)
            self.assertAlmostEqual(sum(r["net"] for r in group) / 10, expected, places=2)
            for r in group:
                self.assertAlmostEqual(r["net"], r["parallax"] + r["air"])
                self.assertAlmostEqual(r["predicted"], r["vacuum"] + r["net"])

    def test_gamma_and_upper_south(self):
        def row(name, z, npd, event):
            return dict(
                name=name,
                event=event,
                day="1859-12-21",
                page=147,
                register="circle",
                source="airy-greenwich-1859",
                ids={},
                values=dict(apparent_zd_south=z, geocentric_npd=npd),
            )

        sights = list(
            air.passages(
                [
                    row("gamma", "-96.56", "138585.41", "a"),
                    row("gamma S.P", "-277016.65", "-138583.22", "b"),
                    row("x", "3600", "142283", "c"),
                    row("x S. P", "-280765", "-142283", "d"),
                    row("y", "3600", "142283", "e"),
                ],
                air.ref.models(),
            )
        )
        self.assertEqual(len(sights), 4)
        pairs = {r["star"]: r for r in air.pairs(sights)}
        self.assertAlmostEqual(pairs["gamma"]["none"], 250.79)
        self.assertAlmostEqual(pairs["gamma"]["Greenwich"], 2.19)
        self.assertAlmostEqual(pairs["x"]["Greenwich"], 0)
        self.assertGreater(
            pairs["x"]["Bennett"],
            pairs["x"]["none"] - air.ref.models()["Bennett"][0](pairs["x"]["low_height"]),
        )

        for r in sights:
            r["to_mean"] = -6.85 if r["kind"] == "upper" else -6.66
        annual = {(r["star"], r["adjust"]): r for r in air.annual(sights)}
        self.assertAlmostEqual(annual["gamma", 1]["Greenwich"], 2.0)
        self.assertAlmostEqual(annual["gamma", 0]["Greenwich"], 2.19)
        sights[1]["day"] = "1859-12-23"
        self.assertEqual([r["star"] for r in air.pairs(sights)], ["x"])

    def test_sextant_candidates(self):
        rows = list(air.nearby_controls())
        jan = [r for r in rows if r["target"] == "1679-01-14"]
        self.assertEqual(len(jan), 29)
        self.assertEqual(min(abs(r["days"]) for r in jan), 5)
        same = [r for r in rows if r["days"] == 0]
        self.assertEqual(len(same), 13)
        self.assertFalse(any(r["matches_degree"] for r in same))

    def test_omissions(self):
        rows = list(air.ref.spica())
        before = list(air.omissions(rows, air.ref.models()))
        day = rows[0]["day"]

        def held(group):
            return [r["expected"] for r in group if r["day"] == day and r["law"] == "readings"]

        self.assertTrue(held(before))
        rows[0]["lift"] += 1000
        after = list(air.omissions(rows, air.ref.models()))
        self.assertEqual(held(before), held(after))

    def test_leo(self):
        rows = list(air.leo(air.ref.models()))
        plain = [r for r in rows if r["law"] == "none"]
        self.assertEqual([r["printed"] for r in plain], [40, 10, 10, 15, 10, 20])
        self.assertTrue(all(abs(r["modeled"]) < 1e-6 for r in plain))

    def test_solar_minutes_are_not_degrees(self):
        source = [
            (
                "a",
                "Sun",
                1,
                "reading",
                "2400",
                369,
                dict(field="observed_zd", printed_scale="arcminute"),
            ),
            (
                "b",
                "Sun",
                1,
                "reduction",
                "1200",
                369,
                dict(field="refraction", printed_scale="arcminute"),
            ),
        ]
        (row,) = air.solar(source, air.ref.models())
        self.assertIsNone(row["height"])
        self.assertIsNone(row["arithmetic"])

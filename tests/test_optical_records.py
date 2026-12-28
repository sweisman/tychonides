"""The historical tests use no modern ephemeris or reference distance."""

import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if not all(importlib.util.find_spec(m) for m in ("numpy", "scipy")):
    raise unittest.SkipTest("Uses NumPy and SciPy")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import optical_records as study
import archive_angles as archive


class OpticalRecords(unittest.TestCase):
    def test_rotation(self):
        x = np.eye(3)
        y = x[[1, 2, 0]]
        np.testing.assert_allclose(study.rotation(x, y), y, atol=1e-10)
        self.assertGreater(np.linalg.det(study.rotation(x, -y)), 0.99)
        self.assertAlmostEqual(study.arc(x[0], x[1]), 90 * 60)

    def test_whole_loop(self):
        with patch.object(study.lm, "load_ephemeris", side_effect=AssertionError):
            train, test = study.mars_samples()
            self.assertTrue(all(r["julian_date"] < "1595" for r in train))
            self.assertEqual(len(test), 21)
            self.assertEqual(len({r["julian_date"] for r in test}), 16)
            self.assertAlmostEqual(sum(r["weight"] for r in test), 16)
            forecast, turns = study.loop(train, test)
            self.assertEqual(len(forecast), 63)
            self.assertEqual([t["train"] for t in turns], [0, 92, 90])
            altered = [dict(r) for r in train]
            for r in altered:
                if r["julian_date"] == "1585-01-24":
                    r["observed"] += 1
            _, newer = study.loop(altered, test)
            self.assertNotEqual(newer[1], turns[1])
            self.assertEqual(newer[2], turns[2])
            self.assertTrue(all(12 < t["arc_deg"] < 20 for t in turns))
            test[0]["observed"] += 1
            changed, other = study.loop(train, test)
            self.assertEqual(other, turns)
            self.assertEqual(forecast[0]["predicted"], changed[0]["predicted"])

    def test_endpoint_blocks(self):
        def item(i, group, code, value):
            return dict(
                id=str(i),
                block=group,
                code=code,
                value=value,
                page=300,
                line=i,
                named="",
                field="Hevelius" if not code else "other_author",
            )

        rows = [
            item(1, "a", "TO", 105),
            item(2, "a", "O", 107),
            item(3, "a", "C", 115),
            item(4, "a", "", 120),
            item(5, "a", "", 100),
            item(6, "b", "", 800),
            item(7, "b", "TE", 830),
            item(8, "", "TO", 870),
        ]
        groups = list(archive.pairs(rows))
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0]["observed_gap"], 4)
        self.assertEqual(groups[0]["computed_gap"], -5)
        self.assertEqual(groups[1]["observed_gap"], -30)
        self.assertEqual(groups[1]["computed_gap"], "")

    def test_rehearsal(self):
        clear = study.rehearse(0)
        distorted = study.rehearse(1)
        self.assertEqual(len(clear), len(distorted))
        self.assertGreater(len(clear), 4)
        self.assertLess(max(abs(r["along"]) for r in clear), 1e-7)
        self.assertGreater(max(abs(r["along"]) for r in distorted), 0.1)

    def test_unassigned_times_and_signed_corrections(self):
        controls = list(study.controls())
        self.assertEqual(len(controls), 28)
        self.assertEqual(sum(c["seconds_after_noon"] is None for c in controls), 8)
        data = list(study.rays())
        for r in data:
            self.assertAlmostEqual(r["mars_effect"] + r["star_effect"] + r["parallax"], r["net"])
        late = [
            a
            for a in data
            if a["law"] == "Tycho" and a["session"] == "toward setting" and a["hip"] == "65474"
        ]
        self.assertEqual(len(late), 4)
        for r in late:
            self.assertAlmostEqual(r["net"] - r["parallax"], -29, delta=1)
        self.assertEqual([round(r["closure"]) for r in study.reductions()], [0, 0, 0, 3, 0])

    def test_danzig_pairing_requires_unique_angles_and_same_date(self):
        def item(line, sextant, field="instrument_angle", day=1):
            meta = {
                "instrument": "Great Brass Sextant" if sextant else "Small Brass Quadrant",
                "date_line": day,
                "field": field,
                "reference_object": "Regulus" if sextant else None,
            }
            return str(line), "Arcturus" if sextant else "Regulus", line, "", "1", 654, meta

        rows = [item(i, i % 2 == 1) for i in range(1, 8)]
        rows += [item(1, True, "portable_clock"), item(6, False), item(8, False, day=2)]
        pairs = list(archive.instrument_pairs(rows))
        self.assertEqual([r["sextant"] for r in pairs], ["1", "3"])
        self.assertEqual([r["sextant_clock"] for r in pairs], ["1", ""])
        self.assertEqual([r["count"] for r in pairs], [2, 2])

    def test_setting_star_at_danzig(self):
        rows = list(study.danzig())
        self.assertEqual(len(rows), 16)
        for law in {r["law"] for r in rows}:
            group = [r for r in rows if r["law"] == law]
            self.assertEqual([r["seconds_after_noon"] for r in group], [34200, None, None, None])
            self.assertEqual(group[-1]["observed"] - group[0]["observed"], -35)
            self.assertAlmostEqual(group[-1]["height"] / 3600, 15 + 1 / 3)
            self.assertTrue(all(r["high_altitude"] > 45 for r in group))
            self.assertGreater(group[-1]["add"], group[0]["add"])
            for r in group:
                self.assertAlmostEqual(r["corrected"] - r["observed"], r["add"])

    def test_unseen_longitude_and_latitude(self):
        with patch.object(study.lm, "load_ephemeris", side_effect=AssertionError):
            trials = list(study.jupiter())
        self.assertEqual(len(trials), 120)
        self.assertEqual(len({r["id"] for r in trials}), 3)
        for r in trials:
            self.assertLessEqual(r["excess"], r["gap_with_lat"])
            if r["scale"] == "1150":
                self.assertGreater(r["excess"], 1500)

    def test_constellation_exclusion(self):
        stars = list(study.star_positions())
        positions, pairs = study.rotations(stars)
        self.assertEqual(len(positions), 703)
        self.assertEqual(len(pairs), 7482)
        a, r = stars[0]
        stars[0] = a, dict(r, lon=str(float(r["lon"]) + 1))
        modified, _ = study.rotations(stars)
        self.assertEqual(modified[0]["shift_minutes"], positions[0]["shift_minutes"])
        self.assertNotEqual(modified[0]["rotation"], positions[0]["rotation"])
        self.assertEqual(modified[1]["rotation"], positions[1]["rotation"])

    def test_time_and_station_controls(self):
        self.assertEqual(len(list(study.noons())), 365)
        self.assertAlmostEqual(next(study.contacts())["opposing_contact_seconds"], 1.25)
        self.assertEqual(sum(r["exposures"] for r in study.eros()), 26)
        self.assertEqual(len(list(study.greenwich())), 3306)
        radii = [r["implied_solar"] for r in study.shadow() if r["moon"] == 56]
        self.assertLess(max(radii), 0)

    def test_signed_clocks(self):
        self.assertEqual(archive.elapsed(86390, 15), 25)
        self.assertEqual(archive.elapsed(35, 20), -15)

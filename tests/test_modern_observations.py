"""Checks on the modern program comparisons, without downloading a release."""

import csv
import unittest
from collections import Counter
from datetime import date
from statistics import correlation, median

from examples import modern_observations as study


def read(name):
    with (study.OUT / f"modern-{name}.csv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class ModernPrograms(unittest.TestCase):
    def test_start_of_calendar_day(self):
        self.assertEqual(study.calendar_label(2451544.5), date(2000, 1, 1))
        self.assertEqual(study.calendar_label(2451544.49999), date(1999, 12, 31))

    def test_calibration_and_shared_scale(self):
        self.assertEqual((study.clock("0:57") - study.clock("22:08")) % 86400, 169 * 60)
        self.assertAlmostEqual(
            study.sensitivity(4000, 154, 132, True)["scale_up_pct"], 100 / 1.01 - 100
        )
        with self.assertRaises(ValueError):
            study.distance(4000, 0)
        rows = read("mars")
        self.assertEqual(len(rows), 6)
        for i, r in enumerate(rows):
            d = study.distance(float(r["chord_miles"]), float(r["parallax_arcsec"]))
            self.assertAlmostEqual(d, float(r["distance_miles"]), delta=0.1)
            self.assertAlmostEqual(float(r["chord_up_pct"]), 1)
            if i < 5:
                self.assertTrue(r["simulation_arcsec"])
            else:
                self.assertFalse(r["simulation_arcsec"])
                self.assertAlmostEqual(float(r["parallax_arcsec"]), 22.8669, places=4)

    def test_frame_projection_and_missing_components(self):
        groups = {
            "a": dict(
                target="Sun",
                ra_limb="L",
                dec_limb="L",
                absolute_minus_HIP_ra=-1,
                absolute_minus_HIP_dec=0,
                declination=60 * 3600,
            )
        }
        self.assertAlmostEqual(study.frame_rows(groups)[0]["east_arcsec"], -7.5)
        del groups["a"]["absolute_minus_HIP_dec"]
        self.assertIsNone(study.frame_rows(groups)[0]["length_arcsec"])
        rows = read("frames")
        self.assertEqual(len(rows), 4383)
        self.assertEqual(
            [sum(bool(r[k]) for r in rows) for k in ("ra_time_s", "dec_arcsec", "length_arcsec")],
            [4322, 4087, 4026],
        )
        self.assertAlmostEqual(
            median(float(r["length_arcsec"]) for r in rows if r["length_arcsec"]),
            0.235625,
            places=5,
        )

    def test_phase_associations(self):
        rows = read("phase")
        self.assertEqual(len(rows), 664)
        self.assertEqual(sum(bool(r["residual_magnitude"]) for r in rows), 450)
        for name, n, a, b in [("Mars", 79, -0.218, 0.185), ("Jupiter", 98, -0.688, -0.535)]:
            subset = [r for r in rows if r["target"] == name]
            self.assertEqual(len(subset), n)
            for axis, expected in [("ra_time_s", a), ("dec_arcsec", b)]:
                c = correlation(
                    [float(r["phase_" + axis]) for r in subset],
                    [float(r["residual_" + axis]) for r in subset],
                )
                self.assertAlmostEqual(c, expected, places=3)

    def test_disjoint_screens(self):
        rows = read("overlaps")
        paired = [r for r in rows if r["usno_event"]]
        self.assertEqual(len(paired), 720)
        self.assertEqual({r["target"] for r in paired}, {"Mars"})
        self.assertEqual(
            Counter((r["jpl_value_available"], r["usno_value_available"]) for r in paired),
            {
                ("True", "True"): 632,
                ("True", "False"): 28,
                ("False", "True"): 30,
                ("False", "False"): 30,
            },
        )
        placeholders = [r for r in rows if r["seconds_placeholder"] == "True"]
        self.assertEqual(len(placeholders), 350)
        self.assertEqual(sum(int(r["same_day_missing_component"]) for r in placeholders), 338)
        self.assertEqual(sum(int(r["same_epoch_missing_component"]) for r in placeholders), 170)

    def test_cadence_and_brightness(self):
        groups = read("exposures")
        self.assertEqual(len(groups), 982)
        self.assertEqual(sum(int(r["frames"]) for r in groups), 1962)
        self.assertEqual(sum(int(r["versions"]) for r in groups), 1963)
        self.assertEqual(len({r["date_obs"][:10] for r in groups}), 12)
        buckets = read("brightness")
        for source, total, n in [(study.CAMC, 25848, 18752), (study.TOKYO, 664, 450)]:
            part = [r for r in buckets if r["source"] == source]
            self.assertEqual(sum(int(r["epochs"]) for r in part), total)
            self.assertEqual(sum(int(r["reported"]) for r in part), n)
            self.assertEqual(sum(int(r["missing"]) for r in part), total - n)

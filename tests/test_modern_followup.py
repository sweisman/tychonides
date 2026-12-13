"""Check clock matching, coordinate arithmetic, replicates and coverage."""

import sqlite3
from contextlib import closing
import unittest

from examples import modern_followup as f

DB = f.OUT.parents[1] / "downloads" / "tychonides.sqlite"


class Methods(unittest.TestCase):
    def test_ra_wrap_and_missing(self):
        self.assertEqual(f.signed_ra(3, f.FULL - 2), 5)
        self.assertEqual(f.compare({f.DEC: None}, {f.DEC: 10}, f.DEC), ("JPL unavailable", None))
        self.assertEqual(f.compare({f.RA: 0}, {f.RA: 0}, f.RA), ("equal", 0))

    def test_interpolation_on_unequal_intervals(self):
        def record(d):
            return {
                f.RA: 5000,
                f.DEC: 100 * d * d,
                f.EPOCH: d * f.DAYS,
                "limb": "0/0",
                "target": "test",
            }

        a, b, c = map(record, (-1, 0, 2))
        _, _, v, miss, quad = f.velocity(b, f.index([a, b, c]), 0.25)
        self.assertEqual(v, [0, 1])
        self.assertAlmostEqual(miss, 2)
        self.assertAlmostEqual(quad[1], 0.25**2)

    def test_clock_first(self):
        rows = [{f.EPOCH: d, "target": "Moon"} for d in (100, 109, 110)]
        self.assertEqual(f.window(f.index(rows), rows[0], 0, 9), rows[:2])


@unittest.skipUnless(DB.is_file(), "needs local catalog")
class FollowUp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            cls.tables = f.generate(db)

    def test_publications(self):
        data = self.tables["publications"]
        self.assertEqual(sum(r["reviewed"] for r in data), 360)
        for src, n, usable in [("jpl-tokyo", 342, 340), ("jpl-lapalma", 3800, 3800)]:
            subset = [r for r in data if r["source"] == src and r["candidates"] == 1]
            self.assertEqual(len(subset), n)
            self.assertTrue(all(r["ra_ms_time_comparison"] == "equal" for r in subset))
            self.assertEqual(
                sum(r["dec_centiarcsec_comparison"] == "equal" for r in subset), usable
            )
        self.assertEqual(len(self.tables["duplicates"]), 52)
        self.assertEqual(sum(r["common_positions"] for r in self.tables["duplicates"]), 104)
        omissions = [r for r in data if "zero_seconds" in r["jpl_dec_centiarcsec_status"]]
        self.assertEqual(
            (len(omissions), sum(r["day_candidates"] == 0 for r in omissions)), (276, 12)
        )

    def test_instruments(self):
        pairs = self.tables["instruments"]
        self.assertEqual(
            sum(
                r["target"] == "Neptune" and r["quadratic_separation_arcsec"] is not None
                for r in pairs
            ),
            23,
        )
        native = self.tables["washington"]
        self.assertEqual(len(native), 832)
        self.assertEqual({r["source_code"] for r in native}, {"U005"})
        self.assertEqual(
            sum(r["dec_native"] == 0 and r["dec_seconds_digits_zero"] for r in native), 114
        )

    def test_calibration_and_magnitudes(self):
        runs = self.tables["calibration"]
        self.assertEqual(len(runs), 44)
        self.assertAlmostEqual(runs[0]["distance_miles"], 38159483.445, places=2)
        for p, tot, reported in [(f.CL, 25848, 18752), (f.CT, 664, 450)]:
            mags = [
                r
                for r in self.tables["photometry"]
                if r["program"] == p
                and r["model_shift_days"] == 0
                and r["grouping"] == "solar_separation_deg"
            ]
            self.assertEqual(sum(r["epochs"] for r in mags), tot)
            self.assertEqual(sum(r["reported"] for r in mags), reported)

"""The March instrument choices and the change across the six dawn readings."""

import csv
import importlib.util
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("scipy"), "requires study dependencies")
class VenusCampaignTests(unittest.TestCase):
    def check_export(self, name, rows):
        with (ROOT / "docs/figures" / f"venus-1590-{name}.csv").open(newline="") as f:
            saved = list(csv.DictReader(f))
        for row, expected in zip(rows, saved, strict=True):
            self.assertEqual(row.keys(), expected.keys())
            for key, value in row.items():
                if isinstance(value, float):
                    self.assertAlmostEqual(value, float(expected[key]), delta=1e-6, msg=key)
                else:
                    self.assertEqual(str(value), expected[key], key)

    def test_four_new_nights_keep_quadrants_and_clocks_distinct(self):
        from venus_1590_campaign import crossings
        from venus_1590_ephemeris import march_epochs

        rows = crossings()
        self.assertEqual(len(rows), 16)
        portable = [r for r in rows if r["instruments"] == "portable mean"]
        self.assertEqual([r["day"] for r in portable], ["27", "28", "29", "30"])
        self.assertEqual(
            [round(r["difference_of_changes_arcsec"]) for r in portable], [-52, -185, -140, -99]
        )
        self.assertEqual(round(rows[3]["difference_of_changes_arcsec"]), 98)
        times = [r["jd_ut"] for r in march_epochs() if r["day"] == "29" and r["phase"] == "evening"]
        self.assertAlmostEqual((times[0] - times[1]) * 86400, 65, delta=0.02)
        self.check_export("late-crossings", rows)

    def test_independent_stars_keep_direction_and_alignment_target(self):
        from venus_1590_campaign import calibration

        rows = calibration()
        west = [
            r
            for r in rows
            if r["day"] == "6" and r["aspect"] == "west" and r["meridian_declination"]
        ]
        self.assertEqual(len(west), 9)
        self.assertEqual(min(r["ring_minus_meridian_min_arcsec"] for r in west), 45)
        east = next(
            r
            for r in rows
            if r["day"] == "6" and r["aspect"] == "east" and r["meridian_declination"]
        )
        self.assertEqual(east["ring_minus_meridian_mean_arcsec"], -82.5)
        (anchor,) = [r for r in rows if r["setting"] == "alignment target"]
        self.assertEqual(anchor["ring_minus_meridian_mean_arcsec"], 0)
        self.check_export("stellar-calibration", rows)

    def test_dawn_changes_use_one_origin_per_law_and_clock(self):
        from venus_1590_campaign import dawn

        rows = dawn()
        self.assertEqual(len(rows), 72)
        self.assertTrue(
            all(r["modeled_change_arcsec"] == 0 for r in rows if r["clock"] == "08:23:55")
        )
        end = {r["law"]: r for r in rows if r["offset_seconds"] == "0" and r["clock"] == "08:55:15"}
        self.assertEqual(end["airless"]["observed_change_arcsec"], 205)
        self.assertAlmostEqual(end["airless"]["modeled_change_arcsec"], 85.22, delta=0.01)
        self.assertAlmostEqual(end["Tycho stellar"]["modeled_change_arcsec"], 202.73, delta=0.01)
        self.assertAlmostEqual(
            end["Tycho stellar"]["change_using_logged_venus_height_for_lift_arcsec"],
            241.69,
            delta=0.01,
        )
        self.check_export("jupiter-dawn", rows)

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "requires the released database")
    def test_six_distances_belong_to_their_observing_clocks(self):
        from venus_1590_ephemeris import DAWN, read
        from venus_reductions import seconds

        path = Path(os.environ["TYCHONIDES_CATALOG"]).resolve()
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            for r in read(DAWN):
                distance = db.execute(
                    "SELECT printed_page,quantity,subject,reference_object,role,unit,value_exact "
                    "FROM catalogue WHERE id=?",
                    (r["distance_quantity_id"],),
                ).fetchone()
                self.assertEqual(
                    (*distance[:-1], Fraction(distance[-1])),
                    (
                        69,
                        "angular_separation",
                        "Venus",
                        "Jupiter",
                        "recorded_reading",
                        "arcsecond",
                        seconds(r["venus_jupiter_distance"]),
                    ),
                )
                times = db.execute(
                    """SELECT c.id,c.value_exact FROM quantity_contexts qc
                    JOIN contexts x USING (context_id,scope_id)
                    JOIN catalogue c ON c.id=json_extract(x.value_json,'$.clock_quantity_id')
                    WHERE qc.id=? AND json_extract(x.value_json,'$.review')='reviewed_timed_reading'
                    AND json_extract(x.value_json,'$.clock_use')='observing_clock'
                    AND c.quantity='recorded_clock' AND c.unit='second_of_time'
                    AND c.id IN (SELECT b.quantity_id FROM locus_quantities a
                                 JOIN locus_quantities b USING (locus_id) WHERE a.quantity_id=?)""",
                    (r["distance_quantity_id"], r["distance_quantity_id"]),
                ).fetchall()
                self.assertEqual(
                    [(key, Fraction(t)) for key, t in times],
                    [(r["clock_quantity_id"], seconds(r["clock"]))],
                )

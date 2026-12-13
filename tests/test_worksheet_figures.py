"""Checks of worksheet conventions, time signs and missing data."""

from fractions import Fraction
import sqlite3
from contextlib import closing
from statistics import median
import unittest

from examples import worksheet_figures as study

DB = study.FIGURES.parents[1] / "downloads" / "tychonides.sqlite"


class WorksheetTests(unittest.TestCase):
    def test_signed_steps(self):
        rows = study.setting(study.read("saturn-setting"))
        self.assertEqual([r["minutes_since_first"] for r in rows], [0, 3, 7])
        self.assertEqual([r["distance_step_per_min"] for r in rows[1:]], [-55, -45])
        self.assertEqual(rows[-1]["distance_change_arcsec"], -345)
        self.assertEqual(rows[-1]["dec_change_arcsec"], 30)
        self.assertEqual(rows[-1]["dec_step_per_min"], Fraction(15, 4))

    def test_offset_excludes_missing_rows(self):
        data = [
            dict(height_arcsec=h, first_minus_next_arcsec=v)
            for h, v in [(1, 8), (2, 10), (3, 0), ("", 100), (5, "")]
        ]
        results = study.with_offset(data)
        self.assertEqual(results[0]["pooled_median_arcsec"], 8)
        self.assertEqual(results[0]["held_out_difference_arcsec"], 3)
        self.assertEqual(results[2]["after_offset_arcsec"], -8)
        self.assertFalse(results[3]["used_for_offset"])
        self.assertEqual(results[4]["after_offset_arcsec"], "")

    def test_longitude_and_time(self):
        s, j = [study.opposition(r) for r in study.read("outer-opposition-times")]
        self.assertEqual(s[0]["crossing_seconds"], -37127.621)
        self.assertEqual(s[1]["shift_from_stated_gap_seconds"], 0)
        self.assertEqual(j[0]["crossing_seconds"], 127195.845)
        self.assertEqual(j[1]["gap_arcsec"] - j[0]["gap_arcsec"], 38)
        self.assertEqual(j[1]["shift_from_stated_gap_seconds"], 812.07)
        for row in (s[0], j[0]):
            elapsed = row["crossing_seconds"] / 86400
            self.assertAlmostEqual(
                row["solar_from_stated_gap_arcsec"] + row["solar_daily_arcsec"] * elapsed,
                row["crossing_arcsec"],
                delta=0.001,
            )
            self.assertAlmostEqual(
                row["planet_start_arcsec"] + row["planet_daily_arcsec"] * elapsed,
                row["crossing_arcsec"],
                delta=0.001,
            )

    @unittest.skipUnless(DB.is_file(), "needs local catalog")
    def test_catalog_tables(self):
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            data = study.generate(db)
        self.assertEqual(len(data["augsburg"]), 60)
        self.assertEqual(
            {
                r["degrees"]: r["extra_minus_table_arcsec"]
                for r in data["augsburg"]
                if r["extra_ids"]
            },
            {5: 987, 10: 1615, 20: 2810},
        )
        pairs = [r for r in data["arcturus"] if r["used_for_offset"]]
        self.assertEqual(len(pairs), 19)
        self.assertEqual({r["pooled_median_arcsec"] for r in pairs}, {20})
        self.assertEqual(median(abs(r["held_out_difference_arcsec"]) for r in pairs), 50)
        self.assertEqual({r["omitted_pair_median_arcsec"] for r in pairs}, {Fraction(35, 2), 20})
        for day, n, catalog, edition in [(18, 17, 9, 8), (19, 19, 11, 11)]:
            entries = [r for r in data["mercury"] if r["day"] == day]
            self.assertEqual(len(entries), n)
            self.assertEqual(sum(r["catalog_in_range"] for r in entries), catalog)
            self.assertEqual(sum(r["edition_in_range"] for r in entries), edition)
        exact = next(
            r for r in data["mercury"] if r["day"] == 19 and r["edition_height_arcsec"] == 21360
        )
        self.assertEqual(exact["upper_star_minus_mercury_seconds"], 4400)
        self.assertEqual(exact["lower_star_minus_mercury_seconds"], 4400)
        self.assertEqual(
            [r["interpretation"] for r in data["february"]], ["reduction"] * 4 + ["conditional"]
        )

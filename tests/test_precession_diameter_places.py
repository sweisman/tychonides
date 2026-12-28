"""Reproduce the source selections, time comparisons, and stellar-rate arithmetic."""

import importlib.util
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


def as_csv(rows):
    return [{k: "" if v is None else str(v) for k, v in row.items()} for row in rows]


@unittest.skipUnless(importlib.util.find_spec("numpy"), "the study scripts need NumPy")
class HistoricalStudyTests(unittest.TestCase):
    def test_mars_latitude_canon_preserves_shared_panel_boundary(self):
        import mars_orb_tables as m

        results = m.calculate(m.read(m.INPUT))
        for name, table in results.items():
            self.assertEqual(as_csv(table), m.read(m.OUTPUT / f"mars-{name}.csv"))
        self.assertEqual(len(results["annual-orb"]), 4)
        self.assertEqual(len(results["latitude-canon"]), 372)
        south = {
            row["annual_anomaly"]: row["printed_arcmin"]
            for row in results["latitude-canon"]
            if row["latitude"] == "south" and row["panel"] == 0
        }
        self.assertEqual((south[16], south[21]), (67, 68))

    def test_each_daily_result_and_both_venus_declinations(self):
        import zero_point_days as z

        daily, declinations = z.calculate(
            z.read(z.INPUT),
            z.read(z.OUTPUT / "zero-point-sun.csv"),
            z.read(z.HERE / "zero-point-venus-ephemeris.csv"),
            z.read(z.HERE / "zero-point-results.csv"),
            z.read(z.OUTPUT / "zero-point-stars.csv"),
        )
        self.assertEqual(as_csv(daily), z.read(z.OUTPUT / "zero-point-days.csv"))
        self.assertEqual(
            as_csv(declinations), z.read(z.OUTPUT / "zero-point-venus-declinations.csv")
        )
        self.assertEqual(len(daily), 27)
        self.assertEqual(len({r["id"] for r in declinations}), 49)
        self.assertEqual(
            [
                r["magnitude_arcsec"]
                for r in declinations
                if r["reading_status"] == "uncertain denominator"
            ],
            ["111015/2", "55510"],
        )

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the verified catalog")
    @unittest.skipUnless(importlib.util.find_spec("scipy"), "lunar clock sessions use SciPy")
    def test_new_release_study_inputs(self):
        import lunar_clock_sessions
        import mars_orb_tables
        import zero_point_days

        with closing(
            sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            for module in (lunar_clock_sessions, mars_orb_tables, zero_point_days):
                with self.subTest(study=module.__name__):
                    self.assertEqual(as_csv(module.select(db)), module.read(module.INPUT))

    @unittest.skipUnless(importlib.util.find_spec("scipy"), "clock crossings use SciPy")
    def test_lunar_clock_segments_and_limb_choices(self):
        import lunar_clock_sessions as sessions

        clocks, heights = sessions.calculate(
            sessions.read(sessions.INPUT), sessions.read(sessions.CACHE)
        )
        for name, records in (("crossings", clocks), ("heights", heights)):
            self.assertEqual(
                as_csv(records), sessions.read(sessions.OUTPUT / f"lunar-session-{name}.csv")
            )
        self.assertEqual(len({r["anchor_id"] for r in clocks}), 91)
        self.assertEqual(len({r["altitude_id"] for r in heights}), 78)
        self.assertEqual(len({r["day"] for r in heights}), 10)

    def test_venus_triangle_uses_clock_and_retains_alternate_heights(self):
        import zero_point_extensions as z

        out = z.HERE.parent / "docs/figures"
        original = z.read(out / "zero-point-venus-distances.csv")
        eph = {r["jd_ut"]: r for r in z.read(z.CACHE)}
        stars = {r["hip"]: r for r in z.read(z.HIP)}
        samples = list(z.venus(original, eph, stars))
        self.assertEqual(len(samples), 49)
        alternatives = [
            r for r in samples if r["alternative_airless_difference_arcmin"] is not None
        ]
        self.assertEqual(len(alternatives), 1)
        self.assertAlmostEqual(alternatives[0]["airless_difference_arcmin"], 0.615, places=3)
        self.assertAlmostEqual(
            alternatives[0]["alternative_airless_difference_arcmin"], 0.510, places=3
        )
        legs = z.triangle_legs(samples, z.read(out / "zero-point-venus-declinations.csv"))
        self.assertEqual(as_csv(legs), z.read(out / "zero-point-venus-legs.csv"))

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the verified catalog")
    def test_all_three_selections_match_their_public_inputs(self):
        import geographical_places
        import lunar_diameter
        import precession

        with closing(
            sqlite3.connect(Path(CATALOG).resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            for study in (geographical_places, lunar_diameter, precession):
                with self.subTest(study=study.__name__):
                    self.assertEqual(as_csv(study.select(db)), study.read(study.INPUT))

    def test_precession_keeps_both_readings_and_printed_intervals(self):
        import precession as p

        places, rates, year_rate = p.calculate(p.read(p.INPUT), p.read(p.MODERN))
        self.assertAlmostEqual(float(year_rate), 50.99361, places=5)
        self.assertEqual(as_csv(places), p.read(p.FIGURES / "precession-places.csv"))
        self.assertEqual(as_csv(rates), p.read(p.FIGURES / "precession-rates.csv"))
        self.assertEqual(rates[0]["arcsec_per_year"], 51)
        self.assertEqual(rates[-1]["advance_arcsec_exact"], str(21 * 3600 + 23 * 60))

    def test_lunar_disk_cache_and_paired_horn_measurements(self):
        import lunar_diameter as m

        table = [
            2 * float(r["full_moon_arcsec"]) / 60
            for r in m.read(m.FIGURES / "semidiameters-table.csv")
        ]
        rows = list(m.compare(m.read(m.INPUT), m.read(m.CACHE), table))
        self.assertEqual(as_csv(rows), m.read(m.FIGURES / "lunar-diameter.csv"))
        self.assertEqual(rows[0]["de441_at_start_arcmin"], "")
        self.assertEqual(rows[1]["de441_at_start_arcmin"], rows[2]["de441_at_start_arcmin"])
        self.assertEqual(rows[2]["printed_arcmin"] - rows[1]["printed_arcmin"], 4)

    def test_meridian_conversion_preserves_unidentified_places(self):
        import geographical_places as g

        rows, regions = g.calculate(g.read(g.INPUT), g.read(g.IDENTITIES))
        self.assertEqual(as_csv(rows), g.read(g.OUTPUT / "geographical-places.csv"))
        self.assertEqual(as_csv(regions), g.read(g.OUTPUT / "geographical-regions.csv"))
        self.assertEqual(len(rows), 184)
        (morsburg,) = (r for r in rows if r["native_place"] == "Morsburg [Merseburg]")
        self.assertAlmostEqual(morsburg["historical_latitude_deg"], 51 + 23 / 60, places=5)
        self.assertFalse(morsburg["region"])
        self.assertEqual(sum(bool(r["alternate_latitude_difference_arcmin"]) for r in rows), 1)
        self.assertEqual(sum(r["time_minus_longitude_conversion_seconds"] == "0" for r in rows), 50)

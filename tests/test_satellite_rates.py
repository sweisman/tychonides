"""Independent checks of the period, precision, and disk comparisons."""

import csv
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from examples.satellite_rates import study

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "downloads/tychonides.sqlite"


def rows(name):
    with (ROOT / "docs/figures" / f"satellite-rates-{name}.csv").open() as f:
        return list(csv.DictReader(f))


class SatelliteRates(unittest.TestCase):
    def test_coverage(self):
        cells = rows("cells")
        self.assertEqual(len({r["id"] for r in cells}), 64)
        self.assertEqual(
            Counter(r["quantity"] for r in cells),
            dict(
                clock_elapsed_time=24,
                distance_in_semidiameters=20,
                angular_hourly_motion=12,
                angular_daily_motion=8,
            ),
        )
        pairs = rows("periods")
        self.assertEqual(len({(r["satellite"], r["authority"]) for r in pairs}), 24)
        self.assertEqual(
            {
                r[k]
                for r in pairs
                for k in ("period_id", "elongation_id", "daily_id", "hourly_id")
                if r[k]
            },
            {r["id"] for r in cells},
        )
        disputed = [r for r in pairs if not r["period_s"]]
        self.assertEqual(len(disputed), 4)
        self.assertTrue(
            all(r["authority"] == "Vuendelino" and not r["hourly_arcsec"] for r in disputed)
        )
        self.assertEqual(Fraction(disputed[0]["fraction_as_day_s"]) / 3600, Fraction("42.456"))
        self.assertEqual(Fraction(disputed[0]["fraction_as_hour_s"]) / 3600, Fraction("24.769"))
        self.assertEqual(len(rows("scaling")), 24)

    def test_precision(self):
        tests = rows("precision")
        self.assertEqual(len(tests), 20)
        counts = Counter()
        for r in tests:
            length = 86400 if r["unit"] == "day" else 3600
            error = Fraction(r["printed"]) - Fraction(1296000 * length, int(r["period_s"]))
            self.assertEqual(error, Fraction(r["printed_minus_calculated"]))
            if abs(error * 2) <= Fraction(r["last_place"]):
                counts[r["authority"], r["unit"]] += 1
                self.assertEqual(r["within_half_place"], "True")
            else:
                self.assertEqual(r["within_half_place"], "False")
        self.assertEqual(
            counts,
            {
                ("Galilæo", "hour"): 2,
                ("Hodiernæ", "hour"): 4,
                ("Mario", "day"): 3,
                ("Hodiernæ", "day"): 1,
            },
        )
        self.assertEqual(
            [
                (r["satellite"], r["authority"], r["unit"])
                for r in tests
                if r["period_half_place_overlap"] != r["within_half_place"]
            ],
            [("I", "Hodiernæ", "day")],
        )

    def test_disks(self):
        disks = rows("disks")
        self.assertEqual(len(disks), 233)
        self.assertEqual(sum(bool(r["arcsec"]) for r in disks), 230)
        read = [r for r in disks if r["source_role"] == "recorded_reading"]
        self.assertEqual(
            Counter(r["planet"] for r in read),
            dict(Jupiter=6, Venus=25, Saturn=3, Mars=4, Mercury=2),
        )
        self.assertEqual(len([r for r in read if r["grouped_dates"]]), 2)
        alternatives = [r for r in disks if r["source_role"] == "source_alternative"]
        index = {r["id"]: r for r in disks}
        self.assertEqual(len(alternatives), 5)
        self.assertEqual(
            sum(
                index[r["alternative_to"]]["source_role"] == "recorded_reading"
                for r in alternatives
            ),
            2,
        )

    def test_geometry(self):
        vals = [float(r["diameter_arcsec"]) for r in rows("geometry")]
        self.assertAlmostEqual(vals[1], 2040 * 4 / 130, places=6)
        self.assertEqual(vals[1], vals[2])
        self.assertAlmostEqual(vals[3], 160 / 3.5, places=6)
        self.assertAlmostEqual(vals[4], 43.797059)
        self.assertAlmostEqual(vals[5], 27.479456)
        self.assertAlmostEqual(vals[6], 160 / 3, places=6)

    @unittest.skipUnless(DB.is_file(), "Catalog unavailable")
    def test_catalog(self):
        with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
            data = study(db)
        for k, seq in data.items():
            exported = rows(k.removeprefix("satellite-rates-"))
            self.assertEqual(len(seq), len(exported))
            for r, actual in zip(seq, exported, strict=True):
                self.assertEqual({k: "" if r.get(k) is None else str(r[k]) for k in actual}, actual)

"""Repeated observations and qualifications of sensitivity in the nova argument."""

import csv
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from examples.nova_precision import separation, study

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "downloads/tychonides.sqlite"


def rows(name):
    with (ROOT / "docs/figures" / f"nova-precision-{name}.csv").open() as f:
        return list(csv.DictReader(f))


class NovaPrecision(unittest.TestCase):
    def test_readings(self):
        rr = rows("heights")
        self.assertEqual(len({r["id"] for r in rr}), 9)
        upper, lower = rows("groups")
        self.assertEqual((upper["range_arcsec"], upper["summary_contrast_arcsec"]), ("75", "60"))
        self.assertEqual((lower["range_arcsec"], lower["summary_contrast_arcsec"]), ("20", "20"))
        self.assertEqual(
            2 * (48 * 3600 + 22 * 60)
            - Fraction(upper["arithmetic_mean"])
            - Fraction(lower["arithmetic_mean"]),
            Fraction("16.75"),
        )

    def test_pairings(self):
        pairs = rows("pairs")
        self.assertEqual(len({(r["upper_id"], r["lower_id"]) for r in pairs}), 20)
        values = [int(r["difference_arcsec"]) for r in pairs]
        self.assertEqual((min(values), max(values)), (-40, 55))
        self.assertEqual(sum(abs(x) == 20 for x in values), 5)
        self.assertTrue(
            all(
                (int(r["difference_arcsec"]) < 0) == r["upper_date"].startswith("1573")
                for r in pairs
            )
        )
        poles = rows("poles")
        self.assertEqual(
            Counter(int(r["pairs_within_scale"]) for r in poles), {5: 4, 2: 3, 14: 2, 15: 1}
        )
        self.assertEqual(
            [
                Fraction(r["midpoint_minus_printed"])
                for r in poles
                if r["midpoint_minus_printed"] != "0"
            ],
            [Fraction(15, 2)],
        )

    def test_distances(self):
        self.assertAlmostEqual(separation(359 * 3600, 0, 3600, 0), 7200)
        self.assertAlmostEqual(separation(0, 50 * 3600, 0, 53 * 3600), 10800)
        grid = rows("grid")
        self.assertEqual(len(grid), 9)
        self.assertEqual(
            round(max(abs(float(r["measured_minus_computed"])) for r in grid), 1), 17.4
        )
        compare = [r for r in rows("sites") if r["comparison_arcsec"]]
        self.assertEqual(
            [(r["star"], r["witness_minus_tycho"]) for r in compare], [("alf Cas", "-30")]
        )

    @unittest.skipUnless(DB.is_file(), "Catalog unavailable")
    def test_catalog_exports(self):
        with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
            data = study(db)
        for name, values in data.items():
            exported = rows(name.removeprefix("nova-precision-"))
            self.assertEqual(len(values), len(exported))
            for source, actual in zip(values, exported, strict=True):
                self.assertEqual(
                    {k: "" if source.get(k) is None else str(source[k]) for k in actual}, actual
                )

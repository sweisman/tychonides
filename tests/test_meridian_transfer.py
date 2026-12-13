"""Check the printed instructions separately from the two transferred clocks."""

import csv
from fractions import Fraction
from pathlib import Path
import sqlite3
from contextlib import closing
from statistics import median
import unittest

from examples import meridian_transfer as study

DB = study.HERE.parent / "downloads" / "tychonides.sqlite"


def read(path: Path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class TransferTests(unittest.TestCase):
    def test_time_directions(self):
        self.assertEqual(study.signed("S", "3/2"), Fraction(-3, 2))
        self.assertEqual(study.signed("ad.", "30"), 30)
        self.assertEqual(study.signed("sub.", "20"), -20)
        self.assertEqual(study.signed("O", "0"), 0)
        for mark, magnitude in [("O", 1), ("—", 20), ("", 30), ("ad.", -5)]:
            with self.assertRaises(ValueError):
                study.signed(mark, magnitude)

    def test_origin_change_and_longitude_check(self):
        # Copenhagen 36°40', Bologna 36°30'. Ten arcminutes imply 40 s.
        values = study.intervals(0, 332, -60, 332, 132000, 131400)
        self.assertEqual(values["danica_after_noon_s"], 10 * 3600 + 21 * 60)
        self.assertEqual(values["difference_from_bologna_s"], 272)
        self.assertEqual(values["difference_from_copenhagen_s"], 0)
        self.assertEqual(values["danica_table_minus_longitude_s"], 20)
        self.assertEqual(values["riccioli_minus_danica_longitude_s"], 292)
        self.assertEqual(
            study.intervals(-60, 0, -60, 332, 131400, 131400)["difference_from_bologna_s"], 0
        )

    def test_precept17(self):
        rows = list(
            study.examples(
                {
                    study.GOA: dict(riccioli_mark="ad.", riccioli_magnitude_s="15480"),
                    study.LIMA: dict(riccioli_mark="sub.", riccioli_magnitude_s="22260"),
                }
            )
        )
        goa, lima = rows
        self.assertEqual(goa["printed_inverse_s"], 6 * 3600 + 30 * 60)
        self.assertEqual(goa["calculated_prose_inverse_s"], 6 * 3600 + 2 * 60)
        self.assertEqual(lima["table_offset_s"] - lima["prose_offset_s"], -20)
        self.assertEqual(lima["printed_inverse_s"], lima["calculated_table_inverse_s"] - 20)
        for row in rows:
            self.assertEqual(row["calculated_prose_forward_s"], row["printed_forward_s"])
            self.assertEqual(row["calculated_table_forward_s"] - row["table_offset_s"], study.EVENT)

    @unittest.skipUnless(DB.is_file(), "needs the local catalog")
    def test_catalog_pairs(self):
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            table = study.table14(db)
        longomontanus = read(study.HERE / "geographical-places-inputs.csv")
        sites = read(study.HERE / "geographical-places-identities.csv")
        paired, unpaired = study.calculate(longomontanus, sites, table)
        self.assertEqual((len(paired), len(unpaired)), (100, 86))
        self.assertEqual(len({r["danica_time_id"] for r in paired + unpaired}), 184)
        self.assertEqual(len({r["riccioli_id"] for r in paired}), 100)
        self.assertEqual(
            {r["riccioli_from_bologna_s"] for r in paired if r["site"] == "Siracusa"}, {860, 960}
        )
        self.assertEqual(
            {r["site"] for r in paired if r["status"] == "conditional direction"}, {"Alexandria"}
        )
        self.assertEqual(
            {r["difference_from_bologna_s"] - r["difference_from_copenhagen_s"] for r in paired},
            {272},
        )
        single = [r for r in paired if r["status"] == "single"]
        self.assertEqual(len(single), 93)
        self.assertEqual(median(abs(r["difference_from_bologna_s"]) for r in single), 284)
        self.assertEqual(median(abs(r["difference_from_copenhagen_s"]) for r in single), 172)
        self.assertEqual([row["table_offset_s"] for row in study.examples(table)], [15480, -22260])

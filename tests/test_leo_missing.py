"""Scope, provenance and date boundaries of the Part II supplement."""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import leo_missing as leo


class MissingDates(unittest.TestCase):
    def test_print_partitions(self):
        base = ROOT / "docs/figures/optical"
        with (base / "leo-missing-pages.csv").open(encoding="utf-8") as f:
            blocks = list(csv.DictReader(f))
        self.assertEqual(len(blocks), 48)
        self.assertEqual({int(r["page"]) for r in blocks}, leo.PAGES)
        self.assertEqual(sum(int(r["settings"]) for r in blocks), 667)
        self.assertEqual(sum(int(r["apparent_fields"]) for r in blocks), 603)
        self.assertEqual(
            sum(int(r["settings"]) for r in blocks if int(r["table"]) in leo.OTHER), 51
        )
        with (base / "leo-missing-bootes.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r["line"]) for r in rows], list(range(5687, 5695)))
        self.assertEqual(len({r["bootes_target"] for r in rows}), 8)
        self.assertEqual({r["page"] for r in rows}, {"59"})
        self.assertEqual(rows[4]["apparent_from_noon"], "17:44:30")

    def test_heading_stays_with_its_lines(self):
        with self.assertRaises(ValueError):
            leo.review(5685, 59, range(5686, 5695))
        with self.assertRaises(ValueError):
            leo.review(5685, 79, leo.BOOTES)
        self.assertIn("November", leo.review(5647, 59, range(5651, 5681)))

    def test_claim_on_other_field_requires_review(self):
        pair = dict(
            body="Fixed stars", table=5647, line=5651, day="", diagonal_id="d", screw_arc_id="s"
        )
        records = [
            (uid, "Fixed stars", 5651, "", "", 59, dict(field=name))
            for uid, name in (("d", "diagonal"), ("s", "screw_arc"), ("t", "apparent"))
        ]
        self.assertEqual(next(leo.screen([pair], records))["apparent_fields"], 1)
        records[-1][-1]["source_date_claim_ids"] = ["new-date"]
        with self.assertRaises(ValueError):
            list(leo.screen([pair], records))

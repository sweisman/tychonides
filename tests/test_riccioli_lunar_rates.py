"""Riccioli's annual remainder and the three apogee subtractions keep their printed roles."""

import csv
import os
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))

import riccioli_lunar_rates as lunar


class RiccioliLunarRatesTests(unittest.TestCase):
    def test_eclipse_interval_and_printed_subtractions(self):
        rows = lunar.study(lunar.inputs())
        interval = {
            r["period"]: r for r in rows if r["operation"] == "anomaly from eclipse interval"
        }
        self.assertEqual(
            {p: r["matching_places_after_degree"] for p, r in interval.items()},
            {"daily": 5, "annual": 2, "hourly": 4},
        )
        self.assertEqual(
            interval["daily"]["computed_arcsec_exact"], Fraction(34636012534 * 86400, 63625364405)
        )
        self.assertEqual(interval["annual"]["whole_turns_removed"], 13)
        self.assertEqual(interval["annual"]["computed_deg_I_to_VI"], "88 43 7 35 22 40 33")
        apogees = [
            r for r in rows if r["operation"] == "printed zodiac motion minus printed anomaly"
        ]
        self.assertEqual([r["computed_minus_printed_arcsec_exact"] for r in apogees], [0, 0, 0])
        with lunar.OUTPUT.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(
                list(csv.DictReader(stream)),
                [{k: str(v) for k, v in row.items()} for row in rows],
            )

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "requires the released database")
    def test_catalog_inputs(self):
        values = lunar.inputs(Path(os.environ["TYCHONIDES_CATALOG"]))
        self.assertEqual(len(values), 14)
        for period in ("daily", "annual"):
            self.assertEqual(values[f"{period}_anomaly"], values[f"{period}_anomaly_operand"])

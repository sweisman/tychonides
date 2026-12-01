"""Regression checks for source epochs, calendar styles, and the published comparisons."""

import csv
import importlib.util
import os
import sys
import unittest
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


def published(name):
    with (ROOT / "docs/figures" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "study dependencies required")
class EpochTests(unittest.TestCase):
    def test_lunar_selection_and_december_reference(self):
        import lunar_predictions as lunar

        rows = lunar.comparisons()
        self.assertEqual(rows, published("lunar-predictions.csv"))
        common = [r for r in rows if r["relation"] == "common epoch"]
        self.assertEqual(len({r["prediction_id"] for r in rows}), 107)
        self.assertEqual(len({r["prediction_id"] for r in common}), 90)
        self.assertTrue(all(bool(r["prediction_minus_log_arcmin"]) == (r in common) for r in rows))
        december = {r["prediction_id"]: r for r in common if r["printed_page"] == "330"}
        self.assertEqual(len(december), 20)
        for place in lunar.read("lunar-inequalities-places.csv"):
            for name in ("magini", "cyprian"):
                row = december[place[name + "_id"]]
                self.assertEqual(row["reference_id"], place["observed_id"])
                self.assertEqual(row["prediction_clock_id"], place["clock_id"])
                delta = Fraction(place[name + "_degrees"]) - Fraction(place["observed_degrees"])
                self.assertEqual(Fraction(row["prediction_minus_log_arcmin"]), delta * 60)

    def test_local_and_reduced_hours(self):
        import lunar_predictions as lunar

        rows = lunar.comparisons()
        selected = [
            r
            for r in rows
            if r["source_date"] == "1586-10-24"
            and r["model"] == "Alphonsine"
            and r["quantity"] == "ecliptic_longitude"
        ]
        self.assertEqual(
            [
                (
                    r["observing_hour"],
                    r["calculation_hour"],
                    Fraction(r["prediction_minus_log_arcmin"]),
                )
                for r in selected
            ],
            [
                ("5:54 AM", "23rd, 17:24", Fraction(-115, 3)),
                ("6:11 AM", "23rd, 18:11", Fraction(-121, 3)),
            ],
        )
        self.assertEqual(lunar.arcminutes("1", "359", "printed sign"), 120)
        self.assertEqual(lunar.arcminutes("1", "119", "within the sign"), 120)
        self.assertEqual(lunar.arcminutes("-4", "-5", "printed direction"), 60)

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "requires the released catalog")
    def test_lunar_readings_in_catalog(self):
        import lunar_predictions as lunar

        lunar.verify_catalog(lunar.comparisons(), Path(os.environ["TYCHONIDES_CATALOG"]))

    def test_mars_calendars_and_repetitions(self):
        import mars_1600 as mars

        records = mars.sessions()
        primary = {r["printed_date"]: r for r in records if r["scenario"] == "source reading"}
        self.assertEqual(sum(1 + bool(r["repeat_id"]) for r in primary.values()), 17)
        self.assertEqual(
            Counter(r["epoch_basis"] for r in primary.values()),
            {
                "printed hour": 6,
                "component clocks": 1,
                "derived opposition": 1,
                "morning window": 3,
                "preceding night window": 2,
            },
        )
        self.assertEqual(date(1599, 12, 14).weekday(), 1)  # Benátky: Tuesday
        fabricius = date.fromisoformat(primary["1600-01-12"]["julian_epoch_date"])
        self.assertEqual((fabricius + timedelta(days=10)).weekday(), 5)  # Fabricius: Saturday
        self.assertEqual(primary["1600-01-24"]["julian_epoch_date"], "1600-01-13")
        self.assertEqual(primary["1600-01-19"]["julian_epoch_date"], "1600-01-19")
        for alt in (r for r in records if r["scenario"] != "source reading"):
            self.assertEqual(alt["instants"][1] - primary[alt["printed_date"]]["instants"][1], 10)

    def test_mars_tables_and_source_subtractions(self):
        import mars_1600 as mars

        sessions = mars.sessions()
        rows = mars.compare(sessions, mars.read(mars.CACHE))
        summary = mars.timed_summary(rows)
        for name, table in [("mars-1600.csv", rows), ("mars-1600-summary.csv", summary)]:
            for r, saved in zip(table, published(name), strict=True):
                self.assertEqual(r.keys(), saved.keys())
                for k, value in r.items():
                    if k.endswith("_arcmin"):
                        self.assertAlmostEqual(float(value), float(saved[k]), delta=0.001)
                    else:
                        self.assertEqual(str(value), saved[k])
        tables = mars.table_predictions(sessions)
        self.assertEqual(tables, published("mars-1600-predictions.csv"))
        # The signed differences printed on XIII p. 224, converted to arcseconds.
        self.assertEqual(
            [Fraction(r["prediction_minus_log_arcmin"]) * 60 for r in tables],
            [-10786, 5114, -10264, 4376, -10170, 3450, -10073, 3367],
        )

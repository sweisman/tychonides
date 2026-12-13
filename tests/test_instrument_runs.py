"""Independent arithmetic and coverage checks for the instrument comparisons."""

import csv
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from statistics import median

from examples.instrument_runs import forecast, proportional, study

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "downloads/tychonides.sqlite"


def tab(name):
    with (ROOT / "docs/figures" / f"instrument-runs-{name}.csv").open() as f:
        return list(csv.DictReader(f))


class InstrumentRuns(unittest.TestCase):
    def test_clock_direction(self):
        self.assertEqual(proportional(21600, 700), 0)
        self.assertEqual(proportional(21600 + 19 * 3600 + 700, 700), 700)
        self.assertEqual(forecast([(0, -1), (12, -4)], 28), (-4, -8))
        with self.assertRaises(ValueError):
            forecast([(0, 3), (12, 6)], 8)

    def test_wandsbek(self):
        rr = tab("stars")
        self.assertEqual([int(r["observed_fast_s"]) for r in rr[::2]], [270, 126, 30])
        self.assertEqual([r["proportional_minus_star_s"] for r in rr[2:4]], ["10.819", "3.494"])
        tower = [r for r in tab("wandsbek") if r["clock"] == "tower"]
        self.assertTrue(all(not r["solar_gain_s"] for r in tower))
        self.assertEqual([int(r["minus_middle_s"]) for r in tower], [-350, -430, -480, -570, -500])

    def test_segments_and_forecasts(self):
        rr = tab("clocks")
        self.assertEqual(len(rr), 150)
        history = {}
        errors = []
        for r in rr:
            g = history.setdefault(r["segment"], [])
            if r["constant_s"]:
                self.assertEqual(int(r["constant_s"]), g[-1][1])
                _, change = forecast(g, int(r["second_s"]))
                self.assertEqual(float(r["changing_s"]), round(float(change), 3))
                errors.append((abs(int(r["constant_error_s"])), abs(float(r["changing_error_s"]))))
            if r["day"] in ("", "20"):
                self.assertFalse(r["changing_s"])
            g.append((int(r["second_s"]), int(r["first_minus_second_s"])))
        self.assertEqual((len(history), len(errors)), (23, 106))
        self.assertEqual(sum(a > b for a, b in errors), 49)
        self.assertAlmostEqual(median(b for a, b in errors), 12.533)
        self.assertEqual(median(a for a, b in errors), 15)

    def test_kassel(self):
        solar = tab("solar")
        self.assertEqual(sum(r["role"] == "recorded_reading" for r in solar), 397)
        self.assertEqual(sum(r["category"] == "lookup table" for r in solar), 186)
        seasons = tab("seasons")
        self.assertEqual(
            [r["case"] for r in seasons[:-1] if r["arc_sec"]],
            ["1561", "1572", "1573", "1578", "1579", "1581"],
        )
        self.assertFalse(seasons[4]["winter_arcsec"])
        self.assertEqual(int(seasons[5]["winter_arcsec"]), 54720)
        self.assertEqual(int(seasons[-1]["corrected_arc_sec"]), 169392)
        sat = [r for r in tab("saturn") if not r["exclusion"]]
        self.assertEqual(len(sat), 55)
        self.assertEqual(median(int(r["range_arcsec"]) for r in sat), 30)
        self.assertEqual(
            median(int(r["range_arcsec"]) for r in sat if r["star"] == "heart of Leo"), 15
        )
        self.assertEqual(int(tab("closure")[0]["sum_minus_star_pair_arcsec"]), -75)

    @unittest.skipUnless(DB.is_file(), "Catalog unavailable")
    def test_catalog_exports(self):
        with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
            data = study(db)
        for key, rows in data.items():
            saved = tab(key.removeprefix("instrument-runs-"))
            self.assertEqual(len(rows), len(saved))
            for source, published in zip(rows, saved, strict=True):
                expected = {k: "" if source.get(k) is None else str(source[k]) for k in published}
                self.assertEqual(expected, published)

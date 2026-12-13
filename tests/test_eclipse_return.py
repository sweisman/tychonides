"""Calendar, coverage, station and eclipse identity checks independent of the ephemeris."""

import importlib.util
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from datetime import date
from pathlib import Path

from examples import eclipse_return as er

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "downloads/tychonides.sqlite"


def rows(name):
    return er.read(ROOT / "docs/figures" / f"eclipse-return-{name}.csv")


class EclipseTest(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(er.convert(1485, 3, 16, True), date(1485, 3, 25))
        self.assertEqual(er.convert(1500, 2, 29, True), date(1500, 3, 10))
        self.assertEqual(er.convert(1582, 6, 19, False), date(1582, 6, 19))
        self.assertEqual(er.source(1506)[0], "unknown")
        self.assertEqual(er.source(1507)[0], "Ulm")
        self.assertEqual(er.source(1600)[1], "Prutenic")
        self.assertEqual(er.source(1601)[1], "Tychonic")
        self.assertEqual(er.source(1700)[0], "Rome")
        self.assertEqual(len(er.places()), 7)

    def test_same_body_and_unique_day(self):
        ref = dict(
            body="Sun",
            date="1620-06-30",
            kind="Partial",
            peak_ut="1620-06-30T03:43",
            site="Frankfurt (Oder)",
            local="no",
        )
        h = dict(
            year=1620,
            month=6,
            day=29,
            body="Sun",
            calendar="Gregorian",
            context_id="h",
            date_as_printed="29",
            clock_id="",
            extent_id="",
        )
        result = next(er.compare([h], [ref]))
        self.assertEqual(result["listed_minus_peak_days"], -1)
        self.assertEqual(result["local"], "no")
        self.assertEqual(
            next(er.compare([dict(h, body="Moon")], [ref]))["status"], "no date coincidence"
        )
        self.assertEqual(next(er.compare([h], [ref, ref]))["status"], "ambiguous")
        self.assertEqual(next(er.compare([dict(h, day=None)], [ref]))["status"], "uncertain day")

    def test_counts(self):
        matches = rows("comparison")
        self.assertEqual(len({r["id"] for r in matches}), 502)
        modern = [r for r in matches if r["basis"] == "Gregorian" and r["status"] == "coincidence"]
        self.assertEqual(len(modern), 385)
        self.assertEqual(len({(r["peak_ut"], r["body"]) for r in modern}), 385)
        self.assertEqual(
            Counter((r["body"], r["local"]) for r in modern if r["year"] == "1620"),
            {("Sun", "no"): 4, ("Moon", "yes"): 2},
        )
        years = rows("years")
        self.assertEqual(len(years), 216)
        self.assertEqual(sum(int(r["listed_sun"]) + int(r["listed_moon"]) for r in years), 501)
        self.assertEqual(sum(not r["local_Moon"] for r in years), 22)
        self.assertEqual(sum(int(r["local_Moon"]) for r in years if r["year"] >= "1582"), 118)

    @unittest.skipUnless(CATALOG.is_file(), "Local catalog required")
    def test_from_catalog(self):
        with closing(sqlite3.connect(CATALOG.as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            historical = er.eclipse_rows(db)
        matches = list(er.compare(historical, rows("reference")))
        self.assertEqual([r["status"] for r in matches], [r["status"] for r in rows("comparison")])
        for r, saved in zip(
            er.annual(historical, rows("reference"), matches), rows("years"), strict=True
        ):
            self.assertEqual({k: str(v) for k, v in r.items()}, saved)

    @unittest.skipUnless(importlib.util.find_spec("astronomy"), "Analysis dependency")
    def test_local_lunar_event(self):
        import astronomy as a

        t = a.Time.Make(1620, 6, 1, 0, 0, 0)
        eclipse = a.SearchLunarEclipse(t)
        station = a.Observer(*er.places()["Frankfurt (Oder)"])
        self.assertEqual(er.day_of(eclipse.peak), date(1620, 6, 15))
        peak, maximum = er.lunar_altitudes(a, eclipse, station)
        self.assertLessEqual(peak, maximum)
        self.assertGreater(maximum, 0)

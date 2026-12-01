"""Check the astronomy and the historical selections for the later comets and planets."""

import os
import json
import sqlite3
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(EXAMPLES))
CATALOG = os.environ.get("TYCHONIDES_CATALOG")


class LaterPlanetStudyTests(unittest.TestCase):
    def test_reviewed_clock_checks_the_linked_source_page_and_observing_date(self):
        from four_planets_select import reviewed_clock

        day = date(1584, 9, 13)
        row = dict(id="place", source_id="tycho-oo-10", printed_page=320)
        review = dict(
            study="four-planet-clocks",
            source_clock_id="clock",
            local_civil_hour_exact="1363/60",
            julian_calendar_date=str(day),
            time_basis="from noon",
        )
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE contexts(context_id,scope_id,kind,value_json);
                CREATE TABLE quantity_contexts(id,context_id,scope_id);
                CREATE TABLE quantities(id,source_id,printed_page,expression);
                INSERT INTO quantity_contexts VALUES('place','context','scope');
                INSERT INTO quantities VALUES('clock','tycho-oo-10',320,'H. 10 M. 43');
            """)
            db.execute(
                "INSERT INTO contexts VALUES('context','scope','source_observation_context',?)",
                (json.dumps(review),),
            )
            self.assertEqual(reviewed_clock(db, row, day)[0], "clock")
            with self.assertRaisesRegex(ValueError, "differs"):
                reviewed_clock(db, row, date(1570, 9, 13))
            db.execute("UPDATE quantities SET printed_page=319")
            with self.assertRaisesRegex(ValueError, "differs"):
                reviewed_clock(db, row, day)

    def test_reconstructed_canons_at_the_printed_worked_examples(self):
        from four_planets import place
        from mars_model import jd_ut

        # Printed longitude and reconstructed-minus-printed seconds, at the named hour.
        cases = [
            ("Saturn", "1591-03-17", 19.5, (82, 45, 35), 4),
            ("Jupiter", "1591-04-14", 23, (224, 19, 43), 0),
            ("Venus", "1607-04-14", 20.5, (48, 19, 33), -28),
            ("Mercury", "1607-04-14", 20.5, (49, 32, 7), 703),
        ]
        for name, day, hour, (d, m, s), gap in cases:
            lon, _ = place(name, jd_ut(date.fromisoformat(day), hour))
            self.assertAlmostEqual(3600 * lon - (3600 * d + 60 * m + s), gap, delta=1)

    def test_halley_uses_the_three_return_solution_and_1618_its_own_apparition(self):
        import later_comets as comets

        self.assertEqual(comets.FITS[1607], ("90000025", "161", "1607-1759"))
        self.assertEqual(comets.FITS[1618], ("90001582", "42", "1618-11-30 to 1619-01-22"))
        # A target and date alone cannot distinguish another fit of the same comet.
        replacement = "Rec #:90000025 Soln.date: - # obs: 161 (1682-1759)"
        with self.assertRaisesRegex(ValueError, "observation arc"):
            list(comets.parse(replacement, 1607, []))

    def test_every_comet_series_reproduces_the_published_differences(self):
        import later_comets as comets

        places = comets.read(EXAMPLES / "later-comet-places.csv")
        cache = {(int(r["year"]), float(r["jd_ut"])): r for r in comets.read(comets.CACHE)}
        found = comets.results(places, cache)
        self.assertEqual([len(series) for series in found.values()], [29, 29, 22, 12, 31, 28])
        with tempfile.TemporaryDirectory() as temporary:
            written = Path(temporary) / "comets.csv"
            comets.write(written, [r for group in found.values() for r in group])
            actual = comets.read(written)
        expected = comets.read(ROOT / "docs/figures/later-comets.csv")
        self.assertEqual(list(actual[0]), list(expected[0]))
        for row, published in zip(actual, expected, strict=True):
            with self.subTest(reading=published["longitude_id"]):
                # The trigonometric functions and the cubic fit can differ in their
                # last digits across NumPy builds. Tolerance is in arcminutes.
                for key in ("sky_separation_arcmin", "interpolation_separation_arcmin"):
                    if published[key]:
                        self.assertAlmostEqual(
                            float(row.pop(key)), float(published.pop(key)), delta=1e-8
                        )
                self.assertEqual(row, published)

    def test_gemini_additions_and_single_regulus_alignment(self):
        import later_comets as comets
        import mars_parallax_1583_extension as extension

        rows = comets.read(extension.INPUT)
        self.assertEqual(Counter(r["use"] for r in rows), {"parallax": 16, "alignment": 1})
        for r in rows:
            if r["use"] == "parallax":
                self.assertEqual(int(r["hip"]), extension.EXTRA[r["star"]])
            else:
                self.assertEqual(
                    (r["hip"], r["julian_date"], r["clock_seconds"]),
                    ("49669", "1583-01-17", "18000"),
                )

    @unittest.skipUnless(CATALOG, "set TYCHONIDES_CATALOG to the repaired release")
    def test_catalog_reproduces_all_places_and_the_saturn_date_and_hours(self):
        import four_planets_select as planets
        import later_comets as comets

        with closing(sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)) as db:
            selected, excluded = planets.select(db)
            later = comets.select(db)
            clocks = comets.read(EXAMPLES / "four-planet-row-hours.csv")
            by_id = {r["id"]: r for r in selected}
            for held in clocks:
                row = by_id[held["id"]]
                self.assertEqual(
                    (row["clock_id"], str(row["julian_date"])),
                    (held["clock_id"], held["julian_date"]),
                )
            self.assertEqual(len(clocks), 27)
            lat = by_id["assertion-v10-36e7bdb449f28e0b3218"]
            self.assertEqual(
                (str(lat["julian_date"]), lat["degrees_exact"], lat["clock_expression"]),
                ("1584-09-13", "-479/180", "H. 10 M. 43"),
            )
            for suffix, kind, seconds in [
                ("4d9a926f4e86a80abba8", "expected_clock", "11280"),
                ("18e5acaea14c143b1d34", "recorded_clock", "23430"),
                ("e9fb56bf762896bfc650", "recorded_clock", "23655"),
            ]:
                self.assertEqual(
                    db.execute(
                        "select quantity,unit,value_exact from catalogue where id=?",
                        ("assertion-v12-" + suffix,),
                    ).fetchone(),
                    (kind, "second_of_time", seconds),
                )
        with tempfile.TemporaryDirectory() as tmp:
            for name, rows in [
                ("four-planet-log.csv", selected),
                ("four-planet-excluded.csv", excluded),
                ("later-comet-places.csv", later),
            ]:
                file = Path(tmp) / name
                comets.write(file, rows)
                self.assertEqual(file.read_bytes(), (EXAMPLES / name).read_bytes(), name)

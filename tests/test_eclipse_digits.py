"""Tests for the two distinct measures of eclipse magnitude."""

import csv
import math
import os
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from examples import eclipse_digits as digits

ROOT = Path(__file__).resolve().parents[1]
CATALOG = Path(os.environ.get("TYCHONIDES_CATALOG", ROOT / "downloads/tychonides.sqlite")).resolve()


class DiameterTests(unittest.TestCase):
    def test_equal_radii_and_containment(self):
        arc, area = digits.from_width(6, 1)
        self.assertAlmostEqual(arc, 120)
        self.assertAlmostEqual(area, 2 / 3 - math.sqrt(3) / (2 * math.pi))
        self.assertEqual(digits.from_width(9, 0.75), (0, 0.5625))
        self.assertEqual(digits.from_width(12, 3), (360, 1))
        with self.assertRaises(ValueError):
            digits.from_width(12, 0.97)

    def test_chord(self):
        for arc in range(1, 180):
            width = digits.from_arc(arc, 3)
            self.assertAlmostEqual(digits.from_width(width, 3)[0], arc)
        self.assertAlmostEqual(160 * digits.from_arc(60, 3), 168.897, places=3)

    def test_reports_keep_the_two_published_sources_and_pages(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE catalogue(id, source_id, subject, printed_page, value_exact,
                                       quantity, role);
                CREATE TABLE quantities(id, scientific_metadata_json);
                CREATE TABLE contexts(context_id, value_json);
                INSERT INTO contexts VALUES ('date', '{"year":1600,"month":6,"day":30}');
            """)
            sources = [
                *(("brahe-progymnasmata-erara", 2) for _ in range(13)),
                ("riccioli-almagestum-novum-t1", 367),
                ("hevelius-machina-coelestis-vol2", 2),
                ("riccioli-almagestum-novum-t1", 368),
                ("brahe-progymnasmata-erara", 3),
            ]
            for uid, (source, page) in enumerate(sources):
                db.execute(
                    """INSERT INTO catalogue VALUES
                       (?, ?, 'Sun', ?, '6', 'eclipse_extent', 'recorded_reading')""",
                    (uid, source, page),
                )
                db.execute(
                    "INSERT INTO quantities VALUES (?, ?)",
                    (uid, '{"source_date_claim_ids":["date"]}'),
                )
            self.assertEqual({r["id"] for r in digits.reports(db)}, set(range(14)))

    @unittest.skipUnless(CATALOG.exists(), "Local catalog required")
    def test_all_dated_summaries(self):
        with closing(sqlite3.connect(CATALOG.as_uri() + "?mode=ro", uri=True)) as db:
            results = digits.reports(db)
        self.assertEqual(len({r["id"] for r in results}), 14)
        report = ROOT / "docs/figures/eclipse-digits-reports.csv"
        with report.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(
                [{k: str(v) for k, v in row.items()} for row in results],
                list(csv.DictReader(stream)),
            )
        self.assertEqual(len(digits.SOLAR), 9)
        self.assertEqual(results[-1]["date_as_listed"], "1600-06-30")

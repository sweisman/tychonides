import csv
import os
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import saturn_appearances as study


class SaturnAppearancesTests(unittest.TestCase):
    def test_source_dates_and_instrument_comparison(self):
        with study.TIMELINE.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        indexed = {r["id"]: r for r in rows}
        self.assertEqual(len(rows), len(indexed))
        for r in rows:
            self.assertTrue(r["source_url"].startswith("https://"))
            for field in ("first_exact_date", "last_exact_date"):
                if r[field]:
                    date.fromisoformat(r[field])
            if r["last_exact_date"]:
                self.assertLessEqual(r["first_exact_date"], r["last_exact_date"])
        long, short = indexed["huygens-long"], indexed["huygens-short"]
        self.assertEqual(long["first_exact_date"], short["first_exact_date"])
        self.assertEqual(
            (long["telescope_as_reported"], short["telescope_as_reported"]), ("23 feet", "6 feet")
        )
        self.assertEqual(list(study.comparisons().values()), [159, 102, 14, 26, 11, 4])

    @unittest.skipUnless(os.getenv("TYCHONIDES_CATALOG"), "requires released catalog")
    def test_printed_longitudes(self):
        study.verify_longitudes(Path(os.environ["TYCHONIDES_CATALOG"]))

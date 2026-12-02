"""The printed station reductions and the measured angles near elongation."""

import csv
import importlib.util
import math
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


@unittest.skipUnless(importlib.util.find_spec("scipy"), "studies need analysis dependencies")
class VenusCampaignTests(unittest.TestCase):
    def test_printed_reductions(self):
        import venus_1595_campaign as v

        rows = v.station()
        self.assertEqual(sum(r["ra_offset_deg"] != "" for r in rows), 6)
        self.assertLess(max(abs(r["longitude_minus_printed_arcsec"]) for r in rows), 8)
        fits = v.station_fits(rows)
        self.assertTrue(all(13.8 < f["julian_march_day"] < 14.3 for f in fits))
        self.assertAlmostEqual(fits[0]["longitude_deg"], 334.2699, places=4)

    def test_matched_sights_and_horizon(self):
        import venus_1595_campaign as v

        results = v.spring()
        dates = Counter(r["julian_date"] for r in results)
        self.assertEqual(
            dates, {"1595-03-25": 3, "1595-04-03": 4, "1595-05-21": 6, "1595-05-26": 3}
        )
        for r in results:
            # Great-circle distance to the ecliptic point at solar longitude.
            value = math.acos(
                math.cos(math.radians(r["latitude_deg"]))
                * math.cos(math.radians(r["longitude_deg"] - r["solar_longitude_deg"]))
            )
            self.assertAlmostEqual(math.degrees(value), r["elongation_deg"], places=5)
        for row in v.branch_checks():
            delta = abs(row["calculated_altitude_deg"] - v.sexagesimal(row["altitude"]))
            self.assertEqual(delta < 1, row["declination_sign"] == row["ra_offset_sign"] == 1)

    def test_checked_in_exports(self):
        import venus_1595_campaign as v

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            v.study(folder)
            for table in ("reductions", "fits", "places", "branches", "model"):
                name = v.PREFIX + table + ".csv"
                with (
                    (folder / name).open(newline="") as new,
                    (ROOT / "docs/figures" / name).open(newline="") as saved,
                ):
                    actual, expected = csv.DictReader(new), csv.DictReader(saved)
                    self.assertEqual(actual.fieldnames, expected.fieldnames)
                    for row, old in zip(actual, expected, strict=True):
                        for field, value in old.items():
                            if value and (
                                field.endswith(("_deg", "_arcsec", "_arcmin"))
                                or field == "julian_march_day"
                            ):
                                tolerance = (
                                    0.0001
                                    if field in ("julian_march_day", "calculated_altitude_deg")
                                    else 0.000001
                                )
                                if field.endswith("_arcsec"):
                                    tolerance = 0.01
                                if field.endswith("_arcmin"):
                                    tolerance = 0.001
                                self.assertAlmostEqual(
                                    float(row[field]),
                                    float(value),
                                    delta=tolerance + 1e-10,
                                    msg=field,
                                )
                            else:
                                self.assertEqual(row[field], value, field)

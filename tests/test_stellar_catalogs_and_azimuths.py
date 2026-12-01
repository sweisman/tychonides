"""The paired star catalogs and the source-directed horizontal observing series."""

import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))

import solar_venus_azimuths as horizontal
import stellar_catalogs as catalogs


class PairedCatalogTests(unittest.TestCase):
    def test_identified_rows_and_printed_differences(self):
        ids = catalogs.read(catalogs.IDS)
        places = catalogs.read(catalogs.PLACES)
        self.assertEqual(len({(r["constellation"], r["ordinal"]) for r in ids}), 778)
        self.assertEqual(len({r["constellation"] for r in ids}), 45)
        self.assertEqual(len({r["context"] for r in places}), 1555)
        self.assertEqual(
            [(r["constellation"], r["ordinal"], r["hip"]) for r in ids if not r["brahe_context"]],
            [("Cyg", "19", "")],
        )
        modern = {
            r["hip"]: catalogs.modern_place(r, catalogs.EPOCH) for r in catalogs.read(catalogs.HIP)
        }
        rows = list(catalogs.results(places, ids, modern))
        lon = Counter(
            round(r["lon_difference"], 4) for r in rows if r["lon_difference"] is not None
        )
        self.assertEqual((sum(lon.values()), lon[-1], lon[-1.5]), (755, 480, 246))
        for author, expected in (("brahe", 746), ("longomontanus", 743)):
            compared = [r for r in rows if r[author + "_offset_arcmin"] is not None]
            self.assertEqual(len(compared), expected)
            self.assertTrue(all(r["identification_flag"] in ("1", "2") for r in compared))

    def test_horizontal_survey_preserves_both_bearings(self):
        inputs = [r for r in catalogs.read(horizontal.INPUT) if r["review"] == "paired"]
        saved = catalogs.read(ROOT / "docs/figures/solar-venus-azimuth-crossings.csv")
        self.assertEqual(Counter(r["target"] for r in inputs), {"Sun": 376, "Venus": 549})
        self.assertEqual({r["azimuth_id"] for r in inputs}, {r["azimuth_id"] for r in saved})
        self.assertEqual((len({r["azimuth_id"] for r in inputs}), len(saved)), (925, 1397))
        self.assertEqual(
            Counter(
                r["crossing_matches_daypart"]
                for r in saved
                if r["reference"] == "east toward south"
            ),
            {"False": 25, "True": 1},
        )
        # The printed 91° in the unheaded continuation at XII, p. 60 allows two
        # meridian bearings. Only the western crossing is in the stated afternoon.
        (case,) = [
            r
            for r in inputs
            if r["date"] == "1590-03-21" and r["azimuth_arcsec"] == "327600" and r["page"] == "60"
        ]
        coords = {
            (r["target"], r["jd_ut"]): (float(r["ra"]), float(r["dec"]))
            for r in catalogs.read(horizontal.CACHE)
        }
        actual = {r["branch"]: r for r in horizontal.compare([case], coords)}
        self.assertEqual(set(actual), {"east from south", "west from south"})
        self.assertFalse(actual["east from south"]["crossing_matches_daypart"])
        west = actual["west from south"]
        self.assertTrue(west["crossing_matches_daypart"])
        self.assertAlmostEqual(west["conditional_lift_arcmin"], 1.563859, places=5)
        self.assertAlmostEqual(west["standard_refraction_arcmin"], 1.868493, places=5)

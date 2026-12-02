"""Check explorer identities and the October 25 path through the printed calculation."""

import json
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


class MarsExplorerTests(unittest.TestCase):
    def test_sky_coordinates_keep_missing_latitudes_and_epochs(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())
        track = {
            r["longitude_id"]: r for r in explorer.read(explorer.FIGURES / "mars-1595-results.csv")
        }
        jpl = {r["key"]: r for r in explorer.read(explorer.HERE / "mars-ephemeris.csv")}
        for r in data["longitudes"]:
            self.assertEqual(r["latitude_id"], track[r["id"]]["latitude_id"])
            self.assertEqual(r["latitude_arcsec"], track[r["id"]]["latitude_arcseconds_exact"])
            self.assertEqual(r["de441_lat"], jpl[r["id"]]["latitude_degrees"])
            self.assertEqual(r["jd_ut"], jpl[r["id"]]["jd_ut"])
        self.assertEqual(sum(bool(r["latitude_id"]) for r in data["longitudes"]), 17)
        self.assertEqual(
            {s["hip"] for s in data["sky"]["stars"]}, {r["hip"] for r in data["distances"]}
        )
        self.assertEqual(len(data["sky"]["path"]), 114)

    def test_campaigns_use_published_differences_and_reviewed_tenth_opposition(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())["campaigns"]
        self.assertEqual(len(data), 10)
        earlier = {
            r["longitude_id"]: r
            for r in explorer.read(explorer.FIGURES / "mars-oppositions-results.csv")
        }
        for number, campaign in data.items():
            if number != "X":
                for row in campaign["reductions"]:
                    original = earlier[row["id"]]
                    for model, delta in row["delta"].items():
                        self.assertEqual(delta, original[f"{model}_minus_log_arcmin"])
        tenth = data["X"]["reductions"]
        self.assertEqual(len(tenth), 13)
        self.assertEqual(sum(r["timing"] == "printed" for r in tenth), 6)
        self.assertEqual(sum(r["timing"] == "calculated" for r in tenth), 1)
        repeats = {r["repeat_id"]: r for r in tenth if r["repeat_id"]}
        self.assertEqual(len(repeats), 4)
        self.assertFalse(set(repeats) & {r["id"] for r in tenth})
        for p in data["X"]["predictions"]:
            r = repeats[p["reference_id"]]
            self.assertEqual(p["date"], r["date"])
            self.assertEqual(
                Fraction(p["delta"]), 60 * (Fraction(p["degrees"]) - Fraction(r["degrees"]))
            )
        self.assertTrue(any(not p["degrees"] and p["delta"] for p in data["VIII"]["predictions"]))

    def test_published_links_and_values(self):
        import mars_explorer as explorer

        data = json.loads(explorer.OUTPUT.read_text())
        self.assertEqual(len(data["distances"]), 248)
        self.assertEqual(len(data["longitudes"]), 21)
        self.assertEqual(len(data["steps"]), 56)
        case = next(r for r in data["longitudes"] if r["id"].endswith("8fad832b40a7dee4ed8d"))
        self.assertEqual(case["date"], "1595-10-25")
        self.assertEqual(case["reading"], "19° 53′ 0″ ♉")
        self.assertTrue(data["pages"][case["page"]].startswith("https://"))
        operands = [data["premises"][i]["reading"] for i in case["operands"]]
        self.assertEqual(set(operands), {"15° 11′", "30° 55′"})
        step = next(r for r in data["steps"] if r["case"] == case["id"])
        self.assertAlmostEqual(float(step["difference"]), -4.555)
        cases = {r["id"] for r in data["longitudes"]}
        self.assertTrue(
            all(set(r["cases"]) <= cases for r in data["distances"] + data["declinations"])
        )
        self.assertEqual(
            sum(bool(r["cases"]) and r["difference"] != "" for r in data["distances"]), 138
        )
        for r in data["distances"]:
            self.assertEqual(bool(r["qualification"]), r["difference"] == "")

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the released SQLite catalog")
    def test_regeneration_from_release(self):
        import mars_explorer as explorer

        url = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(url, uri=True)) as db:
            self.assertEqual(explorer.dataset(db), json.loads(explorer.OUTPUT.read_text()))

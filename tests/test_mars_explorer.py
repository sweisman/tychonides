"""Check explorer identities and the October 25 path through the printed calculation."""

import json
import os
import sqlite3
import sys
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))


class MarsExplorerTests(unittest.TestCase):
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

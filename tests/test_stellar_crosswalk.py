"""Full stellar concordance, uncertainty handling and local calibration."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from html import escape
from pathlib import Path
from statistics import median

from examples import stellar_crosswalk as sc

HTML = sc.FIGURES / "crosswalk-catalogs.html"


class CompleteCrosswalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.early = sc.read(sc.FIGURES / "crosswalk-earlier.csv")
        cls.late = sc.read(sc.FIGURES / "crosswalk-stars.csv")
        cls.index = {r["key"]: r for r in cls.late}

    def test_layout_precedes_numbers(self):
        order = sc.layout()
        self.assertEqual(
            set(order[0]), {"abbr", "rank", "rubric", "latitude_id", "grade", "earlier_ordinals"}
        )
        inv = sc.identify(order, {r["key"] for r in self.early})
        self.assertEqual(
            Counter(r["author"] for r in self.early), {"brahe": 777, "longomontanus": 778}
        )
        self.assertEqual(len(inv), 778)
        self.assertEqual(
            Counter(r["grade"] for r in self.early if r["author"] == "longomontanus"),
            {"strict": 713, "candidate": 59, "ambiguous": 6},
        )
        order[0]["earlier_ordinals"] = "2"
        with self.assertRaisesRegex(ValueError, "Multiple uses"):
            sc.identify(order, set(inv))

    def test_inventory_and_roles(self):
        self.assertEqual(len(self.index), 1470)
        self.assertEqual(len({r["lat_id"] for r in self.late}), 1470)
        self.assertEqual(
            Counter(r["role"] for r in self.late), {"adopted_value": 1452, "source_alternative": 18}
        )
        self.assertEqual(sum(bool(r["mag_id"]) for r in self.late), 1469)
        self.assertEqual(sum(bool(r["editorial_id"]) for r in self.late), 2)
        self.assertEqual(sum("edition supplies sign" in r["limits"] for r in self.late), 229)
        self.assertEqual(self.index["Eri 40"]["mag_id"], "")
        self.assertEqual(self.index["Peg 5"]["lon"], "")
        self.assertEqual(self.index["Vir 26"]["lat"], "")
        for r in self.late:
            if r["grade"] not in sc.PAIRED:
                self.assertEqual(r["brahe_lon_arcmin"], "")
            if r["grade"] == "alternative":
                self.assertEqual(r["alternative_of"], self.index[r["parent"]]["lat_id"])
                self.assertEqual(r["adopted_class_match"], "yes")
        self.assertEqual(self.index["Sgr 6"]["adopted_lon_arcmin"], "")

    def test_edition_and_catalog_distinctions(self):
        head = self.index["Oph 1"]
        self.assertAlmostEqual(float(head["edition_lon"]) - float(head["lon"]), 10)
        star = self.index["Cha 6"]
        self.assertAlmostEqual(float(star["edition_lat"]) - float(star["lat"]), 5)
        self.assertEqual(self.index["Aqr 41"]["certainty"], "2")
        self.assertEqual(self.index["Aqr 42"]["certainty"], "3")
        self.assertEqual(self.index["Hyi 1"]["certainty"], "")

    def test_units_and_wrap(self):
        self.assertEqual(sc.difference(1, 359, True), 120)
        self.assertEqual(sc.difference(359, 1, True), -120)
        self.assertEqual(sc.difference(0, ""), "")
        self.assertAlmostEqual(sc.separation({"lon": 359, "lat": 0}, {"lon": 1, "lat": 0}), 120)
        self.assertEqual(sc.separation({"lon": 15, "lat": 90}, {"lon": 90, "lat": 90}), 0)
        self.assertEqual(sc.separation({"lon": 0, "lat": 0}, {"lon": "", "lat": 0}), "")

    def test_independent_calibration_groups(self):
        common = [
            r
            for r in self.late
            if r["grade"] == "strict" and all(r[a + "_local_residual"] for a in sc.AUTHORS)
        ]
        self.assertEqual(len(common), 524)
        for r in common:
            self.assertEqual(r["certainty"], "2")
            refs = [self.index[r["abbr"] + " " + k] for k in r["anchors"].split()]
            self.assertTrue(all(s["grade"] == "strict" and s["certainty"] == "1" for s in refs))
            for a in sc.AUTHORS:
                center = median(float(q[a + "_lon_arcmin"]) for q in refs)
                self.assertAlmostEqual(
                    float(r[a + "_local_residual"]), float(r[a + "_lon_arcmin"]) - center, places=4
                )
        self.assertEqual(
            [median(abs(float(r[a + "_local_residual"])) for r in common) for a in sc.AUTHORS],
            [0.38333, 0.45],
        )

    def test_embedded_data(self):
        code = HTML.read_text(encoding="utf-8")
        payload = code.split("const [early,rows]=", 1)[1].split(";\n", 1)[0]
        early, late = json.loads(payload)
        self.assertEqual(
            [r["lat_id"] for r in early + late], [r["lat_id"] for r in self.early + self.late]
        )


CHECKS = """
try {
 const test=(condition,message)=>{if(!condition)throw Error(message)};
 const set=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event("change"));};
 for(const width of [1100,390]){
  frameElement.width=width;
  $("reset").click();
  test(current.length===1470,"coverage");
  $("next").click();test($("choice").value==="Ari 2","next");
  set("filter","common");test(current.length===524&&points.length===524,"local plot");
  set("author","longomontanus");test($("overview").textContent.includes("0.450"),"comparison");
  go("Tau 7");test($("entries").rows.length===7,"ambiguous Pleiades");
  go("Com 12");test($("entries").rows.length===2,"alternative");
  go("Cyg 25");test($("entries").rows.length===2,"single source");
  set("grade","outside");test(current.length===229,"unrepresented");
  set("group","Gem");test(!current.length&&$("record").hidden,"empty filter");
  $("reset").click();$("find").value="sirius";$("find").dispatchEvent(new Event("input"));
  test(current.some(r=>r.key==="CMa 1"),"search");
  test(document.documentElement.scrollWidth<=innerWidth+1,"width "+width);
 }
 parent.document.body.textContent="CROSSWALK-PASS";
}catch(e){parent.document.body.textContent="CROSSWALK-CHECK "+e.message;}
"""


@unittest.skipUnless(
    os.getenv("ATLAS_BROWSER") and shutil.which("chromium"), "Optional Chromium check"
)
class BrowserCheck(unittest.TestCase):
    def test_interactions(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = HTML.read_text(encoding="utf-8").replace(
                "</body>", "<script>" + CHECKS + "</script></body>"
            )
            path = Path(tmp) / "check.html"
            path.write_text(
                '<!doctype html><body><iframe width="1100" height="1000" srcdoc="'
                + escape(page, quote=True)
                + '"></iframe></body>',
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    "chromium",
                    "--headless",
                    "--disable-gpu",
                    "--disable-background-networking",
                    "--no-first-run",
                    "--user-data-dir=" + tmp + "/profile",
                    "--virtual-time-budget=3000",
                    "--dump-dom",
                    path.as_uri(),
                ],
                text=True,
                capture_output=True,
                timeout=35,
            )
            self.assertEqual(result.returncode, 0, result.stderr[:320])
            body = result.stdout.split("<body>")[-1].split("</body>")[0]
            self.assertEqual(body.strip()[:150], "CROSSWALK-PASS")

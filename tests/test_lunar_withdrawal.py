"""Dated lunar evidence checks using public samples, independent of ephemeris installation."""

import json
import math
import os
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter, defaultdict
from datetime import date
from html import escape
from pathlib import Path

from examples import lunar_withdrawal as lw

HTML = lw.FIGURES / "withdrawal-curves.html"


class Withdrawal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.windows = lw.read(lw.FIGURES / "withdrawal-dates.csv")
        cls.source = lw.read(lw.FIGURES / "sky-limits.csv")
        cls.series = defaultdict(list)
        for r in lw.read(lw.FIGURES / "withdrawal-samples.csv"):
            cls.series[r["start"]].append(r)
        cls.directions = lw.read(lw.FIGURES / "withdrawal-reports.csv")

    def test_calendar(self):
        intervals = [lw.dates(r) for r in self.source]
        self.assertIn((date(1653, 2, 8), 2, 3, None), intervals)
        self.assertIn((date(1652, 7, 30), 1, None, None), intervals)
        self.assertIn((date(1653, 1, 12), 1, 1, None), intervals)
        self.assertIn((date(1656, 7, 29), 1, 4, None), intervals)
        self.assertEqual(lw.miss(-2, 0, 1), 2)
        self.assertEqual(lw.miss(5, 2, None), 0)
        self.assertEqual(lw.miss(5, None, None), "")
        place, rate = lw.month_segment(
            date(1699, 12, 31), {(1699, 12): ("", 359), (1700, 1): ("", 2)}
        )
        self.assertEqual(place, 359)
        self.assertAlmostEqual(rate, 3 / 31)

    def test_disk_projection(self):
        sem = 0.0045
        self.assertAlmostEqual(lw.gap(0, sem), sem)
        self.assertAlmostEqual(lw.gap(math.pi / 2 - sem, sem), 0)
        self.assertLess(lw.colatitude(5, 1), lw.colatitude(0, 1))
        self.assertGreater(lw.colatitude(5, 1, "Grimaldus"), lw.colatitude(0, 1, "Grimaldus"))

    def test_sampling(self):
        self.assertEqual(len(self.series), 38)
        for r, source in zip(self.windows, self.source, strict=True):
            self.assertEqual(source["month_argument_id"], r["month_argument_id"])
            days = self.series[r["start"]]
            self.assertEqual(len(days), 161)
            self.assertEqual([float(s["day"]) for s in days], [i / 8 for i in range(-80, 81)])
            for k, v in [
                ("relative_day", "disk_percent"),
                ("angular_day", "angle_arcsec"),
                ("proxy_day", "proxy_percent"),
                ("longitude_day", "fixed_percent"),
            ]:
                extreme = (min if k == "proxy_day" else max)(days, key=lambda s: float(s[v]))
                self.assertAlmostEqual(float(r[k]), float(extreme["day"]), delta=0.125)
            self.assertLessEqual(float(r["site_lower_day"]), float(r["latitude_day"]))
            self.assertGreaterEqual(float(r["site_upper_day"]), float(r["latitude_day"]))
            self.assertGreater(float(r["center_swing_deg"]), float(r["parallax_swing_bound_deg"]))

    def test_register(self):
        self.assertEqual(len(self.directions), 148)
        self.assertEqual(len({r["group"] for r in self.directions}), 101)
        self.assertEqual(
            Counter(r["change"] for r in self.directions),
            {"increasing": 66, "decreasing": 40, "stationary": 40, "ambiguous": 2},
        )
        for r in self.directions:
            days = self.series[r["start"]]
            i = 80 + 8 * int(r["offset"])
            key = "disk_percent" if r["feature"] == "Crisium" else "proxy_percent"
            self.assertAlmostEqual(
                float(r["change_percent"]),
                float(days[i + 8][key]) - float(days[i][key]),
                delta=0.000006,
            )
            if r["change"] in ("stationary", "ambiguous"):
                self.assertEqual(r["same_direction"], "")

    def test_embedded_data(self):
        txt = HTML.read_text(encoding="utf-8")
        windows, obs, samples = json.loads(
            txt.split("const [windows,reports,samples]=", 1)[1].split(";\n", 1)[0]
        )
        self.assertEqual(list(samples), [r["start"] for r in self.windows])
        self.assertEqual((len(windows), len(obs)), (38, 148))


CHECKS = """
try {
 for(const width of [1100,390]){
  frameElement.width=width;
  for(let i=0;i<38;i++){
   $("next").click();
   $("mode").selectedIndex=i%4;
   $("mode").dispatchEvent(new Event("change"));
   $("day").value=i%21-10;
   $("day").dispatchEvent(new Event("input"));
   if(document.documentElement.scrollWidth>innerWidth+1)throw Error("layout "+width+" "+i);
   if(/NaN|undefined|Infinity/.test(document.querySelector("main").textContent))throw Error("numbers");
  }
  if(list.selectedIndex!==0)throw Error("paging");
  $("prev").click();
  if(list.selectedIndex!==37)throw Error("reverse");
  $("next").click();
 }
 parent.document.body.textContent="WITHDRAWAL-PASS";
}catch(e){parent.document.body.textContent="WITHDRAWAL-CHECK "+e.message;}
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
            self.assertEqual(body.strip()[:150], "WITHDRAWAL-PASS")

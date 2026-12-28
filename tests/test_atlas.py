"""Run the atlas in headless Chromium against the actual public CSVs."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
JS = (ROOT / "assets/atlas.js").read_text()
PAGE = (DOCS / "atlas.html").read_text()
FILES = json.loads(re.search(r"const files = (\{[^;]+\});", JS)[1])
PAGES = json.loads(re.search(r"const pages = (\[[^;]+\]);", JS)[1])

TEST = """
(async()=>{
  const fail=message=>{throw Error(message)};
  for(const p of pages){
    location.hash=p.slug;
    await loadPage();
    await new Promise(r=>setTimeout(r,15));
    const check=()=>{
      if(document.documentElement.scrollWidth>innerWidth+1)
        fail(p.slug+" exceeds viewport "+innerWidth+" / "+document.documentElement.scrollWidth);
      if(!canvas.querySelector("table"))fail(p.slug+" no table, "+canvas.textContent.slice(0,120));
      if(/NaN|undefined|Infinity/.test(canvas.innerHTML))fail(p.slug+" bad data "+canvas.textContent.match(/.{0,40}(NaN|undefined|Infinity).{0,40}/)?.[0]);
      for (const svg of canvas.querySelectorAll("svg")){
        for(const t of svg.querySelectorAll("text")){
          const bb=t.getBBox();
          if(bb.x < -3 || bb.x+bb.width>884)fail(p.slug+" clipped label "+t.textContent);
        }
      }
    };
    frameElement.width="1140";
    check();
    frameElement.width="390";
    if(innerWidth!==390)fail("wrong viewport "+innerWidth);
    check();
    const change=(n,i)=>{
      const select=controls.querySelectorAll("select")[n];
      select.selectedIndex=i;
      select.dispatchEvent(new Event("change"));
      check();
    };
    if(p.slug==="opposition"){
      change(0,1);
      const reductions=[...controls.querySelectorAll("select")[1].options];
      change(1,reductions.findIndex(o=>o.textContent.endsWith("worksheet")));
      if(!canvas.textContent.includes("1582 stellar reduction · same longitude")||
         !canvas.textContent.includes("Erichthonius"))fail("1582 worksheet link");
      change(0,9);
      const symbol=canvas.querySelector('g[data-row="3"]');
      symbol.dispatchEvent(new MouseEvent("click",{bubbles:true}));
      if(controls.querySelectorAll("select")[1].selectedIndex!==1)fail("Mars date selection");
    }
    if(p.slug==="wheel"){
      const slider=canvas.querySelector("input");
      slider.value=30;
      slider.dispatchEvent(new Event("input"));
      const sight=()=>canvas.querySelector("output").textContent.split(" · ")[1];
      const initial=sight();
      change(2,5);
      if(initial===sight()||canvas.querySelector("input").value!=="30")fail("arm length or time");
      change(1,6);
      if(!canvas.textContent.includes("First opposition    day 0")||
         !canvas.textContent.includes("Interval    780.52 days"))fail("opposition phase");
      change(0,3);
      if(canvas.textContent.includes("First opposition    day 0"))fail("solar phase");
    }
    if(p.slug==="triangles")for(let i=1;i<9;i++)change(1,i);
    if(p.slug==="station"&&!canvas.textContent.includes("five fitted"))fail("station fits");
    if(p.slug==="horizon"){
      canvas.querySelector("button:last-child").click();
      if(!canvas.textContent.includes("03:30"))fail("eclipse clock");
    }
    if(p.slug==="tables"){
      for(let i=1;i<6;i++)change(1,i);
      if(!canvas.textContent.includes("Difference (°)"))fail("descension full scale");
      change(3,1);
      if(!canvas.textContent.includes("Difference (″)"))fail("descension detail scale");
      change(0,1);
      change(2,1);
      change(0,0);
    }
    const first=controls.querySelector("select");
    if(first){
      for(let i=1;i<Math.min(16,first.length);i++){
        change(0,i);
      }
    }
    if(p.slug==="catalog"){
      for(const v of ["−1′ · 480","−1½′ · 246","Unavailable · 23","Unmatched entry (1)","convertible longitudes (22)"])
        if(!canvas.textContent.includes(v))fail("catalog "+v+" "+canvas.textContent.slice(0,130));
    }
  }
  const cells=data(129).map(r=>({...r,...coordinate(r)}));
  const maxima=[2.3,4.3,2,60,726,360295];
  unique(cells.map(r=>r.table)).forEach((s,i)=>{
    const diffs=cells.filter(r=>r.table===s&&r.status==="exact").map(r=>Math.abs(+r.difference_arcsec));
    if(Math.abs(Math.max(...diffs)-maxima[i])>.51)fail(s+" "+Math.max(...diffs));
  });
  parent.document.body.textContent="ATLAS-PASS";
})().catch(e=>parent.document.body.textContent="ATLAS-FAIL "+e.message);
"""


class TestAtlas(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(len({x["slug"] for x in PAGES}), 18)
        guide = (DOCS / "atlas-guide.md").read_text()
        for page in PAGES:
            self.assertIn("atlas.html#" + page["slug"], guide)
            for name in page["studies"]:
                study = DOCS / (name + ".md")
                title = study.read_text().splitlines()[0].removeprefix("# ")
                self.assertIn(f"[{title}]({name}.md)", guide)
                self.assertIn(title.replace("*", ""), JS)
            for key in page["files"]:
                self.assertTrue((DOCS / FILES[str(key)]).is_file())

    @unittest.skipUnless(
        os.getenv("ATLAS_BROWSER") and shutil.which("chromium"), "Optional Chromium check"
    )
    def test_views(self):
        raw = {name: (DOCS / name).read_text() for name in FILES.values()}
        mock = "const raw=" + json.dumps(raw).replace("</", "<\\/") + ";"
        mock += "window.fetch=async(path)=>({ok:true,text:async()=>raw[path]});"
        code = mock + JS + TEST
        page = PAGE.replace('<script defer src="../assets/atlas.js"></script>', "")
        page = page.replace(
            '<link rel="stylesheet" href="../assets/atlas.css">',
            "<style>" + (ROOT / "assets/atlas.css").read_text() + "</style>",
        )
        page = page.replace("</body>", "<script>" + code + "</script></body>")
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "test.html"
            # srcdoc keeps both viewports same-origin under file://.
            from html import escape

            html.write_text(
                '<!doctype html><body><iframe height="900" width="1140" srcdoc="'
                + escape(page, quote=True)
                + '"></iframe></body>'
            )
            result = subprocess.run(
                [
                    "chromium",
                    "--headless",
                    "--disable-gpu",
                    "--no-first-run",
                    "--disable-background-networking",
                    "--user-data-dir=" + tmp + "/profile",
                    "--virtual-time-budget=8000",
                    "--dump-dom",
                    html.as_uri(),
                ],
                text=True,
                capture_output=True,
                timeout=45,
            )
        self.assertEqual(result.returncode, 0, result.stderr[:350])
        body = result.stdout.split("<body>")[-1].split("</body>")[0]
        self.assertTrue(body.strip() == "ATLAS-PASS", body[:180])

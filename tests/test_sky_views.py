"""Exercise the self-contained sky explorers at narrow and wide widths."""

import os
import shutil
import subprocess
import tempfile
import unittest
from html import escape
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[1] / "docs/figures"

CHECKS = """
try {
 const get=id=>document.getElementById(id);
 const check=(ok,why)=>{if (!ok) throw Error(why)};
 const widthCheck=()=>{
  check(document.documentElement.scrollWidth <= innerWidth+1, "page wider than "+innerWidth);
  check(!/NaN|Infinity|undefined/.test(document.querySelector("main").innerHTML),"invalid value");
 };
 for(const width of [1140,390]) {
  frameElement.width=width;
  check(innerWidth===width,"viewport");
  if(get("chosen")){
    const s=get("subset");
    s.value="all"; s.dispatchEvent(new Event("change"));
    check(get("chosen").options.length===87,"candidate count");
    const feature=get("feature").textContent;
    get("next").click();
    check(get("feature").textContent!==feature,"next candidate");
    get("advance").click();
    for(const option of s.options){
       s.value=option.value;s.dispatchEvent(new Event("change"));
       if(s.value==="disagree")check(get("chosen").options.length===4,"class changes");
       check(get("entries").rows.length===3,"catalog table");
       check(get("map").querySelectorAll("[data-key]").length>0,"map");
       widthCheck();
    }
  }else{
    get("only").click();
    check(get("readout").textContent.includes("day -6.75"),"parallax maximum");
    get("variation").value=0;
    get("variation").dispatchEvent(new Event("input",{bubbles:true}));
    check(get("readout").textContent.includes("no unique maximum"),"constant distance");
    get("play").click();
    check(get("play").textContent==="Pause","animation");
    get("play").click();
    widthCheck();
  }
 }
 parent.document.body.textContent="SKY-PASS";
}catch(e){parent.document.body.textContent="SKY-CHECK "+e.message;}
"""


@unittest.skipUnless(
    os.getenv("ATLAS_BROWSER") and shutil.which("chromium"), "Optional Chromium check"
)
class SkyViews(unittest.TestCase):
    def test_explorers(self):
        for name in ("sky-libration", "sky-atlas"):
            with self.subTest(view=name), tempfile.TemporaryDirectory() as tmp:
                page = (FIGURES / (name + ".html")).read_text(encoding="utf-8")
                page = page.replace("</body>", "<script>" + CHECKS + "</script></body>")
                path = Path(tmp) / "check.html"
                path.write_text(
                    '<!doctype html><body><iframe width="1140" height="900" srcdoc="'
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
                        "--virtual-time-budget=2500",
                        "--dump-dom",
                        path.as_uri(),
                    ],
                    text=True,
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr[:350])
                body = result.stdout.split("<body>")[-1].split("</body>")[0]
                self.assertTrue(body.strip() == "SKY-PASS", body[:190])

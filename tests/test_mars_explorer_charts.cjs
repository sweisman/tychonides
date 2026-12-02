const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = resolve(__dirname, "..");
const context = vm.createContext({});
vm.runInContext(readFileSync(resolve(root, "assets/mars-parallax-chart.js"), "utf8"), context);
const {parallax} = JSON.parse(readFileSync(resolve(root, "docs/figures/mars-explorer.json")));

function separation([a,b],[c,d]) {
  const rad=Math.PI/180;
  const h=Math.sin((d-b)*rad/2)**2+
    Math.cos(b*rad)*Math.cos(d*rad)*Math.sin((c-a)*rad/2)**2;
  return 2*Math.asin(Math.sqrt(h))*3600/rad;
}

test("Both plotted arcs preserve the separation from their star at their own epoch", () => {
  for (const night of Object.values(parallax)) for (const r of night.readings) {
    const [n,d=1]=r.observed_exact_arcsec.split("/").map(Number);
    for (const [star,mars,angle] of [
      [r.star_direction,r.mars_direction,n/d],
      [night.stars[r.hip].direction,night.mars_direction,r.corrected_arcsec],
    ]) {
      for (const p of context.marsDistanceArc(star,mars,angle,12))
        assert.ok(Math.abs(separation(star,p)-angle)<1e-6,r.id);
    }
  }
});

test("Dawn moves back toward the evening coordinate under each historical rate", () => {
  for (const n of ["1582-12-26","1583-01-17"]) for (const w of parallax[n].worksheets) {
    const [evening,dawn,...reduced]=context.marsWorksheetPositions(w);
    const west=evening.latitude_deg===null?1:-1;
    assert.ok(Math.abs(west*(dawn.degrees-evening.degrees)*3600-w.apparent)<1e-7);
    for (const p of reduced) {
      const expected=w.apparent-w.rates[p.basis];
      assert.ok(Math.abs(west*(p.degrees-evening.degrees)*3600-expected)<1e-7);
      assert.equal(p.latitude_deg,dawn.latitude_deg);
      assert.equal(p.id,dawn.id);
    }
  }
});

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

test("Motion and differential refraction can be removed independently at the recorded epoch", () => {
  for (const night of Object.values(parallax)) for (const r of night.readings) {
    const [n,d=1]=r.observed_exact_arcsec.split("/").map(Number), recorded=n/d;
    for (const motion of [false,true]) for (const air of ["none","standard","cold","tycho"]) {
      const bend={none:0,standard:r.refraction_arcsec,cold:r.cold_refraction_arcsec,tycho:r.tycho_refraction_arcsec}[air];
      const result=context.marsParallaxDistance(r,recorded,{motion,air});
      assert.equal(result.bend,bend);
      assert.ok(Math.abs(result.adjusted-(recorded-(motion?r.motion_arcsec:0)-bend))<=0.000051,r.id);
    }
  }
});

test("The November 25 Elnath sessions reproduce the published +57″ change of refraction", () => {
  const readings=parallax["1582-11-25"].readings;
  const mean=session=>{
    const rows=readings.filter(r=>r.session===session);
    return rows.reduce((s,r)=>s+r.refraction_arcsec,0)/rows.length;
  };
  assert.equal(Math.round(mean("second")-mean("first")),57);
});

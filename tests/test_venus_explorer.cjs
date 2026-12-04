const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const root=resolve(__dirname,"..");
const context=vm.createContext({});
vm.runInContext(readFileSync(resolve(root,"assets/venus-explorer.js"),"utf8"),context);
const data=JSON.parse(readFileSync(resolve(root,"docs/figures/venus-explorer.json")));
const pairs=data.pairs.filter(p=>p.source_kind==="recap");
function figure(name) {
  const [header,...lines]=readFileSync(resolve(root,"docs/figures/"+name+".csv"),"utf8").trim().split(/\r?\n/);
  return lines.map(line=>Object.fromEntries(line.split(",").map((v,i)=>[header.split(",")[i],v])));
}
const published=name=>figure("parallax-venus-"+name);
const matches=(value,decimal)=>assert.ok(Math.abs(value-Number(decimal))<0.05001,value+" vs "+decimal);
const settings={motion:true,basis:"de441",scale:"850",air:"none"};
test("Both changes match the exact log readings and the published whole-campaign scenarios",()=>{
  assert.equal(pairs.length,7);
  const columns=published("pairs");
  for(const [i,pair] of pairs.entries()) {
    assert.equal(Number(pair.date.slice(-2)),Number(columns[i].day));
    for(const [key,value] of Object.entries(pair.terms)) matches(value,columns[i][key]);
    const rows=context.venusComparison(pair,settings);
    for(const [i,method] of ["from_altitude","armillae"].entries()) {
      const value=time=>Number(pair.readings[time+"_declination_"+method].exact);
      assert.equal(rows[i].observed_arcsec,value("evening")-value("meridian"));
    }
  }
  for(const s of published("scenarios")) {
    const residuals=pairs.map(pair=>{
      const [altitude,rings]=context.venusComparison(pair,{...settings,air:s.refraction});
      const row=s.recorded_change==="by_armillae"?rings:altitude;
      return row[s.parallax==="modern"?"observed_minus_de441_arcsec":"observed_minus_historical_arcsec"];
    });
    const mean=residuals.reduce((a,b)=>a+b,0)/residuals.length;
    matches(mean,s.mean_arcseconds);
    matches(Math.sqrt(residuals.reduce((a,v)=>a+(v-mean)**2,0)/(residuals.length-1)),s.standard_deviation_arcseconds);
    matches(Math.min(...residuals),s.least_arcseconds);matches(Math.max(...residuals),s.greatest_arcseconds);
  }
});
test("March 4 reproduces the log-rate and tangent-distance scenarios only on their supported date",()=>{
  for(const line of published("march-4")) for(const air of ["tycho_stellar","longomontanus_mean","bennett"]) {
    const s={...settings,scale:"tangent",basis:line.motion_estimate==="Horizons"?"de441":"log",air};
    const [r]=context.venusExport(pairs[0],s,data);
    assert.equal(r.refraction_basis.includes("adopted solar distance"),air==="longomontanus_mean");
    matches(r.motion_arcsec,line.motion_arcseconds);
    matches(line.parallax_scale==="historical"?r.observed_minus_historical_arcsec:r.observed_minus_de441_arcsec,line["residual_"+air+"_arcseconds"]);
    const [other]=context.venusComparison(pairs[1],s);
    assert.equal(other.motion_basis,"DE441");assert.equal(other.historical_distance_earth_radii,850);
  }
});
test("Displaying raw motion adds it back to both predictions while preserving the residual",()=>{
  for(const p of data.pairs) for(const air of ["none","tycho_stellar","bennett","longomontanus_mean","tangent_law"]) {
    const reduced=context.venusComparison(p,{...settings,air});
    const full=context.venusComparison(p,{...settings,air,motion:false});
    for(const [i,r] of reduced.entries()) {
      assert.ok(Math.abs(full[i].plotted_arcsec-r.plotted_arcsec-r.motion_arcsec)<1e-8);
      assert.ok(Math.abs(full[i].observed_minus_de441_arcsec-r.observed_minus_de441_arcsec)<1e-8);
      assert.ok(Math.abs(full[i].observed_minus_historical_arcsec-r.observed_minus_historical_arcsec)<1e-8);
    }
  }
});
test("The four dated reconstructions match all sixteen published instrument reductions",()=>{
  const labels={"portable mean":"mean","steel":"steel","revolving":"revolving","mural meridian and portable evening":"mural"};
  const nightly=data.pairs.filter(p=>p.source_kind==="daily_log");
  assert.deepEqual(nightly.map(p=>p.date),[27,28,29,30].map(d=>"1590-03-"+d));
  for(const expected of figure("venus-1590-late-crossings")) {
    const p=nightly.find(p=>p.date==="1590-03-"+expected.day);
    const s={...settings,quadrant:labels[expected.instruments]};
    const [alt,rings]=context.venusComparison(p,s);
    matches(alt.observed_arcsec,expected.altitude_change_in_declination_arcsec);
    matches(rings.observed_arcsec,expected.ring_change_in_declination_arcsec);
    matches(rings.observed_arcsec-alt.observed_arcsec,expected.difference_of_changes_arcsec);
    matches(alt.motion_arcsec,expected.modeled_geocentric_change_arcsec);
    matches(alt.de441_parallax_arcsec,expected.modeled_diurnal_parallax_change_arcsec);
    const [download]=context.venusExport(p,s,data);
    assert.equal(download.meridian_altitude_adopted_arcsec,Number(expected.meridian_altitude_arcsec));
    assert.equal(download.evening_altitude_adopted_arcsec,Number(expected.evening_altitude_arcsec));
    assert.equal(download.meridian_recap_altitude,"");
    assert.ok(download.meridian_url.includes("/page/") && download.evening_url.includes("/page/"));
    assert.ok(download.recap_source_url.endsWith("/n82/mode/1up"));
  }
  const [march29]=context.venusExport(nightly[2],settings,data);
  assert.equal(march29.evening_adopted_clock,"07:17:20");
  assert.equal(march29.evening_recap_clock,"07:16:15");
  assert.notEqual(march29.meridian_page,march29.evening_page);
});

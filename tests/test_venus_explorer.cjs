const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const root=resolve(__dirname,"..");
const context=vm.createContext({});
vm.runInContext(readFileSync(resolve(root,"assets/venus-explorer.js"),"utf8"),context);
const {pairs}=JSON.parse(readFileSync(resolve(root,"docs/figures/venus-explorer.json")));
function published(name) {
  const [header,...lines]=readFileSync(resolve(root,"docs/figures/parallax-venus-"+name+".csv"),"utf8").trim().split(/\r?\n/);
  return lines.map(line=>Object.fromEntries(line.split(",").map((v,i)=>[header.split(",")[i],v])));
}
const matches=(value,decimal)=>assert.ok(Math.abs(value-Number(decimal))<0.05001,value+" vs "+decimal);
const settings={motion:true,basis:"de441",scale:"850",air:"none"};
test("Both changes match the exact log readings and the published whole-campaign scenarios",()=>{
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
    const [r]=context.venusComparison(pairs[0],s);
    matches(r.motion_arcsec,line.motion_arcseconds);
    matches(line.parallax_scale==="historical"?r.observed_minus_historical_arcsec:r.observed_minus_de441_arcsec,line["residual_"+air+"_arcseconds"]);
    const [other]=context.venusComparison(pairs[1],s);
    assert.equal(other.motion_basis,"DE441");assert.equal(other.historical_distance_earth_radii,850);
  }
});
test("Displaying raw motion adds it back to both predictions while preserving the residual",()=>{
  for(const p of pairs) for(const air of ["none","tycho_stellar","bennett","longomontanus_mean","tangent_law"]) {
    const reduced=context.venusComparison(p,{...settings,air});
    const full=context.venusComparison(p,{...settings,air,motion:false});
    for(const [i,r] of reduced.entries()) {
      assert.ok(Math.abs(full[i].plotted_arcsec-r.plotted_arcsec-r.motion_arcsec)<1e-8);
      assert.ok(Math.abs(full[i].observed_minus_de441_arcsec-r.observed_minus_de441_arcsec)<1e-8);
      assert.ok(Math.abs(full[i].observed_minus_historical_arcsec-r.observed_minus_historical_arcsec)<1e-8);
    }
  }
});

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = resolve(__dirname, "..");
const context = vm.createContext({});
vm.runInContext(readFileSync(resolve(root, "assets/mars-parallax-chart.js"), "utf8"), context);
vm.runInContext(readFileSync(resolve(root, "assets/mars-comparisons.js"), "utf8"), context);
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

const fraction=s=>{const [n,d=1]=s.split("/").map(Number);return n/d;};
test("Overview preserves interval identities, shared readings and within-session scatter",()=>{
  for (const clock of [false,true]) for (const air of ["none","tycho","standard","cold"]) {
    const settings={clock,air,motion:true}, pairs=context.marsOverview(parallax,settings,fraction,"historical");
    assert.equal(pairs.length,36);assert.equal(pairs.filter(p=>p.display).length,clock?34:36);
    let last=Infinity;
    for (const p of pairs) {
      if (p.display) {assert.ok(Math.abs(p.display.historical)<=last);last=Math.abs(p.display.historical);}
      const ids=pair=>[...pair.before.rows,...pair.after.rows].map(r=>r.id);
      const shared=pairs.filter(q=>q!==p && ids(q).some(id=>ids(p).includes(id))).map(q=>q.id);
      assert.deepEqual([...p.shared].sort(),[...shared].sort());
      const row=context.marsOverviewRow(p,settings);
      assert.equal(row.altitude_clock_refraction,clock?"Bennett (10 °C, 1010 hPa)":null);
      assert.equal(row.clock_available,Boolean(p.display));assert.equal(row.earlier_ids.length,p.before.rows.length);
      for (const [g,sd] of [[p.before,p.scatterBefore],[p.after,p.scatterAfter]]) {
        if (g.rows.length<2 || (clock&&!g.adjusted)) {assert.equal(sd,null);continue;}
        const vals=g.rows.map(r=>{
          const e=clock?r.clock_adjusted:r;
          const bend={none:0,standard:e.refraction_arcsec,cold:e.cold_refraction_arcsec,tycho:e.tycho_refraction_arcsec}[air];
          return fraction(r.observed_exact_arcsec)-e.geocentric_arcsec-bend;
        });
        let differences=0;
        for(let i=0;i<vals.length;i++)for(let j=0;j<i;j++)differences+=(vals[i]-vals[j])**2;
        assert.ok(Math.abs(sd-Math.sqrt(differences/(vals.length*(vals.length-1))))<1e-8);
      }
    }
  }
});
test("Worksheet export preserves the printed comparison and distinguishes the alternate clock",()=>{
  const rows=Object.values(parallax).flatMap(n=>(n.worksheets||[]).flatMap(w=>context.marsWorksheetRows(w)));
  assert.equal(rows.length,5);
  const [a,b]=rows.filter(r=>r.id==="jan_heart_night");
  assert.equal(a.printed_component_sum_arcsec,228);
  assert.equal(b.printed_component_sum_arcsec,null);
  assert.equal(b.elapsed_seconds,a.elapsed_seconds-900);
  assert.equal(b.morning_clock_id,a.morning_clock_id);assert.notEqual(b.evening_clock_id,a.evening_clock_id);
  assert.ok(Math.abs(b.log_motion_arcsec/a.log_motion_arcsec-b.elapsed_seconds/a.elapsed_seconds)<1e-6);
  assert.equal(b.apparent_westward_arcsec,a.apparent_westward_arcsec);
  assert.equal((b.remaining_westward_arcsec-a.remaining_westward_arcsec).toFixed(2),"9.22");
});
test("Observer geometry preserves the measured axis, finite-distance angles and nightly baseline",()=>{
  vm.runInContext(readFileSync(resolve(root,"assets/mars-diurnal.js"),"utf8"),context);
  const calculate=vm.runInContext("marsDiurnal.reading",context);
  let printed=0, adjusted=0;
  for (const night of Object.values(parallax)) for (const r of night.readings) {
    const first=night.readings.find(p=>p.hip===r.hip);
    for (const clock of [false,true]) for (const air of ["none","tycho","standard","cold"]) {
      const g=calculate(r,first,{clock,air});
      const epoch=clock?r.clock_adjusted:r;
      if (!epoch) {assert.equal(g,null);continue;}
      if (air==="none") clock?adjusted++:printed++;
      const frame=epoch.geometry.frames[air];
      assert.ok(Math.abs(separation(frame.center,frame.star)-g.separation)<1e-6);
      if (g.chord!==null) {
        assert.ok(g.chord<=2 && g.transverse<=g.chord+1e-9);
        if (r===first) assert.equal(g.chord,0);
      }
      for (const key of ["historical","modern"]) {
        const m=g[key];
        assert.ok(Math.abs(separation(frame.center,frame[key])-Math.hypot(m.along,m.across))<1e-6);
        assert.ok(Math.abs(separation(frame.star,frame[key])-g.separation-m.change)<1e-6);
        if (first===r) assert.equal(m.sinceFirst,0);
      }
    }
  }
  assert.equal(printed,166);assert.equal(adjusted,154);
  // An equatorial reference makes the signs and axis orientation independently checkable.
  const frame={center:[0,0],star:[350,0],historical:[1/3600,0],modern:[0,-2/3600]};
  const row={geometry:{frames:{none:frame},observer:[0,0,1]}};
  const known=calculate(row,row,{clock:false,air:"none"});
  assert.ok(Math.abs(known.historical.along-1)<1e-9 && Math.abs(known.historical.across)<1e-9);
  assert.ok(Math.abs(known.modern.along)<1e-9 && Math.abs(known.modern.across+2)<1e-9);
});
test("Clock comparisons use the same recorded distances and require both session offsets",()=>{
  const compare=night=>context.marsSessionPairs(parallax[night].readings,{motion:true,air:"standard",clock:true},fraction);
  const [elnath]=compare("1582-11-25");
  assert.equal(elnath.remaining.toFixed(1),"-4.7");
  assert.equal(elnath.adjusted.remaining.toFixed(1),"-20.6");
  assert.equal(elnath.adjusted.modern.toFixed(1),"-7.7");
  assert.equal(elnath.adjusted.historical.toFixed(1),"-181.3");
  assert.equal(elnath.before.adjusted.minutes.toFixed(1),"-16.9");
  assert.equal(elnath.after.adjusted.minutes.toFixed(1),"-19.0");
  let complete=0,partial=0;
  for (const night of Object.keys(parallax)) for (const pair of compare(night)) {
    if (pair.adjusted) {
      assert.equal(pair.adjusted.observed,pair.observed);complete++;
    } else {
      assert.equal(night,"1587-03-10");
      assert([pair.before,pair.after].some(s=>s.name==="near the meridian" && s.adjusted===null));partial++;
    }
  }
  assert.equal(complete,34);assert.equal(partial,2);
});
test("Same-star session means reproduce each published pair at its printed precision",()=>{
  let checked=0, count=0, longer=0;
  for (const night of Object.values(parallax)) {
    const pairs=context.marsSessionPairs(night.readings,{motion:true,air:"standard"},fraction);
    count+=pairs.length;
    longer+=pairs.filter(p=>p.interval==="First to last across intervening sessions").length;
    assert.equal(new Set(pairs.map(p=>p.id)).size,pairs.length);
  }
  assert.equal(count,36);assert.equal(longer,5);
  for (const year of [1583,1587]) {
    const table=readFileSync(resolve(root,"docs/figures/mars-parallax-"+year+"-pairs.csv"),"utf8").trim().split(/\r?\n/);
    const headers=table.shift().split(",");
    for (const line of table) {
      const row=Object.fromEntries(line.split(",").map((v,i)=>[headers[i],v]));
      const readings=parallax[row.night || row.julian_date].readings;
      const pairs=context.marsSessionPairs(readings,{motion:true,air:"standard"},fraction);
      const aliases={"bright foot of Erichthonius":"25428","upper head of Gemini":"36850",
        "lower head of Gemini":"37826","heart of Leo":"49669"};
      const pair=pairs.find(p=>p.before.name===row.first_session && p.after.name===row.second_session &&
        (p.hip===aliases[row.star] || p.before.rows.some(r=>r.printed_star===row.star)));
      assert.ok(pair,line);
      assert.equal(pair.before.rows.length+" and "+pair.after.rows.length,row.readings);
      for (const [field,value] of [["observed_change_arcsec",pair.observed],["motion_arcsec",pair.motion],
        ["refraction_arcsec",pair.refraction],["modern_parallax_arcsec",pair.modern],
        ["tycho_parallax_arcsec",pair.historical],["observed_minus_tycho_arcsec",pair.remaining-pair.historical],
        ["observed_minus_modern_arcsec",pair.remaining-pair.modern]]) {
        assert.ok(Math.abs(Number(row[field])-value)<=.501,line+" "+field);
      }
      checked++;
    }
  }
  assert.equal(checked,28);
});

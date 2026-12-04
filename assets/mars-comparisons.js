"use strict";

const marsRateLabels={
  "motion from four_day_arc":"Four-day arc of 1°40′",
  "motion from worksheet_arc":"Four-day arc of 1°35′36″",
  "motion from bracketing log days":"Bracketing log readings"
};

function marsWorksheetRows(w) {
  return w.scenarios.flatMap(s=>Object.entries(s.log_motion).map(([rate,motion])=>({
    id:w.id,night:w.night,stars:w.stars,axis:w.axis,distance_earth_radii:w.radii,
    clock:s.clock,evening_seconds_after_noon:s.evening_seconds,morning_seconds_after_midnight:s.morning_seconds,
    elapsed_seconds:s.elapsed_seconds,start_jd_ut:s.start_jd,end_jd_ut:s.end_jd,
    motion_basis:marsRateLabels[rate],apparent_westward_arcsec:w.apparent,
    log_motion_arcsec:motion,remaining_westward_arcsec:w.apparent-motion,
    printed_component_sum_arcsec:s.clock==="worksheet"?w.apparent-w.printed_corrected:null,
    recomputed_component_sum_arcsec:s.clock==="worksheet"?w.recomputed_components[0]+w.recomputed_components[1]:null,
    recomputed_apparent_arcsec:w.recomputed_apparent,after_printed_corrections_arcsec:s.clock==="worksheet"?w.printed_corrected:null,
    historical_distance_signal_arcsec:s.historical_signal,de441_signal_arcsec:s.de441_signal,
    de441_geocentric_motion_arcsec:s.geocentric_motion,de441_topocentric_motion_arcsec:s.geocentric_motion+s.de441_signal,
    evening_clock_id:s.start_clock.id,morning_clock_id:s.end_clock.id,evening_clock_url:s.start_clock.url,morning_clock_url:s.end_clock.url,
    position_ids:w.epochs.map(e=>(e.coords.longitude||e.coords.node_arc).id),component_ids:w.epochs.map(e=>e.coords.along_par.id)
  })));
}

function marsOverview(nights,settings,fraction,order) {
  function scatter(group) {
    if (group.rows.length<2 || (settings.clock && !group.adjusted)) return null;
    const values=group.rows.map(r=>{
      const e=settings.clock?r.clock_adjusted:r;
      return fraction(r.observed_exact_arcsec)-(settings.motion?e.geocentric_arcsec:0)-marsRefraction(e,settings.air);
    });
    const mean=values.reduce((a,b)=>a+b,0)/values.length;
    return Math.sqrt(values.reduce((a,v)=>a+(v-mean)**2,0)/(values.length-1));
  }
  const pairs=Object.values(nights).flatMap(n=>marsSessionPairs(n.readings,settings,fraction));
  for (const p of pairs) {
    const {observed,motion,refraction,remaining,historical,modern}=p;
    p.display=settings.clock?p.adjusted:{observed,motion,refraction,remaining,historical,modern};
    p.scatterBefore=scatter(p.before);p.scatterAfter=scatter(p.after);
    // Group identities are shared by the pairs constructed for this star on this night.
    p.shared=pairs.filter(q=>p!==q && [q.before,q.after].some(g=>g===p.before||g===p.after)).map(q=>q.id);
  }
  if (order!=="date") {
    const magnitude=p=>p.display?Math.abs(p.display[order]):-1;
    pairs.sort((a,b)=>magnitude(b)-magnitude(a));
  } else pairs.sort((a,b)=>a.night.localeCompare(b.night)||a.before.hours-b.before.hours||a.after.hours-b.after.hours);
  return pairs;
}

function marsOverviewRow(p,settings) {
  return {id:p.id,night:p.night,star:p.star,hip:p.hip,earlier_session:p.before.name,later_session:p.after.name,
    interval:p.interval,clock:settings.clock?"altitude-adjusted":"printed",clock_available:Boolean(p.display),air:settings.air,
    altitude_clock_refraction:settings.clock?marsAirModels.standard:null,
    remove_motion:settings.motion,measured_change_arcsec:p.observed,motion_arcsec:p.display?.motion,
    refraction_arcsec:p.display?.refraction,remaining_arcsec:p.display?.remaining,historical_arcsec:p.display?.historical,
    de441_arcsec:p.display?.modern,earlier_scatter_sd_arcsec:p.scatterBefore,later_scatter_sd_arcsec:p.scatterAfter,
    earlier_count:p.before.rows.length,later_count:p.after.rows.length,earlier_ids:p.before.rows.map(r=>r.id),
    later_ids:p.after.rows.map(r=>r.id),shared_interval_ids:p.shared};
}

function drawMarsOverview({canvas,shape,text,pick},chart,pairs,selected,settings,order) {
  const width=Math.max(300,chart.clientWidth||800), top=90, step=58, height=top+step*pairs.length+12;
  const svg=canvas(chart,height,"Same-star intervals across both Mars campaigns",
    "Circles show the remaining shift, squares the historical prediction, and crosses the DE441 prediction.",
    {view:"intervals",order,clock:settings.clock?"altitude-adjusted":"printed",air:settings.air,remove_motion:settings.motion,id:selected.id});
  const limit=Math.ceil(Math.max(1,...pairs.flatMap(p=>p.display?[p.display.remaining,p.display.modern,p.display.historical].map(Math.abs):[]))/50)*50;
  const left=16, right=width-16, x=v=>left+(right-left)*(1+v/limit)/2;
  text(svg,12,20,"Change in Mars–star separation",{"font-size":15,"font-weight":600});
  text(svg,12,39,"● Remaining shift    □ Tycho distance    × DE441");
  text(svg,12,56,"Tinted rows reuse readings from the selected interval.");
  for (const [v,anchor] of [[-limit,"start"],[0,"middle"],[limit,"end"]])
    text(svg,x(v),78,(v>0?"+":"")+v+"″",{"text-anchor":anchor});
  for (const [i,p] of pairs.entries()) {
    const y=top+step*i, g=shape("g",{"data-record":p.id},svg);
    g.addEventListener("click",()=>pick(p.id));
    shape("rect",{x:1,y:y-5,width:width-2,height:step,fill:p===selected?"#d1e7e4":selected.shared.includes(p.id)?"#eaf3f1":i%2?"#f7f9f9":"white"},g);
    const name=gname=>({"near the meridian":"meridian","toward setting":"setting"}[gname]||gname);
    text(g,left,y+9,p.night+" · "+p.star.split(" (")[0]+" · "+name(p.before.name)+" → "+name(p.after.name));
    const scatter=[p.scatterBefore,p.scatterAfter].map(v=>v==null?"—":v.toFixed(1)+"″").join(" / ");
    text(g,left,y+45,"Within-session SD · "+scatter,{fill:"#516a73"});
    if (!p.display) {text(g,left,y+30,"Altitude-adjusted interval unavailable");continue;}
    const cy=y+26, h=x(p.display.historical), m=x(p.display.modern);
    shape("line",{x1:left,x2:right,y1:cy,y2:cy,stroke:"#c8d1d4"},g);
    shape("line",{x1:x(0),x2:x(0),y1:cy-7,y2:cy+7,stroke:"#73868d"},g);
    shape("rect",{x:h-4,y:cy-4,width:8,height:8,fill:"white",stroke:"#894323","stroke-width":2},g);
    shape("path",{d:"M "+(m-4)+" "+(cy-4)+" l 8 8 m 0 -8 l -8 8",stroke:"#185c89","stroke-width":2},g);
    shape("circle",{cx:x(p.display.remaining),cy,r:3.5,fill:"#176b78"},g);
    shape("title",{},g,p.star+" · remaining "+p.display.remaining.toFixed(1)+"″ · within-session SD "+scatter);
  }
  return svg;
}

function drawMarsWorksheet({canvas,text,shape},chart,w) {
  const width=Math.max(300,chart.clientWidth||800);
  const groups=w.scenarios.map(s=>{
    const rows=Object.entries(s.log_motion).map(([rate,v])=>[marsRateLabels[rate]+" · remainder",w.apparent-v,"#176b78"]);
    if (s.clock==="worksheet") {
      rows.push(["Printed along-axis corrections",w.apparent-w.printed_corrected,"#8a4424"],
        ["Recomputed worksheet triangles",w.recomputed_components[0]+w.recomputed_components[1],"#8a4424"]);
    }
    rows.push(["Projection at "+w.radii+" Earth radii",s.historical_signal,"#8a4424"],["Projection at DE441 distance",s.de441_signal,"#185c89"]);
    return {s,rows};
  });
  const height=48+groups.reduce((sum,g)=>sum+36+g.rows.length*36,0);
  const svg=canvas(chart,height,w.stars+" · "+w.night,"Westward shift after the motion estimated in the log and the projected parallax, in arcseconds.",
    {view:"worksheets",id:w.id,axis:w.axis,model_atmosphere:"airless",distance_earth_radii:w.radii});
  const limit=Math.ceil(Math.max(1,...groups.flatMap(g=>g.rows.map(row=>Math.abs(row[1]))))/50)*50;
  const lo=Math.min(0,...groups.flatMap(g=>g.rows.map(row=>row[1]))), left=14,right=width-68;
  const x=v=>left+(v-lo)/(limit-lo)*(right-left);
  text(svg,12,21,w.night+" · "+(w.id==="dec_night"?"Ecliptic longitude":w.stars.split(" (")[0]+" star distance"),{"font-size":14,"font-weight":600});
  text(svg,12,40,"Positive values are westward · arcseconds");
  let y=64;
  for (const {s,rows} of groups) {
    const time=marsWorksheetClock(s.evening_seconds,false)+" → "+marsWorksheetClock(s.morning_seconds,true);
    text(svg,12,y,time+" · "+s.clock,{"font-weight":700});y+=20;
    for (const [name,v,color] of rows) {
      text(svg,12,y,name);y+=12;
      shape("line",{x1:x(0),x2:x(v),y1:y,y2:y,stroke:color,"stroke-width":5},svg);
      text(svg,width-9,y+4,v.toFixed(1)+"″",{"text-anchor":"end"});
      y+=24;
    }
    y+=16;
  }
  return svg;
}

function marsWorksheetClock(seconds,morning) {
  const hours=(Math.floor(seconds/3600)+(morning?0:12))%24,minutes=Math.floor(seconds%3600/60);
  return String(hours).padStart(2,"0")+":"+String(minutes).padStart(2,"0");
}

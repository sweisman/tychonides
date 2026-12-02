"use strict";

// The circle of directions with the measured distance to the star. Sample the
// portion near the predicted Mars direction, then project it onto the sky plane.
function marsDistanceArc(star, planet, distance, halfSpan) {
  const rad=Math.PI/180;
  const vector=([a,b])=>[Math.cos(a*rad)*Math.cos(b*rad),Math.sin(a*rad)*Math.cos(b*rad),Math.sin(b*rad)];
  const s=vector(star), m=vector(planet);
  const sm=s.reduce((v,a,i)=>v+a*m[i],0);
  const u=m.map((a,i)=>a-sm*s[i]), norm=Math.hypot(...u);
  u.forEach((a,i)=>u[i]=a/norm);
  const v=[s[1]*u[2]-s[2]*u[1],s[2]*u[0]-s[0]*u[2],s[0]*u[1]-s[1]*u[0]];
  const angle=distance*rad/3600;
  return Array.from({length:41},(_,i)=>{
    const phi=(i/20-1)*halfSpan*rad/60/Math.sin(angle);
    const w=s.map((a,j)=>Math.cos(angle)*a+Math.sin(angle)*(Math.cos(phi)*u[j]+Math.sin(phi)*v[j]));
    return [Math.atan2(w[1],w[0])/rad,Math.asin(w[2])/rad];
  });
}

function marsWorksheetPositions(w) {
  const ecliptic=Boolean(w.epochs[0].coords.longitude);
  const coordinate=ecliptic?"longitude within Cancer":"arc from equator crossing";
  const printed=w.epochs.map((e,i)=>({
    series:"printed",clock:e.clock,epoch:i,coordinate,
    degrees:Number((e.coords.longitude || e.coords.node_arc).arcsec)/3600,
    latitude_deg:ecliptic?Number(e.coords.latitude.arcsec)/3600:null,
    id:(e.coords.longitude || e.coords.node_arc).id,source_url:(e.coords.longitude || e.coords.node_arc).url,
  }));
  const corrected=Object.entries(w.rates).map(([basis,shift])=>({
    ...printed[1],series:"motion removed",basis,removed_westward_arcsec:shift,
    degrees:printed[1].degrees+(ecliptic?1:-1)*shift/3600,
  }));
  return [...printed,...corrected];
}

const marsAirModels={
  none:"No refraction correction", standard:"Bennett (10 °C, 1010 hPa)",
  cold:"Bennett (−10 °C, 1030 hPa)", tycho:"Tycho’s fixed-star table"
};

function marsRefraction(r,air) {
  return {none:0,standard:r.refraction_arcsec,cold:r.cold_refraction_arcsec,tycho:r.tycho_refraction_arcsec}[air];
}

function marsParallaxDistance(r,recorded,{motion,air}) {
  const bend=marsRefraction(r,air);
  return {recorded,bend,adjusted:(motion?r.corrected_arcsec:recorded)-bend};
}

function marsSessionPairs(readings,settings,fraction) {
  const stars=new Map(), pairs=[];
  const mean=(rows,fn)=>rows.reduce((sum,r)=>sum+fn(r),0)/rows.length;
  function terms(rows) {
    const projection=(r,body)=>settings.air==="standard"?
      r[body+"_projected_arcsec"]:r.alternate_projections[settings.air][body];
    return {hours:mean(rows,r=>r.hours),geocentric:mean(rows,r=>r.geocentric_arcsec),
      bend:mean(rows,r=>marsRefraction(r,settings.air)),
      historical:mean(rows,r=>projection(r,"historical")),modern:mean(rows,r=>projection(r,"modern"))};
  }
  function change(before,after,observed) {
    const motion=after.geocentric-before.geocentric,refraction=after.bend-before.bend;
    return {observed,motion,refraction,remaining:observed-(settings.motion?motion:0)-refraction,
      historical:after.historical-before.historical,modern:after.modern-before.modern};
  }
  for (const r of readings) {
    if (r.use==="alignment") continue;
    if (!stars.has(r.hip)) stars.set(r.hip,new Map());
    const sessions=stars.get(r.hip);
    if (!sessions.has(r.session)) sessions.set(r.session,[]);
    sessions.get(r.session).push(r);
  }
  for (const [hip,sessions] of stars) {
    const means=[];
    for (const [name,rows] of sessions) {
      let adjusted=null;
      if (settings.clock && rows.every(r=>r.clock_adjusted)) {
        const epochs=rows.map(r=>r.clock_adjusted);
        adjusted={...terms(epochs),minutes:mean(epochs,r=>r.minutes)};
      }
      means.push({name,rows,...terms(rows),observed:mean(rows,r=>fraction(r.observed_exact_arcsec)),adjusted});
    }
    means.sort((a,b)=>a.hours-b.hours);
    for (let i=0;i<means.length-1;i++) {
      // Offer consecutive sessions, plus the full span when it is a different comparison.
      const ends=[i+1];
      if (i===0 && means.length>2) ends.push(means.length-1);
      for (const j of ends) {
        const before=means[i],after=means[j],r=before.rows[0];
        const observed=after.observed-before.observed;
        pairs.push({id:[r.night,hip,before.name,after.name].join("_"),night:r.night,star:r.star,hip,
          before,after,interval:j===i+1?"Consecutive sessions":"First to last across intervening sessions",
          ...change(before,after,observed),adjusted:before.adjusted && after.adjusted?
            change(before.adjusted,after.adjusted,observed):null});
      }
    }
  }
  return pairs;
}

function drawMarsSessions({canvas,shape,text},chart,p,settings) {
  const width=Math.max(300,chart.clientWidth || 800),height=settings.clock?369:348;
  const svg=canvas(chart,height,p.star+" · "+p.night,"Later session mean minus earlier session mean, in arcseconds.",
    {view:"sessions",id:p.id,air:settings.air,remove_motion:settings.motion,compare_clocks:Boolean(settings.clock),
      earlier_ids:p.before.rows.map(r=>r.id),later_ids:p.after.rows.map(r=>r.id)});
  const bars=[
    ["Measured change","observed","#9b421f"],["Mars’s motion"+(settings.motion?"":" (kept)"),"motion","#606d72"],
    ["Refraction change","refraction","#606d72"],["Remaining shift","remaining","#176b78"],
    ["Tycho distance","historical","#864c25"],["DE441 distance","modern","#185c89"]
  ];
  const limit=Math.max(1,...bars.map(([,key])=>Math.max(Math.abs(p[key]),Math.abs(p.adjusted?.[key] || 0)))),left=125,right=width-55;
  const x=v=>(right+left)/2+v/limit*(right-left)/2;
  text(svg,12,23,p.star+" · "+p.night,{"font-size":15,"font-weight":600});
  text(svg,12,43,p.before.name+" → "+p.after.name+" · "+p.before.rows.length+" and "+p.after.rows.length+" readings");
  shape("line",{x1:x(0),x2:x(0),y1:66,y2:289,stroke:"#89979d"},svg);
  text(svg,x(0),62,"0″",{"text-anchor":"middle"});
  bars.forEach(([name,key,color],i)=>{
    const y=88+i*30+(i>3?40:0);
    text(svg,10,y+4,name,{"font-weight":i===3?700:400});
    const mark=(value,cy,open)=>{
      shape("rect",{x:Math.min(x(0),x(value)),y:cy-3,width:Math.abs(x(value)-x(0)),height:6,
        fill:open?"white":color,stroke:color},svg);
      shape("circle",{cx:x(value),cy,r:2.4,stroke:color,fill:open?"white":color},svg);
      text(svg,width-7,cy+4,(value>0?"+":"")+value.toFixed(1)+"″",{"text-anchor":"end"});
    };
    mark(p[key],p.adjusted?y-6:y,Boolean(p.adjusted));
    if (p.adjusted) mark(p.adjusted[key],y+7,false);
  });
  text(svg,10,230,"Expected change from projected parallax",{"font-weight":600});
  text(svg,10,314,"Positive values mean greater Mars–star separation.");
  text(svg,10,333,marsAirModels[settings.air]);
  if (settings.clock) text(svg,10,353,p.adjusted?"Upper, open · printed clock     Lower, filled · adjusted":"Printed times only · one session lacks a clock estimate.");
  return svg;
}

function drawMarsParallax({canvas, axes, dot, text, shape, fraction},chart,night,readings,r,settings) {
  const {motion,air,original}=settings;
  const correctedOn=motion || air!=="none", rawOn=original || !correctedOn;
  const correction=motion && air!=="none"?"motion and refraction removed":motion?"motion removed":"refraction removed";
  const raw="#9b421f", corrected="#176b78", blue="#185c89", ink="#253c4c";
  const width=Math.max(300,chart.clientWidth || 800), split=width>=710;
  const stars=Object.entries(night.stars);
  const legendHeight=stars.length*17+15;
  const wideTop=split?306:560, closeTop=306, panelBottom=wideTop+183;
  const worksheetTop=panelBottom+46+legendHeight;
  const intervals=night.worksheets || [];
  const height=worksheetTop+intervals.length*271;
  const svg=canvas(chart,height,"Mars parallax · night of "+r.night,
    "Timed angular distances, the selected distance arc, and the reference stars on the mean equator of date.",
    {view:"parallax",night:r.night,id:r.id,...settings,hips:[...new Set(readings.map(p=>p.hip))],reference_jd_ut:night.jd_ut});
  const distances=p=>marsParallaxDistance(p,fraction(p.observed_exact_arcsec),settings);
  const points=readings.flatMap(p=>{
    const base=night.stars[p.hip].reference_arcsec;
    const {recorded,adjusted}=distances(p);
    const rawPoint={r:p,value:recorded-base,as:"raw"};
    const reduced={r:p,value:adjusted-base,as:correction};
    return rawOn && correctedOn?[rawPoint,reduced]:[rawOn?rawPoint:reduced];
  });
  function extent(values,minimum) {
    const a=Math.min(...values), b=Math.max(...values), margin=Math.max(minimum,(b-a)*.12);
    return [a-margin,b+margin];
  }
  const title=(x,y,label)=>text(svg,x,y,label,{"font-size":14,"font-weight":600});
  title(52,20,"Distance from each star through the night");
  const ts=axes(svg,[56,41,width-23,213],extent(readings.map(p=>p.hours),.15),
    extent(points.map(p=>p.value),4),{xlabel:"Local apparent time at Uraniborg",ylabel:"Offset (arcseconds)",
    xtick:h=>{const m=Math.round((h+12)*60);return String(Math.floor(m/60)%24).padStart(2,"0")+":"+String(m%60).padStart(2,"0");},
    ytick:v=>v.toFixed(0)});
  points.sort((a,b)=>Number(a.r===r)-Number(b.r===r));
  for (const p of points) {
    const isRaw=p.as==="raw", radius=(isRaw?4.3:2.7)+(p.r===r?2:0), color=isRaw?raw:corrected;
    dot(svg,ts.x(p.r.hours),ts.y(p.value),radius,{stroke:color,fill:isRaw?"white":color,"stroke-width":p.r===r?2.5:1.4},
      p.r.star+" · "+p.r.clock+" · "+p.as+" "+p.value.toFixed(1)+"″",p.r.id);
  }
  text(svg,18,260,rawOn?"Open circles · recorded distance":"Solid teal · "+correction);
  if (rawOn && correctedOn) text(svg,18,276,"Solid teal · "+correction);

  const origin=night.mars_direction, rad=Math.PI/180;
  // Gnomonic east/north offsets, in arcminutes at the tangent point.
  function project([ra,dec]) {
    const a=(ra-origin[0])*rad, b=dec*rad, d=origin[1]*rad;
    const den=Math.sin(d)*Math.sin(b)+Math.cos(d)*Math.cos(b)*Math.cos(a);
    return [Math.cos(b)*Math.sin(a)/den*60/rad,
      (Math.cos(d)*Math.sin(b)-Math.sin(d)*Math.cos(b)*Math.cos(a))/den*60/rad];
  }
  const {recorded,adjusted,bend}=distances(r);
  const diff=recorded-r.geocentric_arcsec;
  const span=Math.max(3,Math.hypot(...project(r.mars_direction))+
    Math.max(rawOn?Math.abs(diff):0,correctedOn?Math.abs(diff-bend):0)/60+1)*1.25;
  const closeRight=split?width/2-14:width-23;
  const closeLeft=56, closeBottom=closeTop+183;
  const halfX=span*(closeRight-closeLeft)/(closeBottom-closeTop);
  const close=axes(svg,[closeLeft,closeTop,closeRight,closeBottom],[-halfX,halfX],[-span,span],
    {reverse:true,xlabel:"East offset (arcminutes)",ylabel:"North offset (′)",xtick:v=>v.toFixed(1),ytick:v=>v.toFixed(1)});
  title(closeLeft,closeTop-12,"Selected distance arc");
  const clip=shape("clipPath",{id:"parallax-close"},svg);
  shape("rect",{x:closeLeft,y:closeTop,width:closeRight-closeLeft,height:closeBottom-closeTop},clip);
  const group=shape("g",{"clip-path":"url(#parallax-close)"},svg);
  for (const [visible,s,m,d,color,dash,series] of [
    [rawOn,r.star_direction,r.mars_direction,recorded,raw,"","raw"],
    [correctedOn,motion?night.stars[r.hip].direction:r.star_direction,
      motion?origin:r.mars_direction,adjusted,corrected,"6 3","corrected"]
  ]) {
    if (!visible) continue;
    const coords=marsDistanceArc(s,m,d,3*Math.max(halfX,span)).map(project);
    const arc=shape("polyline",{points:coords.map(([a,b])=>close.x(a)+","+close.y(b)).join(" "),
      fill:"none",stroke:color,"stroke-width":2.4,"stroke-dasharray":dash,"data-arc":series},group);
    shape("title",{},arc,r.star+" · "+(series==="raw"?"recorded":correction)+" · "+d.toFixed(1)+"″");
    const [a,b]=project(m);
    const mark=dot(group,close.x(a),close.y(b),series==="raw"?4.7:2.4,
      {fill:series==="raw"?"white":blue,stroke:blue,"stroke-width":1.5},"DE441 · "+(series==="corrected" && motion?"reference epoch":"reading epoch"));
    mark.setAttribute("data-epoch",series);
  }
  const left=split?width/2+50:56;
  const dirs=[origin,...stars.map(([,s])=>s.direction)];
  const wide=axes(svg,[left,wideTop,width-23,panelBottom],extent(dirs.map(p=>p[0]),2),
    extent(dirs.map(p=>p[1]),2),{reverse:true,xlabel:"Right ascension (°) · east to the left",
    ylabel:"Declination (°)",xtick:v=>v.toFixed(0),ytick:v=>v.toFixed(0)});
  title(left,wideTop-12,"Stars at the reference epoch");
  const [mx,my]=[wide.x(origin[0]),wide.y(origin[1])];
  const active=night.stars[r.hip].direction;
  shape("line",{x1:mx,y1:my,x2:wide.x(active[0]),y2:wide.y(active[1]),stroke:"#8b8277","stroke-dasharray":"3 3"},svg);
  dot(svg,mx,my,4,{fill:blue},"DE441 Mars at the first reading");
  stars.forEach(([hip,s],i)=>{
    const x=wide.x(s.direction[0]), y=wide.y(s.direction[1]);
    dot(svg,x,y,hip===r.hip?4:2.6,{fill:hip===r.hip?raw:ink},s.name+" · HIP "+hip);
    text(svg,x+4,y-4,String(i+1));
    text(svg,18,panelBottom+52+i*17,(i+1)+" · "+s.name+(s.worksheet_only?" (worksheet)":"")+(hip===r.hip?" · selected":""));
  });
  let top=worksheetTop;
  for (const w of intervals) {
    const positions=marsWorksheetPositions(w), ecliptic=positions[0].latitude_deg!==null;
    title(18,top+18,"Worksheet · "+w.epochs.map(e=>e.clock).join(" to "));
    text(svg,18,top+36,w.stars);
    const field=axes(svg,[68,top+53,width-23,top+178],extent(positions.map(p=>p.degrees),.01),
      ecliptic?extent(positions.map(p=>p.latitude_deg),.003):[-.5,1.5],{
        reverse:ecliptic,xlabel:ecliptic?"Longitude within Cancer (°)":"Distance along the star circle from its node (°)",
        ylabel:ecliptic?"North latitude (°)":"",
        xtick:v=>v.toFixed(3),ytick:v=>ecliptic?v.toFixed(3):v===0?"Evening":v===1?"Dawn":""});
    positions.forEach((p,i)=>{
      if (p.series==="printed" && motion && !original && p.epoch!==0) return;
      if (p.series!=="printed" && !motion) return;
      const x=field.x(p.degrees), y=field.y(ecliptic?p.latitude_deg:p.epoch);
      const label=p.clock+" · "+(p.basis || p.series)+" · "+p.degrees.toFixed(5)+"°";
      if (p.series==="printed") {
        dot(svg,x,y,4.6,{fill:"white",stroke:raw,"stroke-width":2},label);
      } else {
        const d=i===2?"M-4 -4h8v8h-8z":"M0 -5l5 5-5 5-5-5z";
        const mark=shape("path",{d,transform:"translate("+x+" "+y+")",fill:"none",
          stroke:corrected,"stroke-width":2,"data-worksheet-rate":p.basis},svg);
        shape("title",{},mark,label);
      }
    });
    text(svg,18,top+230,original || !motion?"Circles · printed evening and dawn positions":"Open circle · printed evening reference");
    if (motion) text(svg,18,top+247,ecliptic?"Square · four-day rate    Diamond · worksheet rate":"Square · dawn after subtracting the bracketing rate");
    if (ecliptic && motion) text(svg,18,top+263,"Only longitude is adjusted for motion.");
    top+=271;
  }
  return svg;
}

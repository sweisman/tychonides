"use strict";

const venusAir={
  none:"No refraction subtracted",tycho_stellar:"Tycho’s fixed-star table",
  longomontanus_mean:"Mean of Tycho’s Sun and star tables",
  bennett:"Bennett standard air",tangent_law:"58″ × tangent of zenith distance"
};

const venusQuadrants={
  mean:"Mean of steel and revolving quadrants",steel:"Steel quadrant",revolving:"Revolving quadrant",
  mural:"Mural at meridian, portable mean in evening"
};
function venusTerms(pair,quadrant) {
  return pair.instruments?.[quadrant]||pair.instruments?.mean||pair.terms;
}

function venusComparison(pair,settings) {
  const t=venusTerms(pair,settings.quadrant), log=settings.basis==="log" && pair.local_motion!=null;
  const tangent=settings.scale==="tangent" && pair.tangent_distance!=null;
  const motion=log?pair.local_motion:t.modern_motion;
  const refraction=settings.air==="none"?0:t["refraction_"+settings.air];
  const historical=tangent?pair.tangent_parallax:t.parallax_850;
  const retained=settings.motion?0:motion;
  return [["Altitude-derived",t.change_from_altitudes],["Armillae",t.change_by_armillae]].map(([method,observed])=>{
    const plotted=observed-(settings.motion?motion:0)-refraction;
    return {date:pair.date,method,observed_arcsec:observed,motion_basis:log?"March 3–4 log rate":"DE441",
      motion_arcsec:motion,remove_motion:settings.motion,refraction_rule:settings.air,refraction_removed_arcsec:refraction,
      plotted_arcsec:plotted,historical_distance_earth_radii:tangent?pair.tangent_distance:850,
      historical_parallax_arcsec:historical,de441_parallax_arcsec:t.modern_parallax,
      historical_prediction_arcsec:retained+historical,de441_prediction_arcsec:retained+t.modern_parallax,
      observed_minus_historical_arcsec:plotted-(retained+historical),
      observed_minus_de441_arcsec:plotted-(retained+t.modern_parallax)};
  });
}

function venusExport(pair,settings,data) {
  const t=venusTerms(pair,settings.quadrant);
  const source={release:data.release,calendar:"Julian",source_kind:pair.source_kind,
    refraction_basis:venusAir[settings.air]+(settings.air==="longomontanus_mean"?" (solar table derived using Tycho’s adopted solar distance)":""),
    event_id:pair.event||"",source_url:pair.nightly?pair.nightly.meridian.url:data.source_url};
  if (pair.nightly) {
    source.recap_source_url=data.source_url;
    source.quadrant=venusQuadrants[settings.quadrant]||venusQuadrants.mean;
    Object.assign(source,{meridian_altitude_adopted_arcsec:t.meridian_altitude_arcsec,
      evening_altitude_adopted_arcsec:t.evening_altitude_arcsec});
    for(const [phase,record] of Object.entries(pair.nightly)) {
      for(const [field,value] of Object.entries(record)) source[phase+"_"+field]=value;
      source[phase+"_adopted_clock"]=record.corrected_clock||record.raw_clock;
    }
  } else {
    for(const [name,r] of Object.entries(pair.readings)) {
      source[name+"_id"]=r.id;
      source[name+"_"+r.unit+"_exact"]=r.exact;
    }
  }
  return venusComparison(pair,settings).map(r=>({...source,...r}));
}

if (typeof document!=="undefined") (async function startVenus(){
  const byId=id=>document.getElementById(id);
  const radios=name=>Array.from(document.querySelectorAll('input[name="'+name+'"]'));
  const chosen=name=>radios(name).find(r=>r.checked).value;
  const choose=(name,value)=>{const group=radios(name);(group.find(r=>r.value===value && !r.disabled)||group[0]).checked=true;};
  const sign=(v,digits=1)=>(v>0?"+":"")+v.toFixed(digits)+"″";
  const ns="http://www.w3.org/2000/svg";
  const append=(tag,parent,value)=>{
    const n=document.createElement(tag);if(value!=null)n.textContent=value;parent.append(n);return n;
  };
  const link=(parent,label,href)=>{const a=append("a",parent,label);a.href=href;return a;};
  let data,pair,rows,svg;
  function controls() {
    return {motion:byId("motion").checked,basis:chosen("basis"),scale:chosen("scale"),
      air:byId("refraction").checked?chosen("air"):"none",quadrant:chosen("quadrant")};
  }
  function dateOptions() {
    pair=data.pairs.find(p=>p.date===byId("date").value)||data.pairs[0];
    byId("quadrants").hidden=!pair.nightly;
    for(const [name,available] of [["basis",pair.local_motion!=null],["scale",pair.tangent_distance!=null]]) {
      const [all,special]=radios(name);
      special.disabled=!available;
      if (!available && special.checked) all.checked=true;
    }
  }
  function draw(settings) {
    const chart=byId("chart"),width=Math.max(280,Math.min(960,chart.clientWidth||800));
    chart.replaceChildren();
    function shape(tag,attrs,parent,value) {
      const el=document.createElementNS(ns,tag);
      for(const [key,v] of Object.entries(attrs)) el.setAttribute(key,v);
      if(value!=null) el.textContent=value;
      parent.append(el);return el;
    }
    svg=shape("svg",{viewBox:"0 0 "+width+" 340",role:"img","aria-label":byId("plot-title").textContent,
      "font-family":"system-ui,sans-serif","font-size":12},chart);
    const text=(x,y,v,attrs={})=>shape("text",{x,y,fill:"#253c4c",...attrs},svg,v);
    shape("title",{},svg,byId("plot-title").textContent);
    shape("metadata",{},svg,JSON.stringify({release:data.release,date:pair.date,event:pair.event,
      source_kind:pair.source_kind,...settings,quadrant:pair.nightly?settings.quadrant:undefined}));
    shape("rect",{width,height:340,fill:"white"},svg);
    const first=rows[0],scale=Math.round(first.historical_distance_earth_radii);
    const bars=[...rows.map(r=>[r.method,r.plotted_arcsec,"#176b78"]),
      ["Historical distance · "+scale+" Earth radii",first.historical_prediction_arcsec,"#934523"],
      ["DE441 distance",first.de441_prediction_arcsec,"#185c89"]];
    shape("desc",{},svg,byId("plot-note").textContent+" "+bars.map(([name,value])=>name+" "+sign(value)).join(". "));
    const left=14,right=width-66,lo=Math.min(0,...bars.map(b=>b[1])),hi=Math.max(0,...bars.map(b=>b[1]));
    const unit=(right-left)/(hi-lo||1),x=v=>left+(v-lo)*unit;
    text(left,22,pair.date+" (Julian) · evening minus meridian",{"font-weight":600});
    text(left,48,settings.motion?"Measurements after subtracting motion":"Measurements including motion",{"font-weight":600});
    text(left,164,settings.motion?"Predicted declination parallax":"Predicted motion plus parallax",{"font-weight":600});
    for(const [i,[label,value,color]] of bars.entries()) {
      const y=[70,112,187,229][i];
      text(left,y,label);
      shape("line",{x1:left,x2:right,y1:y+13,y2:y+13,stroke:"#dce4e5"},svg);
      shape("line",{x1:x(0),x2:x(0),y1:y+7,y2:y+19,stroke:"#647682"},svg);
      shape("line",{x1:x(0),x2:x(value),y1:y+13,y2:y+13,stroke:color,"stroke-width":5},svg);
      shape("circle",{cx:x(value),cy:y+13,r:3.5,fill:color},svg);
      text(width-8,y+17,sign(value),{"text-anchor":"end"});
    }
    text(left,278,first.motion_basis+" · motion "+sign(first.motion_arcsec));
    text(left,300,venusAir[settings.air]+(settings.air==="none"?"":" · "+sign(first.refraction_removed_arcsec)));
    text(left,322,pair.nightly?"Daily log · "+venusQuadrants[settings.quadrant]:"Tycho’s recap");
  }
  function readingTable(target) {
    const table=append("table",target);table.className="mx-clock-table";
    const head=append("tr",append("thead",table));
    for(const name of ["Quantity","Meridian","Evening"]) append("th",head,name).scope="col";
    return append("tbody",table);
  }
  function recapEvidence(target) {
    append("h3",target,"Readings in the recap");
    const body=readingTable(target);
    for(const [measure,title] of [["clock","Clock after noon"],["altitude","Altitude"],["declination_from_altitude","Declination from altitude"],["declination_armillae","Declination by armillae"]]) {
      const tr=append("tr",body);append("th",tr,title).scope="row";
      for(const time of ["meridian","evening"]) {
        const r=pair.readings[time+"_"+measure], cell=append("td",tr);
        link(cell,r.expression.replace(/\^([hm])\^/g,"$1"),"../resources/catalog/search.html?"+new URLSearchParams({source:"tycho-oo-12",id:r.id}));
      }
    }
    link(append("p",target),"Opera Omnia XII, printed p. 69",data.source_url);
  }
  function nightlyEvidence(target,settings,t) {
    const {meridian,evening}=pair.nightly;
    append("h3",target,"Daily log at the meridian and 90° west");
    const sources=append("p",target);
    link(sources,"Meridian, p. "+meridian.page,meridian.url);
    sources.append(" · ");
    link(sources,"Evening, p. "+evening.page,evening.url);
    const body=readingTable(target);
    function row(title,values) {
      const tr=append("tr",body);append("th",tr,title).scope="row";
      for(const value of values) append("td",tr,value||"—");
    }
    const sourcesByPhase=[meridian,evening];
    const angular=value=>value.split("|").filter(Boolean).map(angle=>{
      const [d,m,s]=angle.split(":").map(Number);return d+"° "+m+"′ "+s+"″";
    }).join(" / ");
    row("Recorded clock after noon",sourcesByPhase.map(p=>p.raw_clock));
    row("Corrected clock at the crossing",sourcesByPhase.map(p=>p.corrected_clock));
    row("Clock used for motion",sourcesByPhase.map(p=>p.corrected_clock||p.raw_clock));
    for(const [field,label] of [["steel","Steel altitude"],["revolving","Revolving altitude"],
        ["mural","Mural altitudes"],["declinations","Ring declinations"]])
      row(label,sourcesByPhase.map(p=>angular(p[field])));
    const heights=[t.meridian_altitude_arcsec,t.evening_altitude_arcsec].map(v=>{
      const d=Math.floor(v/3600),m=Math.floor(v%3600/60);return d+"° "+m+"′ "+(v%60)+"″";
    });
    row("Altitude used for this comparison",heights);
    append("p",target,venusQuadrants[settings.quadrant]+". The altitude reduction uses the log’s meridian and due-west geometry. The ring change uses the mean of the readings at each crossing.");
    if(pair.date==="1590-03-29") append("p",target,"On March 29 the recap’s evening clock of 07:16:15 is marked at 89° in the daily log. The 90° west crossing is at 07:17:20.");
    append("h3",target,"What the recap prints");
    const recap=readingTable(target);
    for(const [field,label] of [["recap_clock","Clock after noon"],["recap_altitude","Altitude"],
        ["recap_altitude_declination","Declination from altitude"],["recap_ring_declination","Ring declination"]]) {
      const tr=append("tr",recap);append("th",tr,label).scope="row";
      for(const p of sourcesByPhase) {
        const v=p[field];
        append("td",tr,v?(field==="recap_clock"?v:angular(v)):"Blank");
      }
    }
    link(append("p",target),"Opera Omnia XII, printed p. 69",data.source_url);
  }
  function evidence(settings) {
    const target=byId("detail");target.replaceChildren();
    const t=venusTerms(pair,settings.quadrant);
    if(pair.nightly) nightlyEvidence(target,settings,t);
    else recapEvidence(target);
    append("p",target,t.interval_minutes.toFixed(2)+" minutes between the selected clocks.");
    append("p",target,"Projected parallax in declination is "+sign(rows[0].historical_parallax_arcsec)+" at "+
      Math.round(rows[0].historical_distance_earth_radii)+" Earth radii and "+sign(rows[0].de441_parallax_arcsec)+" at the DE441 distance.");
    append("h3",target,"Observed change less predicted change");
    const residuals=append("table",target);residuals.className="mx-clock-table";
    const header=append("tr",append("thead",residuals));
    for(const s of ["Method",Math.round(rows[0].historical_distance_earth_radii)+" Earth radii","DE441 distance"]) append("th",header,s).scope="col";
    const rb=append("tbody",residuals);
    for(const r of rows) {
      const tr=append("tr",rb);append("th",tr,r.method).scope="row";
      append("td",tr,sign(r.observed_minus_historical_arcsec));append("td",tr,sign(r.observed_minus_de441_arcsec));
    }
    if (pair.local_motion!=null) append("p",target,"The March 3–4 meridian altitudes give "+sign(pair.local_motion)+" of motion over the March 4 interval. The 796-radius comparison uses the approximate 46° Sun–Venus separation near greatest elongation and the study’s adopted solar distance.");
    append("p",target,"The two methods differ by "+Math.abs(t.altitude_minus_armillae_change).toFixed(0)+"″ in declination change. Refraction and a calibration error shared by readings from the same instrument can affect the remainder.");
  }
  function render(save) {
    dateOptions();
    const s=controls();
    byId("refraction-options").hidden=s.air==="none";
    rows=venusComparison(pair,s);
    byId("plot-title").textContent="Venus on "+pair.date+" (Julian)";
    const geometry=pair.nightly?venusQuadrants[s.quadrant]+". The 850-radius prediction uses the selected heights. The DE441 shift comes from its geocentric and Uraniborg declinations at the nightly clocks.":
      "Tycho’s recap supplies both declination pairs. Both distance predictions use its recorded altitudes.";
    byId("plot-note").textContent="Positive values mean a change toward the north. "+geometry+" "+
      (s.air==="none"?"The measurements retain any refraction in the observations.":"The vertical correction is projected into declination at each height. Its evening-minus-meridian change is subtracted from the measurement.")+
      (s.air==="longomontanus_mean"?" The rule averages Tycho’s stellar and solar table values at each height. His adopted solar distance enters the solar table.":"");
    draw(s);evidence(s);
    byId("summary-basis").textContent="Evening minus meridian, before motion or refraction corrections. March 27–30 use the selected quadrant readings ("+venusQuadrants[s.quadrant]+").";
    for(const tr of byId("all-dates").rows) {
      const p=data.pairs.find(row=>row.date===tr.dataset.date),t=venusTerms(p,s.quadrant);
      tr.cells[2].textContent=sign(t.change_from_altitudes,0);
      tr.cells[3].textContent=sign(t.change_by_armillae,1);
    }
    if (save) {
      const q=new URLSearchParams({date:pair.date,motion:s.motion?"on":"off",basis:s.basis,air:s.air,scale:s.scale});
      if(pair.nightly) q.set("quadrant",s.quadrant);
      if(location.search!=="?"+q)history.pushState(null,"","?"+q);
    }
  }
  function restore() {
    const q=new URLSearchParams(location.search);
    byId("date").value=data.pairs.find(p=>p.date===q.get("date"))?.date||data.pairs[0].date;
    dateOptions();
    choose("quadrant",q.get("quadrant"));
    byId("motion").checked=q.get("motion")!=="off";choose("basis",q.get("basis"));choose("scale",q.get("scale"));
    const air=q.get("air");
    byId("refraction").checked=air!=null && air!=="none" && Object.hasOwn(venusAir,air);choose("air",air);
    render(false);
  }
  function download(suffix,content,mime) {
    const url=URL.createObjectURL(new Blob([content],{type:mime})),a=document.createElement("a");
    a.href=url;a.download="venus-"+pair.date+"."+suffix;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  try {
    const response=await fetch("figures/venus-explorer.json");
    if(!response.ok)throw Error("data request");
    data=await response.json();
    for(const p of data.pairs) {
      const basis=p.nightly?"Daily log":"Recap";
      byId("date").add(new Option(p.date+" · "+basis,p.date));
      const tr=append("tr",byId("all-dates")),cell=append("th",tr);cell.scope="row";
      tr.dataset.date=p.date;
      const button=append("button",cell,String(Number(p.date.slice(-2))));
      button.type="button";button.setAttribute("aria-label","Explore March "+button.textContent);
      button.addEventListener("click",()=>{byId("date").value=p.date;render(true);byId("date").focus();});
      append("td",tr,basis);append("td",tr);append("td",tr);
    }
    byId("version").textContent=data.release.replace("tychonides-","Catalog ")+" · seven recap pairs and four nightly reconstructions";
    for(const control of document.querySelectorAll("#workspace input,#date"))
      control.addEventListener("change",()=>render(true));
    byId("download").addEventListener("click",()=>{
      const values=venusExport(pair,controls(),data);
      const keys=Object.keys(values[0]);
      const quoted=v=>'"'+String(v).replaceAll('"','""')+'"';
      download("csv",[keys,...values.map(r=>keys.map(k=>r[k]))].map(line=>line.map(quoted).join(",")).join("\r\n")+"\r\n","text/csv;charset=utf-8");
    });
    byId("save-chart").addEventListener("click",()=>download("svg",new XMLSerializer().serializeToString(svg),"image/svg+xml"));
    byId("workspace").hidden=false;byId("loading").hidden=true;
    restore();window.addEventListener("popstate",restore);
    if(window.ResizeObserver) new ResizeObserver(()=>draw(controls())).observe(byId("chart"));
  } catch {
    byId("workspace").hidden=true;byId("loading").hidden=false;
    byId("loading").textContent="The explorer data could not be loaded. Reload the page or open the Venus study below.";
  }
})();

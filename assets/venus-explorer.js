"use strict";

const venusAir={
  none:"No refraction subtracted",tycho_stellar:"Tycho’s fixed-star table",
  longomontanus_mean:"Longomontanus’s mean of Tycho’s tables",
  bennett:"Bennett standard air",tangent_law:"58″ × tangent of zenith distance"
};

function venusComparison(pair,settings) {
  const t=pair.terms, log=settings.basis==="log" && pair.local_motion!=null;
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
      air:byId("refraction").checked?chosen("air"):"none"};
  }
  function dateOptions() {
    pair=data.pairs.find(p=>p.date===byId("date").value)||data.pairs[0];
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
    svg=shape("svg",{viewBox:"0 0 "+width+" 316",role:"img","aria-label":byId("plot-title").textContent,
      "font-family":"system-ui,sans-serif","font-size":12},chart);
    const text=(x,y,v,attrs={})=>shape("text",{x,y,fill:"#253c4c",...attrs},svg,v);
    shape("title",{},svg,byId("plot-title").textContent);
    shape("metadata",{},svg,JSON.stringify({release:data.release,date:pair.date,event:pair.event,...settings}));
    shape("rect",{width,height:316,fill:"white"},svg);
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
  }
  function evidence() {
    const target=byId("detail");target.replaceChildren();
    append("h3",target,"Readings in the recap");
    const table=append("table",target);table.className="mx-clock-table";
    const head=append("tr",append("thead",table));
    for(const name of ["Quantity","Meridian","Evening"]) append("th",head,name).scope="col";
    const body=append("tbody",table);
    for(const [measure,title] of [["clock","Clock after noon"],["altitude","Altitude"],["declination_from_altitude","Declination from altitude"],["declination_armillae","Declination by armillae"]]) {
      const tr=append("tr",body);append("th",tr,title).scope="row";
      for(const time of ["meridian","evening"]) {
        const r=pair.readings[time+"_"+measure], cell=append("td",tr);
        link(cell,r.expression.replace(/\^([hm])\^/g,"$1"),"../resources/catalog/search.html?"+new URLSearchParams({source:"tycho-oo-12",id:r.id}));
      }
    }
    const source=append("p",target);
    link(source,"Opera Omnia XII, printed p. 69",data.source_url);
    source.append(" · "+pair.terms.interval_minutes+" minutes between readings.");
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
    append("p",target,"The two methods differ by "+Math.abs(pair.terms.altitude_minus_armillae_change).toFixed(0)+"″ in recorded change. Refraction and a calibration error shared by readings from the same instrument can affect the remainder.");
  }
  function render(save) {
    dateOptions();
    const s=controls();
    byId("refraction-options").hidden=s.air==="none";
    rows=venusComparison(pair,s);
    byId("plot-title").textContent="Venus on "+pair.date+" (Julian)";
    byId("plot-note").textContent="Positive values mean a change toward the north. Both predictions use the recorded altitudes to project parallax into declination. "+
      (s.air==="none"?"The measurements retain any refraction present in the recap.":"The selected refraction rule is projected into declination and subtracted from both measured changes.");
    draw(s);evidence();
    if (save) {
      const q=new URLSearchParams({date:pair.date,motion:s.motion?"on":"off",basis:s.basis,air:s.air,scale:s.scale});
      if(location.search!=="?"+q)history.pushState(null,"","?"+q);
    }
  }
  function restore() {
    const q=new URLSearchParams(location.search);
    byId("date").value=data.pairs.find(p=>p.date===q.get("date"))?.date||data.pairs[0].date;
    dateOptions();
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
      byId("date").add(new Option(p.date,p.date));
      const tr=append("tr",byId("all-dates")),cell=append("th",tr);cell.scope="row";
      const button=append("button",cell,String(Number(p.date.slice(-2))));
      button.type="button";button.setAttribute("aria-label","Explore March "+button.textContent);
      button.addEventListener("click",()=>{byId("date").value=p.date;render(true);byId("date").focus();});
      append("td",tr,sign(p.terms.change_from_altitudes,0));append("td",tr,sign(p.terms.change_by_armillae,0));
    }
    byId("version").textContent=data.release.replace("tychonides-","Catalog ")+" · seven complete pairs";
    for(const control of document.querySelectorAll("#workspace input,#date"))
      control.addEventListener("change",()=>render(true));
    byId("download").addEventListener("click",()=>{
      const values=rows.map(r=>({release:data.release,calendar:"Julian",event_id:pair.event,source_url:data.source_url,...r,
        ...Object.fromEntries(Object.entries(pair.readings).flatMap(([name,v])=>[[name+"_id",v.id],[name+"_"+v.unit+"_exact",v.exact]]))}));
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

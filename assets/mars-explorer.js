"use strict";

(() => {
  const byId = id => document.getElementById(id);
  const modes = {
    declinations: {
      title: "Mars declination in the worksheets", axis: "Declination north (degrees)",
      note: "Filled points are recorded or repeated coordinates. Open points are adopted values or inputs to a calculation. Dates are Julian.",
      value: r => Number(r.degrees)
    },
    distances: {
      title: "Observed minus calculated star distance", axis: "Difference (arcminutes)",
      note: "Each point compares a timed distance at Hven with the apparent separation from the same star. Open points belong to other observing series. Qualified readings remain selectable below.",
      value: r => r.difference === "" ? null : Number(r.difference)
    },
    longitudes: {
      title: "Mars among the stars", axis: "Ecliptic longitude (degrees)",
      note: "Longitudes run east from the start of Aries. Filled points are stellar reductions. Open points are the Copenhagen globe estimates and calculated oppositions. Entries on the same date may share observations.",
      value: r => fraction(r.degrees)
    }
  };
  let data, cases, records, selected, shown, svg;
  const fields = ["view", "date", "star", "series"];
  const form = Object.fromEntries(fields.map(key => [key, byId(key)]));
  function fraction(value) {
    const [numerator, denominator = 1] = String(value).split("/").map(Number);
    return numerator / denominator;
  }
  const unitNumber = (v, digits) => Number(v).toFixed(digits);
  const day = value => Date.parse(value + "T00:00:00Z") / 86400000;
  const dateLabel = value => new Date(day(value) * 86400000).toLocaleDateString("en-US", {month:"short", day:"numeric", timeZone:"UTC"});
  const human = value => value.replaceAll("_", " ");
  function clockLabel(hoursFromNoon) {
    const minute = Math.round((hoursFromNoon + 12) * 60);
    const hh = String(Math.floor(minute / 60) % 24).padStart(2, "0");
    const mm = String(minute % 60).padStart(2, "0");
    return hh + ":" + mm + (minute >= 1440 ? " +1d" : "");
  }
  function element(tag, text, parent) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    if (parent) parent.append(node);
    return node;
  }
  function link(parent, label, href) {
    const a = element("a", label, parent);
    a.href = href;
    return a;
  }
  function options(select, values, title) {
    select.replaceChildren();
    if (title) select.add(new Option(title, ""));
    for (const [value, label] of values) select.add(new Option(label, value));
  }
  function selectValue(key, value) {
    const control = form[key];
    if ([...control.options].some(o => o.value === value)) control.value = value;
    else control.selectedIndex = 0;
  }
  function rowLabel(r) {
    return [dateLabel(r.date), r.star || r.kind || human(r.role), r.clock || "", r.reading].filter(Boolean).join(" · ");
  }
  function href(view, id) {
    return "?" + new URLSearchParams({view, id});
  }
  function setLocation() {
    const p = new URLSearchParams({view:form.view.value});
    for (const key of fields.slice(1)) if (form[key].value) p.set(key, form[key].value);
    if (selected) p.set("id", selected.id);
    if (location.search !== "?" + p) history.pushState(null, "", "?" + p);
  }
  function fromLocation() {
    const p = new URLSearchParams(location.search);
    selectValue("view", p.get("view") || "declinations");
    for (const key of fields.slice(1)) selectValue(key, p.get(key) || "");
    render(p.get("id"), false);
  }
  function render(preferred, save) {
    const view = form.view.value;
    const distances = view === "distances";
    byId("star-control").hidden = byId("series-control").hidden = !distances;
    if (!distances) form.star.value = form.series.value = "";
    shown = data[view].filter(r => {
      if (form.date.value && r.date !== form.date.value) return false;
      if (!distances) return true;
      return (!form.star.value || r.star === form.star.value) &&
        (!form.series.value || (form.series.value === "qualified" ? Boolean(r.qualification) :
          form.series.value === "linked" ? r.cases.length > 0 : r.cases.length === 0));
    });
    selected = shown.find(r => r.id === preferred) || shown[0];
    options(byId("pick"), shown.map(r => [r.id, rowLabel(r)]));
    if (selected) byId("pick").value = selected.id;
    byId("pick").disabled = !selected;
    byId("download").disabled = !shown.length;
    byId("plot-title").textContent = modes[view].title;
    byId("plot-note").textContent = modes[view].note;
    draw();
    details();
    if (save) setLocation();
  }
  function pick(id) {
    selected = shown.find(r => r.id === id);
    if (!selected) return;
    byId("pick").value = id;
    draw();
    details();
    setLocation();
  }
  const ns = "http://www.w3.org/2000/svg";
  function shape(tag, attrs, parent, text) {
    const n = document.createElementNS(ns, tag);
    for (const [k,v] of Object.entries(attrs)) n.setAttribute(k,v);
    if (text != null) n.textContent = text;
    parent.append(n);
    return n;
  }
  function draw() {
    const view = form.view.value, mode = modes[view], chart = byId("chart");
    chart.replaceChildren();
    const points = shown.filter(r => mode.value(r) !== null);
    byId("count").textContent = points.length + " plotted · " + shown.length + " records in view";
    byId("save-chart").disabled = !points.length;
    svg = null;
    if (!points.length) {
      element("p", shown.length ? "These readings have no numerical comparison. Select a record below to see why." : "No records match these filters.", chart);
      return;
    }
    const width = Math.max(330, Math.min(960, chart.clientWidth || 800)), height = width < 490 ? 242 : 285;
    const left = 58, right = width - 22, top = 20, bottom = height - 51;
    const values = points.map(mode.value);
    const low = Math.min(...values), high = Math.max(...values);
    const margin = Math.max((high-low)*.09, view === "distances" ? .15 : .02);
    const ymin = low-margin, ymax = high+margin;
    const dates = [...new Set(points.map(r=>r.date))].sort();
    const clocks = view === "distances" && dates.length === 1;
    const times = points.map(r => clocks ? fraction(r.seconds_from_noon) / 3600 : day(r.date));
    const first = Math.min(...times), last = Math.max(...times);
    const x = time => left + (right-left)*(first===last ? .5 : (time-first)/(last-first));
    const y = v => bottom - (bottom-top)*(v-ymin)/(ymax-ymin);
    svg = shape("svg", {viewBox:"0 0 "+width+" "+height,role:"img","aria-label":mode.title,
      "font-family":"system-ui,sans-serif","font-size":11,fill:"#304857"},chart);
    shape("title",{},svg,mode.title + " · 1595");
    shape("desc",{},svg,mode.note + " Select a point, or use the selected record menu.");
    shape("metadata",{},svg,JSON.stringify({release:data.release,view,date:form.date.value,
      star:form.star.value,series:form.series.value,selected:selected?.id}));
    shape("rect",{width,height,fill:"white"},svg);
    for (let i=0; i<5; i++) {
      const value = ymin + (ymax-ymin)*i/4;
      shape("line",{x1:left,x2:right,y1:y(value),y2:y(value),stroke:"#dbe2e5"},svg);
      shape("text",{x:left-7,y:y(value)+4,"text-anchor":"end"},svg,value.toFixed(ymax-ymin<1 ? 2 : 1));
    }
    if (view==="distances" && ymin<0 && ymax>0)
      shape("line",{x1:left,x2:right,y1:y(0),y2:y(0),stroke:"#677d84","stroke-dasharray":"4 3"},svg);
    const ticks = clocks
      ? [...new Set(times)].sort((a,b)=>a-b).map(time => [time, clockLabel(time)])
      : dates.map(date => [day(date), dateLabel(date)]);
    let lastLabel = -Infinity;
    for (const [time, label] of ticks) {
      const at = x(time);
      if (at-lastLabel < 56) continue;
      shape("text",{x:at,y:bottom+18,"text-anchor":"middle"},svg,label);
      lastLabel=at;
    }
    shape("text",{x:(left+right)/2,y:height-7,"text-anchor":"middle"},svg,
      clocks ? "Local observing time · "+dateLabel(dates[0])+" (Julian)" : "Julian date in 1595");
    shape("text",{transform:"translate(14 "+((top+bottom)/2)+") rotate(-90)","text-anchor":"middle"},svg,mode.axis);
    const ordered = [...points.filter(r => r !== selected), ...points.filter(r => r === selected)];
    for (const r of ordered) {
      const isSelected = r === selected;
      const solid = view === "distances" ? r.cases.length > 0 : view === "declinations" ?
        ["recorded_coordinate","repeated_reading"].includes(r.role) : r.kind.includes("stellar");
      const time = clocks ? fraction(r.seconds_from_noon) / 3600 : day(r.date);
      const dot = shape("circle",{cx:x(time),cy:y(mode.value(r)),r:isSelected?6:3.6,
        fill:solid?"#176b78":"white",stroke:isSelected?"#a74818":"#176b78","stroke-width":isSelected?3:1.5,
        "data-record":r.id},svg);
      shape("title",{},dot,rowLabel(r)+" · "+unitNumber(mode.value(r),3));
      dot.addEventListener("click",()=>pick(r.id));
    }
  }
  function info(parent, fields) {
    const dl = element("dl", null, parent);
    for (const [name, value] of fields) {
      if (value === "" || value == null) continue;
      element("dt", name, dl);
      element("dd", value, dl);
    }
  }
  function citation(parent, r) {
    const p = element("p", null, parent);
    link(p, "Opera Omnia XII, printed p. " + r.page, data.pages[r.page]);
    if (r.page === "447") {
      p.append(" · ");
      link(p, "Ars Astronomica edition", "https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=1222");
    }
    p.append(" · ");
    link(p, r.id, "../resources/catalog/search.html?" + new URLSearchParams({source:"tycho-oo-12", id:r.id}));
  }
  function caseLinks(parent, ids) {
    if (!ids.length) return;
    const list = element("ul",null,parent);
    for (const id of ids) {
      const c = cases.get(id);
      link(element("li",null,list), c.reading + " · " + c.kind, href("longitudes",id));
    }
  }
  function inputLine(parent, id) {
    const r = data.premises[id] || records.get(id);
    const li = element("li", null, parent);
    li.append((r.star || r.label || "") + " " + r.reading + " · ");
    link(li, "p. " + r.page, data.pages[r.page]);
    li.append(" · ");
    if (records.has(id)) link(li, id, href("distances", id));
    else element("code", id, li);
  }
  function caseDetails(parent, r) {
    info(parent,[["Source method",r.method],["Hour in the log",r.hours],["Corrections",r.corrections],
      ["Modern longitude",r.computed+"°"],["Modern minus log",r.difference+"′"],["Comparison epoch",r.time_basis+" · JD "+r.jd_ut+" UT"]]);
    element("p",r.relation,parent);
    if (r.operands.length) {
      element("h4","Distances carried into the worksheet",parent);
      const list = element("ul",null,parent);
      r.operands.forEach(id => inputLine(list,id));
    }
    if (r.repeat) link(parent,"Open the individual reading repeated in this worksheet",href("distances",r.repeat));
    if (r.check_ids.length) {
      const check = element("details",null,parent);
      element("summary","Independent distance check",check);
      const list = element("ul",null,check);
      r.check_ids.forEach(id=>inputLine(list,id));
    }
    const steps = data.steps.filter(s=>s.case===r.id);
    if (steps.length) {
      element("h4","Reconstructed calculation",parent);
      for (const s of steps) {
        const box = element("details",null,parent);
        element("summary",s.step+" · calculated minus printed "+s.difference+"″",box);
        element("p",s.basis+". Calculated "+s.computed+"°, printed "+s.printed+"°.",box);
        const list = element("ul",null,box);
        s.inputs.forEach(id=>inputLine(list,id));
      }
    }
    const readingList = data.distances.filter(d=>d.cases.includes(r.id));
    if (readingList.length) {
      const box=element("details",null,parent);
      element("summary","Timed readings in the associated series ("+readingList.length+")",box);
      element("p","The log can use an adopted distance from several readings. A series link alone leaves the individual weights open.",box);
      const list = element("ul",null,box);
      readingList.forEach(d=>link(element("li",null,list),rowLabel(d),href("distances",d.id)));
    }
  }
  function details() {
    const parent = byId("detail"), r = selected;
    parent.replaceChildren();
    if (!r) return;
    const view = form.view.value;
    element("h3",dateLabel(r.date)+", 1595 · "+(r.star || r.kind || "Mars declination"),parent);
    info(parent,[["Printed reading",r.reading],["Catalog role",human(r.role)],
      ["Site",view==="longitudes"?r.site:view==="distances"?"Uraniborg (Hven)":"Uraniborg worksheet"]]);
    citation(parent,r);
    if (view === "longitudes") { caseDetails(parent,r); return; }
    if (view === "distances") {
      info(parent,[["Reference in the log", r.printed_star],["Hipparcos star", r.hip],
        ["Printed clock",r.clock+(r.daypart ? " · "+human(r.daypart) : "")],["Corrected clock",r.corrected_clock],
        ["Instrument",r.instrument],["Qualification",r.qualification],["Comparison epoch",r.jd_ut && "JD "+r.jd_ut+" UT"],
        ["Calculated apparent distance",r.computed && r.computed+"″"],["Observed minus calculated",r.difference && r.difference+"′"]]);
      const clocks = element("details", null, parent);
      element("summary", "Clock records in the log", clocks);
      for (const id of [r.clock_id, r.corrected_clock_id].filter(Boolean)) {
        const clock = data.clocks[id];
        element("p", clock.reading + " · " + human(clock.role), clocks);
        citation(clocks, clock);
      }
    }
    if (r.cases.length) {
      element("h4",view==="distances"?"Longitudes associated with this series":"Longitudes using this declination",parent);
      caseLinks(parent,r.cases);
    } else element("p","This distance is in the observing log. The reviewed longitude worksheets do not establish a link to this series.",parent);
  }
  function download(name, blob) {
    const a = document.createElement("a"), url = URL.createObjectURL(blob);
    a.href=url; a.download=name; a.click();
    setTimeout(()=>URL.revokeObjectURL(url),3000);
  }
  function exportRows() {
    const view=form.view.value, mode=modes[view];
    const rows = shown.map(r=>{
      const row = {release:data.release,view,filter_date:form.date.value,filter_star:form.star.value,
        filter_series:form.series.value,calendar:"Julian",plot_units:mode.axis,plot_value:mode.value(r),
        source_url:data.pages[r.page],...r};
      if (view !== "declinations") {
        row[view === "distances" ? "computed_apparent_distance_arcsec" : "de441_longitude_degrees"] = row.computed;
        row[view === "distances" ? "observed_minus_computed_arcmin" : "de441_minus_log_arcmin"] = row.difference;
        delete row.computed;
        delete row.difference;
      }
      return row;
    });
    const keys=Object.keys(rows[0]);
    const cell=v=>'"'+String(Array.isArray(v)?v.join(" "):v??"").replaceAll('"','""')+'"';
    const lines=[keys.map(cell).join(","),...rows.map(r=>keys.map(k=>cell(r[k])).join(","))];
    download("mars-1595-"+view+".csv",new Blob([lines.join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));
  }
  async function start() {
    try {
      const response=await fetch("figures/mars-explorer.json");
      if (!response.ok) throw new Error("Data request failed");
      data=await response.json();
      byId("catalog-version").textContent = "Tychonides catalog " + data.release.replace(/^tychonides-/, "");
      cases=new Map(data.longitudes.map(r=>[r.id,r]));
      records=new Map(data.distances.map(r=>[r.id,r]));
      const dates=[...new Set(data.longitudes.map(r=>r.date))].sort();
      options(form.date,dates.map(d=>[d,dateLabel(d)]),"All dates");
      const stars=[...new Set(data.distances.map(r=>r.star))].sort();
      options(form.star,stars.map(s=>[s,s]),"All stars");
      fields.forEach(key=>form[key].addEventListener("change",()=>render(selected?.id,true)));
      byId("pick").addEventListener("change",e=>pick(e.target.value));
      byId("reset").addEventListener("click",()=>{ fields.forEach(k=>form[k].selectedIndex=0); render(null,true); });
      byId("download").addEventListener("click",exportRows);
      byId("save-chart").addEventListener("click",()=>download("mars-1595-"+form.view.value+".svg",
        new Blob([new XMLSerializer().serializeToString(svg)],{type:"image/svg+xml"})));
      window.addEventListener("popstate",fromLocation);
      byId("loading").hidden=true;
      byId("workspace").hidden=false;
      fromLocation();
      if (window.ResizeObserver) {
        let oldWidth=byId("chart").clientWidth;
        new ResizeObserver(()=>{const w=byId("chart").clientWidth;if(w!==oldWidth){oldWidth=w;draw();}}).observe(byId("chart"));
      }
    } catch {
      byId("loading").hidden=false;
      byId("loading").textContent="The explorer data could not be loaded. Reload the page or use the measurement study below.";
      byId("workspace").hidden=true;
    }
  }
  start();
})();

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
  let data, cases, records, selected, shown, svg, charts, dates, playing, previousView;
  const fields = ["view", "date", "star", "series"];
  const campaignFields = ["campaign","model","quantity","timing"];
  const parallaxFields = ["night","hip"];
  const timedViews = ["parallax","sessions","diurnal"];
  const airRadios = [...document.querySelectorAll('#air-control input[name="air"]')];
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
    if (r.scenarios) return r.night+" · "+r.stars;
    if (r.before) return (form.view.value==="intervals"?r.night+" · ":"")+r.star+" · "+clockLabel(r.before.hours)+" → "+clockLabel(r.after.hours)+" · "+r.before.name+" to "+r.after.name;
    if (r.observed_exact_arcsec) return [clockLabel(r.hours),r.star,r.reading].join(" · ");
    return [dateLabel(r.date), r.model || r.star || r.kind || human(r.role), r.clock || "", r.reading].filter(Boolean).join(" · ");
  }
  function href(view, id) {
    return "?" + new URLSearchParams({view, id});
  }
  function parallaxSettings() {
    return {motion:byId("motion").checked,original:byId("original").checked,
      clock:["sessions","diurnal","intervals"].includes(form.view.value) && byId("compare-clock").checked,
      air:byId("refraction").checked?airRadios.find(r=>r.checked).value:"none"};
  }
  function restoreParallax(p) {
    const mode=p.get("motion"), model=p.get("air") || (["sessions","intervals"].includes(p.get("view"))?"standard":"none");
    const air=airRadios.find(r=>r.value===model);
    byId("motion").checked=!["raw","off"].includes(mode);
    byId("original").checked=p.has("original")?p.get("original")!=="off":mode!=="corrected";
    byId("refraction").checked=Boolean(air);
    byId("compare-clock").checked=p.get("clock")==="altitudes";
    for (const radio of airRadios) radio.checked=air?radio===air:radio.value==="standard";
  }
  function setLocation(replace = false) {
    const p = new URLSearchParams({view:form.view.value});
    if (form.view.value==="oppositions") {
      campaignFields.forEach(key=>p.set(key,byId(key).value));
    } else if (timedViews.includes(form.view.value) || form.view.value==="intervals") {
      if (form.view.value==="intervals") p.set("order",byId("interval-order").value);
      else parallaxFields.forEach(key=>{if(byId(key).value) p.set(key,byId(key).value);});
      const {motion,original,air,clock}=parallaxSettings();
      if (form.view.value!=="diurnal") p.set("motion",motion?"on":"off");
      if (form.view.value==="parallax" || form.view.value==="sessions") p.set("original",original?"on":"off");
      p.set("air",air);
      if (clock) p.set("clock","altitudes");
    } else if (form.view.value!=="worksheets") {
      for (const key of fields.slice(1)) if (form[key].value) p.set(key, form[key].value);
    }
    if (selected) p.set("id", selected.id);
    if (form.view.value === "sky") {
      p.set("overlay", byId("sky-model").value);
      p.set("geometry", byId("geometry").value);
    }
    if (location.search !== "?" + p) history[replace ? "replaceState" : "pushState"](null, "", "?" + p);
  }
  function fromLocation() {
    const p = new URLSearchParams(location.search);
    stop();
    selectValue("view", p.get("view") || "sky");
    byId("interval-order").value=p.get("order") || "historical";
    if (!byId("interval-order").value) byId("interval-order").selectedIndex=0;
    for (const key of fields.slice(1)) selectValue(key, p.get(key) || "");
    byId("sky-model").value = p.get("overlay") || "both";
    if (!byId("sky-model").value) byId("sky-model").selectedIndex=0;
    byId("geometry").value=p.get("geometry") || "off";
    if (!byId("geometry").value) byId("geometry").selectedIndex=0;
    for (const key of campaignFields) {
      byId(key).value=p.get(key) || "";
      if (!byId(key).value) byId(key).selectedIndex=0;
    }
    const parallaxNight=p.get("night") || Object.keys(data.parallax).find(
      key=>data.parallax[key].readings.some(r=>r.id===p.get("id")));
    byId("night").value=data.parallax[parallaxNight]?parallaxNight:["sessions","diurnal"].includes(p.get("view"))?"1582-11-25":"1582-12-26";
    const byRecord=data.parallax[byId("night").value].readings.find(r=>r.id===p.get("id"));
    parallaxStars(p.get("hip") || (p.get("view")==="diurnal"?byRecord?.hip:null));
    restoreParallax(p);
    render(p.get("id"), false);
  }
  function parallaxStars(hip) {
    const stars=data.parallax[byId("night").value].stars;
    const diurnal=form.view.value==="diurnal";
    options(byId("hip"),Object.entries(stars).filter(([,s])=>!s.worksheet_only).map(([id,s])=>[id,s.name]),diurnal?null:"All measured stars");
    if (diurnal && !hip && byId("night").value==="1582-11-25") hip="25428";
    if (stars[hip] && !stars[hip].worksheet_only) byId("hip").value=hip;
  }
  function render(preferred, save) {
    const view = form.view.value;
    const distances = view === "distances";
    const sky = view === "sky";
    const opposition = view === "oppositions";
    const parallax=view==="parallax";
    const overview=view==="intervals", worksheets=view==="worksheets";
    const sessions=view==="sessions", diurnal=view==="diurnal", parallaxControls=timedViews.includes(view);
    if (save && overview && !timedViews.includes(previousView) && previousView!==view)
      restoreParallax(new URLSearchParams({view}));
    if (save && previousView==="intervals" && parallaxControls && selected) {
      byId("night").value=selected.night;
      parallaxStars(selected.hip);
    }
    if (save && view!==previousView && parallaxControls) {
      if ((sessions || diurnal) && !timedViews.includes(previousView) && previousView!=="intervals") {
        byId("night").value="1582-11-25";
        parallaxStars("");
        restoreParallax(new URLSearchParams({view}));
      } else {
        parallaxStars(byId("hip").value || (diurnal?selected?.hip:null));
        if (diurnal && selected?.after) preferred=selected.after.rows[0].id;
      }
    }
    previousView=view;
    byId("date-control").hidden=opposition || parallaxControls || worksheets || overview;
    byId("interval-order-control").hidden=!overview;
    byId("interval-selection").hidden=!overview;
    parallaxFields.forEach(key=>byId(key+"-control").hidden=!parallaxControls);
    byId("corrections-control").hidden=!parallaxControls && !overview;
    byId("air-control").hidden=(!parallaxControls && !overview) || !byId("refraction").checked;
    byId("original-control").hidden=sessions || diurnal || overview;
    byId("clock-control").hidden=!sessions && !diurnal && !overview;
    byId("motion-control").hidden=diurnal;
    byId("reading-controls").hidden=!diurnal;
    byId("clock-label").textContent=diurnal || overview?"Use altitude-adjusted times":"Compare altitude-adjusted clocks";
    byId("refraction-label").textContent=diurnal?"Apply refraction to the sight lines":"Remove atmospheric refraction";
    byId("original").disabled=!byId("motion").checked && !byId("refraction").checked;
    campaignFields.forEach(key=>byId(key+"-control").hidden=!opposition);
    byId("sky-model-control").hidden = byId("geometry-control").hidden = byId("night-controls").hidden = !sky;
    form.date.options[0].disabled = sky;
    if (sky && !form.date.value)
      form.date.value = cases.get(preferred)?.date || "1595-10-25";
    byId("star-control").hidden = byId("series-control").hidden = !distances;
    if (!distances) form.star.value = form.series.value = "";
    if (opposition) {
      const c=data.campaigns[byId("campaign").value], printed=byId("model").value==="printed";
      const withheld=byId("model").value==="withheld";
      // A printed table typically gives a date without an observation clock.
      byId("timing").disabled=printed || withheld;
      if (printed) byId("timing").value="all";
      if (withheld) byId("timing").value="printed";
      shown=c.reductions.filter(r=>byId("timing").value==="all" || r.timing===byId("timing").value);
      if (withheld) shown=shown.filter(r=>r.withheld);
      if (printed) {
        shown=byId("quantity").value==="difference"?[...c.predictions]:[...shown,...c.predictions];
        shown.sort((a,b)=>a.date.localeCompare(b.date));
      }
    } else if (worksheets) {
      shown=Object.values(data.parallax).flatMap(n=>n.worksheets||[]);
    } else if (overview) {
      shown=marsOverview(data.parallax,parallaxSettings(),fraction,byId("interval-order").value);
    } else if (parallaxControls) {
      shown=data.parallax[byId("night").value].readings.filter(r=>!byId("hip").value || r.hip===byId("hip").value);
      if (sessions) shown=marsSessionPairs(shown,parallaxSettings(),fraction);
    } else shown = (sky ? data.longitudes : data[view]).filter(r => {
      if (form.date.value && r.date !== form.date.value) return false;
      if (!distances) return true;
      return (!form.star.value || r.star === form.star.value) &&
        (!form.series.value || (form.series.value === "qualified" ? Boolean(r.qualification) :
          form.series.value === "linked" ? r.cases.length > 0 : r.cases.length === 0));
    });
    selected = shown.find(r => r.id === preferred) || (parallax || diurnal ? shown.at(-1) : shown[0]);
    const pickLabel=byId("pick-label"), next=sessions || diurnal || overview || worksheets?byId("plot-title"):byId("detail");
    if (pickLabel.nextElementSibling!==next) next.before(pickLabel);
    byId("pick-title").textContent=worksheets?"Worksheet interval":sessions || overview?"Star and observing sessions":"Selected record";
    options(byId("pick"), shown.map(r => [r.id, rowLabel(r)]));
    if (selected) byId("pick").value = selected.id;
    byId("pick").disabled = !selected;
    byId("download").disabled = !shown.length;
    if (worksheets) {
      byId("plot-title").textContent="Tycho’s evening-to-dawn worksheets";
      byId("plot-note").textContent="Subtracting the log’s estimated motion from its apparent displacement gives the remainder. The projections use the same airless DE441 directions at each epoch and the two indicated distances. The printed triangles use their own recorded altitudes and geometry.";
    } else if (overview) {
      byId("plot-title").textContent="All same-star intervals";
      byId("plot-note").textContent="Each row compares the later and earlier means of one star. SD is the sample standard deviation of readings within each session after the selected corrections. A dash marks a single reading or an unavailable clock. Shared setup and clock errors can move an entire session together.";
    } else if (diurnal) {
      byId("plot-title").textContent="Diurnal parallax geometry · "+selected.night+" (Julian)";
      byId("plot-note").textContent="Each dot on Earth places Uraniborg at a reading of this star. The chord starts at its first reading that night. Both sky predictions use the same DE441 direction at the selected hour. Changing the assumed distance changes the shift seen from Uraniborg. The dashed lines project that shift onto the measured star distance.";
    } else if (sessions) {
      byId("plot-title").textContent="Same-star session means · "+byId("night").value+" (Julian)";
      const {air,motion}=parallaxSettings();
      byId("plot-note").textContent="Each value is the later session mean minus the earlier mean, in arcseconds. "+
        (motion?"The remaining shift has Mars’s motion removed. ":"The remaining shift includes Mars’s motion. ")+
        (air==="none"?"Atmospheric refraction is retained. ":"The remaining shift also subtracts the change in modeled refraction. ")+
        "The two distance assumptions predict the projected parallax for these same readings and atmosphere. Clock, refraction, and instrumental uncertainty can affect the comparison.";
    } else if (parallax) {
      const {motion,air}=parallaxSettings();
      byId("plot-title").textContent="Mars parallax · night of "+selected.night+" (Julian)";
      const note=["Each star’s zero is its calculated airless distance from Mars at the first reading of the night."];
      if (motion) note.push("The motion correction brings the separation back to that first epoch.");
      if (air!=="none") {
        note.push(marsAirModels[air]+" gives the bending of both sight lines at the reading’s hour. The plot subtracts the resulting change in separation.");
        if (air==="tycho") note.push("The study interpolates Tycho’s table and uses zero above 20° apparent altitude.");
        else note.push("The air pressure and temperature are assumptions for these nights.");
      }
      note.push("Each arc shows directions consistent with one distance. Blue markers locate DE441 Mars at the epoch of the corresponding arc.");
      if (air!=="none" && data.parallax[selected.night].worksheets)
        note.push("The worksheet panels use their own printed positions and historical motion rates.");
      byId("plot-note").textContent=note.join(" ");
    } else if (opposition) {
      const date=data.campaigns[byId("campaign").value].date, diff=byId("quantity").value==="difference";
      const model=byId("model").value, name=byId("model").selectedOptions[0].text;
      byId("plot-title").textContent="Opposition of "+date+" · "+(diff?"difference from the log":"Mars longitude");
      let note=diff?"Positive values lie east of the log. ":"Rust circles show the recorded longitudes. ";
      if (model==="withheld") {
        const fold=data.campaigns[byId("campaign").value].fold;
        note+="Gold triangles use Longomontanus’s printed starting angles. Green diamonds use the angles fitted on the other nine campaigns. Blue crosses show DE441. ";
        note+=fold.withheld_rows+" reductions on "+fold.withheld_dates+" dates. Campaign RMS is "+Number(fold.withheld_printed_rms_arcmin).toFixed(2)+"′ with the printed angles and "+Number(fold.withheld_refitted_rms_arcmin).toFixed(2)+"′ with the refitted angles.";
        note+=" The fixed orbital geometry already draws on oppositions from these years.";
      } else if (model==="printed") note+="Crosses identify the printed tables. Alphonsine is ocher, Copernicus blue and Prutenic purple. Where a zodiac sign is missing, the difference is measured within the sign.";
      else {
        note+=(diff?"Blue circles show ":"Blue crosses show ")+name+". ";
        note+="Solid circles have a usable printed hour. Open circles have another time basis. ";
        note+=model==="de441"?"DE441 is evaluated independently. ":"The construction uses Longomontanus’s printed opposition as its anchor. ";
        if (model==="de441" && byId("campaign").value==="X") note+="Capped lines join the start, midpoint and end samples of an observing window.";
      }
      byId("plot-note").textContent=note;
    } else {
      byId("plot-title").textContent = sky ? "Mars against the stars · "+dateLabel(selected.date)+", 1595" : modes[view].title;
      if (sky) {
        const overlay=byId("sky-model").value;
        const notes=["Rust circles show paired positions. Open circles mark globe estimates and calculated oppositions."];
        if (overlay==="both" || overlay==="modern") notes.push("The green curve follows the anchored Keplerian model.");
        if (overlay==="both" || overlay==="de441") notes.push("Blue crosses show JPL DE441 at the study epochs.");
        notes.push(selected.latitude_id?"Dashed lines identify linked stellar series.":"The triangle above the path marks the selected longitude. Its latitude is unknown.");
        if (byId("geometry").value!=="off") notes.push("The four plane views share a scale in mean annual radii. Each dark line points from Earth to Mars at the selected calculation epoch. Trails cover 300 days around the printed opposition used to anchor each construction.");
        byId("plot-note").textContent=notes.join(" ");
      } else byId("plot-note").textContent=modes[view].note;
    }
    if ((sessions || diurnal || overview) && parallaxSettings().clock) {
      byId("plot-note").textContent+=" The clock estimates use Bennett standard air for the altitude readings, regardless of the correction selected for the Mars–star angle.";
    }
    if (sky) {
      byId("prev-night").disabled=selected.date===dates[0];
      byId("next-night").disabled=selected.date===dates.at(-1);
    }
    draw();
    details();
    if (save) setLocation(Boolean(playing));
  }
  function pick(id) {
    if (form.view.value === "sky") {
      stop();
      form.date.value = cases.get(id).date;
      render(id,true);
      return;
    }
    selected = shown.find(r => r.id === id);
    if (!selected) return;
    byId("pick").value = id;
    draw();
    details();
    setLocation();
  }
  function stop() {
    clearInterval(playing);
    playing = null;
    byId("play-nights").textContent="Play nights";
  }
  function stepNight(direction) {
    const index = dates.indexOf(form.date.value) + direction;
    if (index<0 || index>=dates.length) {stop(); return;}
    form.date.value=dates[index];
    render(null,true);
    if (index===dates.length-1) stop();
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
    if (view==="worksheets" || view==="intervals") {
      const worksheet=view==="worksheets";
      svg=worksheet?charts.worksheet(chart,selected):charts.overview(chart,shown,selected,parallaxSettings(),byId("interval-order").value);
      if (!worksheet) byId("interval-selection-text").textContent=selected.night+" · "+selected.star+" · "+selected.before.name+" to "+selected.after.name;
      byId("count").textContent=worksheet?"Two nights · three intervals · six worksheet epochs":
        shown.filter(p=>p.display).length+" of "+shown.length+" intervals with both times · "+selected.shared.length+" other intervals share readings with this selection";
      byId("save-chart").disabled=false;
      return;
    }
    if (view==="diurnal") {
      const index=shown.indexOf(selected);
      svg=charts.diurnal(chart,shown,selected,parallaxSettings(),clockLabel);
      byId("count").textContent="Reading "+(index+1)+" of "+shown.length+" · "+selected.star;
      byId("prev-reading").disabled=index===0;
      byId("next-reading").disabled=index===shown.length-1;
      byId("save-chart").disabled=false;
      return;
    }
    if (view==="sessions") {
      svg=selected?charts.sessions(chart,selected,parallaxSettings()):null;
      if (!selected) element("p","This star has readings in only one session on this night. Choose another star to compare session means.",chart);
      byId("count").textContent=shown.length+" session "+(shown.length===1?"pair":"pairs")+" in view";
      byId("save-chart").disabled=!selected;
      return;
    }
    if (view==="parallax") {
      const night=data.parallax[selected.night];
      svg=charts.parallax(chart,night,shown,selected,parallaxSettings());
      byId("count").textContent=shown.length+" timed readings · "+new Set(shown.map(r=>r.hip)).size+" measured stars in view";
      byId("save-chart").disabled=false;
      return;
    }
    if (view==="oppositions") {
      const settings=Object.fromEntries(campaignFields.map(key=>[key,byId(key).value]));
      const points=charts.campaignRows(shown,settings.model,settings.quantity);
      svg=charts.campaign(chart,points,selected,{...settings,view,id:selected?.id,title:byId("plot-title").textContent});
      const ids=new Set(points.filter(p=>p.value!==null).map(p=>p.id));
      byId("count").textContent=ids.size+" plotted · "+shown.length+" source records in view";
      byId("save-chart").disabled=!ids.size;
      return;
    }
    if (view === "sky") {
      svg=charts.sky(chart,selected,byId("sky-model").value,byId("geometry").value);
      byId("count").textContent=data.longitudes.filter(r=>r.latitude_id).length+
        " paired positions · 16 dates · "+data.sky.stars.length+" reference stars";
      byId("save-chart").disabled=false;
      return;
    }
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
  function marsLogAlone(reading, campaign) {
    if (!reading || !campaign) return [];
    const signed = v => (v < 0 ? "−" : "+") + Math.abs(v) + "″";
    return [
      ["Left after this star’s neighboring nights, with no ephemeris",
        signed(reading.left_arcsec)+" · parallax factor "+reading.parallax_factor.toFixed(2)],
      ["Parallax from the log alone",
        "This star over "+reading.nights+" nights from "+reading.first_night+": "+signed(reading.parallax_arcsec)+" ± "+reading.standard_error_arcsec+"″ · whole campaign: "+signed(campaign.implied_arcsec)+" with a session error of "+campaign.session_error_arcsec+"″"]];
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
  function clockChecks(night,group) {
    return night.clock_evidence.filter(e=>!e.session || e.session===group.name);
  }
  function clockEvidenceLabel(e) {
    return (e.session || clockLabel(e.start)+"–"+clockLabel(e.end))+" · "+e.count+
      (e.count===1?" altitude":" altitudes")+" · "+(e.minutes>0?"+":"")+e.minutes.toFixed(1)+" min";
  }
  function sessionClockExport(p) {
    const night=data.parallax[p.night],a=p.adjusted;
    const values={clock_basis:p.night.startsWith("1587")?"session mean":
      night.clock_evidence.length===1?"one altitude run shared across night":"line through altitude runs shared across night",
      altitude_clock_refraction:marsAirModels.standard,adjusted_pair_available:Boolean(a),adjusted_motion_arcsec:a?.motion,
      adjusted_refraction_change_arcsec:a?.refraction,adjusted_remaining_arcsec:a?.remaining,
      difference_in_remaining_arcsec:a?a.remaining-p.remaining:null,
      adjusted_historical_projected_change_arcsec:a?.historical,adjusted_de441_projected_change_arcsec:a?.modern};
    for (const [key,g] of [["earlier",p.before],["later",p.after]]) {
      const checks=clockChecks(night,g);
      values[key+"_adjusted_mean_hours_after_noon"]=g.adjusted?.hours;
      values[key+"_mean_minutes_added"]=g.adjusted?.minutes;
      values[key+"_clock_altitudes"]=checks.reduce((sum,e)=>sum+e.count,0);
      values[key+"_clock_checks"]=checks.map(clockEvidenceLabel).join(" / ");
    }
    return values;
  }
  function sessionClocks(parent,p,night) {
    const late=p.night.startsWith("1587"), fmt=v=>v.toFixed(1)+"″";
    element("h4","Effect of the observing clock",parent);
    const table=element("table",null,parent);
    table.className="mx-clock-table";
    const header=element("tr",null,element("thead",null,table));
    for (const label of ["Quantity","Printed clock","Altitude-adjusted clock"]) element("th",label,header).scope="col";
    const body=element("tbody",null,table);
    function row(label,printed,adjusted) {
      const tr=element("tr",null,body);
      element("th",label,tr).scope="row";
      element("td",printed,tr);element("td",adjusted,tr);
    }
    for (const group of [p.before,p.after]) {
      const v=group.adjusted;
      row(group.name+" · mean local time",clockLabel(group.hours),v?
        clockLabel(v.hours)+" ("+(v.minutes>0?"+":"")+v.minutes.toFixed(1)+" min)":"No altitude estimate");
    }
    for (const [label,key] of [["Measured change","observed"],["Mars’s motion","motion"],["Refraction change","refraction"],
      ["Remaining shift","remaining"],["Projected at Tycho’s distance","historical"],["Projected at DE441 distance","modern"]])
      row(label,fmt(p[key]),key==="observed"?fmt(p.observed):p.adjusted?fmt(p.adjusted[key]):"—");
    if (!p.adjusted) element("p","A comparison at adjusted times needs an altitude-based estimate for both sessions.",parent);
    element("h4","Altitude evidence for these times",parent);
    element("p",late?"The study estimates each session’s clock offset from its own recorded Mars altitudes.":
      night.clock_evidence.length===1?"Both sessions use the same constant offset from this night’s single altitude run.":
      "Both sessions use the night’s line through the median time and clock offset of each altitude run. The applied offset depends on each reading’s hour.",parent);
    const list=element("ul",null,parent);
    const checks=late?[...clockChecks(night,p.before),...clockChecks(night,p.after)]:night.clock_evidence;
    for (const e of checks) element("li",clockEvidenceLabel(e),list);
    if (late) for (const group of [p.before,p.after])
      if (!group.adjusted) element("li",group.name+" · no session clock estimate",list);
    link(parent,"Published altitude checks and clock notes",(late?"mars-parallax-1587":"mars-parallax-1583")+".html#clocks");
  }
  function details() {
    const parent = byId("detail"), r = selected;
    parent.replaceChildren();
    if (!r) return;
    const view = form.view.value;
    if (view==="worksheets") {
      element("h3",r.night+" · "+r.stars,parent);
      const fmt=v=>v.toFixed(2)+"″";
      info(parent,[["Coordinate",r.axis],["Adopted distance",r.radii+" Earth radii"],
        ["Apparent westward shift from printed positions",fmt(r.apparent)],["From reconstructed positions",fmt(r.recomputed_apparent)],
        ["Evening and morning corrections in print",r.epochs.map(e=>e.coords.along_par.arcsec+"″").join(" + ")],
        ["Recomputed components",r.recomputed_components.map(fmt).join(" + ")],
        ["Apparent shift after printed corrections",fmt(r.printed_corrected)]]);
      for (const s of r.scenarios) {
        element("h4",marsWorksheetClock(s.evening_seconds,false)+" to "+marsWorksheetClock(s.morning_seconds,true)+" · "+s.clock,parent);
        const lines=[["Elapsed local time",s.elapsed_seconds/3600+" hours"]];
        for (const [rate,v] of Object.entries(s.log_motion)) {
          lines.push([marsRateLabels[rate],fmt(v)+" of motion · "+fmt(r.apparent-v)+" remains"]);
        }
        lines.push(["DE441 geocentric westward motion",fmt(s.geocentric_motion)],
          ["DE441 westward motion from Uraniborg",fmt(s.geocentric_motion+s.de441_signal)],
          ["Parallax at "+r.radii+" Earth radii",fmt(s.historical_signal)],["Parallax at DE441 distance",fmt(s.de441_signal)]);
        info(parent,lines);
        const p=element("p",null,parent);
        link(p,"Evening clock · p. "+s.start_clock.page,s.start_clock.url);p.append(" · ");
        link(p,"Morning clock · p. "+s.end_clock.page,s.end_clock.url);
      }
      if (r.scenarios.length===2) {
        const [a,b]=r.scenarios;
        const key="motion from bracketing log days";
        element("p","Using the observing log’s 19:45 time shortens the interval by 15 minutes. With the same measured distance, the remainder increases by "+fmt(a.log_motion[key]-b.log_motion[key])+
          ". The projected westward shift decreases by "+fmt(a.historical_signal-b.historical_signal)+" at 778 Earth radii and "+fmt(a.de441_signal-b.de441_signal)+" at the DE441 distance.",parent);
      }
      element("p",r.id==="dec_night"?
        "The worksheet uses its along-parallel components directly as longitude corrections. The ephemeris comparison uses coordinate longitude. December 26 also contributes to the two four-day rates.":
        "The worksheet adds the Regulus distance to its fixed node arc or subtracts the Elnath distance from its node arc. The predictions apply that same operation to each calculated star distance. Atmospheric effects and errors in the log’s multi-day rate can enter the observed remainder.",parent);
      const ul=element("ul",null,parent);
      for (const e of r.epochs) {
        const c=e.coords.longitude||e.coords.node_arc, li=element("li",null,ul);
        li.append(e.clock+" · ");link(li,"Printed position "+c.reading+" · p. "+c.page,c.url);
        li.append(" · ");link(li,"Along-axis correction "+e.coords.along_par.arcsec+"″ · p. "+e.coords.along_par.page,e.coords.along_par.url);
      }
      const p=element("p",null,parent);
      link(p,"Worksheet reconstruction and source tables","mars-parallax-worksheets.html");
      p.append(" · ");link(p,"Individual star readings","?"+new URLSearchParams({view:"parallax",night:r.night}));
      return;
    }
    if (view==="intervals") {
      const settings=parallaxSettings(), p=r.display;
      const value=v=>v==null?"Unavailable":v.toFixed(1)+"″";
      element("h3",r.night+" · "+r.star+" · "+r.before.name+" to "+r.after.name,parent);
      info(parent,[["Recorded change",value(r.observed)],["Remaining shift",value(p?.remaining)],
        ["Predicted at the historical distance",value(p?.historical)],["Predicted at the DE441 distance",value(p?.modern)],
        ["Earlier session",r.before.rows.length+" readings · SD "+value(r.scatterBefore)],
        ["Later session",r.after.rows.length+" readings · SD "+value(r.scatterAfter)]]);
      if (!p) element("p","One session lacks an altitude-based time. The printed clocks give the interval in the session comparison.",parent);
      const params=new URLSearchParams({view:"sessions",night:r.night,hip:r.hip,id:r.id,motion:settings.motion?"on":"off",air:settings.air});
      if (settings.clock) params.set("clock","altitudes");
      link(parent,"Inspect both sessions, their clocks, and the printed readings","?"+params);
      if (r.shared.length) {
        element("h4","Intervals reusing these readings",parent);
        const ul=element("ul",null,parent);
        for (const id of r.shared) {
          const q=shown.find(v=>v.id===id), li=element("li",null,ul);
          const query=new URLSearchParams({view:"intervals",id,order:byId("interval-order").value,
            air:settings.air,motion:settings.motion?"on":"off"});
          if (settings.clock) query.set("clock","altitudes");
          link(li,q.before.name+" to "+q.after.name,"?"+query);
          const common=[r.before,r.after].filter(g=>g===q.before||g===q.after);
          li.append(" · "+common.map(g=>g.name+" ("+g.rows.length+" readings)").join(", "));
        }
      } else element("p","This interval shares no catalog readings with another interval in the overview.",parent);
      return;
    }
    if (view==="diurnal") {
      const settings=parallaxSettings(), first=shown[0], epoch=marsDiurnal.epoch(r,settings.clock);
      const g=marsDiurnal.reading(r,first,settings);
      const signed=v=>(v>=0?"+":"")+v.toFixed(2)+"″";
      element("h3",r.star+" · "+clockLabel(r.hours)+" printed time",parent);
      info(parent,[["Distance in the log",r.reading+" ("+r.observed_exact_arcsec+"″)"],
        ["Star in the log",r.printed_star+" · HIP "+r.hip],["Printed clock",r.clock+" · counted from "+r.origin],
        ["Calculation time",epoch?clockLabel(epoch.hours)+" local · JD "+epoch.jd_ut+" UT"+(settings.clock?" · altitude-adjusted":" · printed"):"No altitude-based estimate"],
        ["Atmosphere",marsAirModels[settings.air]],["First reading of this star",clockLabel(first.hours)+" printed time"],
        ["Site-to-site chord",g?.chord!=null?g.chord.toFixed(4)+" Earth radii":null],
        ["Chord perpendicular to the Mars sight line",g?.transverse!=null?g.transverse.toFixed(4)+" Earth radii":null]]);
      if (g) {
        for (const [key,label] of [["historical","Tycho distance"],["modern","DE441 distance"]]) {
          const m=g[key];
          element("h4",label+" · "+g.geometry.radii[key].toFixed(1)+" Earth radii",parent);
          info(parent,[["Full shift of Mars",m.total.toFixed(2)+"″"],
            ["Component away from the star",signed(m.along)],["Exact change in star distance",signed(m.change)],
            ["Change in that parallax signal since the first reading",m.sinceFirst==null?"First altitude-adjusted time unavailable":signed(m.sinceFirst)]]);
        }
        element("p","The log gives one angular distance to the star. The two-dimensional arrows are calculated. Each compares the from-site direction with the zero-parallax direction at the same time, so Mars’s motion between readings drops out of the parallax signal.",parent);
        if (settings.air!=="none") element("p","The selected refraction model bends both trial Mars directions and the star at Uraniborg. The zero-parallax point then represents the reference direction through that same local air.",parent);
      }
      const p=element("p",null,parent);
      link(p,"Printed p. "+r.page,r.url);
      p.append(" · ");link(p,"Catalog record","../resources/catalog/search.html?"+new URLSearchParams({source:r.source,id:r.id}));
      p.append(" · ");link(p,"Observed star distance and motion correction","?"+new URLSearchParams({view:"parallax",id:r.id,hip:r.hip,air:settings.air}));
      const pair=new URLSearchParams({view:"sessions",night:r.night,hip:r.hip,air:settings.air});
      if (settings.clock) pair.set("clock","altitudes");
      p.append(" · ");link(p,"Same-star session means","?"+pair);
      return;
    }
    if (view==="sessions") {
      const {air,motion,clock}=parallaxSettings(), night=data.parallax[r.night];
      element("h3",r.star+" · "+r.interval,parent);
      info(parent,[["Earlier mean distance",r.before.observed.toFixed(1)+"″"],
        ["Later mean distance",r.after.observed.toFixed(1)+"″"],["Selected refraction",marsAirModels[air]],
        ["Remaining shift at printed times",r.remaining.toFixed(1)+"″"],
        ["Campaign’s historical horizontal parallax",night.historical_horizontal_arcsec+"″"]]);
      element("p","Each reading has equal weight within its session. Pairs that share a session also share its errors.",parent);
      if (clock) sessionClocks(parent,r,night);
      for (const group of [r.before,r.after]) {
        const box=element("details",null,parent);
        const times=group.rows.map(o=>o.hours);
        const first=clockLabel(Math.min(...times)),last=clockLabel(Math.max(...times));
        element("summary",group.name+" · "+(first===last?first:first+"–"+last)+" local · "+group.rows.length+" readings",box);
        const list=element("ul",null,box);
        for (const row of group.rows) {
          const li=element("li",null,list);
          const params=new URLSearchParams({view:"parallax",night:r.night,id:row.id,hip:r.hip,
            motion:motion?"on":"off",air});
          link(li,clockLabel(row.hours)+" · "+row.reading,"?"+params);
          if (clock && row.clock_adjusted) li.append(" · adjusted "+clockLabel(row.clock_adjusted.hours));
          params.set("view","diurnal");
          if (clock) params.set("clock","altitudes");
          li.append(" · ");link(li,"Observer geometry","?"+params);
          li.append(" · ");link(li,"printed p. "+row.page,row.url);
        }
      }
      const study=r.night.startsWith("1587")?"mars-parallax-1587":"mars-parallax-1583";
      link(parent,"Published session means and uncertainty",study+".html#pairs-of-sessions");
      const all=new URLSearchParams({view:"intervals",id:r.id,air,motion:motion?"on":"off"});
      if (clock) all.set("clock","altitudes");
      parent.append(" · ");link(parent,"Compare all 36 intervals","?"+all);
      return;
    }
    if (view==="parallax") {
      const night=data.parallax[r.night], first=night.readings[0], star=night.stars[r.hip];
      const settings=parallaxSettings();
      const distance=marsParallaxDistance(r,fraction(r.observed_exact_arcsec),settings);
      element("h3",r.star+" · "+clockLabel(r.hours)+" local apparent time",parent);
      info(parent,[["Star in the log",r.printed_star+" · HIP "+r.hip],
        ["Measured distance",r.reading+" ("+r.observed_exact_arcsec+"″)"],
        ["Printed clock",r.clock+" · counted from "+r.origin],["Clock evidence",r.clock_basis],
        ["Reading epoch","JD "+r.jd_ut+" UT · "+r.session],
        ["Night’s reference",clockLabel(first.hours)+" · JD "+night.jd_ut+" UT"],
        ["Geocentric distance at reference",star.reference_arcsec.toFixed(1)+"″"],
        ["Change due to motion",r.motion_arcsec.toFixed(1)+"″"],
        ["Refraction model",marsAirModels[settings.air]],
        ["Modeled minus airless separation",settings.air==="none"?null:distance.bend.toFixed(1)+"″"],
        ["Distance after selected corrections",settings.motion || settings.air!=="none"?distance.adjusted.toFixed(1)+"″":null],
        ["Projected parallax in the published standard-air study",r.historical_projected_arcsec.toFixed(1)+"″ using the campaign study’s "+Math.round(night.historical_horizontal_arcsec)+"″ horizontal parallax · "+r.modern_projected_arcsec.toFixed(1)+"″ using the DE441 distance"],
        ...marsLogAlone(r.log_alone,night.log_alone)]);
      if (r.use==="alignment") element("p","The January 17 dawn reading belongs to the ruler alignment begun on January 16.",parent);
      const p=element("p",null,parent);
      link(p,"Opera Omnia "+(r.source==="tycho-oo-10"?"X":"XI")+", printed p. "+r.page,r.url);
      p.append(" · ");link(p,"Catalog record","../resources/catalog/search.html?"+new URLSearchParams({source:r.source,id:r.id}));
      p.append(" · ");link(p,"Parallax assumptions and uncertainty",r.night.startsWith("1587")?"mars-parallax-1587.html":"mars-parallax-1583.html");
      p.append(" · ");link(p,"The parallax from the log alone",(r.night.startsWith("1587")?"mars-parallax-1587.html":"mars-parallax-1583.html")+"#from-the-log-alone");
      p.append(" · ");link(p,"Compare this star’s sessions","?"+new URLSearchParams({view:"sessions",night:r.night,hip:r.hip,air:settings.air,motion:settings.motion?"on":"off"}));
      p.append(" · ");link(p,"Observer geometry","?"+new URLSearchParams({view:"diurnal",id:r.id,air:settings.air}));
      if (settings.air!=="none") {p.append(" · ");link(p,"Refraction tables and formulas","refraction-tables.html");}
      if (night.worksheets) {
        element("h3","Worksheet positions and motion inferred from the log",parent);
        element("p",r.night==="1582-12-26"?
          "The two December rates use different four-day arcs in the log. December 26 contributes to both.":
          "The January worksheet adopts 778 Earth radii. The study estimates motion from readings on bracketing days. The evening Regulus worksheet uses 7:30 p.m. The observing entry gives 7:45 p.m.",parent);
        for (const w of night.worksheets) {
          element("h4",w.stars,parent);
          link(parent,"Compare the printed worksheet and predictions","?"+new URLSearchParams({view:"worksheets",id:w.id}));
          for (const e of w.epochs) {
            const p=element("p",e.clock+" · ",parent);
            for (const [key,name] of [["longitude","Longitude in Cancer"],["latitude","North latitude"],["node_arc","Arc from the equator crossing"]]) {
              const coord=e.coords[key]; if (!coord) continue;
              link(p,name+" "+(fraction(coord.arcsec)/3600).toFixed(5)+"°",coord.url);p.append(" · ");
            }
            link(p,"Along-circle parallax "+e.coords.along_par.arcsec+"″",e.coords.along_par.url);
          }
          info(parent,[["Apparent westward motion",w.apparent+"″"],
            ...Object.entries(w.rates).map(([key,value])=>[key.includes("four_day")?"Four-day rate":key.includes("worksheet")?"Worksheet rate":"Bracketing rate",
              value.toFixed(1)+"″ of motion leaves "+(w.apparent-value).toFixed(1)+"″ westward"]),
            ["After the printed parallax corrections",w.printed_corrected+"″ westward"]]);
        }
        link(parent,"Six worksheet epochs, source readings and spherical triangles","mars-parallax-worksheets.html");
      }
      if (r.night.startsWith("1587"))
        link(element("p",null,parent),"March 7, 1587 · the separate meridian calculation adopts 235″ at 39° altitude","planetary-parallax-comparisons.html");
      return;
    }
    if (view==="oppositions") {
      const name=byId("model").selectedOptions[0].text, model=byId("model").value;
      element("h3",r.date+" (Julian) · "+(r.model || human(r.role)),parent);
      info(parent,[["Printed reading",r.reading],["Source role",human(r.role)],["Printed date",r.printed_date && r.printed_date+" ("+r.calendar_label+")"],
        ["Recorded clock",r.clock],["Epoch basis",r.basis],["Meridian",r.meridian],["Calendar evidence",r.evidence],
        ["Comparison window (UT JD)",r.jd_mid && [r.jd_start,r.jd_mid,r.jd_end].join(" · ")]]);
      const p=element("p",null,parent);
      const volume={10:"X",11:"XI",12:"XII",13:"XIII"}[r.source.split("-").at(-1)];
      link(p,"Opera Omnia "+volume+", printed p. "+r.page,r.url);
      const catalog=id=>"../resources/catalog/search.html?"+new URLSearchParams({source:r.source,id});
      p.append(" · ");link(p,"Catalog record",catalog(r.id));
      if (r.repeat_id) {p.append(" · "); link(p,"Repeated entry",catalog(r.repeat_id));}
      if (r.reference_id) {p.append(" · ");link(p,"Printed observation",catalog(r.reference_id));}
      if (cases.has(r.id)) {p.append(" · ");link(p,"Open this reduction on the 1595 sky map",href("sky",r.id));}
      if (r.model) {
        info(parent,[["Printed table",r.model],["Zodiac sign",r.sign],["Reference",r.reference],
          ["Table minus log",r.delta!==""?fraction(r.delta).toFixed(2)+"′":"No selected reduction on this date"]]);
      } else if (model==="withheld") {
        const w=r.withheld, fold=data.campaigns[byId("campaign").value].fold;
        info(parent,[["Comparison epoch",w.time_basis+" · JD "+w.jd_ut+" UT"],
          ["Printed epochs minus log",w.printed_minus_log_arcmin+"′"],["Refitted epochs minus log",w.refitted_minus_log_arcmin+"′"],
          ["DE441 minus log",w.de441_minus_log_arcmin+"′"],["Mean longitude adjustment",fold.mean_longitude_shift_arcmin+"′"],
          ["Apogee adjustment",fold.apogee_shift_arcmin+"′"],["Weight within withheld campaign",w.campaign_weight]]);
        link(parent,"Selection, inherited geometry and training weights","mars-withheld.html");
      } else if (model!=="printed") {
        info(parent,[[name+" minus log",r.delta[model]+"′"],
          [name+" longitude",(fraction(r.degrees)+Number(r.delta[model])/60).toFixed(5)+"°"],
          ["DE441 at window endpoints",r.timing==="window"?r.de441_start+"′ and "+r.de441_end+"′ (minus log)":null]]);
      }
      return;
    }
    element("h3",dateLabel(r.date)+", 1595 · "+(r.star || r.kind || "Mars declination"),parent);
    info(parent,[["Printed reading",r.reading],["Catalog role",human(r.role)],
      ["Site",r.site || (view==="distances"?"Uraniborg (Hven)":"Uraniborg worksheet")]]);
    citation(parent,r);
    if (view === "sky") {
      const p=element("p",null,parent);
      if (r.latitude_id) {
        p.append("Paired ecliptic latitude "+(fraction(r.latitude_arcsec)/3600).toFixed(4)+"° · ");
        link(p,"Latitude record","../resources/catalog/search.html?"+new URLSearchParams({source:"tycho-oo-12",id:r.latitude_id}));
      } else p.textContent="This reduction gives longitude alone. Its latitude is unknown.";
      const list=element("details",null,parent);
      element("summary","Reference stars and recorded angles for this date",list);
      const readings=data.distances.filter(d=>d.date===r.date);
      if (!readings.length) element("p","This date has no timed star-distance series in the selection.",list);
      for (const s of data.sky.stars) {
        const same=readings.filter(d=>d.hip===s.hip);
        if (!same.length) continue;
        const p=element("p",null,list);
        link(p,s.code+" · "+s.name+" · "+same.length+" readings","?"+new URLSearchParams({view:"distances",date:r.date,star:s.name}));
        p.append(same.some(d=>d.cases.includes(r.id))?" · linked to this reduction":" · other series on this date");
      }
    }
    if (view === "longitudes" || view === "sky") { caseDetails(parent,r); return; }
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
    saveRows("mars-1595-"+view,rows);
  }
  function saveRows(name,rows) {
    const keys=[...new Set(rows.flatMap(r=>Object.keys(r)))];
    const cell=v=>'"'+String(Array.isArray(v)?v.join(" "):v??"").replaceAll('"','""')+'"';
    const lines=[keys.map(cell).join(","),...rows.map(r=>keys.map(k=>cell(r[k])).join(","))];
    download(name+".csv",new Blob([lines.join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));
  }
  function saveChart() {
    const view=form.view.value, plot=svg.cloneNode(true);
    const {width,height}=svg.viewBox.baseVal;
    const title=byId("plot-title").textContent;
    const subtitle=view==="oppositions"?byId("model").selectedOptions[0].text:
      view==="sky"?byId("sky-model").selectedOptions[0].text:
      view==="worksheets"?selected.night+" · airless ephemeris":
      timedViews.includes(view) || view==="intervals"?marsAirModels[parallaxSettings().air]:"1595 observing campaign";
    const label=subtitle+" · "+data.release.replace("tychonides-","Catalog ");
    plot.setAttribute("viewBox",`0 -52 ${width} ${height+52}`);
    shape("rect",{x:0,y:-52,width,height:52,fill:"white"},plot);
    shape("text",{x:8,y:-30,"font-size":width<450?12:15,fill:"#253c4c"},plot,title);
    shape("text",{x:8,y:-10,"font-size":11,fill:"#253c4c"},plot,label);
    shape("desc",{},plot,byId("plot-note").textContent);
    const name=view==="oppositions"?"mars-opposition-"+byId("campaign").value:
      view==="worksheets"?"mars-worksheet-"+selected.id:view==="intervals"?"mars-same-star-intervals":
      timedViews.includes(view)?"mars-"+view+"-"+selected.night:"mars-1595-"+view;
    download(name+".svg",new Blob([new XMLSerializer().serializeToString(plot)],{type:"image/svg+xml"}));
  }
  async function start() {
    try {
      const response=await fetch("figures/mars-explorer.json");
      if (!response.ok) throw new Error("Data request failed");
      data=await response.json();
      byId("catalog-version").textContent = "Tychonides catalog " + data.release.replace(/^tychonides-/, "");
      cases=new Map(data.longitudes.map(r=>[r.id,r]));
      records=new Map(data.distances.map(r=>[r.id,r]));
      charts=marsCharts({shape,fraction,dateLabel,data,pick});
      dates=[...new Set(data.longitudes.map(r=>r.date))].sort();
      options(form.date,dates.map(d=>[d,dateLabel(d)]),"All dates");
      const stars=[...new Set(data.distances.map(r=>r.star))].sort();
      options(form.star,stars.map(s=>[s,s]),"All stars");
      options(byId("campaign"),Object.entries(data.campaigns).map(([id,c])=>[id,c.date+" · "+id]));
      options(byId("night"),Object.entries(data.parallax).map(([key,n])=>[key,key+(n.worksheets?" · worksheet":"")]));
      for (const key of parallaxFields) byId(key).addEventListener("change",()=>{
        if (key==="night") parallaxStars("");
        render(selected?.id,true);
      });
      for (const control of [byId("motion"),byId("refraction"),byId("original"),byId("compare-clock"),...airRadios])
        control.addEventListener("change",()=>render(selected?.id,true));
      campaignFields.forEach(key=>byId(key).addEventListener("change",()=>render(selected?.id,true)));
      fields.forEach(key=>form[key].addEventListener("change",()=>{stop(); render(selected?.id,true);}));
      byId("sky-model").addEventListener("change",()=>{stop(); render(selected?.id,true);});
      byId("geometry").addEventListener("change",()=>{stop(); render(selected?.id,true);});
      byId("interval-order").addEventListener("change",()=>render(selected?.id,true));
      byId("prev-night").addEventListener("click",()=>{stop(); stepNight(-1);});
      byId("next-night").addEventListener("click",()=>{stop(); stepNight(1);});
      byId("play-nights").addEventListener("click",()=>{
        if (playing) { stop(); return; }
        if (form.date.value===dates.at(-1)) { form.date.value=dates[0]; render(null,true); }
        byId("play-nights").textContent="Pause";
        playing=setInterval(()=>stepNight(1),1300);
      });
      byId("pick").addEventListener("change",e=>pick(e.target.value));
      for (const [button,offset] of [["prev-reading",-1],["next-reading",1]]) {
        byId(button).addEventListener("click",()=>pick(shown[shown.indexOf(selected)+offset].id));
      }
      byId("reset").addEventListener("click",()=>{
        stop();
        fields.forEach(k=>form[k].selectedIndex=0);
        [...campaignFields,"sky-model","geometry"].forEach(k=>byId(k).selectedIndex=0);
        restoreParallax(new URLSearchParams());
        byId("night").value="1582-12-26"; parallaxStars("");
        render(null,true);
      });
      byId("download").addEventListener("click",()=>{
        if (form.view.value==="worksheets") {
          saveRows("mars-parallax-worksheets",shown.flatMap(marsWorksheetRows).map(r=>({release:data.release,calendar:"Julian",...r})));
          return;
        }
        if (form.view.value==="intervals") {
          const settings=parallaxSettings();
          saveRows("mars-same-star-intervals",shown.map(r=>({release:data.release,calendar:"Julian",...marsOverviewRow(r,settings)})));
          return;
        }
        if (form.view.value==="diurnal") {
          const settings=parallaxSettings();
          saveRows("mars-diurnal-"+selected.night,shown.map(r=>({release:data.release,calendar:"Julian",
            ...marsDiurnalRow(r,shown[0],settings)})));
          return;
        }
        if (form.view.value==="sessions") {
          const settings=parallaxSettings();
          saveRows("mars-sessions-"+selected.night,shown.map(p=>({
            release:data.release,night:p.night,calendar:"Julian",hip:p.hip,star:p.star,pair_id:p.id,interval:p.interval,
            earlier_session:p.before.name,later_session:p.after.name,earlier_count:p.before.rows.length,later_count:p.after.rows.length,
            earlier_ids:p.before.rows.map(r=>r.id),later_ids:p.after.rows.map(r=>r.id),
            earlier_mean_arcsec:p.before.observed,later_mean_arcsec:p.after.observed,
            earlier_mean_hours_after_noon:p.before.hours,later_mean_hours_after_noon:p.after.hours,
            measured_change_arcsec:p.observed,motion_change_arcsec:p.motion,remove_motion:settings.motion,
            refraction_model:marsAirModels[settings.air],refraction_change_arcsec:p.refraction,remaining_arcsec:p.remaining,
            historical_projected_change_arcsec:p.historical,de441_projected_change_arcsec:p.modern,
            compare_altitude_clocks:settings.clock,...(settings.clock?sessionClockExport(p):{})
          })));
          return;
        }
        if (form.view.value==="parallax") {
          const night=data.parallax[selected.night], settings=parallaxSettings();
          const rows=shown.map(r=>{
            const star=night.stars[r.hip], base=star.reference_arcsec;
            const distance=marsParallaxDistance(r,fraction(r.observed_exact_arcsec),settings);
            const {alternate_projections,clock_adjusted,geometry,log_alone,...timed}=r;
            const projections=alternate_projections[settings.air] || {historical:r.historical_projected_arcsec,modern:r.modern_projected_arcsec};
            return {kind:"timed star distance",...timed,reference_arcsec:base,
              altitude_clock_refraction:clock_adjusted?marsAirModels.standard:null,
              altitude_clock_minutes_added:clock_adjusted?.minutes,altitude_clock_jd_ut:clock_adjusted?.jd_ut,
              selected_historical_projected_arcsec:projections.historical,selected_de441_projected_arcsec:projections.modern,
              raw_offset_arcsec:distance.recorded-base,corrected_offset_arcsec:r.corrected_arcsec-base,
              applied_refraction_arcsec:distance.bend,selected_separation_arcsec:distance.adjusted,
              selected_offset_arcsec:distance.adjusted-base,
              historical_horizontal_arcsec:night.historical_horizontal_arcsec,
              log_alone_left_arcsec:log_alone?.left_arcsec,log_alone_parallax_factor:log_alone?.parallax_factor,
              log_alone_block_first_night:log_alone?.first_night,log_alone_block_nights:log_alone?.nights,
              log_alone_block_parallax_arcsec:log_alone?.parallax_arcsec,
              log_alone_block_standard_error_arcsec:log_alone?.standard_error_arcsec,
              log_alone_campaign_parallax_arcsec:night.log_alone?.implied_arcsec,
              log_alone_campaign_session_error_arcsec:night.log_alone?.session_error_arcsec,
              star_reference_ra_dec_deg:star.direction,mars_reference_ra_dec_deg:night.mars_direction};
          });
          for (const [hip,s] of Object.entries(night.stars))
            rows.push({kind:"reference field",hip,star:s.name,star_reference_ra_dec_deg:s.direction,worksheet_only:Boolean(s.worksheet_only)});
          for (const w of night.worksheets || []) {
            for (const p of marsWorksheetPositions(w)) rows.push({kind:"worksheet position",star:w.stars,...p});
            for (const e of w.epochs) for (const [quantity,c] of Object.entries(e.coords))
              rows.push({kind:"printed worksheet",star:w.stars,clock:e.clock,quantity,...c});
            for (const [basis,value] of Object.entries(w.rates)) rows.push({kind:"worksheet interval",star:w.stars,basis,
              apparent_westward_arcsec:w.apparent,intrinsic_westward_arcsec:value,
              remaining_westward_arcsec:w.apparent-value,after_printed_parallax_arcsec:w.printed_corrected});
          }
          saveRows("mars-parallax-"+selected.night,rows.map(p=>({release:data.release,night:selected.night,calendar:"Julian",
            mode:settings.motion?(settings.original?"both":"corrected"):"raw",
            remove_motion:settings.motion,overlay_original:settings.original,timed_distance_refraction:marsAirModels[settings.air],
            reference_jd_ut:night.jd_ut,direction_units:"RA and declination in degrees of date",...p})));
          return;
        }
        if (form.view.value==="oppositions") {
          const settings=Object.fromEntries(campaignFields.map(key=>[key,byId(key).value]));
          const fold=settings.model==="withheld"?data.campaigns[settings.campaign].fold:{};
          saveRows("mars-opposition-"+settings.campaign,charts.campaignRows(shown,settings.model,settings.quantity)
            .map(p=>({release:data.release,...settings,...fold,calendar:"Julian",units:settings.quantity==="longitude"?"degrees":"arcminutes",...p})));
          return;
        }
        if (form.view.value !== "sky") {exportRows(); return;}
        const overlay=byId("sky-model").value;
        const rows=charts.skyRows(selected,overlay).map(row=>({units:"degrees",...row}));
        const frame=byId("geometry").value;
        if (frame!=="off") rows.push(...charts.orbitRows(selected,frame));
        saveRows("mars-1595-sky",rows.map(row=>({release:data.release,
          selected_id:selected.id,overlay,calendar:"Julian",...row})));
      });
      byId("save-chart").addEventListener("click",saveChart);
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

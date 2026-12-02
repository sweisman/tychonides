"use strict";

// Each point is in the coordinates exported by its study. Only the sampled model path is joined.
function marsCharts({shape, fraction, dateLabel, data, pick}) {
  const ink = "#253c4c", mars = "#9b421f", green = "#276b4c", blue = "#185c89";
  const text = (svg, x, y, label, attrs = {}) =>
    shape("text", {x, y, fill:ink, ...attrs}, svg, label);

  function canvas(chart, height, title, description, settings) {
    chart.replaceChildren();
    const width = Math.max(300, chart.clientWidth || 800);
    const svg = shape("svg", {viewBox:`0 0 ${width} ${height}`, role:"img",
      "aria-label":title, "font-family":"system-ui,sans-serif", "font-size":11}, chart);
    shape("title", {}, svg, title);
    shape("desc", {}, svg, description);
    shape("metadata", {}, svg, JSON.stringify({release:data.release, ...settings}));
    shape("rect", {width, height, fill:"white"}, svg);
    return svg;
  }

  function axes(svg, box, xs, ys, {reverse = false, xlabel, ylabel, xtick, ytick}) {
    const [left, top, right, bottom] = box;
    const x = value => left + (right-left) * (reverse ? xs[1]-value : value-xs[0]) / (xs[1]-xs[0]);
    const y = value => bottom - (bottom-top) * (value-ys[0]) / (ys[1]-ys[0]);
    const steps = right-left < 300 ? 3 : 5;
    let prevLabel;
    for (let i=0; i<=steps; i++) {
      const v = xs[0] + (xs[1]-xs[0])*i/steps;
      shape("line", {x1:x(v), x2:x(v), y1:top, y2:bottom, stroke:"#e1e7e7"}, svg);
      const label=xtick(v);
      if (label!==prevLabel) text(svg, x(v), bottom+16, label, {"text-anchor":"middle"});
      prevLabel=label;
    }
    for (let i=0; i<=4; i++) {
      const v = ys[0] + (ys[1]-ys[0])*i/4;
      shape("line", {x1:left, x2:right, y1:y(v), y2:y(v), stroke:"#d8e1e2"}, svg);
      text(svg, left-6, y(v)+4, ytick(v), {"text-anchor":"end"});
    }
    text(svg, (right+left)/2, bottom+34, xlabel, {"text-anchor":"middle"});
    text(svg, 0, 0, ylabel, {"text-anchor":"middle",
      transform:`translate(${left-39} ${(top+bottom)/2}) rotate(-90)`});
    return {x,y};
  }

  function dot(svg, x, y, r, attrs, label, id) {
    const mark = shape("circle", {cx:x, cy:y, r, ...attrs}, svg);
    shape("title", {}, mark, label);
    if (id) {
      mark.dataset.record = id;
      mark.addEventListener("click", () => pick(id));
    }
    return mark;
  }

  function skyRows(selected, overlay) {
    const points = [];
    for (const r of data.longitudes) {
      const base = {date:r.date, id:r.id, jd_ut:r.jd_ut, time_basis:r.time_basis,
        source_url:data.pages[r.page], printed:r.reading, kind:r.kind};
      points.push({...base, series:"log", lon:fraction(r.degrees),
        lat:r.latitude_id ? fraction(r.latitude_arcsec)/3600 : null, latitude_id:r.latitude_id});
      if (overlay === "both" || overlay === "de441")
        points.push({...base, series:"DE441", lon:Number(r.computed), lat:Number(r.de441_lat)});
    }
    if (overlay === "both" || overlay === "modern") {
      for (const p of data.sky.path)
        points.push({series:"Keplerian path", jd_ut:p.jd, lon:p.lon, lat:p.lat});
      points.push({series:"Keplerian at selection", id:selected.id, date:selected.date,
        jd_ut:selected.jd_ut, lon:Number(selected.kepler_lon), lat:Number(selected.kepler_lat)});
    }
    const related = data.distances.filter(r => r.cases.includes(selected.id));
    for (const star of data.sky.stars) {
      points.push({series:"reference star", hip:star.hip, name:star.name, code:star.code,
        jd_ut:data.sky.star_jd, lon:star.lon, lat:star.lat,
        linked_reading_ids:related.filter(r => r.hip === star.hip).map(r => r.id).join(" ")});
    }
    return points;
  }

  function orbitRows(selected, frame) {
    const rows=[];
    for (const [key,model] of Object.entries(data.orbits.models)) {
      function row(p,jd,series) {
        const [ex,ey,mx,my,gx,gy]=p;
        const dx=frame==="earth"?ex:0, dy=frame==="earth"?ey:0;
        return {series,model:key,frame,jd_ut:jd,guide:model.guide,units:"mean annual radius",
          earth_x:ex-dx,earth_y:ey-dy,mars_x:mx-dx,mars_y:my-dy,guide_x:gx-dx,guide_y:gy-dy,
          sightline_longitude_deg:(Math.atan2(my-ey,mx-ex)*180/Math.PI+360)%360};
      }
      model.trail.forEach((p,i)=>rows.push(row(p,data.orbits.trail_jd[i],"orbital trail")));
      rows.push({...row(model.epochs[selected.id], selected.jd_ut,"orbital sight line"),
        id:selected.id,source_url:data.pages[selected.page],time_basis:selected.time_basis});
    }
    return rows;
  }

  function drawOrbits(svg, width, top, cols, panelHeight, selected, frame) {
    const rows=orbitRows(selected,frame), panelWidth=width/cols;
    text(svg,12,top+21,"Orbital geometry · "+dateLabel(selected.date),{"font-size":15,"font-weight":600});
    text(svg,12,top+41,"Blue Earth · rust Mars · gold Sun or epicycle center");
    Object.entries(data.orbits.models).forEach(([key,model],i)=>{
      const left=(i%cols)*panelWidth, y0=top+53+Math.floor(i/cols)*panelHeight;
      const cx=left+panelWidth/2, cy=y0+panelHeight/2;
      const scale=Math.min(panelWidth-24,panelHeight-50)/5.5;
      const x=v=>cx+v*scale, y=v=>cy-v*scale;
      const points=rows.filter(p=>p.model===key), snapshot=points.pop();
      text(svg,cx,y0+13,model.name,{"text-anchor":"middle","font-weight":600});
      for (const [body,color,label] of [["guide","#ac751d",model.guide],["earth",blue,"Earth"],["mars",mars,"Mars"]]) {
        shape("polyline",{fill:"none",stroke:color,"stroke-width":1.2,
          points:points.map(p=>[x(p[body+"_x"]),y(p[body+"_y"])].join(",")).join(" ")},svg);
        dot(svg,x(snapshot[body+"_x"]),y(snapshot[body+"_y"]),4,{fill:color},label);
      }
      shape("line",{x1:x(snapshot.earth_x),y1:y(snapshot.earth_y),x2:x(snapshot.mars_x),y2:y(snapshot.mars_y),
        stroke:ink,"stroke-width":2,"data-sightline":key},svg);
      const scaleY=y0+panelHeight-29;
      shape("path",{d:`M${left+10},${scaleY-3}v6m0,-3h${scale}m0,-3v6`,stroke:ink,fill:"none"},svg);
      text(svg,left+15+scale,scaleY+4,"1 radius",{"font-size":10});
      text(svg,cx,y0+panelHeight-8,"Sight line "+snapshot.sightline_longitude_deg.toFixed(3)+"°",
        {"text-anchor":"middle"});
    });
  }

  function sky(chart, selected, overlay, frame) {
    const rows = skyRows(selected, overlay);
    const width = Math.max(300, chart.clientWidth || 800), split = width >= 710;
    const height = split ? 308 : 495, cols=width>=760?4:2;
    const panelHeight=Math.min(255,width/cols+25);
    const total=height+(frame==="off"?0:58+Math.ceil(4/cols)*panelHeight);
    const title = "Mars against the stars · " + dateLabel(selected.date) + ", 1595";
    const svg = canvas(chart, total, title,
      "The enlarged path and wider reference field have separate angular scales. East is left.",
      {view:"sky", id:selected.id, date:selected.date, overlay, frame, coordinate_units:"degrees",orbital_units:"mean annual radius"});
    const end = split ? Math.floor(width*.56) : width;
    const close = axes(svg, [47,49,end-19,split ? 256 : 204], [38,59], [-2.4,2.2], {
      reverse:true, xlabel:"Ecliptic longitude (°) · east to the left", ylabel:"Latitude (°)",
      xtick:v=>v.toFixed(0), ytick:v=>v.toFixed(1)});
    text(svg, 47, 25, "Mars’s path", {"font-size":15,"font-weight":600});
    const left = split ? end+49 : 47, top = split ? 49 : 284;
    const wide = axes(svg, [left,top,width-22,height-52], [-22,104], [-24,40], {
      reverse:true, xlabel:"Ecliptic longitude (°) · east to the left", ylabel:"Latitude (°)",
      xtick:v=>((v+360)%360).toFixed(0), ytick:v=>v.toFixed(0)});
    text(svg, left, top-24, "Reference stars", {"font-size":15,"font-weight":600});
    const inField = lon => lon>180 ? lon-360 : lon;
    const path = rows.filter(p=>p.series === "Keplerian path");
    const place = rows.find(p=>p.series==="log" && p.id===selected.id);
    if (place.lat===null) {
      const x=close.x(place.lon);
      const marker=shape("path",{d:`M${x-5},38h10l-5,8z`,fill:mars},svg);
      shape("title",{},marker,"Recorded longitude only · "+place.printed);
    }
    const stars = rows.filter(p=>p.series==="reference star");
    for (const field of [close, wide]) {
      if (path.length)
        shape("polyline",{points:path.map(p=>field.x(p.lon)+","+field.y(p.lat)).join(" "),
          fill:"none",stroke:green,"stroke-width":2},svg);
      if (field===wide) {
        for (const s of stars) {
          const x=wide.x(inField(s.lon)), y=wide.y(s.lat), active=Boolean(s.linked_reading_ids);
          if (active && place.lat!==null)
            shape("line",{x1:x,y1:y,x2:wide.x(place.lon),y2:wide.y(place.lat),
              stroke:"#ad7a47","stroke-dasharray":"4 3"},svg);
          dot(svg,x,y,active?4:2.6,{fill:active?mars:"#57717d"},s.name+" · HIP "+s.hip);
          text(svg,x+(s.code==="Ari"?-5:5),y-4,s.code,{"text-anchor":s.code==="Ari"?"end":"start"});
        }
      }
      const plotted = rows.filter(p=>p.lat!==null && ["log","DE441","Keplerian at selection"].includes(p.series));
      // Draw the selected source position last so coincident symbols can still be inspected.
      plotted.sort((a,b)=>Number(a.id===selected.id && a.series==="log")-Number(b.id===selected.id && b.series==="log"));
      for (const p of plotted) {
        const active = p.id===selected.id, x=field.x(p.lon), y=field.y(p.lat);
        const label = (p.date || "")+" · "+(p.series==="log"?p.kind:p.series);
        if (p.series==="DE441" || p.series==="Keplerian at selection") {
          const n=active?5:2, color=p.series==="DE441"?blue:green;
          const mark=shape("path",{d:`M${x-n},${y}h${2*n}M${x},${y-n}v${2*n}`,
            stroke:color,"stroke-width":active?2.5:1.5},svg);
          shape("title",{},mark,label);
          mark.addEventListener("click",()=>pick(p.id));
        } else {
          const solid=p.kind.includes("stellar");
          dot(svg,x,y,active?5:3.2,{fill:solid?mars:"white",stroke:mars,"stroke-width":active?2.5:1.3},label,p.id);
          if (active) dot(svg,x,y,8,{fill:"none",stroke:mars,"pointer-events":"none"},label);
        }
      }
    }
    if (frame!=="off") drawOrbits(svg,width,height,cols,panelHeight,selected,frame);
    return svg;
  }
  function campaignRows(records, model, quantity) {
    const points=[];
    for (const r of records) {
      const base={id:r.id,date:r.date,source_url:r.url,reading:r.reading,role:r.role,
        timing:r.timing,epoch_basis:r.basis,clock:r.clock,printed_date:r.printed_date,
        calendar_label:r.calendar_label,meridian:r.meridian,jd_mid:r.jd_mid,
        repeat_id:r.repeat_id,exact_longitude_degrees:r.degrees};
      if (r.model) {
        const value=quantity==="longitude"?r.degrees:r.delta;
        points.push({...base,series:r.model,value:value!==""?fraction(value):null,
          sign_basis:r.sign,reference:r.reference,reference_id:r.reference_id});
        continue;
      }
      const longitude=fraction(r.degrees);
      if (quantity==="longitude") points.push({...base,series:"Log",value:longitude});
      if (model==="withheld") {
        const w=r.withheld;
        for (const series of ["printed","refitted","de441"]) {
          points.push({...base,series,epoch_basis:w.time_basis,jd_ut:w.jd_ut,weight:w.campaign_weight,
            value:Number(w[series+(quantity==="longitude"?"_longitude_deg":"_minus_log_arcmin")])});
        }
        continue;
      }
      if (model==="printed") continue;
      const delta=Number(r.delta[model]);
      const value=quantity==="longitude"?longitude+delta/60:delta;
      points.push({...base,series:model,value,delta_arcmin:delta});
      if (model==="de441" && r.timing==="window") {
        for (const key of ["start","end"]) {
          const limit=Number(r["de441_"+key]);
          points.push({...base,series:"Window "+key,epoch_jd_ut:r["jd_"+key],
            value:quantity==="longitude"?longitude+limit/60:limit,delta_arcmin:limit});
        }
      }
    }
    return points;
  }

  function campaign(chart, points, selected, settings) {
    const {model,quantity,title}=settings, diff=quantity==="difference";
    const svg=canvas(chart,290,title,"Individual study results at their Julian dates.",settings);
    const epoch = p => Date.parse(p.date+"T00:00:00Z")/86400000;
    const plotted=points.filter(p=>p.value!==null);
    if (!plotted.length) {
      text(svg,22,45,"No numerical points for this selection.");
      return svg;
    }
    const days=plotted.map(epoch), values=plotted.map(p=>p.value);
    const first=Math.min(...days), last=Math.max(...days);
    const low=Math.min(...values), high=Math.max(...values);
    const margin=Math.max((high-low)*.08, diff ? 0.2 : 0.03);
    const width=Math.max(300,chart.clientWidth || 800);
    const {x,y}=axes(svg,[57,24,width-30,237],[first-(first===last?1:0),last+(first===last?1:0)],
      [low-margin,high+margin],{xlabel:"Julian calendar date",ylabel:diff?"Difference (arcminutes)":"Longitude (degrees)",
        xtick:v=>dateLabel(new Date(Math.round(v)*86400000).toISOString().slice(0,10)),
        ytick:v=>v.toFixed(high-low<2?2:1)});
    if (diff && low-margin<0 && high+margin>0)
      shape("line",{x1:57,x2:width-30,y1:y(0),y2:y(0),stroke:"#617b80","stroke-dasharray":"4 3"},svg);
    const colors={Alphonsine:"#986019",Copernicus:"#185c89",Prutenic:"#755392"};
    const ordered=[...plotted.filter(p=>p.id!==selected?.id),...plotted.filter(p=>p.id===selected?.id)];
    for (const p of ordered) {
      const px=x(epoch(p)), py=y(p.value), active=p.id===selected?.id;
      const label=p.date+" · "+p.series+" · "+p.value.toFixed(3)+(diff?"′":"°");
      const radius=active?5:3.5;
      if (p.series.startsWith("Window ")) {
        const middle=points.find(m=>m.id===p.id && m.series==="de441");
        shape("line",{x1:px,x2:px,y1:y(middle.value),y2:py,stroke:blue},svg);
        shape("path",{d:`M${px-3},${py}h6`,stroke:blue},svg);
      } else if (model==="withheld" && p.series!=="Log") {
        const color={printed:"#956313",refitted:green,de441:blue}[p.series];
        const size=active?5:3.5;
        const d=p.series==="printed"?`M${px},${py-size}l${size},${size*2}h${-2*size}z`:
          p.series==="refitted"?`M${px},${py-size}l${size},${size}l${-size},${size}l${-size},${-size}z`:
          `M${px-size},${py}h${2*size}M${px},${py-size}v${2*size}`;
        const mark=shape("path",{d,fill:"none",stroke:color,"stroke-width":2,"data-record":p.id},svg);
        shape("title",{},mark,label);
        mark.addEventListener("click",()=>pick(p.id));
      } else if (p.series==="Log" || (diff && model!=="printed")) {
        const color=p.series==="Log"?mars:blue;
        dot(svg,px,py,radius,{fill:p.timing==="printed"?color:"white",stroke:color,
          "stroke-width":active?2.6:1.6},label,p.id);
      } else {
        const mark=shape("path",{d:`M${px-radius},${py}h${2*radius}M${px},${py-radius}v${2*radius}`,
          stroke:colors[p.series] || blue,"stroke-width":active?3:2,"data-record":p.id},svg);
        shape("title",{},mark,label);
        mark.addEventListener("click",()=>pick(p.id));
      }
      if (active && !p.series.startsWith("Window "))
        dot(svg,px,py,8,{fill:"none",stroke:ink,"stroke-width":1,"pointer-events":"none"},label);
    }
    return svg;
  }
  function parallax(chart,night,readings,selected,settings) {
    return drawMarsParallax({canvas,axes,dot,text,shape,fraction},chart,night,readings,selected,settings);
  }
  const sessions=(chart,p,settings)=>drawMarsSessions({canvas,shape,text},chart,p,settings);
  const diurnal=(chart,rows,selected,settings,clockLabel)=>
    drawMarsDiurnal({canvas,shape,text,dot},chart,rows,selected,settings,clockLabel);
  const overview=(chart,rows,r,settings,order)=>drawMarsOverview({canvas,shape,text,pick},chart,rows,r,settings,order);
  const worksheet=(chart,w)=>drawMarsWorksheet({canvas,text,shape},chart,w);
  return {sky,skyRows,orbitRows,campaign,campaignRows,parallax,sessions,diurnal,overview,worksheet};
}

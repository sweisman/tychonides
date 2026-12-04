"use strict";

// Compare directions on the unit sphere. The tangential x axis points away from the star.
const marsDiurnal = (() => {
  const rad=Math.PI/180, arcsec=3600/rad;
  const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const vector=([ra,dec])=>[Math.cos(dec*rad)*Math.cos(ra*rad),Math.cos(dec*rad)*Math.sin(ra*rad),Math.sin(dec*rad)];
  const angle=(a,b)=>arcsec*Math.atan2(Math.hypot(...cross(a,b)),dot(a,b));
  const epoch=(r,clock)=>clock?r.clock_adjusted:r;
  function reading(row,first,{clock,air}) {
    const current=epoch(row,clock), start=epoch(first,clock);
    if (!current) return null;
    const {geometry}=current, frame=geometry.frames[air], ref=start?.geometry.frames[air];
    const center=vector(frame.center), star=vector(frame.star), separation=angle(center,star);
    const normal=cross(star,center), across=normal.map(v=>v/Math.hypot(...normal)), away=cross(across,center);
    const result={geometry,frame,separation,chord:null,transverse:null};
    if (start) {
      const chord=geometry.observer.map((v,i)=>v-start.geometry.observer[i]);
      result.chord=Math.hypot(...chord);
      result.transverse=Math.hypot(...cross(chord,vector(geometry.frames.none.center)));
    }
    for (const key of ["historical","modern"]) {
      const site=vector(frame[key]), total=angle(center,site);
      const x=dot(site,away), y=dot(site,across), norm=Math.hypot(x,y);
      const change=angle(star,site)-separation;
      const firstChange=ref?angle(vector(ref.star),vector(ref[key]))-angle(vector(ref.center),vector(ref.star)):null;
      result[key]={total,along:norm?total*x/norm:0,across:norm?total*y/norm:0,change,
        sinceFirst:ref?change-firstChange:null};
    }
    return result;
  }
  return {epoch,reading};
})();

function marsDiurnalRow(row,first,settings) {
  const g=marsDiurnal.reading(row,first,settings), epoch=marsDiurnal.epoch(row,settings.clock);
  const output={id:row.id,night:row.night,date:row.date,star:row.star,hip:row.hip,printed_clock:row.clock,
    reading:row.reading,observed_exact_arcsec:row.observed_exact_arcsec,printed_jd_ut:row.jd_ut,
    clock_basis:settings.clock?"altitude-adjusted":"printed",epoch_available:Boolean(epoch),jd_ut:epoch?.jd_ut,
    altitude_clock_refraction:settings.clock?marsAirModels.standard:null,
    air:settings.air,first_id:first.id,first_jd_ut:marsDiurnal.epoch(first,settings.clock)?.jd_ut,
    source:row.source,printed_page:row.page,source_url:row.url};
  if (!g) return output;
  const [x,y,z]=g.geometry.observer;
  Object.assign(output,{site_x_earth_radii:x,site_y_earth_radii:y,site_z_earth_radii:z,
    chord_earth_radii:g.chord,transverse_earth_radii:g.transverse,reference_separation_arcsec:g.separation});
  for (const [key,[ra,dec]] of Object.entries(g.frame)) {
    const prefix=key==="modern"?"de441":key;
    output[prefix+"_ra_deg"]=ra;output[prefix+"_dec_deg"]=dec;
    if (key==="historical" || key==="modern") {
      output[prefix+"_distance_earth_radii"]=g.geometry.radii[key];
      for (const [field,value] of Object.entries(g[key])) {
        const column=field==="sinceFirst"?"change_since_first":field;
        output[prefix+"_"+column+"_arcsec"]=value;
      }
    }
  }
  return output;
}

function drawMarsDiurnal({canvas,shape,text,dot},chart,rows,selected,settings,clockLabel) {
  const first=rows[0], g=marsDiurnal.reading(selected,first,settings);
  const width=Math.max(300,chart.clientWidth || 800), stacked=width<680;
  const left=stacked?width:Math.round(width*.44), right=stacked?width:width-left;
  const sx=stacked?0:left, sy=stacked?261:0;
  const svg=canvas(chart,sy+344,"Uraniborg and the direction of Mars",
    "The chord joins the first and selected sites. The sky axes show the modeled shift away from the star and perpendicular to it.",
    {view:"diurnal",id:selected.id,first_id:first.id,night:selected.night,hip:selected.hip,air:settings.air,clock:settings.clock?"altitude-adjusted":"printed"});
  const ink="#253c4c", muted="#516a73", pale="#cbdbdb", green="#276b4c", rust="#9b421f", blue="#185c89";
  const line=(x1,y1,x2,y2,stroke,attrs={})=>shape("line",{x1,y1,x2,y2,stroke,...attrs},svg);
  const centerText=(x,y,label,attrs={})=>text(svg,x,y,label,{"text-anchor":"middle",...attrs});
  const ex=left/2, ey=121, radius=83;
  text(svg,12,21,"Uraniborg on a rotating Earth",{"font-size":15,"font-weight":600});
  shape("circle",{cx:ex,cy:ey,r:radius,fill:"#eef4f3",stroke:muted},svg);
  const u=first.geometry.observer;
  shape("circle",{cx:ex,cy:ey,r:radius*Math.hypot(u[0],u[1]),fill:"none",stroke:muted,"stroke-dasharray":"3 3"},svg);
  dot(svg,ex,ey,2,{fill:ink},"North Pole");
  centerText(ex,ey+15,"N");
  const coords=r=>{
    const pos=marsDiurnal.epoch(r,settings.clock)?.geometry.observer;
    return pos?[ex+radius*pos[0],ey-radius*pos[1]]:null;
  };
  const a=coords(first), b=coords(selected);
  if (a && b) line(...a,...b,green,{"stroke-width":2});
  for (const r of [...rows.filter(r=>r!==selected),selected]) {
    const p=coords(r);
    if (!p) continue;
    dot(svg,...p,r===selected?5:r===first?4.5:3,r===first && r!==selected?
      {fill:"white",stroke:green,"stroke-width":2}:{fill:r===selected?rust:muted,stroke:"white"},
      r.star+" · "+clockLabel(marsDiurnal.epoch(r,settings.clock).hours),r.id);
  }
  centerText(ex,225,g?.chord!=null?"First to selected · "+g.chord.toFixed(3)+" Earth radii":"Baseline unavailable for this clock");
  centerText(ex,243,"North polar view · dashed circle at site latitude",{fill:muted});
  centerText(ex,259,"Open ring · first reading     Rust dot · selected",{fill:muted});
  const selectedTime=marsDiurnal.epoch(selected,settings.clock);
  if (selectedTime) centerText(ex,38,clockLabel(selectedTime.hours)+" · "+(settings.clock?"altitude-adjusted time":"printed time"),{fill:muted});
  if (!stacked) line(left,12,left,328,pale);
  text(svg,sx+12,sy+21,"Mars relative to "+selected.star,{"font-size":15,"font-weight":600});
  if (!g) {
    text(svg,sx+12,sy+54,"No altitude-based time for this reading.");
    text(svg,sx+12,sy+75,"Select the printed clock to see both sight lines.");
    return svg;
  }
  // A wide great-circle ruler establishes the angular scale of the enlarged tangent plane.
  const start=sx+32,end=sx+right-32,mid=sx+right/2;
  line(start,sy+56,end,sy+56,muted);
  centerText(start,sy+60,"✦",{fill:green,"font-size":16});
  dot(svg,end,sy+56,3,{fill:ink},"Mars at zero parallax");
  text(svg,start,sy+77,"Star");
  text(svg,end,sy+77,"Mars",{"text-anchor":"end"});
  centerText(mid,sy+49,(g.separation/3600).toFixed(3)+"°");
  const px=Math.min((right-58)/2,84)/330, ox=mid, oy=sy+182;
  const zoom=px*g.separation/(end-start);
  centerText(mid,sy+99,"Displacement · "+zoom.toFixed(1)+"× the ruler’s angular scale",{fill:muted});
  line(start,oy,end,oy,pale);line(ox,sy+106,ox,sy+256,pale);
  const marks=[["historical",rust,"Tycho distance"],["modern",blue,"DE441 distance"]];
  for (const [key,color,label] of marks) {
    const m=g[key], x=ox+px*m.along, y=oy-px*m.across;
    line(x,y,x,oy,color,{"stroke-dasharray":"3 2"});
    line(ox,oy,x,y,color,{"stroke-width":2});
    dot(svg,x,y,key==="historical"?4.5:3,{fill:key==="historical"?"white":color,stroke:color,"stroke-width":1.5},
      label+" · "+m.total.toFixed(2)+"″");
  }
  dot(svg,ox,oy,2,{fill:ink},"Zero-parallax direction");
  text(svg,start,sy+270,"← toward star");text(svg,end,sy+270,"away from star →",{"text-anchor":"end"});
  line(start,sy+288,start+100*px,sy+288,ink,{"stroke-width":2});
  text(svg,start+100*px+5,sy+292,"100″");
  text(svg,end,sy+292,"Origin · zero parallax",{"text-anchor":"end",fill:muted});
  for (const [i,[key,color,label]] of marks.entries()) {
    const m=g[key];
    text(svg,sx+12,sy+314+i*18,label+" · "+m.total.toFixed(1)+"″ total · "+(m.along>=0?"+":"")+m.along.toFixed(1)+"″ along",{fill:color});
  }
  return svg;
}

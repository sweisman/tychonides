"use strict";
const studyTitles = {
  "later-comets": "The comets of 1580, 1585, and 1590",
  "longomontanus-stars": "Longomontanus’s 778 stars",
  "mars-opposition-reductions": "From a measured star distance to an opposition of Mars",
  "mars-1600": "Mars at the opposition of 1600",
  "mars-withheld": "Predicting Mars with one opposition withheld",
  "mars-scale-geometry": "What in the theory of Mars depends on the size of the system?",
  "distance-scale": "The distance of the Sun and the planets in Tycho and Longomontanus",
  "ursus": "What can be calculated from Ursus’s Fundamentum Astronomicum?",
  "venus-nightly-1590": "From the observing nights to Tycho’s Venus recap",
  "venus-four-nights-1590": "Four more nights in Tycho’s Venus parallax experiment",
  "venus-stellar-calibration-1590": "The fixed-star checks during Tycho’s Venus experiment",
  "venus-triangles-1595": "Two triangles for the parallax of Venus in 1595",
  "mercury-venus-parallax": "Mercury and Venus parallax",
  "planetary-parallax-comparisons": "Planetary parallax and refraction comparisons",
  "venus-station-1595": "When did Venus turn eastward in March 1595?",
  "venus-elongation-1595": "How close did Tycho come to the greatest western elongation of Venus in 1595?",
  "venus-copenhagen-1610": "Venus, refraction, and the solar perigee at Copenhagen",
  "venus-two-stars-1610": "Where did the two stars put Venus on December 12, 1610?",
  "longomontanus-planets": "Longomontanus’s theories of Saturn, Jupiter, Venus, and Mercury",
  "saturn-appearances": "When did Saturn’s handles disappear?",
  "riccioli-lunar-rates": "The Moon’s daily motion from two eclipses",
  "lunar-inequalities": "The Moon’s variation in Tycho’s calculations and observations",
  "lunar-predictions": "The Moon in the printed predictions",
  "lunar-diameter": "The Moon’s apparent diameter in Tycho’s logs",
  "semidiameters": "The Sun’s size and the Earth’s shadow in Tycho’s tables",
  "maestlin-eclipse": "The two horizons in Mästlin’s eclipse of July 7, 1590",
  "eclipse-contact-times": "How solar parallax changes the duration of a lunar eclipse",
  "star-distances": "Distances between fixed stars",
  "riccioli-star-distances": "Riccioli’s distances between the fixed stars",
  "precession": "How Tycho obtained 51 arcseconds a year",
  "comet-1577": "The comet of 1577 and its distances from the stars",
  "longomontanus-comets": "Longomontanus’s comets of 1607 and 1618",
  "azimuth-clocks": "Tycho’s azimuth circles and observing clocks",
  "refraction-solstice": "The solar refraction experiment of June 1589",
  "refraction-tables": "Historical refraction tables against modern refraction",
  "ecliptic-coordinate-tables": "The ecliptic coordinate tables of Tycho and Longomontanus",
  "geographical-places": "Copenhagen and the 184 places in the Astronomia Danica"
};
const pages = [
  {
    "slug": "tracks",
    "group": "Comets",
    "title": "Which positions describe a constructed path?",
    "intro": "The observers in 1585 gave midnight places and separate reductions at particular hours. A sequence of calculated points can look more uniform than the underlying sightings. Switch to the 1580 globe to inspect a correction to its stellar epoch.",
    "studies": [
      "later-comets"
    ],
    "files": [
      0
    ]
  },
  {
    "slug": "catalog",
    "group": "Stars",
    "title": "How far did Longomontanus shift Tycho’s stars?",
    "intro": "The new catalog carries a change in the Sun’s longitude into the places of stars. Select a bar to inspect matching entries. A missing or unresolved longitude leaves the difference open.",
    "studies": [
      "longomontanus-stars"
    ],
    "files": [
      4,
      5
    ]
  },
  {
    "slug": "opposition",
    "group": "Mars",
    "title": "How did a reading become an opposition?",
    "intro": "Choose a campaign. Each mark represents a longitude predicted at the hour of a reduction left out of the fit. Follow the same identifier into a worksheet or alternative dating when a direct match exists.",
    "studies": [
      "mars-opposition-reductions",
      "mars-1600",
      "mars-withheld",
      "mars-scale-geometry"
    ],
    "files": [
      6,
      7,
      8,
      9,
      12,
      15,
      16,
      17,
      131
    ]
  },
  {
    "slug": "wheel",
    "group": "Mars",
    "title": "How often does the wheel return to opposition?",
    "intro": "Ursus puts a 156-tooth wheel and a 73-tooth wheel on a carrier making one circuit in 365.2425 days. The starting direction and sizes here are illustrative. A date and distance cannot be inferred from the tooth counts.",
    "studies": [
      "ursus"
    ],
    "files": [
      22
    ]
  },
  {
    "slug": "rings",
    "group": "Venus",
    "title": "Which settings entered the March 1590 summary?",
    "intro": "The instrument settings changed during the campaign. Compare the nightly alternatives with the adopted change and the fixed-star checks on the same March calendar.",
    "studies": [
      "venus-nightly-1590",
      "venus-four-nights-1590",
      "venus-stellar-calibration-1590"
    ],
    "files": [
      26,
      27,
      29,
      30,
      32
    ]
  },
  {
    "slug": "triangles",
    "group": "Planetary distances",
    "title": "How does distance change the correction?",
    "intro": "Begin with the two triangles of February 1595. Compare the distances and corrections adopted for different planets, then see each distance as a proportion of the Sun’s. The plots use angular units except the first distance calculation and the last step.",
    "studies": [
      "venus-triangles-1595",
      "mercury-venus-parallax",
      "planetary-parallax-comparisons",
      "distance-scale"
    ],
    "files": [
      34,
      40,
      41,
      42,
      132,
      133
    ]
  },
  {
    "slug": "station",
    "group": "Venus",
    "title": "Did the observations bracket the turn?",
    "intro": "The longitude of Venus reverses direction in March 1595. Its angular distance from the Sun continues to grow. Different reference stars and repeated reductions can give several places for the same date.",
    "studies": [
      "venus-station-1595",
      "venus-elongation-1595"
    ],
    "files": [
      48,
      49,
      50,
      53
    ]
  },
  {
    "slug": "sextant",
    "group": "Venus",
    "title": "Where did the two stars place Venus?",
    "intro": "On December 12, 1610, Longomontanus used a sextant at Copenhagen. Compare the Sun–Venus angle near 14:20 with a separate construction from Altair and Markab at 16:40.",
    "studies": [
      "venus-copenhagen-1610",
      "venus-two-stars-1610"
    ],
    "files": [
      55,
      59,
      60
    ]
  },
  {
    "slug": "planets",
    "group": "Planetary tables",
    "title": "Which planets share an observing date?",
    "intro": "Compare Longomontanus’s tabular places with the corresponding coordinate from each observing log. The same Julian date can include different hours. Some calculations use a nominal noon.",
    "studies": [
      "longomontanus-planets"
    ],
    "files": [
      61
    ]
  },
  {
    "slug": "saturn",
    "group": "Saturn",
    "title": "When did Saturn appear round?",
    "intro": "Huygens predicted that the handles would disappear in July or August 1671. Inspect the exact dates and the full list of descriptions. A blank stretch of the timeline supplies no observation.",
    "studies": [
      "saturn-appearances"
    ],
    "files": [
      70
    ]
  },
  {
    "slug": "rates",
    "group": "Moon",
    "title": "How much motion fits between two eclipses?",
    "intro": "Riccioli combines complete revolutions with the remaining angle. Trace the calculation in sixtieths and compare it with the printed places.",
    "studies": [
      "riccioli-lunar-rates"
    ],
    "files": [
      71,
      72
    ]
  },
  {
    "slug": "moon",
    "group": "Moon",
    "title": "How did the predictions change with lunar phase?",
    "intro": "The ten timed places of December 1594 allow two printed predictions to be compared at the same hour. The wider sample has its own selection and timing limits.",
    "studies": [
      "lunar-inequalities",
      "lunar-predictions"
    ],
    "files": [
      73,
      74,
      76
    ]
  },
  {
    "slug": "disk",
    "group": "Moon",
    "title": "Which part of the Moon was measured?",
    "intro": "A distance between the horns projected onto the declination axis can differ from a diameter across the center. Keep both kinds of sight distinct from the sizes used in eclipse tables.",
    "studies": [
      "lunar-diameter",
      "semidiameters"
    ],
    "files": [
      79,
      88
    ]
  },
  {
    "slug": "horizon",
    "group": "Eclipses",
    "title": "What stood above Mästlin’s two horizons?",
    "intro": "At Tübingen on July 7, 1590 Julian, Mästlin compared the height of the partly eclipsed Moon at sunrise with that of the Sun at moonset. The two directions can have different skylines.",
    "studies": [
      "maestlin-eclipse",
      "eclipse-contact-times"
    ],
    "files": [
      91,
      92
    ]
  },
  {
    "slug": "network",
    "group": "Stars",
    "title": "Which pairs joined the star grid?",
    "intro": "Each edge joins two catalog identities. Select a star to see its measured neighbors and any paired reports in Riccioli. A copied measure gives no new independent constraint.",
    "studies": [
      "star-distances",
      "riccioli-star-distances",
      "precession"
    ],
    "files": [
      103,
      105,
      106
    ]
  },
  {
    "slug": "motion",
    "group": "Comets",
    "title": "How much of the change came from the comet?",
    "intro": "On November 23, 1577 Tycho followed the comet with a sextant for just over three hours. Longomontanus later used two sites in 1607 and two times in 1618.",
    "studies": [
      "comet-1577",
      "longomontanus-comets"
    ],
    "files": [
      0,
      111
    ]
  },
  {
    "slug": "air",
    "group": "Instruments",
    "title": "How did altitude affect the correction?",
    "intro": "Tycho compared the low winter Sun with the pole from stars. A summer experiment tested similar low altitudes. Choose a height range to compare azimuth crossings, reconstructed values and refraction tables.",
    "studies": [
      "azimuth-clocks",
      "refraction-solstice",
      "refraction-tables"
    ],
    "files": [
      112,
      118,
      121
    ]
  },
  {
    "slug": "tables",
    "group": "Tables",
    "title": "How did astronomers turn an angle into a position or a time?",
    "intro": "Select a coordinate table and a row to follow the calculation. The separate place map compares meridians and their printed offsets from Copenhagen.",
    "studies": [
      "ecliptic-coordinate-tables",
      "geographical-places"
    ],
    "files": [
      129,
      130
    ]
  }
];
const files = {
  "0": "figures/later-comets.csv",
  "4": "../examples/stellar-catalog-identifications.csv",
  "5": "../examples/stellar-catalog-places.csv",
  "6": "figures/mars-opposition-reductions.csv",
  "9": "../examples/mars-opposition-reduction-inputs.csv",
  "12": "figures/mars-1600.csv",
  "17": "figures/mars-withheld-predictions.csv",
  "22": "figures/ursus-oppositions.csv",
  "26": "figures/venus-1590-method-changes.csv",
  "27": "figures/venus-1590-recap-audit.csv",
  "29": "figures/venus-1590-late-crossings.csv",
  "32": "figures/venus-1590-stellar-calibration.csv",
  "34": "figures/venus-1595-triangles.csv",
  "40": "figures/parallax-examples.csv",
  "41": "figures/parallax-mercury.csv",
  "42": "figures/parallax-outer-planets.csv",
  "49": "figures/venus-1595-campaign-model.csv",
  "50": "figures/venus-1595-campaign-reductions.csv",
  "53": "figures/venus-1595-campaign-places.csv",
  "55": "figures/venus-1610-refraction.csv",
  "59": "figures/venus-1610-two-stars-solutions.csv",
  "60": "figures/venus-1610-two-stars-stars.csv",
  "61": "figures/four-planets.csv",
  "70": "../examples/saturn-appearances.csv",
  "71": "figures/riccioli-lunar-rates.csv",
  "72": "../examples/riccioli-lunar-rates-inputs.csv",
  "73": "../examples/lunar-inequalities-ephemeris.csv",
  "74": "../examples/lunar-inequalities-places.csv",
  "76": "figures/lunar-predictions.csv",
  "79": "figures/lunar-diameter.csv",
  "88": "figures/semidiameters-table.csv",
  "91": "../examples/maestlin-eclipse-ephemeris.csv",
  "92": "figures/eclipse-contact-observations.csv",
  "103": "../examples/star-distances-readings.csv",
  "105": "../examples/riccioli-star-distances.csv",
  "106": "figures/precession-places.csv",
  "111": "../examples/comet-1577-distances.csv",
  "112": "figures/solar-venus-azimuth-crossings.csv",
  "118": "figures/refraction-solstice-log.csv",
  "121": "figures/refraction-tables-comparison.csv",
  "129": "../examples/ecliptic-coordinate-cells.csv",
  "130": "figures/geographical-places.csv",
  "131": "figures/mars-scale-geometry-rows.csv",
  "132": "figures/distance-scale-planets.csv",
  "133": "figures/distance-scale-solar.csv",
  "30": "../examples/venus-1590-late-crossings.csv",
  "48": "figures/venus-1595-campaign-fits.csv",
  "7": "figures/mars-opposition-stellar-steps.csv",
  "8": "../examples/mars-opposition-reduction-epochs.csv",
  "15": "figures/mars-withheld-exclusions.csv",
  "16": "figures/mars-withheld-folds.csv"
};

const el=id=>document.getElementById(id);
const canvas=el("canvas"), controls=el("switches"), subject=el("subject");
const cache={},state={},colors=["#006476","#ad421d","#6b4290","#3b7335","#784314","#3c5cb0"];
const shapes=["●","◆","▲","■","✚","✖"];
let current=0, request=0,timer;
function parseCSV(text){
  const result=[];let fields=[],s="",inside=false,headers;
  for(let i=0;i<=text.length;i++){
    const ch=text[i]??"\n";
    if(ch==='"'){
      if(inside&&text[i+1]==='"'){s+='"';i++}
      else inside=!inside;
    }else if(!inside&&(ch===","||ch==="\n")){
      fields.push(s);s="";
      if(ch==="\n"){
        if(!headers)headers=fields;
        else if(fields.length>1){
          if(fields.length!==headers.length)throw Error("Inconsistent column count");
          result.push(Object.fromEntries(headers.map((k,j)=>[k,fields[j]])));
        }
        fields=[];
      }
    }else if(ch!=="\r")s+=ch;
  }
  if(inside||!result.length)throw Error("Invalid source table");
  return result;
}
function num(x){
  if(typeof x==="number")return x;
  if(!x)return NaN;
  const [a,b=1]=x.split("/");
  return Number(a)/Number(b);
}
const fmt=(n,p=2)=>Number.isFinite(n)?String(+n.toFixed(p)):"—";
const neat=s=>s.replaceAll("_"," ");
const unique=a=>Array.from(new Set(a));
const range=n=>Array.from({length:n},(_,i)=>i);
const data=i=>cache[i];
const yearDay=s=>{const [,m,d]=s.split("-").map(Number);return [0,31,59,90,120,151,181,212,243,273,304,334][m-1]+d};
const esc=t=>String(t??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
function add(node,tag,text,cls){
  const e=document.createElement(tag);if(text!=null)e.textContent=text;
  if(cls)e.className=cls;
  node.append(e);return e;
}
function link(node,name,href){
  const a=add(node,"a",name);a.href=href;return a;
}
const note=s=>add(canvas,"p",s,"note");
const metric=s=>add(canvas,"p",s,"metric");
const heading=s=>add(canvas,"h3",s);
function choose(label,values,initial){
  const select=add(add(controls,"label",label),"select");
  for(const v of values)add(select,"option",neat(String(v))).value=v;
  const chosen=values.find(v=>v===state[label])??initial??values[0];
  select.value=chosen;
  select.onchange=()=>{state[label]=values[select.selectedIndex];render()};
  return chosen;
}
function action(parent,label,call){
  const button=add(parent,"button",label);
  button.onclick=call;return button;
}
function frame(label,body,h=260){
  const div=add(canvas,"div",null,"scroll");
  div.tabIndex=0;
  div.innerHTML='<svg role="img" aria-label="'+esc(label)+'" viewBox="0 0 880 '+h+'">'+body+'</svg>';
  return div;
}
const label=(x,y,t,a="middle",rest="")=>'<text x="'+x+'" y="'+y+'" text-anchor="'+a+'" '+rest+'>'+esc(t)+'</text>';
const line=(x,y,u,v,c="#ced9d6",extra="")=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" '+extra+'/>';
const dot=(x,y,r,col)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+col+'"/>';
const rect=(x,y,w,h,col,extra="")=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+col+'" '+extra+'/>';
const marker=(x,y,i)=>label(x,y+5,shapes[i%6],"middle",'fill="'+colors[i%6]+'" font-size="17"');
function table(title,rows,columns=null,open=false){
  if(!rows.length){note("No matching entries in this selection.");return}
  columns=columns??Object.keys(rows[0]);
  const block=add(canvas,"details");
  block.open=open;
  add(block,"summary",title+" ("+rows.length+")");
  const div=add(block,"div",null,"scroll");div.tabIndex=0;
  const tbl=add(div,"table");tbl.setAttribute("aria-label",title);
  const head=add(add(tbl,"thead"),"tr");
  for(const k of columns)add(head,"th",neat(k)).scope="col";
  const body=add(tbl,"tbody");
  for(const r of rows){
    const tr=add(body,"tr");
    for(const k of columns){
      const v=r[k],td=add(tr,"td");
      if(typeof v==="string"&&v.startsWith("assertion-"))
        link(td,v,"../resources/catalog/search.html?id="+encodeURIComponent(v));
      else if(k==="source_url"&&v.startsWith("https://"))link(td,"Witness",v);
      else td.textContent=v==null||v===""?"—":v;
    }
  }
  return body;
}
function point(x,y,series,name){return {x:num(x),y:num(y),series,name}}
function plot(title,points,xTitle,yTitle,opts={}){
  const valid=points.filter(p=>Number.isFinite(p.x)&&Number.isFinite(p.y));
  heading(title);
  if(!valid.length){note("No paired numerical values in this selection.");return}
  const series=unique(valid.map(p=>p.series));
  const legend=add(canvas,"div",null,"legend");
  series.forEach((s,i)=>{const t=add(legend,"span",shapes[i%6]+" "+s);t.style.color=colors[i%6]});
  const xs=valid.map(p=>p.x),ys=valid.map(p=>p.y);
  let [lo,hi]=opts.x??[Math.min(...xs),Math.max(...xs)];
  if(lo===hi){lo-=1;hi+=1}
  let [min,max]=opts.y??[Math.min(...ys),Math.max(...ys)];
  if(min===max){min-=1;max+=1}
  const X=x=>84+764*(x-lo)/(hi-lo),Y=y=>222-182*(y-min)/(max-min);
  let svg=label(16,19,yTitle,"start")+label(460,273,xTitle);
  for(const [a,b] of opts.bands??[])svg+=rect(X(a),30,X(b)-X(a),202,"#f4e5c4");
  if(opts.widths)svg+=rect(76,Y(opts.widths[1]),784,Y(opts.widths[0])-Y(opts.widths[1]),"#f4e5c4");
  for(const x of opts.marks??[])svg+=line(X(x),24,X(x),228,"#a44020",'stroke-dasharray="4 4"');
  for(let i=0;i<5;i++){
    const y=min+(max-min)*i/4;
    svg+=line(76,Y(y),860,Y(y))+label(68,Y(y)+4,fmt(y,3),"end");
  }
  if(min<0&&max>0)svg+=line(76,Y(0),860,Y(0),"#567375");
  for(let i=0;i<=5;i++){
    const x=lo+(hi-lo)*i/5;
    svg+=label(X(x),250,fmt(x,2));
  }
  valid.forEach((p,i)=>{
    const desc=p.name+" · "+p.series+" · "+fmt(p.x,5)+" / "+fmt(p.y,5);
    svg+='<g data-row="'+i+'"><title>'+esc(desc)+'</title>'+marker(X(p.x),Y(p.y),series.indexOf(p.series))+"</g>";
  });
  const div=frame(title,svg,288),out=add(canvas,"output");
  out.textContent="Select a symbol to inspect its values, or open the table.";
  const body=table(title+" · values",valid.map(p=>({entry:p.name,series:p.series,[xTitle]:fmt(p.x,6),[yTitle]:fmt(p.y,6)})));
  let selected;
  div.onclick=e=>{
    const g=e.target.closest("[data-row]");if(!g)return;
    const i=Number(g.dataset.row);
    if(selected)selected.forEach(n=>n.classList.remove("chosen","highlight"));
    selected=[g,body.children[i]];
    g.classList.add("chosen");body.children[i].classList.add("highlight");
    out.textContent=g.querySelector("title").textContent;
    body.children[i].parentElement.parentElement.parentElement.scrollTop=body.children[i].offsetTop-body.children[0].offsetTop;
    opts.select?.(valid[i]);
  };
}
function scrubber(values,draw,initial=0){
  let index=initial;
  const row=add(canvas,"div",null,"row"), slider=add(add(row,"label","Step through the sequence"),"input");
  slider.type="range";slider.min=0;slider.max=values.length-1;
  const pause=()=>{clearInterval(timer);play.textContent="Play"};
  function update(i){
    index=i;slider.value=i;slider.setAttribute("aria-valuetext",String(values[i]));draw(i);
    if(i===values.length-1)pause();
  }
  const play=action(row,"Play",()=>{
    if(play.textContent==="Pause"){pause();return}
    if(index===values.length-1)update(0);
    play.textContent="Pause";
    timer=setInterval(()=>update(index+1),matchMedia("(prefers-reduced-motion: reduce)").matches?1100:300);
  });
  slider.oninput=()=>{pause();update(Number(slider.value))};
  action(row,"Step back",()=>{pause();update(Math.max(0,index-1))});
  action(row,"Step forward",()=>{pause();update(Math.min(values.length-1,index+1))});
  update(index);
}

function tracks(){
 const year=choose("Apparition",["1585","1580","1590"]), rows=data(0).filter(r=>r.year===year);
 const origin=Math.floor(Math.min(...rows.map(r=>+r.jd_ut)));
 const points=rows.flatMap(r=>{
   const x=num(r.jd_ut)-origin;
   const p=point(x,r.longitude,r.series,r.julian_date);
   if(year!=="1580")return [p];
   p.series="Globe less 17′";
   return [p,point(x,p.y+17/60,"Before correction",r.julian_date)];
 });
 metric(unique(rows.map(r=>r.series)).map(name=>{
   const series=rows.filter(r=>r.series===name);
   return series.length+" "+name+" · "+unique(series.map(r=>r.julian_date)).length+" dates";
 }).join(" / "));
 plot("Longitude through the apparition",points,"Days from JD "+origin+" UT","Ecliptic longitude (°)");
 if(year==="1580")plot("The stellar epoch correction",rows.map(r=>point(r.longitude,(+r.longitude+17/60),"Original globe",r.julian_date)),"Corrected (°)","Original (°)");
 note("Midnight closes the named date. The 1590 series uses a common hour. Each orbit used evidence from the corresponding apparition.");
 table("Dates and reference orbits",rows,["julian_date","series","jd_ut","longitude","latitude","sky_separation_arcmin","longitude_id"]);
}
function catalog(){
 const byContext=new Map(data(5).map(r=>[r.context,r]));
 const list=data(4).map(r=>{
   const t=byContext.get(r.brahe_context),l=byContext.get(r.longomontanus_context);
   let change=(num(l.lon)-num(t?.lon))*60;
   if(change>10800)change-=21600;if(change< -10800)change+=21600;
   return {star:r.constellation+" "+r.ordinal,paired:r.brahe_context?"yes":"no",Tycho:t?.lon_expression,Longomontanus:l.lon_expression,
     change_arcmin:fmt(change,5),Tycho_id:t?.lon_id,Longomontanus_id:l.lon_id};
 });
 const bins=[["Below −1½′",x=>x< -1.5],["−1½′",x=>x===-1.5],["Between",x=>x> -1.5&&x< -1],["−1′",x=>x===-1],["Above −1′",x=>x> -1],["Unavailable",x=>!Number.isFinite(x)]];
 const box=add(canvas,"div",null,"row");
 const target=add(canvas,"div");
 const buttons=bins.map(([s,fn],i)=>{
   const subset=list.filter(x=>fn(num(x.change_arcmin)));
   const b=action(box,s+" · "+subset.length,()=>{
     buttons.forEach(btn=>btn.setAttribute("aria-pressed",String(b===btn)));
     target.replaceChildren();
     const t=table("Catalog pairs · "+s,subset,null,true);
     if(t)target.append(t.closest("details"));
   });
   b.style.borderBottom="6px solid "+colors[i];return b;
 });
 const div=frame("Count of longitude differences by interval",bins.map(([s,fn],i)=>{
   const n=list.filter(x=>fn(num(x.change_arcmin))).length,y=28+i*34;
   return '<g data-row="'+i+'">'+label(130,y,s,"end")+rect(145,y-15,Math.max(2,n*1.32),20,colors[i])+label(155+n*1.32,y,n,"start")+'</g>';
 }).join(""),225);
 target.before(div);
 div.onclick=e=>{const g=e.target.closest("[data-row]");if(g)buttons[+g.dataset.row].click()};
 buttons[3].click();
 note("Change is Longomontanus minus Tycho. Unavailable includes a star with no counterpart and pairs lacking a convertible longitude. The middle interval excludes both endpoints.");
 table("Unmatched entry",list.filter(r=>r.paired==="no"),null,true);
 table("Paired entries without two convertible longitudes",list.filter(r=>r.paired==="yes"&&r.change_arcmin==="—"));
}
function opposition(){
 const all=data(17),opp=choose("Opposition",unique(all.map(r=>r.opposition)));
 const rows=all.filter(r=>r.opposition===opp);
 const worksheets=new Set(data(9).map(r=>r.quantity_id));
 const labels=rows.map((r,i)=>(i+1)+" · "+r.selection_date+" · "+r.epoch_expression+" · "+r.longitude_expression+(worksheets.has(r.longitude_id)?" · worksheet":""));
 const selected=choose("Reduction",labels);
 const source=rows[labels.indexOf(selected)],match=[source];
 const base=Math.floor(+rows[0].jd_ut);
 plot("Withheld predictions",rows.flatMap((r,i)=>["printed","refitted","de441"].map(k=>({
   ...point(+r.jd_ut-base,r[k+"_minus_log_arcmin"],k==="de441"?"DE441":k,r.julian_date),index:i
 }))),"Days from JD "+base+" UT","Prediction minus log (′)",{
   marks:[+source.jd_ut-base],select:p=>{state.Reduction=labels[p.index];render()}
 });
 metric(source.julian_date+" · printed "+fmt(num(source.printed_minus_log_arcmin))+"′ · refitted "+fmt(num(source.refitted_minus_log_arcmin))+"′ · DE441 "+fmt(num(source.de441_minus_log_arcmin))+"′");
 table("Selected reading",match,["julian_date","printed_page","longitude_expression","role","epoch_expression","time_basis","longitude_id"],true);
 const scale=data(131).filter(r=>r.sample==="near the ten oppositions"&&r.longitude_id===source.longitude_id);
 if(scale.length){
   table("Parallax in longitude at this hour, by the size of the system",scale,["altitude_degrees","mars_distance_in_suns","parallax_in_longitude_tycho_arcsec","parallax_in_longitude_longomontanus_arcsec","parallax_in_longitude_modern_arcsec"],true);
   note("The theory gives the same place of Mars at any size of the system. The size enters through this parallax alone, with the Sun at 1,150 Earth radii for Tycho, 1,288 for Longomontanus and 23,455 in modern measure. For most reductions the catalog does not record whether a parallax was taken out. A longitude dated to an hour when Mars had set takes none.");
 }
 const linked=r=>match.some(m=>m.longitude_id===r);
 const inputs=data(9).filter(r=>linked(r.quantity_id));
 if(inputs.length)table("Same reading in a worksheet",inputs,null,true);
 else note("No direct worksheet input uses this longitude identifier. The following rows are linked at the campaign level only.");
 const cases=data(8).filter(r=>r.opposition===opp);
 const stellar=data(7).filter(r=>cases.some(c=>c.case===r.case));
 if(stellar.length){
   const name=stellar[0].case+" stellar reduction";
   const direct=inputs.some(r=>r.case===name);
   heading(name+(direct?" · same longitude":" · same campaign only"));
   table("Star distances and coordinates",data(9).filter(r=>r.case===name),["field","expression","unit","printed_page","quantity_id"],direct);
   table("From star distances to the place of Mars",stellar,null,direct);
 }
 table("Timing assumptions for this campaign",cases);
 table("Opposition reductions for the campaign",data(6).filter(r=>r.table_row===opp),null,true);
 table("Training and withheld selections",data(16).filter(r=>r.opposition===opp));
 const excluded=data(15).filter(r=>r.opposition===opp);
 if(excluded.length)table("Exclusions from the prediction sample",excluded,["selection_date","longitude_expression","reason","longitude_id"]);
 if(opp==="X"){
   const dates=data(12).filter(r=>linked(r.longitude_id));
   if(dates.length)table("Date evidence and alternatives for this reading",dates,["printed_date","calendar","calendar_evidence","julian_epoch_date","scenario","de441_minus_log_mid_arcmin","longitude_id"],true);
   else note("This reduction has no shared longitude identifier in the 1600 calendar study.");
   table("All 1600 calendar cases, including dates outside the withheld sample",data(12));
 }
 link(canvas,"Open the full opposition explorer","mars-explorer.html?view=oppositions&model=withheld&quantity=difference");
}
function wheel(){
 const directions=range(12).map(i=>i*30);
 const start=choose("Starting Sun (°)",directions);
 const pointer=choose("Starting Mars arm (°)",directions);
 const ratio=choose("Mars arm / solar arm",[1.1,1.25,1.5,2,2.5,3],1.5);
 const wrap=a=>(a%360+360)%360;
 const period=365.2425*156/73;
 const first=wrap(180+pointer-start)*period/360;
 const angle=(a,r)=>[r*Math.cos(a*Math.PI/180),-r*Math.sin(a*Math.PI/180)];
 const seq=range(121).map(i=>{
   const lag=i*3,carrier=wrap(start+lag*156/73),arm=wrap(pointer+lag*83/73);
   const [x,y]=angle(carrier,1),[u,v]=angle(arm,ratio);
   const sight=wrap(Math.atan2(-y-v,x+u)*180/Math.PI);
   return {days:fmt(i*period/120,3),carrier_deg:fmt(carrier,3),pointer_deg:fmt(arm,3),
     relative_turn_deg:lag,seen_from_earth_deg:fmt(sight,3),distance_in_solar_arms:fmt(Math.hypot(x+u,y+v),3)};
 });
 const panel=frame("Earth to Sun in blue, Sun to Mars in red, Earth to Mars dashed","",360);
 const out=add(canvas,"output");
 const trail=seq.map(r=>{
   const [x,y]=angle(+r.carrier_deg,42),[u,v]=angle(+r.pointer_deg,42*ratio);
   return (185+x+u)+","+(180+y+v);
 }).join(" ");
 scrubber(seq.map(r=>r.days+" days"),i=>{
   state.wheelStep=i;
   const r=seq[i],[dx,dy]=angle(+r.carrier_deg,42),x=185+dx,y=180+dy,[u,v]=angle(+r.pointer_deg,42*ratio);
   panel.querySelector("svg").innerHTML='<polyline points="'+trail+'" fill="none" stroke="#aec4c3" stroke-width="2"/>'+
     '<circle cx="185" cy="180" r="42" stroke="#9eb7ba" fill="none"/>'+
     line(185,180,x+u,y+v,"#49445e",'stroke-dasharray="4 4" stroke-width="2"')+
     line(185,180,x,y,colors[0],'stroke-width="4"')+line(x,y,x+u,y+v,colors[1],'stroke-width="4"')+
     dot(185,180,5,colors[0])+dot(x,y,7,"#be7906")+dot(x+u,y+v,4,colors[1])+
     label(393,63,"Earth to Sun    "+r.carrier_deg+"°","start")+
     label(393,103,"Sun to Mars    "+r.pointer_deg+"°","start")+
     label(393,143,"Earth to Mars    "+r.seen_from_earth_deg+"°","start")+
     label(393,204,"First opposition    day "+fmt(first),"start")+
     label(393,244,"Following opposition    day "+fmt(first+period),"start")+
     label(393,284,"Interval    "+fmt(period)+" days","start");
   out.textContent=r.days+" days · Mars from Earth "+r.seen_from_earth_deg+"° · distance "+r.distance_in_solar_arms+" solar arms";
 },state.wheelStep||0);
 note("The faint path follows Mars through one return to the same angle relative to the Sun. The blue carrier turns faster than the red arm. Opposition occurs with the arms pointing in opposite directions and Mars beyond Earth. A longer arm changes the sight line. A new starting angle can also move the first opposition. Each 360° of relative turn takes 365.2425 × 156/73 days.");
 table("One relative turn at the selected settings",seq);
 table("Observed campaign intervals and the gear period",data(22),["start_row","end_row","tabulated_interval_days","gear_interval_days","table_minus_gear_days"]);
}
function rings(){
 const phase=choose("Ring readings",["evening","meridian"]);
 const instrument=choose("Late meridian instrument",unique(data(29).map(r=>r.instruments)));
 const late=data(29).filter(r=>r.instruments===instrument);
 const opts={x:[1,31],marks:[16,17]};
 const arc=s=>s?s.split(":").reduce((sum,t)=>sum*60+Number(t),0):NaN;
 const readings=[...data(27),...data(30)].filter(r=>r.phase===phase);
 const paired=readings.flatMap(r=>{
   const recap=r.recap_ring_arcsec?num(r.recap_ring_arcsec):arc(r.recap_ring_declination);
   return (r.ring_declinations??r.declinations).split("|").map((value,i)=>
     point(r.day,arc(value)-recap,"Reading "+(i+1),"March "+r.day+" · "+value));
 });
 plot("Individual declinations relative to the recap",paired,"Day in March 1590","Nightly minus recap (″)",opts);
 note("Zero marks agreement with the recap. Reading numbers follow the order in the log. March 21 lacks an evening ring reading. March 27–30 supply evening recap values only.");
 plot("Evening minus meridian · ring change less altitude-derived change",[
 ...data(26).flatMap(r=>[point(r.day,r.recap_difference_of_changes_arcsec,"Recap","March "+r.day),point(r.day,r.nightly_difference_min_arcsec,"Nightly low","March "+r.day),point(r.day,r.nightly_difference_max_arcsec,"Nightly high","March "+r.day)]),
 ...late.map(r=>point(r.day,r.difference_of_changes_arcsec,instrument,"March "+r.day))],"Day in March 1590","Difference of changes (″)",opts);
 plot("Independent stellar checks",data(32).map(r=>point(r.day,r.ring_minus_meridian_mean_arcsec,"Ring minus meridian",r.star)),"Day in March 1590","Offset (″)",opts);
 note("Dashed lines mark the March 16–17 adjustments. Missing checks remain blank. No date supplies a complete stellar pair matching both Venus bearings.");
 table("Nightly inputs and recap choices",data(27));table("Later readings and evening recap",data(30));table("Later crossings",late);table("Stellar offsets",data(32));
}
function triangles(){
 const step=choose("Calculation",["Venus triangles","Adopted distances","Mercury","Outer planets","Sun’s distance"]);
 if(step==="Sun’s distance"){
  const rows=data(132);
  plot("Each distance as a proportion of the Sun’s",rows.flatMap(r=>[point(r.proportion,r.printed_radii,"Printed",r.case+" · "+r.author),point(r.proportion,r.recomputed_radii,"Proportion × Sun’s distance",r.case+" · "+r.author)]),"Distance in parts of the Sun’s distance","Distance (Earth radii)");
  note("Each author’s planetary distance is a proportion from the planet’s theory times one number for the Sun. The proportions come from the theories. The Sun’s distance comes from elsewhere: Tycho adopts 1,150 Earth radii, the log of 1582 takes 1,142 from Copernicus, and Longomontanus derives 1,288.");
  table("Printed and recomputed distances",rows,["case","author","printed_page","proportion","solar_distance_used","printed_radii","recomputed_radii","at_1150_radii","at_1288_radii"],true);
  table("The Sun’s distance by author",data(133),null,true);
  return;
 }
 if(step==="Venus triangles"){
  const rows=data(34),i=choose("Step",range(rows.length).map(i=>i+1));
  const r=rows[i-1];heading(r.calculation);
  metric((r.printed||"—")+" printed · "+r.calculated+" calculated · "+r.unit);
  if(i<=2){
   const degrees=i===1?10:num(rows[1].calculated);
   const angle=degrees*Math.PI/180,x=130+411*Math.cos(angle),y=196-411*Math.sin(angle);
   frame("First triangle, in Earth radii",line(130,196,686,196,colors[0])+line(130,196,x,y,colors[0])+line(x,y,686,196,colors[1])+label(130,217,"A")+label(x,y-10,"C")+label(686,217,"B")+label(332,130,"822")+label(413,218,"1,112")+label(706,144,"BC ≈ "+(i===1?"334.475":"343"))+label(361,182,fmt(degrees,5)+"°"),235);
   note("The first triangle gives BC² = 1,112² + 822² − 2 × 1,112 × 822 cos(BAC). Step 2 asks what angle would produce 343 Earth radii.");
  }else{
   const d=i===4?rows[0].calculated:i>=8?348:343;
   const explanation=[
    "tan(CBA) = sin(78°) / (343 − cos(78°)). The second diagram uses the printed distance.",
    "Use the same formula with BC from the first calculation as the new distance AB.",
    "Taking 12° as observed altitude gives arcsin(cos(12°) / 343).",
    "Subtract 360″ of refraction from 560″ of parallax.",
    "The February 5 additions of 160″ and 120″ combine to √(160² + 120²) arcseconds.",
    "March 7 supplies a separate case. At 3° observed altitude use arcsin(cos(3°) / 348).",
    "In March, 750″ of refraction exceeds 592″ of parallax."
   ];
   frame("Second triangle, schematic with Earth enlarged",
    line(135,177,754,177,colors[0])+line(135,177,164,40,colors[0])+line(164,40,754,177,colors[1])+
    label(135,204,"A · Earth’s center")+label(164,27,"C · observer")+label(754,204,"B · Venus")+
    label(441,204,"AB = "+d+" Earth radii")+label(85,100,"AC = 1")+label(688,165,"CBA"),225);
   note("The letters start again. The angle at Venus is exaggerated. "+explanation[i-3]);
  }
  table("Steps in the calculation",rows,null,true);
 }else if(step==="Adopted distances"){
  plot("Printed examples",data(40).flatMap(r=>[point(r.distance_earth_radii,r.printed_altitude_parallax_arcseconds,"Printed",r.example),point(r.distance_earth_radii,r.recomputed_arcseconds,"Recomputed",r.example)]),"Distance (Earth radii)","Altitude parallax (″)");
  table("Distances and altitudes",data(40),null,true);
 }else{
  const mercury=step==="Mercury",rows=data(mercury?41:42);
  plot("Correction after refraction",rows.flatMap(r=>["historical","modern"].map(k=>point(r.altitude_degrees,r[k+"_net_tycho_stellar_arcseconds"],k,mercury?"Mercury":r.planet+" · "+r.historical_distance_earth_radii+" Earth radii"))),"Altitude (°)","Parallax less stellar refraction (″)");
  table("Correction alternatives",rows,null,true);
 }
}
function station(){
 const x=r=>yearDay(r.julian_date)-yearDay("1595-03-07"),model=data(49);
 const start=yearDay("1595-04-03")-yearDay("1595-03-07"),end=yearDay("1595-05-21")-yearDay("1595-03-07");
 const last=x(model.at(-1)),axis={x:[0,last+5],bands:[[start,end],[last,last+5]]};
 const unwrap=r=>num(r.longitude_deg)+(num(r.longitude_deg)<180?360:0);
 const positions=model.map(r=>point(x(r),unwrap(r),"Model",r.julian_date)).concat(data(50).map(r=>point(x(r),unwrap(r),"Reduction",r.julian_date+" · "+r.case)));
 plot("The morning station",positions,"Days after March 7, 1595","Venus longitude through 360°",axis);
 plot("Elongation",model.map(r=>point(x(r),r.elongation_deg,"Model",r.julian_date)).concat(data(53).map(r=>point(x(r),r.elongation_deg,"From star sights",r.julian_date))),"Days after March 7, 1595","Sun–Venus angle (°)",axis);
 note("The upper axis continues past 360° through Aries. Shading marks the gap between numerical sights from April 3 to May 21 and the interval shown after the last sight on May 26. May 16 has a sight through clouds but no numerical place. The model grid also skips March 21 through April 2. The date of greatest elongation remains unresolved.");
 plot("March 7–20 · where does the movement reverse?",[
  ...positions.filter(p=>p.x<=13),...data(48).map(r=>point(num(r.julian_march_day)-7,r.longitude_deg,"Fitted station",r.case))
 ],"Days after March 7, 1595","Venus longitude (°)");
 note("Model and sight markers use the named date. The five fitted stations include fractions of a day and depend on which mornings and reductions enter the fit.");
 table("Choices behind the fitted station",data(48));
 table("March reductions",data(50));table("Later positions",data(53));
}
function sextant(){
 const lag=choose("Minutes from 14:20",unique(data(55).map(r=>+r.minutes_from_1420)),0);
 const rows=data(55).filter(r=>+r.minutes_from_1420===lag);
 const key=r=>r.catalog+" · "+r.star_refraction;
 const method=choose("Star grid and atmosphere",unique(data(59).map(key)));
 const stars=data(60).filter(r=>key(r)===method);
 const both=data(59).filter(r=>key(r)===method),low=both.find(r=>r.branch==="low");
 const earth=[130,215],sun=[130+155*Math.cos(2822/60*Math.PI/180),215-155*Math.sin(2822/60*Math.PI/180)];
 frame("Sextant angle and star distances, schematic",line(...earth,285,215,colors[0])+line(...earth,...sun,colors[0])+'<path d="M225 215 A95 95 0 0 0 194.77 145.5" stroke="#a44020" fill="none"/>'+label(169,91,"Venus")+label(304,220,"Sun")+label(266,169,"47°02′")+line(490,55,634,197,colors[0])+line(764,55,634,197,colors[0])+dot(634,197,6,colors[1])+label(490,43,"Altair")+label(764,43,"Markab")+label(518,152,fmt(+low.altair_distance_deg,4)+"°")+label(757,152,fmt(+low.markab_distance_deg,4)+"°")+label(634,228,"Low crossing at "+fmt(+low.altitude_deg)+"°"),258);
 note("Schematic angles. The observer reported Venus at 15½°. The printed latitude is 1°29′ north. Compare both possible crossings and the angular differences under each sign below.");
 table("14:20 series · predicted minus measured",rows,["rule","solar_airless_alt_deg","venus_airless_alt_deg","refraction_change_arcmin","calculated_minus_recorded_arcmin"],true);
 table("16:40 · intersections",both,["branch","lon_deg","lat_deg","altitude_deg","solar_minus_table_arcmin"],true);
 table("16:40 · latitude alternatives",stars,["star","airless_alt_deg","lift_arcmin","printed_north_minus_reading_arcmin","reversed_sign_minus_reading_arcmin","reading_id"],true);
}

function planets(){
 const q=choose("Coordinate",["longitude","latitude"]);
 const rows=data(61).filter(r=>r.quantity==="ecliptic_"+q);
 const dates=unique(rows.map(r=>r.julian_date)).sort(),names=["Saturn","Jupiter","Venus","Mercury"];
 const shared=dates.filter(d=>unique(rows.filter(r=>r.julian_date===d).map(r=>r.planet)).length>1);
 const shown=choose("Dates",["All","Shared dates"])==="All"?dates:shared;
 metric(shared.length+" of "+dates.length+" dates include multiple planets");
 if(!shown.length){note("This coordinate has no shared dates.");return}
 const date=choose("Date",shown,shared[0]??shown[0]);
 const w=700/shown.length;
 let svg="";
 names.forEach((name,i)=>{
   const y=24+36*i;
   svg+=label(124,y+19,name,"end");
   shown.forEach((d,j)=>{
    const n=rows.filter(r=>r.julian_date===d&&r.planet===name).length;
    svg+='<g data-row="'+j+'"><title>'+esc(d+" · "+name+" · "+n)+'</title>'+rect(140+j*w,y,Math.max(1,w-.6),26,n?colors[i]:"#e6efea")+(w>=18?label(140+(j+.5)*w,y+18,n||"","middle",'fill="white"'):"")+"</g>";
   });
 });
 const selected=shown.indexOf(date);
 svg+=rect(140+selected*w,18,w,146,"none",'stroke="#221e15" stroke-width="2" pointer-events="none"')+label(140,190,shown[0],"start")+label(840,190,shown.at(-1),"end");
 frame("Date columns in chronological order, planet rows",svg,205).onclick=e=>{
   const g=e.target.closest("[data-row]");if(!g)return;
   state.Date=shown[g.dataset.row];render();
 };
 note("A colored cell denotes at least one "+q+" comparison. Select a column to inspect the date. Dates are equally spaced.");
 table("Julian "+date,rows.filter(r=>r.julian_date===date),["planet","page","expression","time_basis","theory_minus_log_arcmin","modern_minus_log_arcmin","id"],true);
 table("All "+q+" comparisons",rows);
}
function saturn(){
 const records=data(70),dated=records.filter(r=>r.first_exact_date);
 const year=d=>{
   const y=+d.slice(0,4),leap=y%4===0;
   return y+(yearDay(d)-1+Number(leap&&d.slice(5,7)>"02"))/(leap?366:365);
 };
 const mode=choose("Scale",["All exact dates","Around 1671"]);
 const [a,b]=mode==="All exact dates"?[1613,1687]:[1670,1673];
 const x=t=>130+(t-a)/(b-a)*710;
 const rows=dated.filter(r=>year(r.first_exact_date)>=a&&year(r.first_exact_date)<b).sort((u,v)=>u.first_exact_date.localeCompare(v.first_exact_date));
 let svg=[1671,1672].map(y=>{
   const left=x(year(y+"-07-01")),right=x(year(y+"-09-01"));
   return rect(left,15,right-left,rows.length*21+25,"#fae4b8");
 }).join("");
 rows.forEach((r,i)=>{
   const y=32+i*21,u=x(year(r.first_exact_date)),v=x(year(r.last_exact_date||r.first_exact_date));
   const symbol=/\bround\b/i.test(r.appearance)?1:r.last_exact_date?2:0;
   svg+=line(121,y,850,y,"#e1e5de")+label(112,y+4,r.observer.slice(0,15),"end")+'<g data-row="'+i+'"><title>'+esc(r.date_as_reported+" "+r.appearance)+'</title>'+line(u,y,v,y,colors[symbol],'stroke-width="4"')+marker(u,y,symbol)+'</g>';
 });
 for(let i=0;i<=6;i++){const t=a+(b-a)*i/6;svg+=label(x(t),rows.length*21+60,fmt(t,1))}
 const timeline=frame("Saturn reports by date and observer",svg,rows.length*21+80);
 const detail=add(canvas,"output","Select a report for its description.");
 timeline.onclick=e=>{
   const g=e.target.closest("[data-row]");if(!g)return;
   detail.textContent=rows[g.dataset.row].observer+" · "+g.querySelector("title").textContent;
 };
 note("Diamonds mark explicit reports of roundness. Circles mark other starts, triangles other bounded ranges. A line spans two exact endpoints without assuming continuous observation. Dates are shown as reported. The shaded July–August forecasts concern disappearance in 1671 and return in 1672. Huygens reported a round disk on July 18, 1671. Cassini saw arms on June 5, 1672.");
 table("Appearance at each point",rows,["date_as_reported","observer","appearance","telescope_as_reported","source_url"],true);
 table("Other reports without an exact start",records.filter(r=>!r.first_exact_date));
}
function rates(){
 const rows=data(71),inputs=data(72);
 const get=k=>inputs.find(r=>r.field===k).value_exact;
 const s=choose("Step",["1. Count turns","2. Divide by time","3. Compare rates"]);
 const angle=num(get("anomaly_turns"))*360*3600+num(get("anomaly_remainder"));
 if(s.startsWith("1"))metric(get("anomaly_turns")+" × 360° + "+get("anomaly_remainder")+"″ = "+angle+"″");
 if(s.startsWith("2"))metric(angle+"″ ÷ ("+get("elapsed_time")+" s / 86,400) = "+fmt(angle*86400/num(get("elapsed_time")),9)+"″ per day");
 if(s.startsWith("3"))note("Compare the common year of 365 days with the day and hour. Subtracting anomalistic motion from motion in the zodiac gives the motion of the apogee.");
 const row=s.startsWith("3")?rows[choose("Calculation",rows.map((r,i)=>i+1+" · "+r.period+" · "+r.operation)).split(" ")[0]-1]:rows[0];
 heading(row.period+" · "+row.operation);
 const pairs=[row.computed_deg_I_to_VI,row.printed_deg_I_to_VI].map(t=>t.split(" "));
 const first=pairs[0].findIndex((x,i)=>x!==pairs[1][i]);
 const txt=add(canvas,"div",null,"scroll");txt.tabIndex=0;
 txt.innerHTML="<table><thead><tr><th>Rate</th><th>°</th><th>′</th><th>″</th><th>III</th><th>IV</th><th>V</th><th>VI</th></tr></thead><tbody>"+pairs.map((r,i)=>"<tr><th>"+(i?"Printed":"Calculated")+"</th>"+r.map((n,j)=>"<td>"+(j===first?"<mark>"+esc(n)+"</mark>":esc(n))+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
 note("Each place is one sixtieth of the previous one. The first differing place is shaded when present. The calculation retains six places without rounding.");
 table("All rates and exact fractions",rows);table("Printed inputs",inputs);
}
function moon(){
 const phase=data(74).flatMap(r=>{
  const model=data(73).find(x=>x.julian_date===r.julian_date);
  const x=(num(model.moon_geocentric)-num(model.sun_geocentric)+360)%360;
  return ["magini","cyprian"].map(k=>point(x,60*(num(r[k+"_degrees"])-num(r.observed_degrees)),k==="magini"?"Magini":"Leovitius",r.julian_date));
 });
 plot("December 1594",phase,"Moon east of Sun in geocentric longitude (°)","Prediction minus observed longitude (′)");
 table("Ten reductions",data(74));
 heading("Other prediction comparisons");
 const rel=choose("Wider sample",["All relations",...unique(data(76).map(r=>r.relation))]);
 const rows=data(76).filter(r=>rel==="All relations"||r.relation===rel);
 note("This separate export lists coordinate components. A blank difference preserves a timing or matching limit. The counts here are rows rather than independent predictions.");
 table("Predictions and the epochs that can be paired",rows,["selection_date","model","quantity","relation","prediction_minus_log_arcmin","conditional_difference_arcmin","epoch_evidence","prediction_id"],true);
}
function disk(){
 const r=data(79).filter(r=>/eclipse|horn/.test(r.method));
 const x=choose("Measurement",r.map((t,i)=>(i+1)+" · "+t.julian_date+" · "+t.method));
 const selected=r[parseInt(x)-1];
 const y=110;
 frame("Schematic of diameter and declination projection",
 [175,570].map(u=>dot(u,y,77,"#e2eae7")).join("")+line(98,y,252,y,colors[0],'stroke-width="3"')+label(175,216,"Direct diameter")+
 '<path d="M 526 47 Q 647 91 614 173 A 77 77 0 0 0 526 47" fill="#659999"/>'+
 line(526,47,715,47)+line(614,173,715,173)+line(715,47,715,173,colors[1],'stroke-width="3"')+label(605,216,"North–south difference of horns"),242);
 metric(selected.printed_arcmin+"′ · "+selected.method);
 const widths=data(88).map(z=>+z.full_moon_arcsec/30);
 note("The drawing shows the distinction in projection only. Doubling the tabulated full Moon semidiameters gives "+Math.min(...widths)+"′ to "+Math.max(...widths)+"′.");
 plot("Eight readings and the shaded range of full Moon diameters",r.map((z,i)=>point(i+1,z.printed_arcmin,z.method.includes("horn")?"Horns":"Diameter",z.julian_date)),"Reading in table order","Angular measure (′)",{
   marks:[parseInt(x)],y:[Math.min(...r.map(z=>num(z.printed_arcmin))),Math.max(...widths)],widths:[Math.min(...widths),Math.max(...widths)]
 });
 table("Direct and projected readings",r,["julian_date","method","printed_arcmin","id"],true);
 table("Semidiameter assumptions",data(88));
}
function horizon(){
 const phase=choose("Contact to test",["Sunrise","Moonset"]);
 const rows=data(91).map(r=>{
   const time=r.ut_gregorian.split(" ")[1];
   const [h,m]=time.split(":").map(Number),minutes=h*60+m+36;
   const local=Math.floor(minutes/60)+":"+String(minutes%60).padStart(2,"0");
   const sum=num(r.sun_airless_deg)+num(r.moon_airless_deg);
   return {...r,local_mean_time:local,sum_deg:fmt(sum,4),lift_less_skylines_at_2_deg:fmt(2-sum,4),
    in_contact_window:time>="03:21"&&time<="04:08"?"yes":"no"};
 });
 const sunrise=phase==="Sunrise";
 note(sunrise?"At sunrise Mästlin saw the Moon almost 2° above the skyline. Use 2° as an upper endpoint. The unknown shortfall reduces the inferred lift by the same amount.":"At moonset he placed the Sun 2° above the skyline. The calculation assumes a center altitude. The observation leaves the choice of limb or center open.");
 const panel=frame("Airless solar and lunar centers at Tübingen","",285);
 const out=add(canvas,"output");
 const result=add(canvas,"p",null,"metric");
 scrubber(rows.map(r=>r.ut_gregorian),i=>{
   const r=rows[i],u=+r.sun_airless_deg,v=+r.moon_airless_deg;
   panel.querySelector("svg").innerHTML=rect(0,146,880,139,"#ebe9df")+line(10,146,870,146,colors[0])+label(24,140,"0°","start")+dot(278,146-u*17,9,"#c17d00")+dot(604,146-v*17,9,"#1f5979")+label(278,23,"East · Sun "+fmt(u,3)+"°")+label(604,23,"West · Moon "+fmt(v,3)+"°")+label(440,275,"Geometric horizontal plane · center elevations");
   out.textContent=r.ut_gregorian+" UT · about "+r.local_mean_time+" local mean solar time at 9.05° E · sum "+fmt(u+v,3)+"°";
   result.textContent=r.in_contact_window==="yes"?
    "Combined lift less both skyline elevations · "+(sunrise?"below ":"")+fmt(2-u-v,3)+"°":
    "Outside the estimated contact interval";
 },sunrise?5:11);
 note("July 17 Gregorian. The two contacts fall between approximately 03:21 and 04:08 UT. Local mean time adds 36m12s, displayed to the minute. The rising Sun and setting Moon were seen over different skylines. Their exact observed times are unknown. Step in five-minute increments to test possible times.");
 table("Airless elevations and lift at the 2° endpoint",rows);
 const eclipse=choose("Other eclipse",unique(data(92).map(r=>r.eclipse)));
 note("The following intervals belong to other eclipses. Their durations cannot supply Mästlin’s missing clock times.");
 table("Separate contact durations and model differences",data(92).filter(r=>r.eclipse===eclipse),["site_or_observer","status","interval","measured_seconds_exact","observed_minus_zero_s","observed_minus_modern_s","observed_minus_tycho_s"],true);
}
function network(){
 const edges=new Map(),names={};
 for(const source of [103,105])for(const r of data(source)){
   const [i,j]=[r.first_hip,r.second_hip];
   if(!i||!j||i===j)continue;
   names[i]??=r.first;names[j]??=r.second;
   const key=[i,j].sort().join("/");
   if(!edges.has(key))edges.set(key,[]);
   edges.get(key).push({origin:source===103?"Log":"Riccioli",first:r.first,second:r.second,authority:r.authority||"Log",separation_arcsec:r.value_arcseconds||r.separation_arcseconds_exact,id:r.id});
 }
 const shared=[...edges].filter(([,rs])=>unique(rs.map(r=>r.origin)).length===2);
 const hubs=unique(shared.flatMap(([key])=>key.split("/")));
 const hub=choose("Shared star",hubs.map(h=>h+" · "+names[h])).split(" ")[0];
 const neighbors=[...edges].filter(([k])=>k.split("/").includes(hub)).sort((a,b)=>new Set(b[1].map(r=>r.origin)).size-new Set(a[1].map(r=>r.origin)).size);
 const page=choose("Neighbor panel",range(Math.ceil(neighbors.length/12)).map(i=>i+1));
 const around=neighbors.slice((page-1)*12,page*12);
 metric(shared.length+" pairs occur in both selections");
 let svg=label(440,180,"HIP "+hub);
 around.forEach(([k,r],i)=>{
   const t=i*2*Math.PI/around.length,j=k.split("/").find(a=>a!==hub);
   const x=Math.cos(t),y=Math.sin(t),color=unique(r.map(z=>z.origin)).length===2?colors[1]:colors[0];
   svg+=line(440+65*x,175+22*y,440+313*x,175+135*y,color)+dot(440+313*x,175+135*y,5,color)+label(440+358*x,180+157*y,j);
 });
 frame("Catalog neighbors by Hipparcos number",svg,365);
 note("Orange links occur in both selections. Blue links occur in one. Distances on the drawing indicate connectivity only. Entries lacking either Hipparcos number stay in the source tables.");
 table("Angles in this panel",around.flatMap(([,r])=>r),null,true);
 plot("Longitude at the stated epochs",data(106).map(r=>point(r.epoch,r.historical_minus_modern_arcmin,r.hip==="65474"?"Spica":"Regulus",r.observer)),"Epoch year","Historical minus modern longitude (′)");
 note("The longitude comparison concerns each star’s individual place, independently of the separation network.");
}

function motion(){
 const mode=choose("Comparison",["1577 · five sextant sights","1607 · Copenhagen and Prague","1618 · evening and morning"]);
 if(mode.startsWith("1577")){
  const rows=data(111).filter(r=>r.julian_date==="1577-11-23"&&r.instrument==="sextant"&&r.star==="mouth of Pegasus").sort((a,b)=>num(a.clock_seconds)-num(b.clock_seconds));
  plot("Approach to the mouth of Pegasus",rows.flatMap(r=>{
   const t=(num(r.clock_seconds)-num(rows[0].clock_seconds))/3600;
   const approach=(num(rows[0].separation_arcsec)-num(r.separation_arcsec))/60;
   return [point(t,approach,"Observed",r.julian_date),...[2,3].map(rate=>point(t,t*60*rate/24,rate+"° per day","Assumed approach"))];
  }),"Hours after the first sight","Decrease in separation (′)");
  note("The comet moved 12′ closer in 3h05m. Treating all its motion as an approach, 2° per day gives 15.42′ and 3° gives 23.13′. The remainder depends on the assumed direction and speed.");
  table("Five sightings",rows,null,true);
 }else{
  const early=mode.startsWith("1607");
  if(early){
    metric("September 18 · two sky directions 2.50′ apart");
    plot("Longitudes and latitudes from two sites",[point(57,5,"Copenhagen","Virgo 11°57′"),point(60,4,"Prague","Virgo 12°00′")],"Longitude beyond Virgo 11° (′)","Latitude above 40° north (′)");
    note("This coordinate diagram uses different axis scales. The sky distance includes the latitude projection. The later orbit includes observations from this return of Halley’s comet.");
  }else{
    const rate=choose("Adopted motion (′ per day)",[85,85.5,86]);
    const shift=rate*10.75/24;
    metric("53⅚′ − "+fmt(shift)+"′ = "+fmt(53+5/6-shift)+"′");
    plot("December 16–17 · declination change",[point(0,0,"Observed","Evening"),point(10.75,53+5/6,"Observed","Morning"),point(10.75,shift,"Comet motion","Adopted rate")],"Hours elapsed","Northward change (′)");
    note("The rate interval leaves clock, refraction and direction uncertainties open. Bessel’s orbit used observations within this apparition.");
  }
  table("Ephemeris series, separate from the comparisons above",data(0).filter(r=>r.year===mode.slice(0,4)),["julian_date","series","declination","right_ascension","sky_separation_arcmin","longitude_id"]);
 }
}
function air(){
 const low=choose("Lower altitude (°)",[-15,-10,...range(12).map(i=>i*5)],5);
 const rule=choose("Comparison",["Tycho solar","Tycho stellar","Standard atmosphere"]);
 const field={"Tycho solar":"tycho_solar_table_arcmin","Tycho stellar":"tycho_star_table_arcmin","Standard atmosphere":"standard_refraction_arcmin"}[rule];
 const inside=x=>num(x)>=low&&num(x)<low+5;
 const subset=data(112).filter(r=>inside(r.airless_altitude_deg));
 const ids=new Set(subset.map(r=>r.azimuth_id)),rows=data(112).filter(r=>ids.has(r.azimuth_id));
 const log=data(118).filter(r=>inside(r.altitude_degrees));
 const curves=data(121).filter(r=>r.author==="Tycho"&&inside(r.altitude_degrees)&&r.body===(rule==="Tycho stellar"?"fixed stars":"Sun"));
 const winter=data(121).find(r=>r.author==="Tycho"&&r.body==="Sun"&&num(r.altitude_degrees)===11);
 metric("Winter noon at about 11° · at least 9′ required · "+fmt(num(winter.table_arcseconds)/60)+"′ in the solar table");
 note("The pole from stars stood just over 4′ above the solstitial determination. Tycho tested the winter geometry in summer at the same height. The band spans "+low+"° up to "+(low+5)+"°. The azimuth selection uses airless altitude, the experiment uses recorded height. The source table arguments remain as printed.");
 if(!inside(11))action(canvas,"Show the winter height",()=>{state["Lower altitude (°)"]=10;render()});
 plot("Lift at the possible crossings",subset.flatMap(r=>[point(r.airless_altitude_deg,r.conditional_lift_arcmin,r.target+" · conditional",r.date+" "+r.branch),point(r.airless_altitude_deg,r[field],rule,r.date)]),"Airless altitude (°)","Lift (′)");
 plot("Summer checks and the reference curve",[
  ...log.map(r=>point(r.altitude_degrees,num(r.reconstructed_refraction_arcseconds)/60,r.series,"Row "+r.row)),
  ...curves.map(r=>point(r.altitude_degrees,num(rule.startsWith("Standard")?r.modern_arcseconds:r.table_arcseconds)/60,rule,"Curve")),
  ...(inside(11)?[point(11,9,"Winter lower bound","Tycho’s estimate")]:[])
 ],"Altitude argument (°)","Refraction (′)",{x:[low,low+5]});
 note("When either crossing falls in the band, both alternatives remain in the table below. Clock differences use the indicated starting convention. A negative lift can arise from other assumptions in the reconstruction.");
 table("Alternative crossings and clock differences",rows,["date","target","branch","crossing_matches_daypart","airless_altitude_deg","clock_from_midnight_minus_crossing_min","clock_from_noon_minus_crossing_min","azimuth_id"]);
 table("June readings",log);table("Tabulated values",curves);
}
function coordinate(r){
 const rad=Math.PI/180,lambda=num(r.argument_degrees)*rad,epsilon=num(r.obliquity_deg)*rad;
 const delta=Math.asin(Math.sin(epsilon)*Math.sin(lambda));
 const alpha=(Math.atan2(Math.cos(epsilon)*Math.sin(lambda),Math.cos(lambda))/rad+360)%360;
 let value=r.quantity==="declination"?Math.abs(delta/rad):alpha;
 if(r.quantity.startsWith("oblique")){
   const shift=Math.asin(Math.tan(num(r.latitude_deg)*rad)*Math.tan(delta))/rad;
   value=(alpha+(r.quantity==="oblique_ascension"?-shift:shift)+360)%360;
 }
 return {degrees:fmt(value,7),difference_arcsec:fmt(((value*3600-num(r.value)+1944000)%1296000)-648000,3)};
}
function tables(){
 const mode=choose("Lookup",["Ecliptic coordinates","Place map"]);
 if(mode==="Place map"){
  const all=data(130);
  const region=choose("Region",["All",...unique(all.map(r=>r.region).filter(Boolean))]);
  const places=all.filter(r=>r.region&&(region==="All"||r.region===region));
  const scale=choose("Marker color",["Printed time offset","Time less converted longitude"]);
  const key=scale==="Printed time offset"?"signed_time_seconds":"time_minus_longitude_conversion_seconds";
  plot("Meridians relative to Copenhagen",places.map(r=>point(r.longitude_from_copenhagen_deg,r.historical_latitude_deg,num(r[key])===0?"Zero":num(r[key])<0?"Negative":"Positive",r.identification+" · "+r[key]+" s")),"Longitude from Copenhagen (°)","Historical latitude (°)");
  note("The grid uses printed coordinates and a rectangular projection. An hour corresponds to 15° of longitude. Babylon has a conditional identification.");
  plot("Clock readings along the grid",places.map(r=>point(r.longitude_from_copenhagen_deg,r[key],scale,r.identification)),"Longitude from Copenhagen (°)",scale+" (s)");
  table("Mapped places and differences",places);table("Locations without a secure modern match",all.filter(r=>!r.region),["native_place","basis","longitude_from_copenhagen_deg","signed_time_seconds"]);
 }else{
  const name=choose("Printed table",unique(data(129).map(r=>r.table)));
  const rows=data(129).filter(r=>r.table===name).map(r=>({...r,...coordinate(r)}));
  const index=choose("Row",rows.map((r,i)=>i+1+" · "+r.argument_degrees+"°"));
  const r=rows[parseInt(index)-1];
  heading(neat(name)+" · page "+r.page);
  metric("λ "+r.argument_degrees+"° · ε "+r.obliquity_deg+"°"+(r.latitude_deg?" · φ "+r.latitude_deg+"°":""));
  note("sin δ = sin ε sin λ. Right ascension α = atan2(cos ε sin λ, cos λ). For oblique ascension subtract arcsin(tan φ tan δ) from α. For descension add it. The declination panels compare magnitudes.");
  metric(r.degrees+"° calculated · "+r.expression+" printed");
  if(r.difference_arcsec==="—")note("This cell lacks a numerical interpretation.");
  else note("Calculated minus printed, on the shortest arc, is "+r.difference_arcsec+"″. The parameters are those of the study.");
  const sagittarius="assertion-slongomontanus-astronomia-danica-8424ae77eda00ce7f091";
  if(r.id===sagittarius){
    note("The last entry for Sagittarius reads 329°52′. The first entry for Capricorn gives 229°52′ for the same point. The table keeps both readings.");
    link(canvas,"Inspect page 72","https://archive.org/details/astronomiadanica00long/page/n87/mode/1up");
  }else link(canvas,"Inspect the printed cell","../resources/catalog/search.html?id="+encodeURIComponent(r.id));
  const boundary=rows.some(z=>z.id===sagittarius);
  const detail=boundary&&choose("Plot range",["All cells","Except 30° Sagittarius"])==="Except 30° Sagittarius";
  const shown=detail?rows.filter(z=>z.id!==sagittarius):rows;
  const degrees=boundary&&!detail;
  if(boundary)note("The two cells at 270° differ by 100°. Use Plot range to examine the other differences in arcseconds. The table below keeps both entries.");
  plot(detail?"Differences except 30° Sagittarius":"Differences across this table",
       shown.map(z=>point(z.argument_degrees,degrees?num(z.difference_arcsec)/3600:z.difference_arcsec,"Calculated minus printed",z.expression)),
       "Argument (°)",degrees?"Difference (°)":"Difference (″)",{marks:[num(r.argument_degrees)]});
  table("All entries, including unresolved cells",rows);
 }
}
const views={tracks,catalog,opposition,wheel,rings,triangles,station,sextant,planets,saturn,rates,moon,disk,horizon,network,motion,air,tables};
function render(){
 clearInterval(timer);
 const focused=[...controls.querySelectorAll("select")].indexOf(document.activeElement);
 controls.replaceChildren();canvas.replaceChildren();
 views[pages[current].slug]();
 if(focused>=0)controls.querySelectorAll("select")[focused]?.focus({preventScroll:true});
}
async function loadPage(){
 const step=++request;
 clearInterval(timer);
 Object.keys(state).forEach(k=>delete state[k]);
 current=Math.max(0,pages.findIndex(p=>location.hash==="#"+p.slug));
 const p=pages[current];
 subject.value=p.slug;
 document.title=p.title+" · Tychonides";
 el("folio").textContent=p.group+"   /   "+(current+1)+" of "+pages.length;
 el("title").textContent=p.title;el("intro").textContent=p.intro;
 controls.replaceChildren();canvas.textContent="Loading source tables…";
 const sources=el("sources"),downloads=el("data");
 sources.replaceChildren();downloads.replaceChildren();
 for(const s of p.studies)link(sources,studyTitles[s],s+".html");
 for(const i of p.files)link(downloads,files[i].replace("../examples/","inputs/"),files[i]);
 try{
   await Promise.all(p.files.map(async i=>{
     if(!cache[i]){
       const res=await fetch(files[i]);
       if(!res.ok)throw Error("Could not load "+files[i]);
       cache[i]=parseCSV(await res.text());
     }
   }));
   if(step===request)render();
 }catch(err){
   if(step===request)canvas.textContent="This view could not load. Try the source tables below. "+err.message;
   console.error(err);
 }
}
pages.forEach((p,i)=>{add(subject,"option",(i+1)+" · "+p.group+" · "+p.title).value=p.slug});
subject.onchange=()=>location.hash=subject.value;
el("next").onclick=()=>location.hash=pages[(current+1)%pages.length].slug;
el("previous").onclick=()=>location.hash=pages[(current+pages.length-1)%pages.length].slug;
window.addEventListener("hashchange",loadPage);
loadPage();

"use strict";
const labels = {
  area_m2: "Pipe area (m²)", velocity_m_s: "Velocity (m/s)", reynolds: "Reynolds number", regime: "Flow regime",
  plastic_viscosity_cp: "Plastic viscosity (cP)", yield_point_lb_100ft2: "Yield point (lb/100 ft²)",
  apparent_viscosity_cp: "Apparent viscosity (cP)", yield_point_pa: "Yield point (Pa)",
  pressure_pa: "Pressure (Pa)", pressure_kpa: "Pressure (kPa)", pressure_psi: "Pressure (psi)",
  gradient_kpa_m: "Gradient (kPa/m)", gradient_psi_ft: "Gradient (psi/ft)"
};
const format = value => typeof value === "number" ? new Intl.NumberFormat("en", {maximumSignificantDigits: 7}).format(value) : value;
let profile = [];
const metric = (label, value) => {
  const div = document.createElement("div"); div.className = "metric";
  const span = document.createElement("span"); span.textContent = label;
  const strong = document.createElement("strong"); strong.textContent = format(value);
  div.append(span, strong); return div;
};
const selectors = [...document.querySelectorAll(".tabs button")];
selectors.forEach(button => button.addEventListener("click", () => {
  selectors.forEach(b => { b.setAttribute("aria-selected", String(b === button)); document.getElementById(b.dataset.tab).hidden = b !== button; });
}));
function showPlot(points) {
  const w=420,h=295,left=72,right=16,top=13,bottom=45;
  const maxX=Math.max(points.at(-1).depth_m,1),maxY=Math.max(points.at(-1).pressure_kpa,1);
  const x=d=>left+d/maxX*(w-left-right), y=p=>h-bottom-p/maxY*(h-top-bottom);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");svg.setAttribute("viewBox",`0 0 ${w} ${h}`);svg.setAttribute("role","img");svg.setAttribute("aria-label","Chart of computed hydrostatic pressure against depth");
  function add(tag,attrs,text) {let el=document.createElementNS(svg.namespaceURI,tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));if(text!==undefined)el.textContent=text;svg.append(el);}
  for(let i=0;i<=4;i++){let X=x(maxX*i/4),Y=y(maxY*i/4);
    add("line",{x1:left,x2:w-right,y1:Y,y2:Y,stroke:"#29404e"});
    add("text",{x:left-8,y:Y+4,fill:"#a9b8c5","text-anchor":"end","font-size":10},format(maxY*i/4));
    add("text",{x:X,y:h-bottom+18,fill:"#a9b8c5","text-anchor":"middle","font-size":10},format(maxX*i/4));
  }
  add("path",{d:`M${left} ${top} V${h-bottom} H${w-right}`,stroke:"#9eafbc",fill:"none"});
  add("polyline",{points:points.map(p=>`${x(p.depth_m)},${y(p.pressure_kpa)}`).join(" "),stroke:"#50dcc3","stroke-width":3,fill:"none"});
  add("text",{x:w/2+20,y:h-5,fill:"#c9d5df","text-anchor":"middle","font-size":12},"True vertical depth (m)");
  add("text",{x:12,y:h/2,fill:"#c9d5df",transform:`rotate(-90 12 ${h/2})`,"text-anchor":"middle","font-size":12},"Gauge pressure (kPa)");
  document.getElementById("plot").replaceChildren(svg);
}
async function calculate(form) {
  const panel=form.closest(".panel"), output=panel.querySelector(".results"), route=form.dataset.route;
  output.replaceChildren();
  if(route==="profile"){document.getElementById("plot").replaceChildren();document.getElementById("download").disabled=true;}
  const data=Object.fromEntries([...new FormData(form)].map(([key,value])=>[key,form.elements[key].type==="number"?Number(value):value]));
  try {
    const response=await fetch("/api/"+route,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
    const result=await response.json();if(!response.ok)throw new Error(result.error||"Calculation failed");
    if(route==="profile"){
      profile=result;showPlot(result);output.append(metric("Maximum pressure (kPa)",result.at(-1).pressure_kpa),metric("Computed points",result.length));document.getElementById("download").disabled=false;
    } else if(route==="convert"){output.append(metric("Converted value ("+data.to_unit+")",result));}
    else Object.entries(result).forEach(([key,value])=>output.append(metric(labels[key]||key,value)));
  } catch(err){const p=document.createElement("p");p.className="error";p.textContent=err.message;output.append(p);}
}
document.querySelectorAll("form").forEach(form=>form.addEventListener("submit",event=>{event.preventDefault();calculate(form);}));
document.getElementById("download").addEventListener("click",()=>{const csv="depth_m,pressure_kpa\n"+profile.map(p=>p.depth_m+","+p.pressure_kpa).join("\n")+"\n";const url=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));const a=document.createElement("a");a.href=url;a.download="petrocalc-pressure-profile.csv";a.click();URL.revokeObjectURL(url);});
(async()=>{
  const category=document.getElementById("category"),form=category.closest("form");
  try{
    const units=await (await fetch("/api/units")).json();
    Object.keys(units).forEach(key=>category.add(new Option(key[0].toUpperCase()+key.slice(1),key)));
    function update(){const list=units[category.value];for(const name of ["from_unit","to_unit"]){const select=form.elements[name];select.replaceChildren(...list.map(unit=>new Option(unit,unit)));}form.elements.to_unit.selectedIndex=1;}
    category.value="density";update();form.elements.from_unit.value="ppg";form.elements.to_unit.value="kg/m³";category.addEventListener("change",update);
    document.querySelectorAll("form").forEach(calculate);
  }catch(err){form.closest(".panel").querySelector(".results").textContent="Unable to load unit categories.";}
})();

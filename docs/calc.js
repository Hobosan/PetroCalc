/* PetroCalc browser calculations — MIT; educational use only. */
"use strict";
const PetroCalc = (() => {
const G = 9.80665;
const PSI_PA = 6894.757293168;
const UNITS = {
  "length": {
    "m": 1,
    "ft": 0.3048,
    "in": 0.0254,
    "mm": 0.001
  },
  "pressure": {
    "Pa": 1,
    "kPa": 1000,
    "MPa": 1000000.0,
    "psi": 6894.757293168,
    "bar": 100000.0
  },
  "density": {
    "kg/m³": 1,
    "g/cm³": 1000,
    "ppg": 119.82642731689663
  },
  "viscosity": {
    "Pa·s": 1,
    "cP": 0.001,
    "mPa·s": 0.001
  },
  "flow": {
    "m³/s": 1,
    "L/s": 0.001,
    "L/min": 1.6666666666666667e-05,
    "gpm": 6.30901964e-05,
    "bbl/d": 1.8401307283333336e-06
  },
  "volume": {
    "m³": 1,
    "L": 0.001,
    "US gal": 0.003785411784,
    "bbl": 0.158987294928
  },
  "velocity": {
    "m/s": 1,
    "ft/s": 0.3048
  }
};
function number(name, value, min, strict=false) {
  if (typeof value === "boolean" || value === null || (typeof value==="string" && !value.trim())) throw new Error(name+" must be a number");
  const v=Number(value);
  if(!Number.isFinite(v)) throw new Error(name+" must be finite");
  if(min!==undefined && (v<min || strict && v===min)) throw new Error(name+" must be "+(strict?"greater than ":"at least ")+min);
  return v;
}
function valid(result) {
  if(typeof result==="number" && !Number.isFinite(result)) throw new Error("Result exceeds the supported numeric range");
  if(result!==null && typeof result==="object") Object.values(result).forEach(valid);
  return result;
}
function hydrostatic({density_kg_m3,tvd_m}){
  const rho=number("Density",density_kg_m3,0,true),depth=number("True vertical depth",tvd_m,0);
  const pressure=rho*G*depth;
  return {pressure_pa:pressure,pressure_kpa:pressure/1000,pressure_psi:pressure/PSI_PA,gradient_kpa_m:rho*G/1000,gradient_psi_ft:rho*G*0.3048/PSI_PA};
}
function reynolds({density_kg_m3,viscosity_cp,diameter_m,flow_m3_s}){
  const rho=number("Density",density_kg_m3,0,true),mu=number("Dynamic viscosity",viscosity_cp,0,true)*0.001,d=number("Internal diameter",diameter_m,0,true),q=number("Volumetric flow rate",flow_m3_s,0);
  const area=Math.PI*d*d/4,velocity=q/area,re=rho*velocity*d/mu;
  const regime=q===0?"No flow":re<2300?"Laminar":re<4000?"Transitional":"Turbulent";
  return {area_m2:area,velocity_m_s:velocity,reynolds:re,regime};
}
function mud({reading_600,reading_300}){
  const r600=number("600 rpm reading",reading_600,0),r300=number("300 rpm reading",reading_300,0),pv=r600-r300,yp=r300-pv;
  if(pv<0||yp<0)throw new Error("Readings imply negative PV or YP; verify measurements and model applicability");
  return {plastic_viscosity_cp:pv,yield_point_lb_100ft2:yp,apparent_viscosity_cp:r600/2,yield_point_pa:yp*0.4788025898};
}
function convert({value,from_unit,to_unit}){
  const v=number("Value",value);
  for(const units of Object.values(UNITS)){
    if(Object.prototype.hasOwnProperty.call(units,from_unit)&&Object.prototype.hasOwnProperty.call(units,to_unit))return v*units[from_unit]/units[to_unit];
  }
  throw new Error("Choose two units from the same measurement category");
}
function profile({density_kg_m3,tvd_m,steps=20}){
  const rho=number("Density",density_kg_m3,0,true),depth=number("True vertical depth",tvd_m,0);
  if(!Number.isInteger(steps)||steps<1||steps>1000)throw new Error("Steps must be an integer between 1 and 1000");
  return Array.from({length:steps+1},(_,i)=>({depth_m:depth*i/steps,pressure_kpa:hydrostatic({density_kg_m3:rho,tvd_m:depth*i/steps}).pressure_kpa}));
}
const routes={hydrostatic,reynolds,mud,convert,profile};
return Object.freeze({units:UNITS, calculate(route,data){if(!Object.prototype.hasOwnProperty.call(routes,route))throw new Error("Unknown calculation");return valid(routes[route](data));}});
})();
if(typeof module!=="undefined"&&module.exports) module.exports=PetroCalc;

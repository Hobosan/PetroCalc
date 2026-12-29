"""PetroCalc: educational petroleum engineering calculations in SI units."""
from math import isfinite, pi

__version__ = "0.1.0"
G = 9.80665
PSI_PA = 6894.757293168

def finite(name, value, *, minimum=None, strict=False):
    """Validate numeric, finite inputs and optional lower bound."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")
    try:
        value = float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not isfinite(value):
        raise ValueError(f"{name} must be finite")
    if minimum is not None and (value < minimum or strict and value == minimum):
        raise ValueError(f"{name} must be {'greater than' if strict else 'at least'} {minimum}")
    return value

# Each factor converts a value to the base SI unit of its dimension.
UNITS = {
    "length": {"m": 1, "ft": 0.3048, "in": 0.0254, "mm": 0.001},
    "pressure": {"Pa": 1, "kPa": 1000, "MPa": 1e6, "psi": PSI_PA, "bar": 1e5},
    "density": {"kg/m³": 1, "g/cm³": 1000, "ppg": 0.45359237 / 0.003785411784},
    "viscosity": {"Pa·s": 1, "cP": 0.001, "mPa·s": 0.001},
    "flow": {"m³/s": 1, "L/s": 0.001, "L/min": 0.001/60, "gpm": 0.003785411784/60, "bbl/d": 0.158987294928/86400},
    "volume": {"m³": 1, "L": 0.001, "US gal": 0.003785411784, "bbl": 0.158987294928},
    "velocity": {"m/s": 1, "ft/s": 0.3048},
}

def convert(value, from_unit, to_unit):
    """Convert between units of the same dimension (US liquid gallons)."""
    value = finite("Value", value)
    for units in UNITS.values():
        if from_unit in units and to_unit in units:
            return value * units[from_unit] / units[to_unit]
    raise ValueError("Choose two units from the same measurement category")

def hydrostatic(density_kg_m3, tvd_m):
    """Static gauge pressure due to a uniform-density vertical liquid column."""
    rho = finite("Density", density_kg_m3, minimum=0, strict=True)
    depth = finite("True vertical depth", tvd_m, minimum=0)
    pressure = rho * G * depth
    return {"pressure_pa": pressure, "pressure_kpa": pressure/1000,
            "pressure_psi": pressure/PSI_PA, "gradient_kpa_m": rho*G/1000,
            "gradient_psi_ft": rho*G*0.3048/PSI_PA}

def reynolds(density_kg_m3, viscosity_cp, diameter_m, flow_m3_s):
    """Newtonian steady flow through a full circular pipe (not annular mud flow)."""
    rho = finite("Density", density_kg_m3, minimum=0, strict=True)
    mu = finite("Dynamic viscosity", viscosity_cp, minimum=0, strict=True) * 0.001
    d = finite("Internal diameter", diameter_m, minimum=0, strict=True)
    q = finite("Volumetric flow rate", flow_m3_s, minimum=0)
    area = pi*d*d/4
    velocity = q/area
    re = rho*velocity*d/mu
    regime = "No flow" if q == 0 else "Laminar" if re < 2300 else "Transitional" if re < 4000 else "Turbulent"
    return {"area_m2": area, "velocity_m_s": velocity, "reynolds": re, "regime": regime}

def mud_properties(reading_600, reading_300):
    """Conventional 600/300 rpm direct-indicating viscometer Bingham estimates."""
    r600 = finite("600 rpm reading", reading_600, minimum=0)
    r300 = finite("300 rpm reading", reading_300, minimum=0)
    pv = r600-r300
    yp = r300-pv
    if pv < 0 or yp < 0:
        raise ValueError("Readings imply negative PV or YP; verify measurements and model applicability")
    return {"plastic_viscosity_cp": pv, "yield_point_lb_100ft2": yp,
            "apparent_viscosity_cp": r600/2, "yield_point_pa": yp*0.4788025898}

def pressure_profile(density_kg_m3, tvd_m, steps=20):
    """Depth/pressure pairs for a static uniform-density column."""
    rho = finite("Density", density_kg_m3, minimum=0, strict=True)
    depth = finite("True vertical depth", tvd_m, minimum=0)
    if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= 1000:
        raise ValueError("Steps must be an integer between 1 and 1000")
    return [{"depth_m": depth*i/steps,
             "pressure_kpa": hydrostatic(rho, depth*i/steps)["pressure_kpa"]}
            for i in range(steps+1)]

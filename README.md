# PetroCalc

An open-source educational petroleum engineering toolkit for students. PetroCalc combines introductory fluid mechanics, drilling-fluid calculations, unit conversion and plotted engineering data in a small Python project.

**Release:** v0.1.0 · **License:** MIT · **Python:** 3.10+ · **Runtime dependencies:** None

## Quick start

Clone or download this repository, open a terminal in its root directory, then run:

```bash
python -m petrocalc serve
```

Open <http://127.0.0.1:8000> in a browser. Stop the server with Ctrl+C. The dashboard runs locally without an API key, internet connection, or account. On Windows, use `py -m petrocalc serve` if `python` is not on your PATH.

## What it does

| Module | Inputs | Output |
| --- | --- | --- |
| Fluid flow | Density, Newtonian viscosity, circular pipe diameter, volumetric flow | Mean velocity, Reynolds number, approximate regime |
| Drilling fluid properties | 600 and 300 rpm dial readings | Plastic viscosity, yield point, apparent viscosity |
| Hydrostatic pressure | Fluid density and true vertical depth | Gauge pressure and pressure gradient |
| Unit conversion | Value and compatible units | Length, pressure, density, viscosity, flow, volume and velocity conversions |
| Visualization | Density and maximum depth | Calculated pressure-depth plot and CSV export |

### Command-line examples

```bash
python -m petrocalc hydrostatic 1200 1500
python -m petrocalc reynolds 1000 1 0.1 0.001
python -m petrocalc mud 40 25
python -m petrocalc convert 10 ppg "kg/m³"
python -m petrocalc profile 1200 2000
```

Example: the hydrostatic calculation returns 17,651.97 kPa (approximately 2,560.20 psi). The mud example yields PV = 15 cP, YP = 10 lb/100 ft² and AV = 20 cP. These are teaching examples, **not measurements**.

### Use as a Python library

```python
from petrocalc import hydrostatic, reynolds, convert

print(hydrostatic(1200, 1500)["pressure_kpa"])
print(reynolds(1000, 1, 0.1, 0.001)["regime"])
print(convert(10, "ppg", "kg/m³"))
```

## Calculation notes

- **Hydrostatic:** \(P=\rho g h\), using standard gravity 9.80665 m/s² and true vertical depth (TVD), with uniform density and zero surface gauge pressure. Pressure is not equivalent circulating density or a well-control recommendation.
- **Reynolds:** \(Re=\rho vD/\mu\), where \(v=Q/(\pi D^2/4)\). Dynamic viscosity is converted from cP to Pa·s. Indicative full circular pipe thresholds: below 2300 laminar, 2300–3999 transitional, 4000 and above turbulent. This does not describe non-Newtonian drilling mud, annular flow or multiphase flow.
- **Drilling fluids:** conventional 600/300 rpm direct-indicating viscometer estimates: PV = θ600 − θ300 (cP); YP = θ300 − PV (lb/100 ft²); AV = θ600/2 (cP). Negative derived PV/YP is flagged because the assumptions or readings may not be appropriate. This does not replace rheological testing, a full rheogram or a validated model.
- **Units:** US liquid gallons and 42-US-gallon petroleum barrels. All conversions go through the SI base factor for the corresponding dimension.
- **Visualization:** plots model-generated gauge pressure, not actual well data. Downloaded CSV contains explicit SI column units.

For further reading: [NIST Guide to the SI](https://www.nist.gov/pml/special-publication-811), [OpenStax University Physics: Fluid Mechanics](https://openstax.org/books/university-physics-volume-1/pages/14-introduction), and the [SLB Oilfield Glossary](https://glossary.slb.com/) for drilling-fluid terminology.

## Development and tests

```bash
python -m unittest discover -s tests -v
```

The calculation functions are separate from the local dashboard. Unit and HTTP tests check formulas, validation, chart data, routes and the CLI. GitHub Actions repeats the tests across supported Python versions.

```
petrocalc/           Python functions, CLI, local web server
petrocalc/web/       HTML, CSS and JavaScript dashboard
tests/               Automated tests
.github/workflows/   Continuous integration
```

## Contributing

Issues and pull requests are welcome. Suggestions for the next release include an additional flow-rate calculator, clearly attributed public data examples, and a more complete drilling-fluid model. See [CONTRIBUTING.md](CONTRIBUTING.md).

This project was created as an AI-assisted educational portfolio starter. Review the formulas, run the tests, and be prepared to explain and extend the code before presenting it as evidence of your own skills.

**Educational use only.** This software is not validated for operational engineering, well control, safety-critical design or professional advice. Always consult qualified professionals, verified measurements and applicable standards for real decisions.

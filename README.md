# Engineering Calculations

A growing, dependency-free engineering calculation toolkit for learning and reusable analysis.

## Engineering Toolbox web app

Run locally with Python 3.10 or newer, from the repository directory:

```sh
python calculator_app.py
```

Open **http://127.0.0.1:8000** in a browser. Select a discipline or search the catalogue, choose a calculator, modify its example values, and calculate. Results show units alongside the formula and limitations. The app binds to localhost only; no data is stored, no external services are used, and this development server is not intended for public deployment.

```sh
python -m unittest -v
```

### Extend the toolbox

- Add a pure, validated numerical function in its own module, with independent tests.
- Add one `Calculator` entry to `calculator_catalog.py` (field names, units, example, formula, assumptions and adapter returning labelled `Result` objects).
- The browser UI and search automatically include the entry; add a reference-result test in `test_calculator_platform.py`.
- The same catalogue can power future CLI or API interfaces without duplicating numerical functions. Existing individual CLI tools remain available.

This is educational software, not certified engineering design or safety assessment. Check modelling assumptions and independently verify results. AI-assisted implementation.

## Hydraulic power

For steady flow, ideal fluid power is pressure difference multiplied by volumetric flow:
P = Δp × Q. Use pascals and cubic metres per second for watts; 1 bar = 100,000 Pa and 1 L/min = 1/60,000 m³/s. Thus power in kW is bar × L/min ÷ 600.

`hydraulic_power_kw(10, 60)` returns 1 kW.

For an illustrative pump with assumed overall efficiency η, shaft input is fluid power divided by η. `shaft_input_kw(1, 0.8)` returns 1.25 kW.

```sh
python hydraulic_power.py 10 60 --efficiency 0.8
python -m unittest -v
```

Expected output: ideal fluid power 1 kW, estimated shaft input 1.25 kW.

Uses positive pressure drop and flow magnitudes, not transient simulation, pump selection, operating limits or a safety assessment. Examples are synthetic and educational. AI-assisted implementation.

## Circular pipe flow

Compute mean velocity (Q/A), Reynolds number (ρvD/μ), and approximate flow regime. Inputs use m³/s, metres, kg/m³ and Pa·s.

```sh
python pipe_flow.py 0.001 0.05 1000 0.001
```

Expected: 0.509296 m/s and Reynolds number about 25,465 (turbulent). The 2,300 and 4,000 regime boundaries are approximate for fully developed circular pipe flow; no pressure-loss or pipe-design calculation is implied.

## Sensible heat

Calculate Q = m cₚ ΔT with mass in kg, specific heat in J/(kg·K), and temperature change in K (or a difference in °C). The sign distinguishes heating from cooling.

```sh
python sensible_heat.py 10 4180 20 --duration-s 836
```

Expected: 836,000 J (about 0.23222 kWh) and 1,000 W average heat rate. Assumes constant specific heat, no phase change or heat loss; this is not an electrical heater sizing tool.

## Hydrostatic buoyancy

Use Archimedes' principle, F = ρgV, for a known displaced fluid volume in m³, density in kg/m³ and standard gravity. Optionally subtract the object's weight.

```sh
python buoyancy.py 1000 0.1 --object-mass-kg 100
```

Expected: 100 kg displaced fluid, 980.665 N buoyancy and zero net vertical force. Assumes static fluid and known displacement; does not predict floating equilibrium, vessel stability, safe loading or seaworthiness.

## Elastic axial deformation

For a uniform bar in uniaxial linear-elastic loading, nominal stress is σ = F/A, strain is ε = σ/E, and length change is ΔL = εL. Use N, m², Pa and m. Negative force represents compression.

```sh
python axial_deformation.py 1000 0.0001 200000000000 1
```

Expected: 10 MPa stress, 0.00005 strain, 0.00005 m extension. Assumes a uniform ideal material and small elastic deformation; excludes buckling, failure, joints and stress concentrations. Not a structural design or safety check.

## Ideal gas state

For an ideal gas with amount n in mol, absolute temperature T in K and absolute pressure p in Pa, V = nRT/p. Density is pM/(RT), with molar mass M in kg/mol and R = 8.314462618 J/(mol·K).

```sh
python ideal_gas.py 1 300 100000 --molar-mass-kg-mol 0.02897
```

Expected: about 0.0249434 m³ and 1.16143 kg/m³. Assumes ideal-gas behavior; not applicable to phase changes, high-pressure real-gas modeling or pressure-vessel sizing.

## Plane-wall conduction

For steady, one-dimensional conduction through a uniform planar layer, thermal resistance is R = L/(kA) in K/W and signed heat rate is (T₁ − T₂)/R in W. Use metres, m², W/(m·K), and K temperature difference.

```sh
python wall_conduction.py 0.1 2 0.5 20
```

Expected: 0.1 K/W and 200 W toward the second surface. Assumes constant conductivity, fixed face temperatures, no edge effects, radiation or convection. Not a building energy certification or thermal safety assessment.

## Rotational shaft power

For constant torque τ in N·m and rotational speed N in rpm, angular speed ω = 2πN/60 in rad/s and mechanical power P = τω. Signs indicate the selected torque and rotation directions.

```sh
python shaft_power.py 10 600
```

Expected: 62.8319 rad/s and approximately 628.319 W. Does not model losses, acceleration, shaft strength, fatigue or equipment selection.

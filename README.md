# Engineering Calculations

**Engineering Toolbox** is a local Python app for exploring engineering calculations. Search by quantity or unit, change the example inputs and see results alongside the formulas and assumptions. The app runs without third-party dependencies.

<picture>
  <source media="(max-width: 600px)" srcset="docs/screenshots/library-mobile.png">
  <img alt="Engineering Toolbox library with search, discipline filters and eight illustrated calculator cards" src="docs/screenshots/library.png">
</picture>

<details>
<summary>Preview a calculation · Circular pipe flow</summary>

<picture>
  <source media="(max-width: 600px)" srcset="docs/screenshots/pipe-flow-mobile.png">
  <img alt="Circular pipe flow calculator showing input units, mean velocity, Reynolds number, flow regime and model assumptions" src="docs/screenshots/pipe-flow.png">
</picture>

</details>

## Engineering Toolbox web app

Run locally with Python 3.10 or newer, from the repository directory:

```sh
python calculator_app.py
```

Open **http://127.0.0.1:8000**. Press `/` to search, type a quantity, unit or name (try `pump`, `torque`, `heat`, `stress` or `Reynolds`), and press Enter to open the first match. Use the arrow keys to browse matches and Esc to clear the query. A discipline filter narrows the results. **Show formulas** lets you compare equations before opening a calculator. Switch between illustrated cards and a compact list. The drawings are conceptual and do not change scale with the inputs.

Use the star on a card or calculator to save a shortcut in **Favorites**. This browser stores only the names and identifiers of starred calculators for the local site. Click the star again to remove a shortcut.

Bookmark a search such as [heat transfer](http://127.0.0.1:8000/?q=heat+transfer) or go straight to [pipe flow](http://127.0.0.1:8000/calculator/pipe-flow). Edit the example inputs using the displayed units. After a brief pause the local Python engine validates your inputs and updates the results. Select **Calculate** to jump to results or an error. Check the formula and assumptions before using a value. **Reset example** restores the defaults. **Back to results** keeps your search and discipline.

The server binds to localhost only. It uses no external services or persistent storage. Searches appear in URLs and can appear in browser history and server logs. Numeric inputs are submitted by POST. This server is for local use only. Without JavaScript, press Enter to submit a search, open a result and select **Calculate** after each edit.

Run the standard library tests with

```sh
python -m unittest -v
```

For optional desktop and mobile browser checks, install Playwright in a development virtual environment and run the following commands. Set `CHROMIUM_PATH` to an existing Chromium executable to skip the browser download.

```sh
python -m pip install playwright
python -m playwright install chromium
python browser_check.py
```

### Extend the toolbox

- Add a pure, validated numerical function in its own module, with independent tests.
- Add one `Calculator` entry to `calculator_catalog.py` (field names, units, example, formula, assumptions and adapter returning labelled `Result` objects).
- Include a short topic and aliases for useful search terms. Titles, topics, aliases, input labels, units, summaries, disciplines and formulas are indexed automatically. An optional diagram in `calculator_diagrams.py` can illustrate a model. New entries get a generic icon by default. Add a reference-result test in `test_calculator_platform.py`.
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

## Hydrostatic pressure

For a stationary constant-density liquid, pressure increases by Δp = ρgh beneath the surface. Absolute pressure is surface absolute pressure plus this increase. Inputs use kg/m³, m, Pa and standard gravity (9.80665 m/s²); outputs are kPa.

```sh
python hydrostatic_pressure.py 1000 2 101325
```

Expected: 19.6133 kPa above surface and 120.938 kPa absolute. No flow, waves, density stratification or equipment safety assessment.

## Free linear thermal expansion

For a freely expanding material, signed length change is ΔL = αL₀ΔT; final length is L₀ + ΔL. Use metres, 1/K and K (or a temperature difference in °C). A negative coefficient or cooling may produce contraction.

```sh
python thermal_expansion.py 2 0.000012 50
```

Expected: 0.0012 m extension and 2.0012 m final length. Assumes small thermal strain, a constant coefficient and no external restraint. Not a clearance, restraint stress or structural safety check.

## Fluid stream energy balance

For two steady streams with constant specific heats and no external heat loss, the transfer rate is Q̇ = ṁh cₚ,h (Th,in − Th,out). The inferred cold outlet is Tc,in + Q̇/(ṁc cₚ,c). Input temperatures are absolute K, flow rates kg/s and specific heats J/(kg·K).

```sh
python stream_energy_balance.py 1 4000 350 330 2 4000 290
```

Expected: 80,000 W transferred and a 300 K cold outlet. The passive bounds require cold inlet ≤ hot outlet ≤ hot inlet and inferred cold outlet ≤ hot inlet. They do not establish exchanger feasibility, effectiveness, arrangement or sizing; no phase change or operating-limit prediction.

## Linear spring force and energy

For an ideal conservative linear spring, the restoring force is F = −kx and stored potential energy U = ½kx². Inputs use N/m and signed displacement in m relative to equilibrium.

```sh
python spring_energy.py 200 0.1
```

Expected: −20 N restoring force and 1 J stored energy. Negative restoring force opposes positive displacement. This simple model excludes damping, dynamic behavior, spring geometry, fatigue and load ratings.

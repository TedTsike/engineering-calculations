# Engineering Calculations

Small, dependency-free Python examples for learning engineering calculations.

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

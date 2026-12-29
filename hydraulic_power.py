"""Educational steady-state hydraulic power calculations (SI internally)."""
import argparse
import math


def _nonnegative(value: float, name: str) -> float:
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def hydraulic_power_w(pressure_pa: float, flow_m3_s: float) -> float:
    """Ideal fluid power for a nonnegative pressure drop and flow."""
    result = _nonnegative(pressure_pa, "pressure") * _nonnegative(flow_m3_s, "flow")
    if not math.isfinite(result):
        raise ValueError("result exceeds finite numeric range")
    return result


def hydraulic_power_kw(pressure_bar: float, flow_l_min: float) -> float:
    """Return ideal fluid power in kW from bar and L/min."""
    pressure = _nonnegative(pressure_bar, "pressure") * 100_000
    flow = _nonnegative(flow_l_min, "flow") / 60_000
    return hydraulic_power_w(pressure, flow) / 1_000


def shaft_input_kw(fluid_power_kw: float, efficiency: float) -> float:
    """Estimate required shaft input using an assumed pump efficiency."""
    if not math.isfinite(efficiency) or not 0 < efficiency <= 1:
        raise ValueError("efficiency must be greater than 0 and at most 1")
    result = _nonnegative(fluid_power_kw, "fluid power") / efficiency
    if not math.isfinite(result):
        raise ValueError("result exceeds finite numeric range")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pressure_bar", type=float)
    parser.add_argument("flow_l_min", type=float)
    parser.add_argument("--efficiency", type=float, default=1.0)
    args = parser.parse_args()
    try:
        power = hydraulic_power_kw(args.pressure_bar, args.flow_l_min)
        shaft = shaft_input_kw(power, args.efficiency)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Ideal fluid power: {power:.6g} kW")
    print(f"Estimated shaft input: {shaft:.6g} kW")


if __name__ == "__main__":
    main()

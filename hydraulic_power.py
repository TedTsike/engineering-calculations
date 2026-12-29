"""Educational steady-state hydraulic power calculations (SI internally)."""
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

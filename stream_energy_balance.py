"""Steady two-stream sensible energy balance with no external loss."""
import argparse
from _engineering import finite, positive


def stream_energy_balance(hot_flow_kg_s: float, hot_cp_j_kg_k: float,
                          hot_inlet_k: float, hot_outlet_k: float,
                          cold_flow_kg_s: float, cold_cp_j_kg_k: float,
                          cold_inlet_k: float) -> tuple[float, float]:
    """Return thermal power transferred (W) and cold outlet temperature (K)."""
    hot_capacity = positive(positive(hot_flow_kg_s, "hot flow") *
                          positive(hot_cp_j_kg_k, "hot specific heat"), "hot capacity rate")
    cold_capacity = positive(positive(cold_flow_kg_s, "cold flow") *
                             positive(cold_cp_j_kg_k, "cold specific heat"), "cold capacity rate")
    hot_in = positive(hot_inlet_k, "hot inlet temperature")
    hot_out = positive(hot_outlet_k, "hot outlet temperature")
    cold_in = positive(cold_inlet_k, "cold inlet temperature")
    if not cold_in <= hot_out <= hot_in:
        raise ValueError("Require cold inlet ≤ hot outlet ≤ hot inlet for passive transfer")
    power = finite(hot_capacity * (hot_in - hot_out), "thermal power")
    cold_out = finite(cold_in + power / cold_capacity, "cold outlet temperature")
    if cold_out > hot_in:
        raise ValueError("The energy balance would raise the cold outlet above the hot inlet")
    return power, cold_out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("hot_flow_kg_s", "hot_cp_j_kg_k", "hot_inlet_k", "hot_outlet_k",
                 "cold_flow_kg_s", "cold_cp_j_kg_k", "cold_inlet_k"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        power, cold_out = stream_energy_balance(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Thermal power: {power:.6g} W")
    print(f"Cold outlet temperature: {cold_out:.6g} K")


if __name__ == "__main__":
    main()

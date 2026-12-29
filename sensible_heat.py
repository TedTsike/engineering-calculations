"""Sensible heating or cooling with constant specific heat."""
import argparse
from _engineering import finite, nonnegative, positive


def sensible_heat_j(mass_kg: float, cp_j_kg_k: float, delta_t_k: float) -> float:
    """Return signed heat transfer, positive for heating, negative for cooling."""
    return finite(nonnegative(mass_kg, "mass") * positive(cp_j_kg_k, "specific heat")
                  * finite(delta_t_k, "temperature change"), "heat")


def joules_to_kwh(energy_j: float) -> float:
    return finite(energy_j, "energy") / 3_600_000


def average_heat_rate_w(energy_j: float, duration_s: float) -> float:
    """Return signed average thermal power over a nonzero duration."""
    return finite(finite(energy_j, "energy") / positive(duration_s, "duration"), "heat rate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mass_kg", type=float)
    parser.add_argument("cp_j_kg_k", type=float)
    parser.add_argument("delta_t_k", type=float)
    parser.add_argument("--duration-s", type=float)
    args = parser.parse_args()
    try:
        q = sensible_heat_j(args.mass_kg, args.cp_j_kg_k, args.delta_t_k)
        p = average_heat_rate_w(q, args.duration_s) if args.duration_s is not None else None
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Sensible heat: {q:.6g} J ({joules_to_kwh(q):.6g} kWh)")
    if p is not None:
        print(f"Average heat rate: {p:.6g} W")


if __name__ == "__main__":
    main()

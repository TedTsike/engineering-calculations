"""Steady one-dimensional heat conduction through a plane layer."""
import argparse
from _engineering import finite, positive


def resistance_k_w(thickness_m: float, area_m2: float, conductivity_w_m_k: float) -> float:
    conductance_factor = positive(positive(area_m2, "area") *
                                  positive(conductivity_w_m_k, "conductivity"), "kA")
    return positive(positive(thickness_m, "thickness") / conductance_factor, "resistance")


def conduction_w(thickness_m: float, area_m2: float, conductivity_w_m_k: float,
                 delta_t_k: float) -> float:
    return finite(finite(delta_t_k, "temperature difference") /
                  resistance_k_w(thickness_m, area_m2, conductivity_w_m_k), "heat rate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("thickness_m", "area_m2", "conductivity_w_m_k", "delta_t_k"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        watts = conduction_w(**vars(args))
        resistance = resistance_k_w(args.thickness_m, args.area_m2, args.conductivity_w_m_k)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Thermal resistance: {resistance:.6g} K/W")
    print(f"Heat rate: {watts:.6g} W")


if __name__ == "__main__":
    main()

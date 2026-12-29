"""Steady incompressible flow in a circular pipe; SI inputs."""
import argparse
import math
from _engineering import finite, nonnegative, positive


def mean_velocity_m_s(flow_m3_s: float, diameter_m: float) -> float:
    """Return bulk velocity from volumetric flow and inner pipe diameter."""
    flow = nonnegative(flow_m3_s, "flow")
    diameter = positive(diameter_m, "diameter")
    area = positive(math.pi * (diameter / 2) * (diameter / 2), "pipe area")
    return finite(flow / area, "velocity")


def reynolds_number(density_kg_m3: float, velocity_m_s: float,
                    diameter_m: float, viscosity_pa_s: float) -> float:
    """Dimensionless Reynolds number based on bulk velocity and diameter."""
    density = positive(density_kg_m3, "density")
    velocity = nonnegative(velocity_m_s, "velocity")
    diameter = positive(diameter_m, "diameter")
    viscosity = positive(viscosity_pa_s, "dynamic viscosity")
    return finite(density * velocity * diameter / viscosity, "Reynolds number")


def flow_regime(reynolds: float) -> str:
    """Conventional approximate regimes for fully developed circular pipe flow."""
    value = nonnegative(reynolds, "Reynolds number")
    if value < 2300:
        return "laminar"
    if value < 4000:
        return "transitional"
    return "turbulent"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flow_m3_s", type=float)
    parser.add_argument("diameter_m", type=float)
    parser.add_argument("density_kg_m3", type=float)
    parser.add_argument("viscosity_pa_s", type=float)
    args = parser.parse_args()
    try:
        v = mean_velocity_m_s(args.flow_m3_s, args.diameter_m)
        re = reynolds_number(args.density_kg_m3, v, args.diameter_m, args.viscosity_pa_s)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Mean velocity: {v:.6g} m/s")
    print(f"Reynolds number: {re:.6g} ({flow_regime(re)})")


if __name__ == "__main__":
    main()

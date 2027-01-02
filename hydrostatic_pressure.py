"""Pressure at a specified depth in a static, constant-density liquid."""
import argparse
from _engineering import finite, nonnegative, positive
from buoyancy import STANDARD_GRAVITY_M_S2


def hydrostatic_pressures(density_kg_m3: float, depth_m: float,
                          surface_pressure_pa: float) -> tuple[float, float]:
    """Return pressure increase relative to the surface and absolute pressure (Pa)."""
    density = positive(density_kg_m3, "density")
    depth = nonnegative(depth_m, "depth")
    surface = nonnegative(surface_pressure_pa, "surface absolute pressure")
    gauge = finite(density * depth * STANDARD_GRAVITY_M_S2, "pressure increase")
    absolute = finite(surface + gauge, "absolute pressure")
    return gauge, absolute


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("density_kg_m3", "depth_m", "surface_pressure_pa"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        gauge, absolute = hydrostatic_pressures(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Pressure above surface: {gauge / 1000:.6g} kPa")
    print(f"Absolute pressure: {absolute / 1000:.6g} kPa")


if __name__ == "__main__":
    main()

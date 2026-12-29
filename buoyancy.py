"""Static Archimedean buoyancy for a displaced fluid volume."""
import argparse
from _engineering import finite, nonnegative, positive

STANDARD_GRAVITY_M_S2 = 9.80665


def displaced_mass_kg(density_kg_m3: float, displaced_volume_m3: float) -> float:
    """Return mass of fluid displaced by an immersed volume."""
    return finite(positive(density_kg_m3, "density") *
                  nonnegative(displaced_volume_m3, "displaced volume"), "displaced mass")


def buoyant_force_n(density_kg_m3: float, displaced_volume_m3: float,
                    gravity_m_s2: float = STANDARD_GRAVITY_M_S2) -> float:
    """Return magnitude of hydrostatic buoyant force under uniform gravity."""
    return finite(displaced_mass_kg(density_kg_m3, displaced_volume_m3) *
                  positive(gravity_m_s2, "gravity"), "buoyant force")


def net_vertical_force_n(density_kg_m3: float, displaced_volume_m3: float,
                         object_mass_kg: float,
                         gravity_m_s2: float = STANDARD_GRAVITY_M_S2) -> float:
    """Buoyancy minus weight, ignoring drag and all other forces."""
    buoyancy = buoyant_force_n(density_kg_m3, displaced_volume_m3, gravity_m_s2)
    weight = finite(nonnegative(object_mass_kg, "object mass") * gravity_m_s2, "weight")
    return finite(buoyancy - weight, "net force")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("density_kg_m3", type=float)
    parser.add_argument("displaced_volume_m3", type=float)
    parser.add_argument("--object-mass-kg", type=float)
    args = parser.parse_args()
    try:
        mass = displaced_mass_kg(args.density_kg_m3, args.displaced_volume_m3)
        force = buoyant_force_n(args.density_kg_m3, args.displaced_volume_m3)
        net = net_vertical_force_n(args.density_kg_m3, args.displaced_volume_m3,
                                   args.object_mass_kg) if args.object_mass_kg is not None else None
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Displaced fluid mass: {mass:.6g} kg")
    print(f"Buoyant force: {force:.6g} N")
    if net is not None:
        print(f"Net vertical force: {net:.6g} N")


if __name__ == "__main__":
    main()

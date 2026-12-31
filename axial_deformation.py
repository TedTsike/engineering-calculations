"""Nominal stress, strain and length change of an ideal elastic bar."""
import argparse
from _engineering import finite, positive


def axial_response(force_n: float, area_m2: float, modulus_pa: float,
                   length_m: float) -> tuple[float, float, float]:
    """Return signed stress in Pa, strain and length change in m."""
    stress = finite(finite(force_n, "force") / positive(area_m2, "area"), "stress")
    strain = finite(stress / positive(modulus_pa, "elastic modulus"), "strain")
    extension = finite(strain * positive(length_m, "length"), "extension")
    return stress, strain, extension


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("force_n", "area_m2", "modulus_pa", "length_m"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        stress, strain, extension = axial_response(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Nominal stress: {stress / 1e6:.6g} MPa")
    print(f"Strain: {strain:.6g}")
    print(f"Length change: {extension:.6g} m")


if __name__ == "__main__":
    main()

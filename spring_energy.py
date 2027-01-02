"""Restoring force and stored energy of an ideal linear spring."""
import argparse
from _engineering import finite, positive


def linear_spring(stiffness_n_m: float, displacement_m: float) -> tuple[float, float]:
    """Return signed restoring force (N) and nonnegative stored energy (J)."""
    stiffness = positive(stiffness_n_m, "spring stiffness")
    displacement = finite(displacement_m, "displacement")
    force = finite(-stiffness * displacement, "restoring force")
    energy = finite(-0.5 * force * displacement, "stored energy")
    return force, energy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stiffness_n_m", "displacement_m"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        force, energy = linear_spring(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Restoring force: {force:.6g} N")
    print(f"Stored energy: {energy:.6g} J")


if __name__ == "__main__":
    main()

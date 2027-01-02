"""Free linear thermal expansion under a constant expansion coefficient."""
import argparse
from _engineering import finite, positive


def linear_expansion(length_m: float, coefficient_per_k: float,
                     delta_t_k: float) -> tuple[float, float]:
    """Return signed length change and final length in m."""
    length = positive(length_m, "original length")
    coefficient = finite(coefficient_per_k, "expansion coefficient")
    delta_t = finite(delta_t_k, "temperature change")
    strain = finite(coefficient * delta_t, "thermal strain")
    change = finite(length * strain, "length change")
    final = positive(length + change, "final length")
    return change, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("length_m", "coefficient_per_k", "delta_t_k"):
        parser.add_argument(name, type=float)
    args = parser.parse_args()
    try:
        change, final = linear_expansion(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Length change: {change:.6g} m")
    print(f"Final length: {final:.6g} m")


if __name__ == "__main__":
    main()

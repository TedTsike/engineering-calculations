"""Ideal-gas algebra for absolute temperature and pressure."""
import argparse
from _engineering import finite, nonnegative, positive

GAS_CONSTANT = 8.314462618


def volume_m3(amount_mol: float, temperature_k: float, pressure_pa: float) -> float:
    return finite(nonnegative(amount_mol, "amount") * GAS_CONSTANT
                  * positive(temperature_k, "absolute temperature")
                  / positive(pressure_pa, "absolute pressure"), "volume")


def density_kg_m3(pressure_pa: float, temperature_k: float, molar_mass_kg_mol: float) -> float:
    denominator = positive(GAS_CONSTANT * positive(temperature_k, "absolute temperature"),
                           "RT")
    return finite(positive(pressure_pa, "absolute pressure") *
                  positive(molar_mass_kg_mol, "molar mass") / denominator, "density")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("amount_mol", "temperature_k", "pressure_pa"):
        parser.add_argument(name, type=float)
    parser.add_argument("--molar-mass-kg-mol", type=float)
    args = parser.parse_args()
    try:
        v = volume_m3(args.amount_mol, args.temperature_k, args.pressure_pa)
        rho = (density_kg_m3(args.pressure_pa, args.temperature_k, args.molar_mass_kg_mol)
               if args.molar_mass_kg_mol is not None else None)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Volume: {v:.6g} m³")
    if rho is not None:
        print(f"Density: {rho:.6g} kg/m³")


if __name__ == "__main__":
    main()

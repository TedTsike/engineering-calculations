"""Mechanical power for a specified torque and angular speed."""
import argparse
import math
from _engineering import finite


def angular_speed_rad_s(speed_rpm: float) -> float:
    return finite(finite(speed_rpm, "speed") * (2 * math.pi / 60), "angular speed")


def shaft_power_w(torque_nm: float, speed_rpm: float) -> float:
    return finite(finite(torque_nm, "torque") * angular_speed_rad_s(speed_rpm), "power")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("torque_nm", type=float)
    parser.add_argument("speed_rpm", type=float)
    args = parser.parse_args()
    try:
        omega = angular_speed_rad_s(args.speed_rpm)
        power = shaft_power_w(args.torque_nm, args.speed_rpm)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Angular speed: {omega:.6g} rad/s")
    print(f"Shaft power: {power:.6g} W")


if __name__ == "__main__":
    main()

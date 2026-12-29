"""Shared input checks for educational scalar calculations."""
import math


def finite(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def nonnegative(value: float, name: str) -> float:
    if finite(value, name) < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def positive(value: float, name: str) -> float:
    if finite(value, name) <= 0:
        raise ValueError(f"{name} must be positive")
    return value

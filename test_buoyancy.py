import math
import subprocess
import sys
import unittest

from buoyancy import displaced_mass_kg, buoyant_force_n, net_vertical_force_n


class BuoyancyTests(unittest.TestCase):
    def test_freshwater(self):
        self.assertEqual(displaced_mass_kg(1000, 0.1), 100)
        self.assertAlmostEqual(buoyant_force_n(1000, 0.1), 980.665)

    def test_neutral(self):
        self.assertAlmostEqual(net_vertical_force_n(1000, 0.1, 100), 0)

    def test_sign(self):
        self.assertGreater(net_vertical_force_n(1000, 0.1, 80), 0)
        self.assertLess(net_vertical_force_n(1000, 0.1, 120), 0)

    def test_zero(self):
        self.assertEqual(buoyant_force_n(1000, 0), 0)

    def test_invalid(self):
        for value in (-1, math.inf, math.nan):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    buoyant_force_n(1000, value)
                with self.assertRaises(ValueError):
                    net_vertical_force_n(1000, 0.1, value)
        with self.assertRaises(ValueError):
            buoyant_force_n(0, 0.1)
        with self.assertRaises(ValueError):
            buoyant_force_n(1000, 0.1, 0)

    def test_cli(self):
        proc = subprocess.run([sys.executable, "buoyancy.py", "1000", "0.1", "--object-mass-kg", "100"],
                              check=True, capture_output=True, text=True)
        self.assertIn("Buoyant force: 980.665 N", proc.stdout)
        self.assertIn("Net vertical force: 0 N", proc.stdout)

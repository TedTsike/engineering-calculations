import math
import subprocess
import sys
import unittest
from shaft_power import angular_speed_rad_s, shaft_power_w


class ShaftPowerTests(unittest.TestCase):
    def test_conversion(self):
        self.assertAlmostEqual(angular_speed_rad_s(60), 2 * math.pi)

    def test_example(self):
        self.assertAlmostEqual(shaft_power_w(10, 600), 200 * math.pi)

    def test_sign_and_zero(self):
        self.assertLess(shaft_power_w(10, -600), 0)
        self.assertGreater(shaft_power_w(-10, -600), 0)
        self.assertEqual(shaft_power_w(10, 0), 0)

    def test_invalid_and_overflow(self):
        for value in (math.inf, math.nan):
            with self.assertRaises(ValueError):
                shaft_power_w(10, value)
            with self.assertRaises(ValueError):
                shaft_power_w(value, 60)
        with self.assertRaises(ValueError):
            shaft_power_w(1e308, 1e308)

    def test_cli(self):
        p = subprocess.run([sys.executable, "shaft_power.py", "10", "600"], check=True, capture_output=True, text=True)
        self.assertIn("Shaft power: 628.319 W", p.stdout)

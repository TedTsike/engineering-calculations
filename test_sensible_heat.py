import math
import subprocess
import sys
import unittest

from sensible_heat import sensible_heat_j, joules_to_kwh, average_heat_rate_w


class SensibleHeatTests(unittest.TestCase):
    def test_heating_water(self):
        self.assertEqual(sensible_heat_j(10, 4180, 20), 836000)

    def test_cooling_and_zero(self):
        self.assertEqual(sensible_heat_j(10, 4180, -20), -836000)
        self.assertEqual(sensible_heat_j(10, 4180, 0), 0)
        self.assertEqual(sensible_heat_j(0, 4180, 20), 0)

    def test_units_and_rate(self):
        self.assertEqual(joules_to_kwh(3_600_000), 1)
        self.assertEqual(average_heat_rate_w(3_600_000, 3600), 1000)

    def test_invalid(self):
        for value in (0, -1, math.nan, math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    average_heat_rate_w(100, value)
                with self.assertRaises(ValueError):
                    sensible_heat_j(10, value, 20)
        with self.assertRaises(ValueError):
            sensible_heat_j(-1, 4180, 20)
        with self.assertRaises(ValueError):
            sensible_heat_j(10, 4180, math.nan)

    def test_cli(self):
        proc = subprocess.run([sys.executable, "sensible_heat.py", "10", "4180", "20", "--duration-s", "836"],
                              check=True, capture_output=True, text=True)
        self.assertIn("Average heat rate: 1000 W", proc.stdout)

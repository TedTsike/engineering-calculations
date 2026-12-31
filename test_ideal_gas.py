import math
import subprocess
import sys
import unittest
from ideal_gas import volume_m3, density_kg_m3


class IdealGasTests(unittest.TestCase):
    def test_volume(self):
        self.assertAlmostEqual(volume_m3(1, 300, 100000), 0.024943387854)

    def test_mass_consistency(self):
        self.assertAlmostEqual(volume_m3(2, 300, 100000) *
                               density_kg_m3(100000, 300, 0.02897), 2 * 0.02897)

    def test_pressure_scaling(self):
        self.assertAlmostEqual(volume_m3(1, 300, 200000), volume_m3(1, 300, 100000) / 2)

    def test_invalid(self):
        for value in (0, -1, math.inf, math.nan):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    volume_m3(1, value, 100000)
                with self.assertRaises(ValueError):
                    volume_m3(1, 300, value)
                with self.assertRaises(ValueError):
                    density_kg_m3(100000, 300, value)
        with self.assertRaises(ValueError):
            volume_m3(-1, 300, 100000)
        self.assertEqual(volume_m3(0, 300, 100000), 0)

    def test_cli(self):
        p = subprocess.run([sys.executable, "ideal_gas.py", "1", "300", "100000", "--molar-mass-kg-mol", "0.02897"], check=True, capture_output=True, text=True)
        self.assertIn("Volume: 0.0249434", p.stdout)
        self.assertIn("Density: 1.16143", p.stdout)

import math
import subprocess
import sys
import unittest

from hydraulic_power import hydraulic_power_kw, hydraulic_power_w, shaft_input_kw


class HydraulicPowerTests(unittest.TestCase):
    def test_example(self):
        self.assertAlmostEqual(hydraulic_power_kw(10, 60), 1)

    def test_si_equivalence(self):
        self.assertAlmostEqual(hydraulic_power_kw(25, 48), hydraulic_power_w(2.5e6, 0.0008) / 1000)

    def test_zero(self):
        self.assertEqual(hydraulic_power_kw(0, 60), 0)
        self.assertEqual(hydraulic_power_kw(10, 0), 0)

    def test_scaling(self):
        self.assertAlmostEqual(hydraulic_power_kw(20, 120), 4 * hydraulic_power_kw(10, 60))

    def test_invalid_inputs(self):
        for value in (-1, math.inf, -math.inf, math.nan):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    hydraulic_power_kw(value, 60)
                with self.assertRaises(ValueError):
                    hydraulic_power_kw(10, value)

    def test_overflow(self):
        with self.assertRaises(ValueError):
            hydraulic_power_w(1e308, 1e308)

    def test_efficiency(self):
        self.assertAlmostEqual(shaft_input_kw(1, 0.8), 1.25)
        self.assertEqual(shaft_input_kw(1, 1), 1)

    def test_efficiency_invalid(self):
        for value in (0, -1, 1.1, math.inf, math.nan):
            with self.subTest(value=value), self.assertRaises(ValueError):
                shaft_input_kw(1, value)

    def test_cli(self):
        result = subprocess.run([sys.executable, "hydraulic_power.py", "10", "60", "--efficiency", "0.8"], capture_output=True, text=True, check=True)
        self.assertIn("Ideal fluid power: 1 kW", result.stdout)
        self.assertIn("Estimated shaft input: 1.25 kW", result.stdout)

    def test_cli_rejects_negative_flow(self):
        result = subprocess.run([sys.executable, "hydraulic_power.py", "10", "-60"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("flow", result.stderr)


if __name__ == "__main__":
    unittest.main()

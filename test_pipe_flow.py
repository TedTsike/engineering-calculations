import math
import subprocess
import sys
import unittest

from pipe_flow import mean_velocity_m_s, reynolds_number, flow_regime


class PipeFlowTests(unittest.TestCase):
    def test_velocity_known_area(self):
        self.assertAlmostEqual(mean_velocity_m_s(math.pi * 0.05**2, 0.1), 1)

    def test_reynolds(self):
        self.assertAlmostEqual(reynolds_number(1000, 1, 0.1, 0.001), 100000)

    def test_zero_flow(self):
        self.assertEqual(mean_velocity_m_s(0, 0.1), 0)
        self.assertEqual(reynolds_number(1000, 0, 0.1, 0.001), 0)

    def test_regime_boundaries(self):
        for value, expected in [(2299, "laminar"), (2300, "transitional"),
                                (3999, "transitional"), (4000, "turbulent")]:
            self.assertEqual(flow_regime(value), expected)

    def test_invalid(self):
        for value in [-1, 0, math.nan, math.inf]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    mean_velocity_m_s(1, value)
                with self.assertRaises(ValueError):
                    reynolds_number(1000, 1, 0.1, value)
        with self.assertRaises(ValueError):
            mean_velocity_m_s(-1, 0.1)

    def test_cli(self):
        proc = subprocess.run([sys.executable, "pipe_flow.py", "0.001", "0.05", "1000", "0.001"],
                              check=True, capture_output=True, text=True)
        self.assertIn("turbulent", proc.stdout)

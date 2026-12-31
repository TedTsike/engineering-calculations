import math
import subprocess
import sys
import unittest
from wall_conduction import resistance_k_w, conduction_w


class ConductionTests(unittest.TestCase):
    def test_example(self):
        self.assertAlmostEqual(resistance_k_w(0.1, 2, 0.5), 0.1)
        self.assertAlmostEqual(conduction_w(0.1, 2, 0.5, 20), 200)

    def test_sign_and_zero(self):
        self.assertAlmostEqual(conduction_w(0.1, 2, 0.5, -20), -200)
        self.assertEqual(conduction_w(0.1, 2, 0.5, 0), 0)

    def test_thickness_scaling(self):
        self.assertAlmostEqual(conduction_w(0.2, 2, 0.5, 20), 100)

    def test_invalid(self):
        for index in range(3):
            for value in (0, -1, math.inf, math.nan):
                args = [0.1, 2, 0.5, 20]
                args[index] = value
                with self.subTest(args=args), self.assertRaises(ValueError):
                    conduction_w(*args)
        with self.assertRaises(ValueError):
            conduction_w(0.1, 2, 0.5, math.inf)

    def test_cli(self):
        p = subprocess.run([sys.executable, "wall_conduction.py", "0.1", "2", "0.5", "20"], check=True, capture_output=True, text=True)
        self.assertIn("Heat rate: 200 W", p.stdout)

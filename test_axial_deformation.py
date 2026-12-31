import math
import subprocess
import sys
import unittest
from axial_deformation import axial_response


class AxialTests(unittest.TestCase):
    def test_example(self):
        stress, strain, extension = axial_response(1000, 0.0001, 2e11, 1)
        self.assertAlmostEqual(stress, 1e7)
        self.assertAlmostEqual(strain, 5e-5)
        self.assertAlmostEqual(extension, 5e-5)

    def test_compression_and_zero(self):
        self.assertLess(axial_response(-1000, 0.0001, 2e11, 1)[2], 0)
        self.assertEqual(axial_response(0, 1, 2e11, 1), (0, 0, 0))

    def test_length_scaling(self):
        a = axial_response(100, 0.01, 2e11, 1)
        b = axial_response(100, 0.01, 2e11, 2)
        self.assertEqual(a[:2], b[:2])
        self.assertAlmostEqual(b[2], 2 * a[2])

    def test_invalid(self):
        for index in range(1, 4):
            for value in (0, -1, math.inf, math.nan):
                args = [100, 0.01, 2e11, 1]
                args[index] = value
                with self.subTest(args=args), self.assertRaises(ValueError):
                    axial_response(*args)
        with self.assertRaises(ValueError):
            axial_response(math.inf, 1, 1, 1)

    def test_cli(self):
        p = subprocess.run([sys.executable, "axial_deformation.py", "1000", "0.0001", "2e11", "1"], check=True, capture_output=True, text=True)
        self.assertIn("Nominal stress: 10 MPa", p.stdout)
        self.assertIn("Length change: 5e-05 m", p.stdout)

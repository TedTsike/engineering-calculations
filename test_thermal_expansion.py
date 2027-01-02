import unittest
from thermal_expansion import linear_expansion


class ThermalExpansionTests(unittest.TestCase):
    def test_reference(self):
        change, final = linear_expansion(2, 12e-6, 50)
        self.assertAlmostEqual(change, 0.0012)
        self.assertAlmostEqual(final, 2.0012)

    def test_cooling(self):
        change, final = linear_expansion(2, 12e-6, -50)
        self.assertAlmostEqual(change, -0.0012)
        self.assertAlmostEqual(final, 1.9988)

    def test_no_change(self):
        self.assertEqual(linear_expansion(2, 12e-6, 0), (0, 2))

    def test_negative_coefficient(self):
        self.assertAlmostEqual(linear_expansion(2, -1e-6, 100)[0], -0.0002)

    def test_invalid_inputs(self):
        for args in ((0, 1e-6, 5), (1, 0.1, -10), (1, float("nan"), 1),
                     (1, 1, float("inf")), (1e200, 1e100, 1e100)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                linear_expansion(*args)

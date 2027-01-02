import unittest
from spring_energy import linear_spring


class LinearSpringTests(unittest.TestCase):
    def test_reference(self):
        force, energy = linear_spring(200, 0.1)
        self.assertAlmostEqual(force, -20)
        self.assertAlmostEqual(energy, 1)

    def test_opposite_displacement(self):
        self.assertEqual(linear_spring(200, -0.1), (20, 1))

    def test_origin(self):
        self.assertEqual(linear_spring(200, 0), (0, 0))

    def test_energy_scales_quadratically(self):
        self.assertAlmostEqual(linear_spring(200, 0.2)[1], 4 * linear_spring(200, 0.1)[1])

    def test_invalid_inputs(self):
        for args in ((0, 1), (-1, 1), (float("nan"), 1),
                     (1, float("inf")), (1e200, 1e200), (1, 1e200)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                linear_spring(*args)

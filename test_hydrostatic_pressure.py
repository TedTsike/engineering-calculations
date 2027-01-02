import unittest
from hydrostatic_pressure import hydrostatic_pressures


class HydrostaticPressureTests(unittest.TestCase):
    def test_reference(self):
        gauge, absolute = hydrostatic_pressures(1000, 2, 101325)
        self.assertAlmostEqual(gauge, 19613.3)
        self.assertAlmostEqual(absolute, 120938.3)

    def test_surface(self):
        self.assertEqual(hydrostatic_pressures(1000, 0, 101325), (0, 101325))

    def test_density_and_depth_scaling(self):
        first = hydrostatic_pressures(1000, 2, 0)[0]
        self.assertAlmostEqual(hydrostatic_pressures(500, 4, 0)[0], first)

    def test_invalid_inputs(self):
        for args in ((0, 1, 0), (1000, -1, 0), (1000, 1, -1),
                     (float("nan"), 1, 0), (1000, float("inf"), 0),
                     (1e200, 1e200, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                hydrostatic_pressures(*args)

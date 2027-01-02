import unittest
from stream_energy_balance import stream_energy_balance


class StreamEnergyBalanceTests(unittest.TestCase):
    def test_reference_and_conservation(self):
        q, cold_out = stream_energy_balance(1, 4000, 350, 330, 2, 4000, 290)
        self.assertAlmostEqual(q, 80000)
        self.assertAlmostEqual(cold_out, 300)
        self.assertAlmostEqual(2 * 4000 * (cold_out - 290), q)

    def test_no_transfer(self):
        self.assertEqual(stream_energy_balance(1, 4000, 350, 350, 2, 4000, 290), (0, 290))

    def test_counterflow_outlets_can_cross(self):
        q, cold_out = stream_energy_balance(1, 1000, 350, 310, 1, 1000, 300)
        self.assertEqual(q, 40000)
        self.assertEqual(cold_out, 340)

    def test_infeasible(self):
        for args in ((1, 4000, 350, 360, 1, 4000, 290),
                     (1, 4000, 350, 280, 1, 4000, 290),
                     (1, 4000, 350, 330, 0.1, 4000, 290)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                stream_energy_balance(*args)

    def test_invalid_inputs(self):
        for args in ((0, 4000, 350, 330, 1, 4000, 290),
                     (1, 0, 350, 330, 1, 4000, 290),
                     (1, 4000, 0, 330, 1, 4000, 290),
                     (1, 4000, 350, 330, 1e-200, 1e-200, 290),
                     (1, 4000, 350, 330, 1, float("nan"), 290)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                stream_energy_balance(*args)

import math
import unittest
from spicelib.utils.sweep_iterators import sweep_log_n


class CountedLogSweepTests(unittest.TestCase):
    def test_exact_endpoints(self):
        for a, b in [(1, 10), (10, 1), (0.001, 1000), (1e-10, 1e10)]:
            for n in (2, 3, 7, 19):
                with self.subTest(a=a, b=b, n=n):
                    sweep = sweep_log_n(a, b, n)
                    values = list(sweep)
                    self.assertEqual(len(values), n)
                    self.assertEqual(values[0], a)
                    self.assertEqual(values[-1], b)
                    self.assertEqual(list(sweep), values)

    def test_extreme_finite_endpoints(self):
        for a, b in [(1e-300, 1e300), (1e300, 1e-300)]:
            with self.subTest(a=a, b=b):
                values = list(sweep_log_n(a, b, 7))
                self.assertEqual(len(values), 7)
                self.assertEqual(values[0], a)
                self.assertEqual(values[-1], b)
                for i, v in enumerate(values):
                    self.assertTrue(math.isfinite(v) and v > 0)
                    self.assertAlmostEqual(math.log10(v),
                                           math.log10(a) + i * (math.log10(b)-math.log10(a))/6,
                                           places=10)


if __name__ == '__main__':
    unittest.main()

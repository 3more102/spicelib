import math
import unittest
from decimal import Decimal, localcontext
from spicelib.utils.sweep_iterators import sweep_log_n


class LogSweepRangeTests(unittest.TestCase):
    def test_large_finite_ratios(self):
        for a, b in [(1e-250, 1e250), (1e250, 1e-250),
                     (-1e-250, -1e250), (-1e250, -1e-250),
                     (1e-300, 1e20), (1e20, 1e-300), (5e-324, 1e308)]:
            for count in (2, 3, 9, 33):
                with self.subTest(a=a, b=b, count=count):
                    sweep = sweep_log_n(a, b, count)
                    points = list(sweep)
                    self.assertEqual(len(points), count)
                    self.assertEqual(points[0], a)
                    self.assertEqual(points[-1], b)
                    self.assertEqual(list(sweep), points)
                    self.assertEqual(sorted(points, reverse=a > b), points)
                    with localcontext() as ctx:
                        ctx.prec = 80
                        for i, value in enumerate(points):
                            f = Decimal(i) / Decimal(count - 1)
                            target = float((Decimal.from_float(abs(a)).ln() * (1-f) +
                                            Decimal.from_float(abs(b)).ln() * f).exp())
                            self.assertTrue(math.isclose(abs(value), target, rel_tol=2e-12,
                                                         abs_tol=5e-324))

    def test_ordinary(self):
        for a, b in [(1., 1000.), (1000., 1.), (-1., -1000.), (-1000., -1.)]:
            points = list(sweep_log_n(a, b, 4))
            for i, value in enumerate(points):
                self.assertAlmostEqual(value, a * (b/a)**(i/3), places=9)


if __name__ == '__main__':
    unittest.main()

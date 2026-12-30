import unittest

from spicelib.utils.sweep_iterators import sweep_log


class TestLogSweepSingleton(unittest.TestCase):
    def test_equal_positive_bounds(self):
        for value in (0.125, 1, 4.5, 1000):
            for factor in (0.25, 2, 10):
                with self.subTest(value=value, factor=factor):
                    seq = sweep_log(value, value, factor)
                    self.assertEqual(list(seq), [value])
                    with self.assertRaises(StopIteration):
                        next(seq)
                    self.assertEqual(list(seq), [value])

    def test_implicit_equal_bounds(self):
        self.assertEqual(list(sweep_log(1)), [1])

    def test_regular_sequences(self):
        self.assertEqual(list(sweep_log(1, 8, 2)), [1, 2, 4, 8])
        self.assertEqual(list(sweep_log(8, 1, 2)), [8, 4, 2, 1])


if __name__ == '__main__':
    unittest.main()

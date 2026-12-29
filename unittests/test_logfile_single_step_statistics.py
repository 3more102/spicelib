"""Scalar step selectors are documented for measurement statistics."""
import unittest

from spicelib.log.logfile_data import LogfileData


class TestSingleStepStatistics(unittest.TestCase):
    def test_numeric_step(self):
        data = LogfileData(dataset={"v": [1, 4, 2]})
        for step, expected in ((0, 1), (1, 4), (-1, 2)):
            with self.subTest(step=step):
                self.assertEqual(data.get_measure_values_at_steps("V", step), expected)
                for method in (data.min_measure_value, data.max_measure_value, data.avg_measure_value):
                    self.assertEqual(method("V", step), expected)
                    self.assertEqual(method("V", [step]), expected)

    def test_string_and_multi_step_selectors(self):
        data = LogfileData(dataset={"s": ["word", "alpha"], "v": [1, 4, 2]})
        for method in (data.min_measure_value, data.max_measure_value):
            self.assertEqual(method("s", 0), "word")
        self.assertEqual(data.min_measure_value("v"), 1)
        self.assertEqual(data.max_measure_value("v", (0, 2)), 2)
        self.assertEqual(data.avg_measure_value("v", iter([0, 2])), 1.5)
        for method in (data.min_measure_value, data.max_measure_value, data.avg_measure_value):
            with self.assertRaises(IndexError):
                method("v", 3)

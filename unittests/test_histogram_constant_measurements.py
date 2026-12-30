"""Histogram rendering for single-step and constant SPICE measurements."""
import tempfile
import unittest
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

from spicelib.log.logfile_data import LogfileData


class HistogramConstantMeasurements(unittest.TestCase):
    def tearDown(self):
        plt.close('all')

    def check_histogram(self, values, steps, normalized, expected, gaussian):
        plt.figure()
        log = LogfileData(dataset={"voltage": values})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "histogram.png"
            with warnings.catch_warnings():
                warnings.simplefilter("error", RuntimeWarning)
                warnings.filterwarnings("error", message="Attempting to set identical.*")
                log.plot_histogram("voltage", steps=steps, bins=8,
                                   normalized=normalized, image_file=path)
            self.assertGreater(path.stat().st_size, 0)
        ax = plt.gca()
        heights = np.array([p.get_height() for p in ax.patches[:8]])
        widths = np.array([p.get_width() for p in ax.patches[:8]])
        self.assertEqual(len(heights), 8)
        self.assertTrue(np.isfinite(heights).all())
        self.assertTrue((widths > 0).all())
        self.assertAlmostEqual(float(np.dot(heights, widths) if normalized
                                     else heights.sum()), expected)
        self.assertEqual(len(ax.lines), int(gaussian))
        self.assertTrue(ax.get_xlim()[0] < ax.get_xlim()[1])
        plt.close()

    def test_constant_measurements(self):
        for value in (-3.0, 0.0, 0.1, 7.0):
            for normalized in (False, True):
                with self.subTest(value=value, normalized=normalized):
                    self.check_histogram([value] * 5, None, normalized,
                                         1 if normalized else 5, False)

    def test_single_step(self):
        for normalized in (False, True):
            with self.subTest(normalized=normalized):
                self.check_histogram([1., 2., 4.], 1, normalized, 1, False)

    def test_varying_measurements(self):
        for normalized in (False, True):
            with self.subTest(normalized=normalized):
                self.check_histogram([1., 2., 4., 8.], None, normalized,
                                     1 if normalized else 4, normalized)


if __name__ == '__main__':
    unittest.main()

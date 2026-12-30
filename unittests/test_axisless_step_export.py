import tempfile
import unittest
from pathlib import Path

import numpy as np
from spicelib import RawRead


class AxislessStepExportTest(unittest.TestCase):
    def test_stepped_operating_point_export_one_row_per_run(self):
        raw = RawRead(Path(__file__).resolve().parents[1] /
                      'examples/testfiles/DC op point - STEP.raw')
        columns = ['V(in)', 'V(out)']
        all_rows = {col: raw.get_wave(col).copy() for col in columns}
        self.assertEqual(len(raw.steps), len(all_rows[columns[0]]))
        for steps in (None, 1, [3, 1, 3], [0, 9]):
            with self.subTest(steps=steps):
                result = raw.export(columns.copy()) if steps is None else raw.export(columns.copy(), step=steps)
                index = list(range(len(raw.steps))) if steps is None else ([steps] if isinstance(steps, int) else steps)
                for col in columns:
                    np.testing.assert_array_equal(result[col], all_rows[col][index])

    def test_unstepped_and_axis_wave_exports(self):
        root = Path(__file__).resolve().parents[1] / 'examples/testfiles'
        raw = RawRead(root / 'DC op point_1.raw')
        np.testing.assert_array_equal(raw.export(['V(in)'])['V(in)'], raw.get_wave('V(in)'))
        raw = RawRead(root / 'TRAN - STEP_1.raw')
        column = 'V(out)'
        # Load traces to avoid unrelated lazy-axis fixture behavior.
        raw.get_trace(0)
        for step in range(len(raw.steps)):
            with self.subTest(step=step):
                np.testing.assert_array_equal(raw.export([column], step=step)[column], raw.get_wave(column, step))


if __name__ == '__main__':
    unittest.main()

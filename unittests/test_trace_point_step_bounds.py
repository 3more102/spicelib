"""Regression: point indexing stays inside the selected raw-file step."""
import unittest
from pathlib import Path

from spicelib import RawRead

FIXTURES = Path(__file__).resolve().parents[1] / 'examples' / 'testfiles'


class TestStepPointBounds(unittest.TestCase):
    def test_step_local_points(self):
        raw = RawRead(FIXTURES / 'AC - STEP_1.raw')
        traces = [raw.get_trace('V(out)'), raw.axis]
        for trace in traces:
            for step in range(len(raw.steps)):
                # AC axis does not have transient negative timestamp encoding.
                wave = trace.get_wave(step)
                with self.subTest(trace=trace.name, step=step):
                    self.assertEqual(trace.get_point(0, step), wave[0])
                    self.assertEqual(trace.get_point(len(wave) - 1, step), wave[-1])
                    self.assertEqual(trace.get_point(-1, step), wave[-1])
                    self.assertEqual(trace.get_point(-len(wave), step), wave[0])

    def test_cannot_read_neighbor_step(self):
        raw = RawRead(FIXTURES / 'AC - STEP_1.raw')
        for trace in (raw.get_trace('V(out)'), raw.axis):
            for step in range(len(raw.steps)):
                length = len(trace.get_wave(step))
                for index in (length, length + 1, -length - 1):
                    with self.subTest(trace=trace.name, step=step, index=index):
                        with self.assertRaises(IndexError):
                            trace.get_point(index, step)

    def test_unstepped_indexing(self):
        raw = RawRead(FIXTURES / 'AC_1.raw')
        for trace in (raw.get_trace('V(out)'), raw.axis):
            wave = trace.get_wave()
            self.assertEqual(trace.get_point(-1), wave[-1])
            self.assertEqual(trace.get_point(0), wave[0])
            for bad_index in (None, 1.5, slice(1, 2)):
                with self.assertRaises(TypeError):
                    trace.get_point(bad_index)
            with self.assertRaises(IndexError):
                trace.get_point(len(wave))


if __name__ == '__main__':
    unittest.main()

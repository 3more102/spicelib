"""Regression for source identity during aligned RAW trace imports."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from spicelib import RawRead, RawWrite
from spicelib.raw.raw_write import Trace


class TestAlignedTraceSourceIdentity(unittest.TestCase):
    def test_repeated_aligned_import_preserves_original_trace(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'source.raw'
            source = RawWrite()
            time = np.arange(0., 6.)
            source.add_trace(Trace('time', time))
            source.add_trace(Trace('V(in)', 3 * time + 7))
            source.save(path)
            reader = RawRead(path)
            original = reader.get_trace('V(in)')
            original_values = original.get_wave().copy()
            for tag in ('a', 'b'):
                with self.subTest(tag=tag):
                    writer = RawWrite()
                    writer.add_trace(Trace('time', time))
                    writer.add_trace(Trace('V(ref)', 2 * time))
                    writer.add_traces_from_raw(reader, 'V(in)', force_axis_alignment=True, add_tag=tag)
                    self.assertEqual(original.name, 'V(in)')
                    self.assertIs(reader.get_trace('V(in)'), original)
                    np.testing.assert_array_equal(original.get_wave(), original_values)
                    target = Path(directory) / f'{tag}.raw'
                    writer.save(target)
                    exported = RawRead(target)
                    self.assertIn(f'V(in_{tag})', exported.get_trace_names())
                    np.testing.assert_allclose(exported.get_trace(f'V(in_{tag})').get_wave(),
                                               3 * exported.get_axis() + 7)
            self.assertEqual(reader.get_trace_names(), ['time', 'V(in)'])

    def test_two_queued_names_do_not_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'source.raw'
            source = RawWrite()
            time = np.arange(0., 8.)
            source.add_trace(Trace('time', time))
            source.add_trace(Trace('V(in)', 2 * time))
            source.save(path)
            reader = RawRead(path)
            writer = RawWrite()
            writer.add_trace(Trace('time', time))
            writer.add_traces_from_raw(reader, 'V(in)', force_axis_alignment=True, add_tag='a')
            writer.add_traces_from_raw(reader, 'V(in)', force_axis_alignment=True, add_tag='b')
            destination = Path(directory) / 'combined.raw'
            writer.save(destination)
            result = RawRead(destination)
            self.assertEqual(result.get_trace_names(), ['time', 'V(in_a)', 'V(in_b)'])
            for name in ('V(in_a)', 'V(in_b)'):
                np.testing.assert_allclose(result.get_trace(name).get_wave(), 2 * result.get_axis())


if __name__ == "__main__":
    unittest.main()

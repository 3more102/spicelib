import tempfile
import unittest
from pathlib import Path

import numpy as np
from spicelib import RawRead, RawWrite, Trace


class TestComplexRawWrite(unittest.TestCase):
    def test_default_ac_plot_name(self):
        for numtype in ('auto', 'complex'):
            with self.subTest(numtype=numtype):
                writer = RawWrite(numtype=numtype)
                writer.add_trace(Trace('frequency', [1+0j, 2+0j],
                                       numerical_type='complex'))
                self.assertEqual(writer.plot_name, 'AC Analysis')
                self.assertEqual(writer.flag_numtype, 'complex')

    def test_complex_raw_header_matches_interleaved_payload(self):
        frequency = np.array([100+0j, 1000+0j, 10000+0j])
        voltage = np.array([1+2j, -3+4j, 5-6j])
        current = np.array([-6+5j, 4-3j, 2+1j])
        for fast in (False, True):
            for encoding in ('utf_8', 'utf_16_le'):
                with self.subTest(fast=fast, encoding=encoding):
                    with tempfile.TemporaryDirectory() as directory:
                        writer = RawWrite(plot_name='AC Analysis',
                                          fastacces=fast, encoding=encoding)
                        writer.add_trace(Trace('frequency', frequency,
                                               numerical_type='complex'))
                        writer.add_trace(Trace('V(a)', voltage))
                        writer.add_trace(Trace('I(R1)', current, 'current'))
                        path = Path(directory) / 'ac.raw'
                        writer.save(path)
                        reader = RawRead(path)
                        self.assertNotIn('fastaccess', reader.get_raw_property('Flags').split())
                        np.testing.assert_array_equal(reader.get_wave('frequency'), frequency)
                        np.testing.assert_array_equal(reader.get_wave('V(a)'), voltage)
                        np.testing.assert_array_equal(reader.get_wave('I(R1)'), current)

    def test_real_fastaccess_is_preserved(self):
        for fast in (False, True):
            with self.subTest(fast=fast):
                with tempfile.TemporaryDirectory() as directory:
                    writer = RawWrite(fastacces=fast)
                    writer.add_trace(Trace('time', [0., 1., 2.]))
                    writer.add_trace(Trace('V(a)', [3., 4., 5.]))
                    path = Path(directory) / 'transient.raw'
                    writer.save(path)
                    reader = RawRead(path)
                    self.assertEqual('fastaccess' in reader.get_raw_property('Flags').split(), fast)
                    np.testing.assert_array_equal(reader.get_wave('time'), [0., 1., 2.])
                    np.testing.assert_array_equal(reader.get_wave('V(a)'), [3., 4., 5.])


if __name__ == "__main__":
    unittest.main()

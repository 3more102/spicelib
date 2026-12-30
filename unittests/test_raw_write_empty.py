from pathlib import Path
import tempfile
import unittest
import numpy as np
from spicelib import RawWrite, RawRead, Trace

class TestEmptyRawWrite(unittest.TestCase):
    def test_empty_writer_preserves_existing_file_and_does_not_create_one(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / 'existing.raw'
            absent = Path(folder) / 'absent.raw'
            original = b'original waveform bytes'
            existing.write_bytes(original)
            no_points = RawWrite()
            no_points.add_trace(Trace('time', [], numerical_type='double'))
            for writer in (RawWrite(), no_points):
                for path in (existing, absent):
                    with self.subTest(path=path, traces=len(writer._traces)):
                        with self.assertRaisesRegex(ValueError, 'at least one'):
                            writer.save(path)
                        if path == existing:
                            self.assertEqual(existing.read_bytes(), original)
                        else:
                            self.assertFalse(absent.exists())

    def test_populated_writer_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder) / 'populated.raw'
            writer=RawWrite()
            writer.add_trace(Trace('time', [0.,1.,2.]))
            writer.add_trace(Trace('V(out)', [1.,3.,2.]))
            writer.save(path)
            r=RawRead(path, traces_to_read="*")
            np.testing.assert_array_equal(r.get_axis(),[0.,1.,2.])
            np.testing.assert_array_equal(r.get_wave('V(out)'),[1.,3.,2.])

if __name__ == '__main__':
    unittest.main()

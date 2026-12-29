import csv
import io
import itertools
import tempfile
import unittest
from pathlib import Path

from spicelib.log.logfile_data import LogfileData


class LogfileTerminatorTest(unittest.TestCase):
    def test_export_file_bytes(self):
        with tempfile.TemporaryDirectory() as path:
            target = Path(path) / 'measurements.txt'
            correct = total = 0
            for delimiter, terminator, encoding, offset, prefix in itertools.product(
                    (',', '\t', ';'), ('\n', '\r\n', '\r'), ('utf-8', 'utf-16'), (-4, 5), (None, 'trial')):
                total += 1
                with self.subTest(delimiter=delimiter, terminator=terminator, encoding=encoding, offset=offset, prefix=prefix):
                    dataset = LogfileData(dataset={'v': [offset, offset + 4], 'vec': [[1, 2], [3, 4]]})
                    rows = [['step', 'v', 'vec_0', 'vec_1'], [1, offset, 1, 2], [2, offset + 4, 3, 4]]
                    s = io.StringIO(newline='')
                    writer = csv.writer(s, delimiter=delimiter, lineterminator=terminator)
                    if target.exists():
                        target.unlink()
                    dataset.export_data(str(target), encoding=encoding, value_separator=delimiter, line_terminator=terminator)
                    writer.writerows(rows)
                    if prefix is not None:
                        dataset.export_data(str(target), encoding=encoding, append_with_line_prefix=prefix,
                                            value_separator=delimiter, line_terminator=terminator)
                        writer.writerows([['user info'] + rows[0]] + [[prefix] + r for r in rows[1:]])
                    self.assertEqual(target.read_bytes(), s.getvalue().encode(encoding))
                    correct += 1
            print(f'{correct}/{total} byte-level export comparisons')

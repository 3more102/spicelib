import tempfile
import unittest
from pathlib import Path
from spicelib.log.logfile_data import split_line_into_values
from spicelib.log.qspice_log_reader import QspiceLogReader


class MeasurementSeparatorsTest(unittest.TestCase):
    def test_explicit_separators_after_group_or_whitespace(self):
        cases = {
            "1 , 2": [1, 2],
            "1 ; 2": [1, 2],
            "(1,2),3": [[1, 2], 3],
            "[1 2] ; 3": [[1, 2], 3],
            "{(1,2), [3,4]},5": [[[1, 2], [3, 4]], 5],
            "1 2,3": [1, 2, 3],
            "1 , ,2": [1, None, 2],
            "(1,2),,3": [[1, 2], None, 3],
            "1,,2": [1, None, 2],
            ",1": [None, 1],
            "1,2,": [1, 2],
            "(1,2) 3": [[1, 2], 3],
        }
        for data, expected in cases.items():
            with self.subTest(data=data):
                self.assertEqual(split_line_into_values(data), expected)

    def test_actual_qpost_dataset_no_phantom_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "case.log"
            meas_path = log_path.with_suffix(".meas")
            log_path.write_text("")
            meas_path.write_text(
                ".meas tran gain MAX v(out)\n"
                "(1,2), 3\n"
                "(4,5) ; 6\n",
                encoding="utf8")
            reader = QspiceLogReader(str(log_path), read_measures=False)
            reader.parse_meas_file(meas_path)
            self.assertEqual(reader.dataset, {
                "gain": [[1, 2], [4, 5]], "gain_1": [3, 6]
            })


if __name__ == "__main__":
    unittest.main()

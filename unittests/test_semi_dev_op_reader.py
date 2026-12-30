"""Whitespace and device-table boundaries in semiconductor OP logs."""
import tempfile
import unittest
from pathlib import Path

from spicelib.log.semi_dev_op_reader import opLogReader


class SemiconductorOPTests(unittest.TestCase):
    def read(self, body):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "op.log"
            path.write_text("Circuit: sample\nSemiconductor Device Operating Points:\n" + body)
            return opLogReader(str(path))

    def test_indented_and_trailing_whitespace(self):
        expected = {'diodes': {'D1': {'Model': 'M1', 'Id': -1e-8, 'Gmb': 0.5},
                               'D2': {'Model': 'M2', 'Id': 2e-8, 'Gmb': 0.25}}}
        for indent in ("", " ", "\t", "  \t"):
            for tail in ("", " ", "\t"):
                with self.subTest(indent=indent, tail=tail):
                    lines = ("Name: D1 D2", "Model: M1 M2", "Id: -1e-8 2e-8", "Gmb 0.5 0.25")
                    self.assertEqual(self.read(" --- Diodes ---\n" + "\n".join(
                        indent + line + tail for line in lines) + "\n"), expected)

    def test_rows_require_current_device_header(self):
        expected = {'diodes': {'D1': {'Id': 0.1}},
                    'bipolar transistors': {'Q1': {'Ic': 0.2}}}
        text = ("Name: stray\nId: -1\n"
                "--- Diodes ---\nName: D1\nId: 0.1\n"
                "--- Bipolar Transistors ---\nIc: 99\nName: Q1\nIc: 0.2\n")
        self.assertEqual(self.read(text), expected)


if __name__ == "__main__":
    unittest.main()

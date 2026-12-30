"""Step queries honor SPICE's case-insensitive identifiers."""
from pathlib import Path
import unittest

from spicelib import RawRead


FIXTURES = Path(__file__).resolve().parents[1] / "examples" / "testfiles"


class RawStepCaseTest(unittest.TestCase):
    def test_lt_and_qspice_case_variants(self):
        for name in ("TRAN - STEP_1.raw", "QSPICE_TRAN - STEP_1.qraw"):
            with self.subTest(file=name):
                raw = RawRead(FIXTURES / name)
                self.assertEqual(raw.get_steps(VIN=1), [0, 2])
                self.assertEqual(raw.get_steps(Vin=10, R1=1000), [1])
                self.assertEqual(raw.get_steps(r1=10000, vIN=10), [3])
                self.assertEqual(raw.get_steps(Missing=1), [])
                self.assertEqual(raw.get_steps(VIN=1, vin=10), [])

    def test_exact_spellings_and_order(self):
        raw = RawRead(FIXTURES / "TRAN - STEP_1.raw")
        self.assertEqual(list(raw.get_steps()), [0, 1, 2, 3])
        self.assertEqual(raw.get_steps(vin=1), [0, 2])
        self.assertEqual(raw.get_steps(r1=1000), [0, 1])
        self.assertEqual(raw.get_steps(vin=20), [])


if __name__ == "__main__":
    unittest.main()

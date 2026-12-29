import unittest

from spicelib.utils.float_unit import float_unit


class TestRmsUnits(unittest.TestCase):
    def test_current_and_voltage_are_distinct(self):
        for token, unit in (("ARMS", "Arms"), ("VRMS", "Vrms")):
            for numeric in (0.5, 2.0, -3.0, 1200.0):
                with self.subTest(token=token, numeric=numeric):
                    for value in (float_unit(numeric, token), float_unit(f"{numeric:g}{token}")):
                        self.assertEqual(value.unit, unit)
                        self.assertEqual(value.unit_long, unit)
                        cleaned = str(value.clean())
                        self.assertTrue(cleaned.endswith(unit))
                        reparsed = float_unit(cleaned)
                        self.assertEqual(reparsed.unit, unit)
                        self.assertEqual(float(reparsed), numeric)

    def test_clean_is_idempotent_and_ordinary_units_preserved(self):
        for token, expected in (("0.5Arms", "Arms"), ("0.5Vrms", "Vrms"),
                                ("2A", "A"), ("2V", "V")):
            with self.subTest(token=token):
                value = float_unit(token)
                self.assertEqual(value.unit, expected)
                self.assertEqual(str(value.clean()), str(value.clean()))


if __name__ == "__main__":
    unittest.main()

"""The permissive engineering parser should recover from a missing number."""
import math
import unittest

from spicelib.utils.float_unit import parse_value, scan_eng, to_float


class TestParseValueInvalid(unittest.TestCase):
    def test_missing_number_permissive(self):
        for token in ('R', 'Ohm', 'abc', 'NaN', 'inf', 'OPEN', 'V',
                      'k', 'Meg', 'Ω', 'µ', '  V  ', '☃', ''):
            with self.subTest(token=token):
                value, unit = parse_value(token, accept_invalid=True)
                self.assertTrue(math.isnan(value))
                self.assertEqual(unit, '')

    def test_invalid_strict(self):
        for token in ('R', 'Open', 'Ω', '  Hz ', ''):
            with self.subTest(token=token):
                with self.assertRaises(ValueError):
                    parse_value(token, accept_invalid=False)
                with self.assertRaises(ValueError):
                    scan_eng(token)
                self.assertEqual(to_float(token), token)

    def test_valid_engineering_tokens(self):
        for token, expected in [('12', (12, '')), ('42V', (42, 'V')),
                                ('2k2', (2200, '')), (' 4R7 ', (4.7, 'Ω')),
                                ('1.2E-3 A', (0.0012, 'A')),
                                ('33Meg', (33000000, ''))]:
            with self.subTest(token=token):
                self.assertEqual(parse_value(token, accept_invalid=False), expected)
                self.assertEqual(parse_value(token, accept_invalid=True), expected)


if __name__ == '__main__':
    unittest.main()

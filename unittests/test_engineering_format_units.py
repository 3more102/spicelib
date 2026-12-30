"""Engineering formatter should preserve float_unit's stored unit."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from spicelib import SpiceEditor
from spicelib.utils.float_unit import float_unit, format_eng, scan_eng


class EngineeringFormatUnitsTest(unittest.TestCase):
    def test_numeric_units(self):
        for value, unit, expected in (
                (0, 'V', '0V'), (47e-6, 'F', '47uF'),
                (-2.2e3, 'A', '-2.2kA'), (12.5, 'Hz', '12.5Hz'),
                (5e-9, 'H', '5nH')):
            with self.subTest(value=value, unit=unit):
                tagged = float_unit(value, unit)
                self.assertEqual(format_eng(tagged), expected)
                self.assertEqual(str(tagged), expected)
                self.assertAlmostEqual(scan_eng(expected) / value if value else scan_eng(expected),
                                       1 if value else 0)

    def test_clean_and_original_representation(self):
        tagged = float_unit('2.2KV')
        self.assertEqual(str(tagged), '2.2KV')
        self.assertEqual(format_eng(tagged), '2.2kV')
        self.assertEqual(str(tagged.clean()), '2.2kV')
        tagged.unit = 'A'
        self.assertEqual(format_eng(tagged), '2.2kA')
        self.assertEqual(str(tagged), '2.2kA')

    def test_unitless_controls(self):
        for value, expected in ((0, '0'), (1, '1'), (5e-9, '5n'),
                                (47e-6, '47u'), (-2.2e3, '-2.2k')):
            with self.subTest(value=value):
                self.assertEqual(format_eng(value), expected)
                self.assertEqual(format_eng(float_unit(value)), expected)
                self.assertEqual(str(float_unit(value)), expected)

    def test_editor_save_and_reopen(self):
        with TemporaryDirectory() as td:
            source = Path(td) / 'input.net'
            target = Path(td) / 'output.net'
            source.write_text('* simple\nC1 n 0 1u\nV1 n 0 1\n.end\n')
            editor = SpiceEditor(source)
            editor.set_component_value('C1', float_unit(47e-6, 'F'))
            editor.set_component_value('V1', float_unit(2.2, 'V'))
            editor.save_netlist(target)
            reopened = SpiceEditor(target)
            self.assertEqual(reopened.get_component_value('C1'), '47uF')
            self.assertEqual(reopened.get_component_value('V1'), '2.2V')


if __name__ == '__main__':
    unittest.main()

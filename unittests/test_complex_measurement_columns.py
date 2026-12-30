"""Derived magnitude/phase columns must not overwrite input measurements."""
import math
import tempfile
import unittest
from pathlib import Path
from spicelib.log.logfile_data import LogfileData, LTComplex
from spicelib.log.ltsteps import LTSpiceLogReader


class TestComplexMeasurementColumns(unittest.TestCase):
    def test_actual_log_collision_is_atomic(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'measure.log'
            path.write_text('Circuit: example\nfirst=(1,0)\nfoo=(3,4)\nfoo_mag=99\n',encoding='utf-8')
            log=LTSpiceLogReader(str(path),encoding='utf-8')
            before=dict(log.dataset)
            with self.assertRaisesRegex(ValueError,'foo_mag'):
                log.obtain_amplitude_and_phase_from_complex_values()
            self.assertEqual(dict(log.dataset),before)
            self.assertEqual(log.get_measure_value('foo_mag'),99)
            self.assertNotIn('first_mag',log.dataset)

    def test_case_and_step_name_conflicts(self):
        for data,steps,name in [({'foo':[LTComplex('(3,4)')],'FOO_PH':[100]}, {}, 'foo_ph'),
                                ({'foo':[LTComplex('(3,4)')]},{'foo_mag':[20]},'foo_mag')]:
            with self.subTest(name=name):
                log=LogfileData(step_set=steps,dataset=data)
                before=dict(log.dataset)
                with self.assertRaisesRegex(ValueError,name):
                    log.split_complex_values_on_datasets()
                self.assertEqual(dict(log.dataset),before)
                self.assertEqual(log.stepset,steps)

    def test_valid_expansion_and_repeat_are_idempotent(self):
        values=[LTComplex('(3,4)'),LTComplex('(-2,0)')]
        log=LogfileData(dataset={'foo':values,'other':[9,10]})
        log.obtain_amplitude_and_phase_from_complex_values()
        self.assertEqual(log.dataset['foo_mag'],[5.,2.])
        self.assertEqual(log.dataset['foo_ph'],[math.degrees(math.atan2(4,3)),180.])
        before=dict(log.dataset)
        log.split_complex_values_on_datasets()
        self.assertEqual(dict(log.dataset),before)
        self.assertIs(log.dataset['foo'],values)


if __name__ == '__main__':
    unittest.main()

"""Resetting analysis tolerances also resets prefix-wide defaults."""
import tempfile
import unittest
from pathlib import Path
from spicelib import SpiceEditor
from spicelib.sim.tookit.montecarlo import Montecarlo
from spicelib.sim.tookit.worst_case import WorstCaseAnalysis
from spicelib.sim.tookit.tolerance_deviations import DeviationType

NET = """* passive components
R1 a 0 1k
R2 b 0 2k
C1 a 0 1u
L1 b 0 1m
V1 a 0 1
I1 b 0 1m
.param X=1
.end
"""

class TestToleranceResetDefaults(unittest.TestCase):
    def test_reset_clears_prefix_defaults(self):
        for cls in (Montecarlo, WorstCaseAnalysis):
            with self.subTest(cls=cls), tempfile.TemporaryDirectory() as tmp:
                f = Path(tmp)/"test.net"
                f.write_text(NET)
                obj = cls(SpiceEditor(f))
                obj.set_tolerances({p: 0.12 for p in "RCLVI"})
                obj.set_tolerance("R1", 0.2)
                obj.set_parameter_deviation("X", 0, 2)
                self.assertEqual(obj.get_component_value_deviation_type("R1")[1].tolerance, 0.2)
                self.assertEqual(obj.get_component_value_deviation_type("R2")[1].tolerance, 0.12)
                obj.reset_tolerances()
                self.assertEqual(obj.device_deviations, {})
                self.assertEqual(obj.parameter_deviations, {})
                for ref in ("R1", "R2", "C1", "L1", "V1", "I1"):
                    with self.subTest(ref=ref):
                        self.assertIs(obj.get_component_value_deviation_type(ref)[1].typ, DeviationType.none)
                obj.set_tolerance("C", 0.3)
                self.assertEqual(obj.get_component_value_deviation_type("C1")[1].tolerance, 0.3)
                self.assertIs(obj.get_component_value_deviation_type("R2")[1].typ, DeviationType.none)

if __name__ == "__main__":
    unittest.main()

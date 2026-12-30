"""Aggregating simulation logs must not mutate the contributing logs."""
import unittest
from copy import deepcopy
from pathlib import Path
from spicelib.log.ltsteps import LTSpiceLogReader
from spicelib.sim.tookit.sim_analysis import SimAnalysis

class TestSimAnalysisLogOwnership(unittest.TestCase):
    def test_repeated_aggregation_preserves_parsed_steps(self):
        path = Path(__file__).resolve().parents[1] / "examples/testfiles/TRAN - STEP_1.log"
        first = LTSpiceLogReader(path)
        second = LTSpiceLogReader(path)
        original_steps = deepcopy(first.stepset)
        original_data = deepcopy(first.dataset)
        for _ in range(2):
            analysis = SimAnalysis(None)
            analysis.add_log_data(first)
            analysis.add_log_data(second)
            for key, values in original_steps.items():
                with self.subTest(key=key):
                    self.assertEqual(analysis.log_data.stepset[key], values * 2)
                    self.assertEqual(first.stepset[key], values)
                    self.assertEqual(second.stepset[key], values)
                    self.assertIsNot(analysis.log_data.stepset[key], first.stepset[key])
            self.assertEqual(analysis.log_data.dataset,
                             {key: values*2 for key,values in original_data.items()})
            self.assertEqual(first.dataset, original_data)
            self.assertEqual(analysis.log_data.step_count, 8)

if __name__ == "__main__":
    unittest.main()

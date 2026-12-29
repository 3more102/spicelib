import itertools
import tempfile
import unittest
from pathlib import Path

from spicelib import SpiceEditor
from spicelib.sim.sim_stepping import SimStepper
from spicelib.utils.sweep_iterators import sweep


class RecordingRunner:
    """Record configurations; no external simulator is launched."""

    def __init__(self):
        self.rows = []
        self.waits = 0

    def run(self, editor, **kwargs):
        self.rows.append(tuple(editor.get_component_floatvalue(f"R{i}")
                               for i in (1, 2)))

    def wait_completion(self):
        self.waits += 1


class TestSimStepperIterators(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "circuit.net"
        self.path.write_text("* sweep\nR1 a 0 1\nR2 b 0 2\n.end\n")

    def make_stepper(self, x, y):
        runner = RecordingRunner()
        stepper = SimStepper(SpiceEditor(self.path), runner)
        stepper.add_value_sweep("R1", x)
        stepper.add_value_sweep("R2", y)
        return stepper, runner

    def test_count_does_not_consume_generators(self):
        stepper, runner = self.make_stepper(iter([1, 2]), (n for n in (10, 20, 30)))
        expected = list(itertools.product((1, 2), (10, 20, 30)))
        self.assertEqual(stepper.total_number_of_simulations(), 6)
        self.assertEqual(stepper.total_number_of_simulations(), 6)
        stepper.run_all()
        self.assertEqual(runner.rows, expected)
        stepper.run_all()
        self.assertEqual(runner.rows, expected * 2)

    def test_inner_iterator_restarts_for_every_outer_value(self):
        stepper, runner = self.make_stepper([1, 2], iter([10, 20, 30]))
        stepper.run_all()
        self.assertEqual(runner.rows, list(itertools.product((1, 2), (10, 20, 30))))

    def test_empty_dimensions_predict_zero_runs(self):
        for x, y in (([], [10, 20]), ([1, 2], []), ([], [])):
            with self.subTest(x=x, y=y):
                stepper, runner = self.make_stepper(x, y)
                self.assertEqual(stepper.total_number_of_simulations(), 0)
                stepper.run_all()
                self.assertEqual(runner.rows, [])

    def test_reiterable_sweeps_and_no_dimensions(self):
        ramp = sweep(1, 2, 1)
        stepper, runner = self.make_stepper(ramp, [10, 20])
        self.assertIs(stepper.iter_list[0].iter, ramp)
        self.assertEqual(stepper.total_number_of_simulations(), 4)
        stepper.run_all()
        self.assertEqual(runner.rows, [(1, 10), (1, 20), (2, 10), (2, 20)])
        runner = RecordingRunner()
        stepper = SimStepper(SpiceEditor(self.path), runner)
        self.assertEqual(stepper.total_number_of_simulations(), 1)
        stepper.run_all()
        self.assertEqual(runner.rows, [(1, 2)])


if __name__ == "__main__":
    unittest.main()

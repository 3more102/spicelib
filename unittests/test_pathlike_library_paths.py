import tempfile
import unittest
from pathlib import Path

from spicelib import SpiceEditor


class TestPathLikeLibraryPaths(unittest.TestCase):
    def test_library_lookup_accepts_pathlike(self):
        previous = SpiceEditor.custom_lib_paths
        try:
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                lib = root / 'library folder'
                lib.mkdir()
                (lib / 'qualified.lib').write_text(
                    '.subckt customcell in out\nR1 in out 1234\n.ends customcell\n')
                net = root / 'test.net'
                net.write_text('* example\n.include qualified.lib\n'
                               'X1 a 0 customcell\n.end\n')
                for paths in ((str(lib),), (lib,), ([lib],),
                              ([str(root), lib],)):
                    with self.subTest(paths=paths):
                        SpiceEditor.set_custom_library_paths(*paths)
                        self.assertIn(str(lib), SpiceEditor.custom_lib_paths)
                        editor = SpiceEditor(net)
                        self.assertEqual(editor.get_component_value('X1:R1'),
                                         '1234')
        finally:
            SpiceEditor.custom_lib_paths = previous

    def test_missing_paths_and_replacement(self):
        previous = SpiceEditor.custom_lib_paths
        try:
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                SpiceEditor.set_custom_library_paths(root, root/'missing')
                self.assertEqual(SpiceEditor.custom_lib_paths, [str(root)])
                SpiceEditor.set_custom_library_paths()
                self.assertEqual(SpiceEditor.custom_lib_paths, [])
        finally:
            SpiceEditor.custom_lib_paths = previous


if __name__ == '__main__':
    unittest.main()

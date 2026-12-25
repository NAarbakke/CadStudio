"""The overlap measurement behind tools/model_check.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations"))


class CommonVolume(unittest.TestCase):
    def test_leaves_its_inputs_unchanged(self):
        """A boolean that altered them made later tests of the same part miss a 0.5 mm overlap and take gigabytes."""
        import build123d as bd
        from build123d.persistence import serialize_shape
        from compare import common_volume
        a, b = bd.Box(10, 10, 10), bd.Pos(9.99995, 0, 0) * bd.Box(10, 8, 8)      # touching, within the fuzz
        before = [serialize_shape(s.wrapped) for s in (a, b)]
        self.assertAlmostEqual(common_volume(a, b, 1e-4), 0, places=1)
        self.assertEqual(before, [serialize_shape(s.wrapped) for s in (a, b)])
        self.assertAlmostEqual(common_volume(a, bd.Pos(9.5, 0, 0) * bd.Box(10, 8, 8), 1e-4), 32, places=3)


if __name__ == "__main__":
    unittest.main()

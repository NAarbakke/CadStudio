"""Check the SolidCraft importer's planning and comparison without running SolidCraft or cad."""
import json
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from integrations.solidcraft import solidcraft_import as sc


def write_glb(path, doc):
    data = json.dumps(doc).encode()
    data += b" " * (-len(data) % 4)
    path.write_bytes(struct.pack("<4s3I4s", b"glTF", 2, 20 + len(data), len(data), b"JSON") + data)


class SolidCraftImportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.enterContext(patch.object(sc, "MODELS", self.root))
        self.step = self.root / "example" / "STEP" / "example.step"
        self.step.parent.mkdir(parents=True)
        self.step.touch()
        self.args = SimpleNamespace(models=["example"], out=None, preview=False, force=False)

    def test_name_and_path_share_the_model_folder(self):
        dest = self.root / "example" / "SolidCraft" / "example.sc"
        for value in ("example", str(self.step)):
            self.assertEqual(sc.paths(value), (self.step, None, dest))
        glb = self.root / "example" / "GLB" / "example.glb"
        glb.parent.mkdir()
        glb.touch()
        self.assertEqual(sc.paths("example")[1], glb)
        self.assertFalse(dest.parent.exists())

    def test_refuse_missing_export_and_invalid_name(self):
        with self.assertRaisesRegex(ValueError, "cad run"):
            sc.paths("missing")
        for invalid in ("..", "../example", "example.glb"):
            with self.assertRaises(ValueError):
                sc.paths(invalid)

    def test_collisions_and_existing_files_guarded(self):
        dest = sc.jobs(self.args)[0][2]
        dest.parent.mkdir()
        dest.touch()
        with self.assertRaisesRegex(ValueError, "exists"):
            sc.jobs(self.args)
        self.args.force = True
        self.assertEqual(len(sc.jobs(self.args)), 1)
        self.args.models *= 2
        with self.assertRaisesRegex(ValueError, "Two inputs"):
            sc.jobs(self.args)

    def test_looks_and_assignments(self):
        glb = self.root / "part.glb"
        steel = {"name": "Steel", "pbrMetallicRoughness": {
            "baseColorFactor": [1, 0, 0.215861, 1], "metallicFactor": 0.5, "roughnessFactor": 0.01}}
        write_glb(glb, {
            "nodes": [{"name": "group"}, {"name": "group/bolts", "mesh": 0}, {"name": "group/prop<As_Made>", "mesh": 0},
                      {"name": "group/mixed", "mesh": 1}],
            "meshes": [{"primitives": [{"material": 0}]}, {"primitives": [{"material": 0}, {"material": 1}]}],
            "materials": [steel, {"name": "Other"}]})
        found = sc.looks(glb)
        look = {"name": "Steel", "color": "#ff0080", "pbr": {"metallic": 0.5, "roughness": 0.045, "dielectric_ior": 1.5}}
        self.assertEqual(found, {"bolts": look, "prop_As_Made_": look})
        steps, bare = sc.assignments(["bolts", "bolts (2)", "mixed"], found)
        self.assertEqual(steps, [{"command": "appearance.assign", "params": {"bodies": ["bolts", "bolts (2)"], **look}}])
        self.assertEqual(bare, ["mixed"])

    def test_compare_parts(self):
        source = {"case": (1000, (5, 0, 0), 100), "bolts": (20, (0, 0, 0), 100), "spacer": (14, (1, 0, 0), 10)}
        with patch.object(sc, "measure", lambda shape, eps: shape):
            self.assertEqual(sc.compare_parts(source, {**source, "case": (1000.5, (5.15, 0, 0), 100)}, 0.001), {})
            wrong = {"case": (1000, (9, 0, 0), 100), "bolts": (10, (0, 0, 0), 100), "extra": (1, (0, 0, 0), 1)}
            found = sc.compare_parts(source, wrong, 0.001)
        self.assertEqual(set(found), {"case", "bolts", "spacer", "extra"})
        for name, expected in (("case", "centroid 4.000"), ("bolts", "volume"), ("spacer", "missing"), ("extra", "not in")):
            self.assertIn(expected, found[name])

    def test_own_difference(self):
        def body(volume, x=0):
            return {"volume_mm3": volume, "center_of_mass": [x, 0, 0]}
        with patch.object(sc, "measure", lambda shapes, eps: shapes[0]):
            one, two = [(20, (1, 0, 0), 10)], [(7, (1, 0, 0), 10), (7, (2, 0, 0), 10)]
            self.assertIsNone(sc.own_difference(one, [body(10, 0), body(10, 2)], 0.001))
            self.assertIn("centroid", sc.own_difference(one, [body(20, 5)], 0.001))
            self.assertIn("volume", sc.own_difference(one, [body(5, 1)], 0.001))
            self.assertIsNone(sc.own_difference(two, [body(7)], 0.001))
            self.assertIn("volume", sc.own_difference(two, [body(9)], 0.001))
            self.assertIn("missing", sc.own_difference(one, [], 0.001))
            self.assertIn("open", sc.own_difference(one, [body(None)], 0.001))

    def test_coarse_mismatch_is_measured_again(self):
        steps = []

        def measure(shape, eps):
            steps.append(eps)
            return (100 + (shape == "design") * eps * 1000, (0, 0, 0), 10)
        with patch.object(sc, "measure", measure):
            self.assertEqual(sc.compare_parts({"pipe": "step"}, {"pipe": "design"}, 0.001), {})
        self.assertEqual(steps, [1e-3, 1e-3, 1e-4, 1e-4])

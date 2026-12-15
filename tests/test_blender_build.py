"""Check the Blender batch launcher without importing bpy or building CAD."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from integrations.blender import blender_build


class BlenderBuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.enterContext(patch.object(blender_build, "MODELS", self.root))
        self.glb = self.root / "example" / "GLB" / "example.glb"
        self.glb.parent.mkdir(parents=True)
        self.glb.touch()
        self.args = SimpleNamespace(models=["example"], out=None, render=False, force=False)

    def test_name_and_path_share_the_model_folder(self):
        dest = self.root / "example" / "Blender" / "example.blend"
        for value in ("example", str(self.glb)):
            self.assertEqual(blender_build.paths(value), (self.glb, dest))
        self.assertFalse(dest.parent.exists())

    def test_standalone_glb_and_output_override(self):
        glb = self.root / "my part.GLB"
        glb.touch()
        self.assertEqual(blender_build.paths(str(glb))[1], self.root / "Blender" / "my part.blend")
        self.args.out = self.root / "review"
        self.assertEqual(blender_build.jobs(self.args), [(self.glb, self.args.out / "example.blend")])

    def test_refuse_missing_export_and_invalid_name(self):
        with self.assertRaisesRegex(ValueError, "cad run"):
            blender_build.paths("missing")
        for invalid in ("..", "../example", "example.step"):
            with self.assertRaises(ValueError):
                blender_build.paths(invalid)

    def test_colliding_stems_rejected_even_with_force(self):
        second = self.root / "example.glb"
        second.touch()
        self.args.models.append(str(second))
        self.args.out = self.root / "review"
        self.args.force = True
        with self.assertRaisesRegex(ValueError, "Two inputs"):
            blender_build.jobs(self.args)

    def test_existing_files_guarded(self):
        _, dest = blender_build.jobs(self.args)[0]
        dest.parent.mkdir()
        dest.with_suffix(".png").touch()
        self.assertEqual(len(blender_build.jobs(self.args)), 1)
        self.args.render = True
        with self.assertRaisesRegex(ValueError, "png exists"):
            blender_build.jobs(self.args)
        dest.touch()
        with self.assertRaisesRegex(ValueError, "blend exists"):
            blender_build.jobs(self.args)
        self.args.force = True
        self.assertEqual(len(blender_build.jobs(self.args)), 1)

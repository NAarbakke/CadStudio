"""Fast checks of the visible changes, without rebuilding the whole engines."""
import importlib.util
import math
from pathlib import Path
import unittest


def model(name):
    path = Path(__file__).resolve().parents[1] / "models" / name / "src" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def part(module, label, solids=1):
    from lib.shapes import build
    ops = next(ops for name, _, ops in module.parts() if name == label)
    shape = build(ops)
    if not shape.is_valid or len(shape.solids()) != solids:
        raise AssertionError(f"{label} should have {solids} valid solids")
    return shape


class DisplayRefinements(unittest.TestCase):
    def test_e3_panel_is_recessed_and_skin_survives(self):
        ge = model("ge_e3_turbofan")
        cowl = part(ge, "fan_frame_cowl")

        def in_skin(x, angle, depth):
            r = ge.NAC_MAX_R - depth
            return cowl.is_inside((x, r * math.cos(math.radians(angle)), r * math.sin(math.radians(angle))))

        self.assertFalse(in_skin(365, 106, 3))
        self.assertTrue(in_skin(365, 106, 11))
        self.assertTrue(in_skin(420, 106, 3))
        self.assertFalse(in_skin(619, 100, 4))
        self.assertTrue(in_skin(592.5, 100, 4))

    def test_e3_pylon_tapers_in_plan(self):
        pylon = part(model("ge_e3_turbofan"), "pylon")
        self.assertTrue(pylon.is_inside((-600, 1280, 45)))
        self.assertFalse(pylon.is_inside((-600, 1280, 110)))
        self.assertTrue(pylon.is_inside((350, 1280, 110)))

    def test_e3_mixer_faces_outward(self):
        """The quick .volume has the wrong sign on this skin, which once turned the solid inside out in the exports."""
        mixer = part(model("ge_e3_turbofan"), "mixer")
        from lib.shapes import exact_volume
        from OCP.TopAbs import TopAbs_REVERSED
        solid = mixer.solids()[0]
        self.assertGreater(exact_volume(solid, 1e-4), 5e6)
        self.assertNotEqual(solid.wrapped.Orientation(), TopAbs_REVERSED)

    def test_oreshnik_nose_is_smooth_and_its_tiles_lie_on_it(self):
        o = model("oreshnik")
        fairing = part(o, "nose_fairing")
        self.assertLess(len(fairing.faces()), 20)          # one arc, not a stack of cones
        from lib.shapes import build
        row = next(ops for name, _, ops in o.parts() if name == "fairing_tiles")[0]
        tile = build([(*row[:4], 1, row[5])]).solids()[0]  # one tile of the first row
        self.assertLess(fairing.distance_to(tile), 1e-4)
        self.assertLess(sum(s.volume for s in (fairing & tile or ())), 1e-3)
        x = tile.center().X
        self.assertAlmostEqual(math.hypot(tile.center().Y, tile.center().Z), o.nose_r(x), delta=8)

    def test_lewis_housing_has_relief_and_lid(self):
        housing = part(model("nasa_lewis_small_turbojet"), "fuel_control")
        self.assertFalse(housing.is_inside((320, 174, 48)))
        self.assertTrue(housing.is_inside((320, 163, 52)))
        self.assertTrue(housing.is_inside((197, 187, 40)))

    def test_tunnel_pivot_overhangs_flat_link(self):
        naca = model("naca_lewis_16in_ramjet")
        support = part(naca, "tunnel_mounts", solids=2)
        self.assertTrue(support.is_inside((24.6*naca.IN, -8.1*naca.IN, 1.2*naca.IN)))
        self.assertFalse(support.is_inside((24.6*naca.IN, -12*naca.IN, 1.2*naca.IN)))

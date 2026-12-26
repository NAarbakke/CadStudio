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

    def test_ss_27_shares_the_oreshnik_stages(self):
        o, m = model("oreshnik"), model("ss_27")

        def plain(module):
            """{label: (finish, ops without their names)}; a radius given as a function becomes the radii it gives."""
            return {label: (finish, [(op[0], *([v(p) for p in op[2]] if callable(v) else v for v in op[2:])) for op in ops])
                    for _, label, finish, ops in module.SPEC}

        theirs, ours = plain(o), plain(m)
        same = {"case", "closure", "closure_bolts", "grain", "igniter", "nozzle_flange", "nozzle_flange_bolts", "nozzle"}
        for here, there in ((3, 2), (2, 1)):
            for name in same:
                self.assertEqual(ours[f"stage{here}_{name}"], theirs[f"stage{there}_{name}"], name)
        for name in ("nose_fairing", "ic_shell", "pbv_shell", "joint_dashes", "alignment_marks"):
            self.assertEqual(ours[name], theirs[name])
        self.assertEqual(ours["fairing_tiles"][1][:-1], theirs["fairing_tiles"][1])  # cleared round the fitting, no more
        interstage, case = part(m, "interstage"), part(m, "stage1_case")
        self.assertAlmostEqual(interstage.bounding_box().min.X, o.SKIRT, delta=0.01)  # behind the 2nd stage's skirt
        self.assertAlmostEqual(case.bounding_box().max.Y, 930, delta=0.01)
        self.assertGreater(case.bounding_box().min.X, o.LENGTH + 500)                 # clear of the 2nd stage's nozzle

    def test_ss_27_marks_measured_in_photographs(self):
        m = model("ss_27")
        for label, elevation, length in (("fairing_fitting", 22, 320), ("stage1_stripe", -93, 5976)):
            shape = part(m, label)
            c, box = shape.center(), shape.bounding_box()
            self.assertAlmostEqual(math.degrees(math.atan2(c.Y, -c.Z)), elevation, delta=0.5)  # -Z is the side the drawing shows
            self.assertAlmostEqual(box.size.X, length, delta=1)
        case, skirt = part(m, "stage1_case"), part(m, "aft_skirt")  # these two overlapped at first
        self.assertFalse(case.is_inside((m.AFT_JOINT + 1, 915.3, 0)))
        self.assertTrue(skirt.is_inside((m.AFT_JOINT + 10, 920, 0)))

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

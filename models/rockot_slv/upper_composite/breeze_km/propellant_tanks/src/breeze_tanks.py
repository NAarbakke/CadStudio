# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Propellant tanks of the Breeze-KM. Units mm, vehicle frame.

One conical shell with a common bulkhead: UDMH in front, N2O4 behind and round the recess for the main engine (user's guide, 2.1.3
and Figure 2-2, which gives the outline, the rings and the rollers). The common bulkhead stands at the drawn bands, which leaves room
for the stated 1,665 kg of UDMH and 3,310 kg of N2O4. Plate thicknesses, ribs and pipes are assumed. The propellants are modelled as solid volumes.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import EQ_END, Dome, at, component, fit, ring, turned

T = 6.0                                         # wall
SHELL = (7726.0, 8589.0)                        # conical shell between the two rings
LOW = 8666.0                                    # aft end of the lower ring


def outer(x):
    return 1032.0 + 0.1275 * (x - SHELL[0])


FRONT = Dome(7308.0, 7700.0, 1029.0)
COMMON = Dome(8309.0, 7958.0, outer(7958) - T)
AFT = Dome(9150.0, LOW, 1136.0)
R_MOUTH, R_TOP, X_TOP = 490.0, 270.0, 8335.0    # recess for the engine: mouth in the aft bulkhead, closed front end
X_MOUTH = AFT.x(R_MOUTH)
COVER = 10.0                                    # outside of the black cover on the aft bulkhead, measured along X


def recess(x):
    """Outer radius of the recess wall."""
    return R_TOP + (x - X_TOP) / (X_MOUTH - X_TOP) * (R_MOUTH - R_TOP)


def recess_in(x):
    """Inner radius of the recess wall."""
    return recess(x - T) - T


def aft_ball(dx=COVER):
    """The sphere that the aft bulkhead (or its cover) is part of, for parts that stand on it."""
    return bd.Pos(AFT.apex - AFT.rho + dx, 0, 0) * bd.Sphere(AFT.rho)


def band(x, w, h):
    """Ring on the conical shell."""
    return [(x - w / 2, outer(x - w / 2)), (x + w / 2, outer(x + w / 2)), (x + w / 2, outer(x + w / 2) + h), (x - w / 2, outer(x - w / 2) + h)]


def line(angle, dia, x0, x1):
    """A pipe along the shell, resting on the bands."""
    lift = T + 0.4 + dia / 2
    return [(x, *at(outer(x) + lift, angle)) for x in (x0, x1)]


def udmh():
    a, b = FRONT.arc(0, FRONT.r, T), COMMON.arc(COMMON.r, 0)
    return [a, ("line", a[3], (SHELL[0], FRONT.r)), ("line", (SHELL[0], FRONT.r), (SHELL[0], outer(SHELL[0]) - T)), ("line", (SHELL[0], outer(SHELL[0]) - T), b[1]), b, ("line", b[3], a[1])]


def n2o4():
    a, b = COMMON.arc(0, COMMON.r, T), AFT.arc(1130, R_MOUTH)
    path = [a[3], (SHELL[1], outer(SHELL[1]) - T), (SHELL[1], 1130), b[1]]
    back = [b[3], (X_TOP, R_TOP), (X_TOP, 0), a[1]]
    return [a, *(("line", p, q) for p, q in zip(path, path[1:])), b, *(("line", p, q) for p, q in zip(back, back[1:]))]


RIBS = [(x, recess_in(x) - h) for x, h in ((X_TOP + 60, 0.2), (X_MOUTH - 20, 0.2), (X_MOUTH - 20, 8), (X_TOP + 60, 8))]
SPEC = fit([
    ("shell", "support_cone", "anodised_alu", [turned("Cone", [(EQ_END, 1199), (EQ_END, 1205), (7683, 1042), (7683, 1036)]), ("cut_pins", "Openings", 7490, 1000, 1300, 150, 16)]),
    ("shell", "front_bulkhead", "tank_silver", [FRONT.plate("Front", T)]),
    ("shell", "upper_ring", "machined_steel", [ring("Ring", 7683, SHELL[0], FRONT.r, 1048, 3), ring("Lip", 7683, 7690, 1029, 1040, 0)]),
    ("shell", "conical_shell", "tank_silver", [turned("Shell", [(SHELL[0], outer(SHELL[0]) - T), (SHELL[0], outer(SHELL[0])), (SHELL[1], outer(SHELL[1])), (SHELL[1], outer(SHELL[1]) - T)])]),
    ("shell", "shell_bands", "polished_alloy", [turned(f"Band{i}", band(x, 22, T)) for i, x in enumerate((7906, 7958, 8010))]),
    ("shell", "common_bulkhead", "tank_silver", [COMMON.plate("Common", T)]),
    ("shell", "lower_ring", "machined_steel", [turned("Ring", [(SHELL[1], 1130), (LOW, 1130), (LOW, 1136), (LOW + 6, 1136), (LOW + 6, 1142), (LOW - 16, 1150), (SHELL[1], 1150)]),
                                               ("cut_lathe", "Groove", [(8618, 1144), (8632, 1144), (8632, 1160), (8618, 1160)], 0)]),
    ("shell", "aft_bulkhead", "tank_silver", [AFT.plate("Aft", T, R_MOUTH)]),
    ("shell", "engine_recess", "tank_silver", [turned("Recess", [(X_TOP, 0), (X_TOP, R_TOP), (X_MOUTH, R_MOUTH), (X_MOUTH + T, R_MOUTH), (X_MOUTH + T, R_MOUTH - T), (X_TOP + T, R_TOP - T), (X_TOP + T, 0)])]),
    ("shell", "recess_ribs", "polished_alloy", [("fins", "Rib", RIBS, 5, 1)]),
    ("shell", "aft_cover", "vinyl_black", [("contour", "Cover", [AFT.arc(520, 1120, T), ("line", AFT.arc(520, 1120, T)[3], AFT.arc(1120, 520, COVER)[1]), AFT.arc(1120, 520, COVER),
                                                                 ("line", AFT.arc(1120, 520, COVER)[3], AFT.arc(520, 1120, T)[1])])]),
    ("propellant", "udmh_volume", "fuel_yellow", [("contour", "UDMH", udmh())]),
    ("propellant", "n2o4_volume", "oxidizer_red", [("contour", "N2O4", n2o4())]),
    ("rollers", "roller_brackets", "cast_alloy", [("fins", "Cheeks", [(8600, 1149), (8646, 1149), (8690, 1142), (8732, 1150), (8732, 1184), (8690, 1184), (8600, 1162)], 66, 1),
                                                  ("cut_fins", "Slot", [(8668, 1130), (8740, 1130), (8740, 1200), (8668, 1200)], 44, 1)]),
    ("rollers", "rollers", "dark_steel", [("pin_row", "Roller", (8706, 1166, 0), (0, 0, 1), 1, (0, 0, 1), 59.6, 40)]),
    ("rollers", "roller_pins", "polished_steel", [("pin_row", f"Pin{k}", (8706, 1166, 37 * k), (0, 0, 1), 1, (0, 0, 1), 18, 34) for k in (-1, 1)]),
    ("lines", "udmh_lines", "polished_steel", [("sweep", f"Line{i}", line(a, 26, 7750, 8570), 26, 60) for i, a in enumerate((22, 202))]),
    ("lines", "pressure_lines", "copper", [("sweep", f"Line{i}", line(a, 14, 7750, 8570), 14, 60) for i, a in enumerate((28, 112, 208, 292))]),
    ("lines", "harness", "vinyl_black", [("sweep", f"Line{i}", line(a, 32, 7740, 8580), 32, 60) for i, a in enumerate((68, 248))]),
    ("lines", "line_clamps", "machined_steel", [("part", "Clamps", lambda: [bd.Rot(a, 0, 0) * bd.Pos(x, outer(x) + 16, 0) * bd.Box(16, 34, 60) for a in (25, 205, 68, 248) for x in (8180, 8420)]),
                                                ("cut_part", "Shell", lambda: bd.revolve(bd.Face(bd.Wire.make_polygon([(7900, 0, 0), (8580, 0, 0), (8580, outer(8580), 0), (7900, outer(7900), 0)], close=True)), bd.Axis.X)),
                                                *[("cut_sweep", f"Bore{i}", line(a, d, 7750, 8570), d, 60) for i, (a, d) in enumerate(((22, 26), (202, 26), (28, 14), (208, 14), (68, 32), (248, 32)))]]),
], {"roller_brackets": ["roller_pins", "lower_ring"]})
REPEATS = {"recess_ribs": (24, 7.5), "roller_brackets": (4, 0), "rollers": (4, 0), "roller_pins": (4, 0)}
WHOLE = {"rollers", "roller_pins", "roller_brackets"}
PREFIX = "breeze_"


@glb("../GLB/breeze_tanks.glb", tolerance=0.6, angle=10)
@stl("../STL/breeze_tanks.stl")
@step("../STEP/breeze_tanks.step")
def breeze_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    breeze_tanks()

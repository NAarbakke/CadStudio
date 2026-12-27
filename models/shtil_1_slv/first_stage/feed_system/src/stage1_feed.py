# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Feed system of the Shtil-1's first stage: oxidizer line through the fuel tank to both turbopumps, sensors, pressurisation. Units mm, vehicle frame.

The colour cutaway shows the line on the axis with a bellows, its bend to the main turbopump and the branch to the steering engine's, and a round baffle over the
sump. Photographs of a recovered piece of the fuel tank (profile/README.md) show the line as it is between stations 12,100 and 12,575, two fittings on the wall
under the cable ducts, the lines and the cable that run from them, a flat sensor strip, a tube that runs forward along the wall and a steel tube with a union beside
the oxidizer line. What these lines carry, how they go on outside that piece, the vanes, the braces and the oxidizer tank's sensor and gas fitting are assumed.
"""
import sys
from math import cos, radians
from pathlib import Path
from random import Random

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from lib.shapes import build
from shtil_frame import at, component, fit, line, ring, turned, under_skin
from stage1_tanks import COMMON, DX2, FRAMES_FUEL, FRAMES_OX, R_SUMP, T2, X_WALL, behind
from stage2_feed import cruciform
from waffle import R_HOLES, R_IN

SUMP = COMMON.x(R_SUMP)
A_MAIN, R_MAIN, X_MAIN = 90.0, 300.0, 13040.0   # inlet of the main turbopump
A_STEER, R_STEER, X_STEER = 270.0, 400.0, 13040.0
D_LINE, D_BRANCH = 180.0, 84.0
BACK = SUMP + DX2 + T2                          # rear face of the common bulkhead at the sump
BELLOWS, WRAP = (12080.0, 12270.0), (12270.0, 12440.0)
FLAT = 934.0                                    # inner face of the wall's pads
A_ROUND, A_STUB = 60.0, 120.0                   # the two wall fittings, each under a cable duct
A_STRIP, R_STRIP = 16.5, 856.0                  # sensor strip
A_WALL, A_WALL2, R_WALL = 88.0, 71.0, 858.0     # tube along the wall: angle in front of the fourth frame and behind the fifth
R_GAS = 170.0                                   # steel tube beside the oxidizer line


def crumpled(x0, x1, r0, r1, n=30, rows=8, seed=5):
    """Sleeve of loose foil on the axis: its outside is a mesh of flat facets between the radii r0 and r1."""
    rnd = Random(seed)
    xs = [x0 + (x1 - x0) * j / rows for j in range(rows + 1)]
    pts = [[(x, *at(rnd.uniform(r0, r1), 360 / n * (i + 0.5 * (j % 2)))) for i in range(n)] for j, x in enumerate(xs)]
    tri = lambda a, b, c: bd.Face(bd.Wire.make_polygon([a, b, c], close=True))
    faces = []
    for j in range(rows):
        for i in range(n):
            a, b, c, d = pts[j][i], pts[j][(i + 1) % n], pts[j + 1][i], pts[j + 1][(i + 1) % n]
            faces += [tri(a, b, c), tri(b, d, c)] if j % 2 == 0 else [tri(a, d, c), tri(a, b, d)]
    faces += [bd.Face(bd.Wire.make_polygon(row, close=True)) for row in (pts[0], pts[-1])]
    return bd.Solid(bd.Shell(faces))


def wall_fitting(name, a, points):
    """Turned fitting on a pad of the wall: (height above the pad, radius)."""
    y, z = at(FLAT, a)
    inward = at(-1, a)
    return ("lathe", name, points, 0, (X_WALL, y, z), (0, *inward), True)


def clip(x, a, r, dia, hole, w, t=3.0):
    """Clip on the rear of the frame at x that holds a tube at radius r and angle a: a plate with the tube's bore, a bolt through the frame's hole at angle `hole`."""
    mid = (a + hole) / 2
    lo, hi = r - dia / 2 - 7, R_HOLES + 9
    strap = bd.Rot(mid, 0, 0) * bd.Pos(x + 4 + t / 2, (lo + hi) / 2, 0) * bd.Box(t, hi - lo, w) - bd.Pos(x, *at(r, a)) * bd.Cylinder(dia / 2, 60, rotation=(0, 90, 0))
    bolt = lambda x0, x1, d: bd.Pos((x0 + x1) / 2, *at(R_HOLES, hole)) * bd.Cylinder(d / 2, x1 - x0, rotation=(0, 90, 0))
    return strap + bolt(x - 7, x - 2, 17) + bolt(x - 2, x + 4, 9) + bolt(x + 2, x + 4, 17) + bolt(x + 4 + t, x + 9 + t, 17)


def lug(x, a, r0, r1, dx=14.0, w=16.0):
    """Small block between two radii."""
    return bd.Rot(a, 0, 0) * bd.Pos(x, (r0 + r1) / 2, 0) * bd.Box(dx, r1 - r0, w)


def strip(x0, x1, a):
    """Sensor strip: a flat dark bar parallel to the wall, with a connector at its rear end."""
    return [bd.Rot(a, 0, 0) * bd.Pos((x0 + x1) / 2, R_STRIP, 0) * bd.Box(x1 - x0, 12, 30)]


def strip_clips(xs, a, hole):
    """Straps that hold the strip at the lips of the frames at xs: a plate behind the lip, bolted through the hole next to it."""
    out = []
    for x in xs:
        plate = bd.Rot((a + hole) / 2, 0, 0) * bd.Pos(x + 5.5, (R_STRIP - 14 + R_HOLES + 9) / 2, 0) * bd.Box(3, R_HOLES + 9 - R_STRIP + 14, 64)
        plate -= bd.Rot(a, 0, 0) * bd.Pos(x, R_STRIP, 0) * bd.Box(60, 12, 30)
        out.append(plate + bd.Pos(x + 10, *at(R_HOLES, hole)) * bd.Cylinder(8, 6, rotation=(0, 90, 0)) + bd.Pos(x + 3, *at(R_HOLES, hole)) * bd.Cylinder(4.5, 14, rotation=(0, 90, 0)))
    return out


def ring_points(x, r, a0, a1, n):
    """Corners of a line that runs round the wall at station x."""
    return [(x, r / cos(radians((a1 - a0) / n / 2)) if 0 < i < n else r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


F3, F4 = FRAMES_FUEL[2], FRAMES_FUEL[3]         # 12,575 and 13,120, the frame at the recovered piece's torn rim
STUB_TUBE = line((X_WALL + 28, 736, A_STUB), (X_WALL + 28, 690, A_STUB), (F4 - 110, 790, 114), *ring_points(F4 - 18, 896, 108, 66, 4), (F4 - 110, 908, 54), (F3 + 80, 908, 54))
WALL_TUBE = line((11214, R_WALL, A_WALL), (F3 + 30, R_WALL, A_WALL), (F4 - 30, R_WALL, A_WALL2), (14100, R_WALL, A_WALL2))
CENTRE_TUBE = line((COMMON.x(R_GAS) + 10, R_GAS, 0), (13080, R_GAS, 0), (13330, 640, 0), (14400, 640, 0))
CABLE = line((X_WALL, FLAT - 78, A_ROUND), (X_WALL, 820, A_ROUND), (X_WALL - 90, 840, 59), *ring_points(F3 + 16, 896, 54, 24, 3), (F3 + 16, 850, 17.5), (F3 - 60, R_STRIP, A_STRIP), (12395, R_STRIP, A_STRIP))
SPEC = fit([
    ("oxidizer_line", "oxidizer_sump", "machined_steel", [turned("Sump", [(SUMP - 4, 98), (SUMP - 4, R_SUMP), (BACK, R_SUMP), (BACK, 134), (BACK + 14, 134), (BACK + 50, 106), (BACK + 74, 106), (BACK + 74, 82), (BACK + 40, 82)])]),
    ("oxidizer_line", "sump_vanes", "anodised_alu", [("part", "Vanes", cruciform, SUMP - 90, SUMP + 30, 96, 8, 5), turned("Hub", [(SUMP - 90, 0), (SUMP - 90, 16), (SUMP + 30, 16), (SUMP + 30, 0)])]),
    ("oxidizer_line", "sump_baffle", "tank_silver", [ring("Disc", SUMP - 94, SUMP - 90, 0, 427, 0), ("cut_axial_pins", "Holes", SUMP - 92, 250, 60, 20, 12), ("cut_axial_pins", "Outer", SUMP - 92, 350, 60, 20, 18)]),
    ("oxidizer_line", "baffle_legs", "anodised_alu", [("axial_pins", "Leg", SUMP - 60, 390, 22, 60, 6), ("cut_part", "Bulkhead", build, [COMMON.plate("Front", 200)])]),
    ("oxidizer_line", "upper_line", "polished_steel", [ring("Line", BACK + 74, BELLOWS[0], 87, D_LINE / 2, 0)]),
    ("oxidizer_line", "line_bellows", "polished_alloy", [turned("Bellows", [(BELLOWS[0], 87), (BELLOWS[0], 98), *[(BELLOWS[0] + 9.5 * (i + 0.5), 103 + 22 * (i % 2)) for i in range(20)], (BELLOWS[1], 98), (BELLOWS[1], 87)])]),
    ("oxidizer_line", "lower_line", "polished_steel", [("sweep", "Line", line((BELLOWS[1], 0, 0), (12640, 0, 0), (12860, R_MAIN, A_MAIN), (X_MAIN, R_MAIN, A_MAIN)), D_LINE, 150)]),
    ("oxidizer_line", "line_wrap", "glass_wrap", [("part", "Foil", crumpled, *WRAP, 125, 135), ("cut_lathe", "Line", [(WRAP[0] - 5, 0), (WRAP[0] - 5, D_LINE / 2), (WRAP[1] + 5, D_LINE / 2), (WRAP[1] + 5, 0)], 0)]),
    ("oxidizer_line", "line_flanges", "machined_steel", [ring("Upper", 12440, 12456, 90, 129.5, 2), ring("Lower", 12481, 12497, 90, 129.5, 2), ("axial_pins", "Pump", X_MAIN - 14, R_MAIN, 236, 28, 1, A_MAIN)]),
    ("oxidizer_line", "flange_bolts", "fastener", [("axial_pins", "Studs", 12468.5, 112, 9, 25, 16), ("hex_circle", "Heads", (12502, 0, 0), (1, 0, 0), 112, 13, 10, 16)]),
    ("oxidizer_line", "branch_line", "polished_steel", [("sweep", "Branch", line((12570, 60, A_STEER), (12690, 200, A_STEER), (12860, R_STEER, A_STEER), (X_STEER - 0.1, R_STEER, A_STEER)), D_BRANCH, 90)]),
    ("oxidizer_line", "branch_valve", "brass", [("axial_pins", "Valve", 12970, R_STEER, 128, 70, 1, A_STEER), ("pins", "Actuator", 12970, R_STEER + 50, R_STEER + 120, 50, 1, A_STEER)]),
    ("oxidizer_line", "line_braces", "anodised_alu", [ring("Collar", FRAMES_FUEL[1] - 8, FRAMES_FUEL[1] + 8, 90, 122, 2), ("pins", "Rod", FRAMES_FUEL[1], 120, R_IN - 0.02, 16, 3, 84)]),
    ("instruments", "round_fitting", "machined_steel", [wall_fitting("Boss", A_ROUND, [(0, 0), (0, 53.5), (8, 53.5), (8, 30), (16, 27), (34, 15), (46, 13), (62, 13), (62, 8), (78, 8), (78, 0)])]),
    ("instruments", "sensor_cable", "dark_steel", [("sweep", "Cable", CABLE, 8, 22)]),
    ("instruments", "cable_clips", "anodised_alu", [("part", "Clips", lambda: [lug(F3 + 8, a, 888, 904, 12, 14) for a in (49, 39, 29)]), ("cut_sweep", "Cable", CABLE, 8, 22)]),
    ("instruments", "fuel_level_strip", "graphite", [("part", "Strip", strip, 11200, 12395, A_STRIP)]),
    ("instruments", "oxidizer_level_strip", "graphite", [("part", "Strip", strip, 8730, 10425, 315)]),
    ("instruments", "strip_bracket", "anodised_alu", [("part", "Arms", lambda: [bd.Rot(A_STRIP + s, 0, 0) * bd.Pos(12388, R_STRIP + 58, 0) * bd.Box(10, 100, 6) for s in (-0.6, 0.6)] + [bd.Rot(A_STRIP, 0, 0) * bd.Pos(12388, R_STRIP + 9, 0) * bd.Box(14, 6, 34)]), under_skin(12300, 12500)]),
    ("instruments", "strip_clips", "anodised_alu", [("part", "Fuel", strip_clips, FRAMES_FUEL[:2], A_STRIP, 18.0), ("part", "Oxidizer", strip_clips, FRAMES_OX[2:], 315, 319.5)]),
    ("pressurisation", "stub_fitting", "machined_steel", [wall_fitting("Body", A_STUB, [(0, 0), (0, 75), (10, 75), (10, 64), (18, 57), (18, 50), (112, 50), (112, 54), (130, 54), (150, 46), (158, 30), (158, 0)]),
                                                          ("pins", "NozzleAft", X_WALL + 28, 736, FLAT - 154, 20, 1, A_STUB), ("pins", "NozzleFwd", X_WALL - 28, 716, FLAT - 154, 20, 1, A_STUB)]),
    ("pressurisation", "stub_tube", "tank_alloy", [("sweep", "Tube", STUB_TUBE, 20, 36)]),
    ("pressurisation", "stub_tube_clips", "anodised_alu", [("part", "Clips", lambda: [lug(F4 - 11, a, 885.2, 912, 18, 30) for a in (103, 87, 77)] + [lug(12793, 54, 905, 923.8, 12, 34)]), ("cut_sweep", "Tube", STUB_TUBE, 20, 36)]),
    ("pressurisation", "wall_tube", "tank_alloy", [("sweep", "Tube", WALL_TUBE, 24, 60), ("cut_part", "Bulkhead", behind)]),
    ("pressurisation", "wall_tube_clips", "anodised_alu", [("part", "Clips", lambda: [clip(x, A_WALL, R_WALL, 24, 90.0, 64) for x in FRAMES_FUEL[:3]] + [clip(x, A_WALL2, R_WALL, 24, 72.0, 56) for x in FRAMES_FUEL[3:]]), ("cut_sweep", "Tube", WALL_TUBE, 24, 60)]),
    ("pressurisation", "centre_tube", "hot_alloy", [("sweep", "Tube", CENTRE_TUBE, 30, 90), ("cut_part", "Bulkhead", behind), ("cut_part", "Common", lambda: build([COMMON.plate("Plates", DX2 + T2)]))]),
    ("pressurisation", "centre_union", "machined_steel", [turned("Union", [(12926, 15), (12926, 20), (12938, 25), (12960, 25), (12960, 29), (12986, 29), (12986, 25), (13022, 23), (13022, 15)], 0, (0, R_GAS, 0))]),
    ("pressurisation", "tube_flanges", "machined_steel", [("axial_pins", "Wall", 13950, R_WALL, 64, 120, 1, A_WALL2), ("axial_pins", "Centre", 14240, 640, 70, 140, 1, 0), ("cut_part", "Bulkhead", behind), ("cut_lathe", "Front", [(13800, 0), (13800, 960), (13919, 858), (14219, 640), (14350, 545), (14350, 0)], 0)]),
    ("pressurisation", "gas_diffusers", "brass", [("pins", "Oxidizer", 8051.5, 800, 955, 50, 1, 42), ("pins", "OxidizerPlate", 8051.5, 790, 802, 130, 1, 42), under_skin(7900, 8200),
                                                  turned("Fuel", [(11154, 0), (11154, 16), (11162, 22), (11214, 22), (11224, 12), (11224, 0)], 0, (0, *at(R_WALL, A_WALL)))]),
], {"sump_vanes": ["oxidizer_sump"], "branch_line": ["lower_line"], "branch_valve": ["branch_line"], "line_flanges": ["lower_line"], "gas_diffusers": ["wall_tube"], "tube_flanges": ["wall_tube", "centre_tube"], "stub_tube": ["stub_fitting"]})
REPEATS = {}
GONE = {"stub_fitting"}                         # it stands in the quarter that the cutaway leaves out
WHOLE = {part[1] for part in SPEC} - {"stub_tube", "stub_tube_clips"}
PREFIX = "s1_"


@glb("../GLB/stage1_feed.glb", tolerance=0.4, angle=10)
@stl("../STL/stage1_feed.stl")
@step("../STEP/stage1_feed.step")
def stage1_feed():
    return component("feed_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_feed()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RD-0233 engine of Rockot's first stage: gimballed, closed cycle, N2O4/UDMH. Units mm, in its own frame.

X runs along the thrust axis aft with x = 0 at the exit plane; +Y points away from the vehicle axis, so the turbopump stands on the inner side. The
user's guide states three RD-0233 and one RD-0234, which also heats the gas for the tanks; it is modelled alike and gets a heat exchanger
beside it (feed_system). Figure 2-1 gives the exit, the bell's outline and the lattice between the bell's ring and its throat. Chamber, turbopump,
preburner and pipes follow the usual order of such an engine and are not taken from a drawing of it.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import acos, cos, sin

import build123d as bd
from cad import glb, step, stl
from rockot_frame import AXIS, at, bell, component, fit, ring, turned
from lib.shapes import flange_bolts
from stage2_tanks import closed

HEAD, MOUNT = -1110.0, -1290.0                  # injector face; face on the vehicle's bracket
CONTOUR = [(HEAD, 105), (-930, 105), (-858, 84), (-800, 70), (-742, 92), (-620, 206), (-470, 310), (-290, 384), (-150, 409), (0, 423)]
YP = -300.0                                     # turbopump axis
R_ACT = 215.0
BALL = -1246.0                                  # centre of the gimbal

LATTICE = [(-742, 124), (-690, 159), (-640, 210.5), (-580, 259), (-500, 314), (-420, 355.5), (-345, 386.5)]   # struts lie on the bell
CASING = [(-1480, 0), (-1480, 62), (-1442, 100), (-1368, 100), (-1352, 70), (-1282, 70), (-1264, 104), (-1190, 104), (-1175, 80), (-1175, 0)]


def pump(points, c=4.0):
    return (points, c, (0, YP, 0), (1, 0, 0))


SEAT = [BALL + 44 * cos(t) for t in (acos(10 / 44), 0.7)], [44 * sin(t) for t in (acos(10 / 44), 0.7)]      # spherical seat of the socket: two points of its arc
SOCKET = closed(("arc", (SEAT[0][0], SEAT[1][0]), (SEAT[0][1], SEAT[1][1]), (BALL + 44, 0.0)), (-1194.0, 0.0), (-1194.0, 78.0), (SEAT[0][0], 78.0))


SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Bell", bell, CONTOUR, 9)]),
    ("chamber", "nozzle_bands", "machined_steel", [ring("Exit", -16, 0, 427, 442, 2), ring("Middle", -158, -144, 414, 430, 2), ring("Chamber1", -1010, -996, 113, 124, 2), ring("Chamber2", -950, -936, 113, 124, 2)]),
    ("chamber", "cooling_manifold", "machined_steel", [("torus", "Manifold", -330, 408, 24)]),
    ("chamber", "gas_manifold", "hot_alloy", [("contour", "Manifold", closed(("arc", (-1076.2, 114.1), (-1062.0, 179.0), (-1047.8, 114.1))))]),
    ("chamber", "injector_head", "machined_steel", [turned("Head", [(-1194, 0), (-1194, 70), (-1160, 112), (-1130, 122), (-1130, 146), (HEAD, 146), (HEAD, 0)], 5)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 135, 8, 24, [(-1130, -1)])),
    ("gimbal", "gimbal_mount", "machined_steel", [ring("Plate", MOUNT, MOUNT + 16, 0, 96, 3), ring("Stem", MOUNT + 16, BALL, 0, 32, 0), ("part", "Ball", lambda: bd.Pos(BALL, 0, 0) * bd.Sphere(43.6))]),
    ("gimbal", "gimbal_socket", "cast_alloy", [("contour", "Socket", SOCKET)]),
    ("gimbal", "mount_bolts", "fastener", [("hex_circle", "Bolts", (MOUNT + 21, 0, 0), (1, 0, 0), 76, 18, 10, 8)]),
    ("gimbal", "actuators", "dark_steel", [("pipe", f"Body{a}", [(MOUNT, *at(R_ACT, a)), (-1040, *at(R_ACT, a))], 50) for a in (0, 90)] + [("pipe", f"Rod{a}", [(-1040, *at(R_ACT, a)), (-752, *at(146, a))], 24) for a in (0, 90)]),
    ("lattice", "throat_collar", "machined_steel", [ring("Collar", -756, -728, 103, 130, 2), *[("box", f"Lug{a}", (-742, *at(136, a)), (28, 40, 44), (a, 0, 0)) for a in (0, 90)]]),
    ("lattice", "bell_ring", "machined_steel", [ring("Ring", -276, -250, 397, 424, 2)]),
    ("lattice", "lattice_struts", "machined_steel", [("sweep", f"Strut{s}", [(x, *at(r, 13.4 * s * (x + 742) / 397)) for x, r in LATTICE], 18, 90) for s in (1, -1)]),
    ("turbopump", "pump_casing", "cast_alloy", [("lathe", "Casing", *pump(CASING))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(-1175, 0), (-1175, 126), (-1112, 126), (-1080, 84), (-1080, 0)]))]),
    ("turbopump", "pump_volutes", "cast_alloy", [("lathe", f"Volute{i}", *pump([(x - 24, r), (x + 24, r), (x + 24, 140), (x - 24, 140)], 10)) for i, (x, r) in enumerate(((-1405, 100), (-1226, 104)))]),
    ("turbopump", "preburner", "hot_alloy", [("lathe", "Preburner", [(100, 0), (100, 44), (150, 44), (150, 60), (166, 60), (166, 44), (236, 44), (262, 26), (262, 0)], 4, (-1143, YP, 0), (0, 0, 1))]),
    ("turbopump", "turbine_duct", "hot_alloy", [("sweep", "Duct", [(-1080, YP, 0), (-976, YP, 0), (-976, -160, 0), (-1070, -160, 0)], 70, 60)]),
    ("turbopump", "pump_brace", "machined_steel", [("pipe", f"Brace{s}", [(-1226, YP + 128, 30 * s), (-1217, -70, 24 * s)], 20) for s in (1, -1)]),
    ("lines", "cooling_line", "machined_steel", [("sweep", "Line", [(-1226, YP, -130), (-1226, YP, -230), (-900, YP, -230), (-830, *at(190, 214)), (-690, *at(190, 214)), (-500, *at(430, 214)), (-330, *at(500, 214)), (-330, *at(424, 214))], 40, 50)]),
    ("lines", "main_valve", "brass", [("box", "Body", (-1060, YP, -230), (120, 84, 84)), ("pin_row", "Actuator", (-1060, YP, -296), (0, 0, 1), 1, (0, 0, 1), 54, 50)]),
    ("lines", "preburner_line", "copper", [("sweep", "Line", [(-1405, YP, 130), (-1405, YP, 310), (-1143, YP, 310), (-1143, YP, 258)], 26, 26)]),
    ("lines", "harness", "vinyl_black", [("sweep", "Harness", [(-1220, 74, 0), (-1220, 130, 60), (-1150, 164, 76), (-1085, 164, 76)], 14, 20)]),
], {"nozzle_bands": ["chamber_and_nozzle", "turbine_duct"], "cooling_manifold": ["chamber_and_nozzle"], "bell_ring": ["chamber_and_nozzle"], "throat_collar": ["chamber_and_nozzle", "actuators"],
    "lattice_struts": ["cooling_manifold", "throat_collar", "bell_ring", "chamber_and_nozzle"], "preburner": ["turbine"], "turbine_duct": ["gas_manifold", "chamber_and_nozzle"], "pump_brace": ["pump_volutes", "gimbal_socket"],
    "cooling_line": ["pump_volutes", "cooling_manifold"], "main_valve": ["cooling_line"], "preburner_line": ["pump_volutes", "preburner"], "harness": ["gimbal_socket"]})
REPEATS = {"lattice_struts": (12, 15)}
WHOLE = "all"


@glb("../GLB/engine_rd0233.glb", tolerance=0.4, angle=8)
@stl("../STL/engine_rd0233.stl")
@step("../STEP/engine_rd0233.step")
def engine_rd0233():
    return component("engine_rd0233", SPEC, REPEATS)


if __name__ == "__main__":
    engine_rd0233()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Instrument compartment of the Shtil-1: nose cap, frames, sealed bulkhead, star sight, gyro platform and electronics. Units mm, vehicle frame.

The outline follows the colour cutaway of the R-29RM (profile/photos/gunm_1.jpg), the arrangement inside its line drawing (figures/re_180714.jpg):
sight, wide bench, column and units on a shelf above a dished bulkhead. Clamps round both joints, the white round cover and the ports
show in photographs. The units' number, shape and names are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from shtil_frame import DECK, NOSE_JOINT, V, around, at, component, fit, offset, ring, slab, turned

APEX = 14.0
NOSE = [(APEX, 0), (26, 122), (71, 246), (142, 338), (213, 398), (285, 441), (356, 476), (427, 508), (498, 537), (569, 566), (640, 596), (NOSE_JOINT, 627)]
R_COMP, SHELF, BOX_IN = 648.0, 762.0, 260.0     # skin; face the units stand on; radius of their inner faces
SIGHT, A_SIGHT = 215.0, V(-28)                  # star sight: station and angle, after the round window in both cutaways


def curve(t):
    """The nose outline moved out by t (in, when negative), as points."""
    pts = offset(NOSE, t)
    return [(APEX - t, 0.0), *pts[1:-1], (NOSE_JOINT, NOSE[-1][1] + 1.09 * t)]


def cap(t0, t1):
    """The layer of the nose cap between two offsets of its outline; t1 = None gives the solid under the first."""
    def edge(t):
        p = curve(t)
        return bd.Edge.make_spline([(x, r, 0) for x, r in p], tangents=[(0, 1, 0), (p[-1][0] - p[-2][0], p[-1][1] - p[-2][1], 0)])
    a = edge(t0)
    if t1 is None:
        foot = bd.Vector(NOSE_JOINT, 0, 0)
        wire = [a, bd.Edge.make_line(a @ 1, foot), bd.Edge.make_line(foot, a @ 0)]
    else:
        b = edge(t1)
        wire = [a, bd.Edge.make_line(a @ 1, b @ 1), b, bd.Edge.make_line(b @ 0, a @ 0)]
    return bd.revolve(bd.Face(bd.Wire(wire)), bd.Axis.X)


def on_nose(x, angle):
    """Origin and outward axis on the nose cap at station x."""
    (x0, r0), (x1, r1) = next((p, q) for p, q in zip(NOSE, NOSE[1:]) if p[0] <= x <= q[0])
    r = r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    s = ((x1 - x0) ** 2 + (r1 - r0) ** 2) ** 0.5
    return (x, *at(r, angle)), (-(r1 - r0) / s, *at((x1 - x0) / s, angle))


def drum(r):
    return bd.Pos(850, 0, 0) * bd.Cylinder(r, 400, rotation=(0, 90, 0))


def unit(angle, h, w, d, plugs):
    """An instrument box standing on the shelf at `angle`: h high, w wide, d deep, with a lid, a foot and connectors."""
    y, x = BOX_IN + d / 2, SHELF - h / 2
    body = bd.Pos(x, y, 0) * bd.Box(h, d, w)
    body = bd.fillet(body.edges().filter_by(bd.Axis.X), 10)
    lid = bd.Pos(SHELF - h - 3, y, 0) * bd.Box(6, d - 24, w - 24)
    shells = [bd.Pos(SHELF - h - 14, y, (k - (plugs - 1) / 2) * 44) * bd.Cylinder(14, 18, rotation=(0, 90, 0)) for k in range(plugs)]
    return bd.Rot(angle, 0, 0) * (body + [lid, *shells])


UNITS = {   # label: (angle, height, width, depth, connectors, finish)
    "flight_computer_1": (0, 200, 190, 200, 4, "electronics"), "star_sight_electronics": (45, 170, 170, 190, 3, "anodised_alu"),
    "satellite_navigation_receiver": (90, 190, 180, 200, 3, "electronics"), "telemetry_encoder": (135, 160, 180, 190, 4, "medium_grey"),
    "flight_computer_2": (180, 200, 190, 200, 4, "electronics"), "engine_controller": (225, 180, 170, 200, 3, "medium_grey"),
    "power_distribution": (270, 190, 190, 200, 4, "anodised_alu"), "command_receiver": (315, 150, 170, 180, 2, "electronics")}
PORT = [(-12, 0), (3, 0), (3, 20), (-12, 20)]
PORTS = [V(p) for p in (12, 60, 118, 200, 262)]
P0, N0 = on_nose(SIGHT, A_SIGHT)
P1, N1 = on_nose(430.0, 0)
DISH = [(783, 643), (783, 598), (950, 180), (960, 150), (960, 0)]
SPEC = fit([
    ("structure", "nose_coating", "shtil_teal_dark", [("part", "Coating", cap, 0, -4), ("cut_lathe", "Window", [(-60, 0), (60, 0), (60, 60), (-60, 60)], 0, P0, N0),
                                                      *[("cut_lathe", f"Port{i}", [(-60, 0), (60, 0), (60, 20), (-60, 20)], 0, *on_nose(430.0, a)) for i, a in enumerate(PORTS)]]),
    ("structure", "nose_shell", "anodised_alu", [("part", "Shell", cap, -4, -10), ("cut_lathe", "Window", [(-60, 0), (60, 0), (60, 60), (-60, 60)], 0, P0, N0)]),
    ("structure", "nose_button", "polished_steel", [ring("Button", 0, 16, 0, 32, 3), ("cut_part", "Nose", cap, 0, None)]),
    ("structure", "nose_frame", "machined_steel", [turned("Frame", [(NOSE_JOINT, 600), (NOSE_JOINT, 630), (724, 652), (783, 652), (783, 600)])]),
    ("structure", "compartment_skin", "shtil_teal", [ring("Skin", 783, 950, 643, R_COMP, 0)]),
    ("structure", "deck_frame", "machined_steel", [ring("Frame", 950, DECK, 600, 655, 2)]),
    ("structure", "sealed_bulkhead", "anodised_alu", [turned("Dish", DISH + [(x + 5, r) for x, r in reversed(DISH)])]),
    ("structure", "equipment_shelf", "anodised_alu", [ring("Shelf", SHELF, SHELF + 10, 150, 600, 1), ("cut_axial_pins", "Lightening", SHELF + 5, 535, 70, 40, 16, 11.25)]),
    ("joints", "nose_clamps", "machined_steel", [("part", "Clamp", slab, 734, 768, 652, 660, 1.7), ("pins", "Screw", 751, 660, 665, 14, 1)]),
    ("joints", "deck_clamps", "machined_steel", [("part", "Clamp", slab, 956, 990, 655, 663, 1.7), ("pins", "Screw", 973, 663, 668, 14, 1)]),
    ("guidance", "gyro_mount", "cast_alloy", [turned("Mount", [(960, 0), (960, 135), (900, 135), (890, 118), (800, 118), (790, 150), (744, 150), (744, 0)], 4)]),
    ("guidance", "gyro_platform", "polished_alloy", [turned("Housing", [(744, 0), (744, 132), (714, 146), (650, 146), (640, 136), (630, 136), (620, 146), (560, 146), (520, 108), (520, 0)], 4)]),
    ("guidance", "optical_bench", "anodised_alu", [turned("Bench", [(300, 0), (300, 318), (312, 330), (400, 330), (400, 100), (420, 70), (520, 70), (520, 0)], 3), ("cut_axial_pins", "Pockets", 390, 220, 90, 40, 8, 22.5)]),
    ("guidance", "star_sight", "satin_black", [("lathe", "Barrel", [(30, 0), (30, 60), (150, 60), (160, 50), (322, 50), (322, 42), (170, 42), (170, 0)], 2, (SIGHT, 0, 0), (0, *at(1, A_SIGHT)))]),
    ("guidance", "sight_foot", "machined_steel", [("box", "Foot", (278, *at(95, A_SIGHT)), (44, 110, 84), (A_SIGHT, 0, 0))]),
    ("guidance", "sight_mirror", "polished_alloy", [("lathe", "Mirror", [(170, 0), (176, 0), (186, 41.9), (173, 41.9), (170, 39)], 0, (SIGHT, 0, 0), (0, *at(1, A_SIGHT)))]),
    ("guidance", "sight_window", "sensor_window", [("lathe", "Glass", [(-12, 0), (-3, 0), (-3, 60), (-12, 60)], 0, P0, N0)]),
    ("guidance", "sight_window_rim", "machined_steel", [("lathe", "Rim", [(-30, 60), (6, 60), (6, 80), (-30, 80)], 1.5, P0, N0), ("cut_part", "Nose", cap, 0, None)]),
    *[("equipment", label, finish, [("part", "Unit", unit, *size)]) for label, (*size, finish) in UNITS.items()],
    ("equipment", "batteries", "paint_olive", [("box", "Case", (811, 325, 0), (78, 150, 150)), ("pins", "Terminals", 795, 400, 408, 16, 1)]),
    ("equipment", "harness_ring", "vinyl_black", [("torus", "Ring", SHELF - 17, 565, 17)]),
    ("equipment", "harness_branches", "vinyl_black", [("pins", "Branch", SHELF - 17, 440, 552, 20, 1), ("cut_part", "Unit", lambda: bd.Pos(700, 355, 0) * bd.Box(300, 210.5, 300))]),
    ("exterior", "port_plugs", "sensor_window", [("lathe", "Plug", [(-3.4, 0), (2, 0), (2, 20), (-3.4, 20)], 0, P1, N1)]),
    ("exterior", "service_covers", "gelcoat_white", [("pins", "Cover", 868, 600, 656, 150, 1), ("cut_part", "Skin", drum, R_COMP)]),
    ("exterior", "arming_plugs", "stripe_red", [("pins", "Plug", 868, 600, 662, 56, 1), ("cut_part", "Skin", drum, R_COMP)]),
    ("exterior", "vent_ports", "machined_steel", [("pins", "Port", 868, 600, 653, 74, 1), ("cut_part", "Skin", drum, R_COMP), ("cut_pins", "Bore", 868, 640, 660, 40, 1)]),
], {"harness_branches": ["harness_ring"], "sight_foot": ["star_sight"]})
REPEATS = {"nose_clamps": (36, 5), "deck_clamps": (36, 5), "batteries": (4, 45), "harness_branches": (8, 0), "port_plugs": PORTS, "service_covers": (4, 0), "arming_plugs": (4, 40), "vent_ports": (4, 62)}
WHOLE = {*UNITS, "batteries", "harness_ring", "harness_branches", "gyro_mount", "gyro_platform", "optical_bench", "star_sight", "sight_foot", "sight_mirror", "nose_button", "equipment_shelf"}


@glb("../GLB/instrument_compartment.glb", tolerance=0.5, angle=10)
@stl("../STL/instrument_compartment.stl")
@step("../STEP/instrument_compartment.step")
def instrument_compartment():
    return component("instrument_compartment", SPEC, REPEATS)


if __name__ == "__main__":
    instrument_compartment()

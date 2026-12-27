# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Sarmat's first stage with a plain closed tail: solid bodies, nothing inside. Units mm, missile frame.

As launched in May 2026. Pictures of 2022 give the rows of round ports, the long slots on both sides of each raceway, the end of the skin and the ring behind it with its four
upright seams. In the film of 2026 the ports and slots are painted over and four small ports are light dots. Only ports that a picture shows are here: on camera A's side the
exhaust hides everything behind the row at 18,420. The engines are left out: a plain drum stands in their place, so that the model keeps the stated length. Rims, screws and the
lengths of the raceway covers are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from sarmat_frame import BODY_END, LENGTH, R, RACEWAYS, RING_END, SEPARATION, V, around, clear_of, component, discs, plate, port_rims, port_screws, raceway_flanges, raceway_nose, raceway_run, raceway_screws, screws, turned

COLUMNS = {     # view angle: stations of the ports in that column
    0.0: (11210, 14830, 16500, 18420), 105.0: (11210, 14830, 18420, 23920, 28740), -105.0: (11210, 14830, 18420, 23920, 28740),
    175.0: (11210, 14830, 18420, 20220, 23920, 28740), 151.0: (11210,)}
PORTS = [(float(x), phi) for phi, xs in COLUMNS.items() for x in xs]
SMALL = [(13660.0, 151.0), (21180.0, 151.0), (22820.0, -148.0), (30150.0, 175.0)]
SLOTS = [(x, phi) for x in (13950.0, 22910.0) for phi in (62.0, -62.0, 98.0, -98.0)]
D, D_SMALL, L_SLOT, W_SLOT = 176.0, 100.0, 1560.0, 150.0
R_RING, R_TAIL = R - 12, 1390.0
X0, X1 = SEPARATION + 10, BODY_END - 40         # raceway
NOSE = 110.0
IN = -14.0                                      # ports, slots and seams go this deep into the body
SEAMS = (BODY_END + RING_END) / 2, RING_END - BODY_END - 40, 34, [45, 135, 225, 315]


def slot_frames(h=7.0, w=20.0):
    out = []
    for x, phi in SLOTS:
        out += [a - b for a, b in zip(plate(x, L_SLOT + 2 * w, W_SLOT + 2 * w, [phi], h, 0, 40, R), plate(x, L_SLOT, W_SLOT, [phi], h + 20, -20, 30, R))]
    return out


def slot_plates(h):
    return [p for x, phi in SLOTS for p in plate(x, L_SLOT, W_SLOT, [phi], h, IN, 30, R)]


def aft_nose():
    """The sloped end of a raceway, turned round to face aft."""
    return bd.Pos(X0 + X1, 0, 0) * bd.Rot(0, 180, 0) * raceway_nose(X0, X0 + NOSE - 3)


SPEC = [
    ("body", "body", "launch_grey", [turned("Body", [(SEPARATION, 0), (BODY_END, 0), (BODY_END, R), (SEPARATION, R)], 3), ("cut_part", "Ports", discs, PORTS, D, 20, IN), ("cut_part", "SmallPorts", discs, SMALL, D_SMALL, 20, IN), ("cut_part", "Slots", slot_plates, 20)]),
    ("ports", "ports", "lid_grey", [("part", "Ports", discs, PORTS, D, -4, IN)]),
    ("ports", "port_rims", "launch_grey", [("part", "Rims", port_rims, PORTS, D)]),
    ("ports", "port_screws", "fastener", [("part", "Heads", port_screws, PORTS, D + 22)]),
    ("ports", "small_ports", "marking_white", [("part", "Ports", discs, SMALL, D_SMALL, 1, IN)]),
    ("ports", "small_port_rims", "launch_grey", [("part", "Rims", port_rims, SMALL, D_SMALL, 6, 13)]),
    ("slots", "slots", "lid_grey", [("part", "Slots", slot_plates, -4)]),
    ("slots", "slot_frames", "launch_grey", [("part", "Frames", slot_frames)]),
    ("raceways", "raceway_covers", "launch_grey", [("part", "Covers", raceway_run, X0, X1 - NOSE)]),
    ("raceways", "raceway_ends", "launch_grey", [("part", "End", aft_nose)]),
    ("raceways", "raceway_flanges", "lid_grey", [("part", "Flanges", raceway_flanges, X0, X1)]),
    ("raceways", "raceway_screws", "fastener", [("part", "Heads", raceway_screws, X0, X1)]),
    ("tail", "tail_ring", "lid_grey", [turned("Ring", [(BODY_END, 0), (RING_END, 0), (RING_END, R_RING), (BODY_END, R_RING)], 8), ("cut_part", "Seams", plate, *SEAMS, 20, IN, 0, R_RING)]),
    ("tail", "tail_ring_seams", "satin_black", [("part", "Seams", plate, *SEAMS, 1, IN, 0, R_RING)]),
    ("tail", "tail_drum", "gunship_grey", [turned("Drum", [(RING_END, 0), (LENGTH, 0), (LENGTH, R_TAIL), (RING_END, R_TAIL)], 40)]),
    ("fasteners", "front_screws", "fastener", [screws("Front", SEPARATION + 26)]),
    ("fasteners", "aft_screws", "fastener", [screws("Aft", BODY_END - 24)]),
    ("fasteners", "tail_ring_screws", "fastener", [screws("Front", BODY_END + 40, R_RING), screws("Aft", RING_END - 40, R_RING)]),
]
PAIR = [V(phi) for phi in RACEWAYS]
REPEATS = {"raceway_covers": PAIR, "raceway_ends": PAIR, "raceway_flanges": PAIR, "raceway_screws": PAIR,
           "front_screws": clear_of(around(72, 2.5), [(phi, 6.5) for phi in RACEWAYS]), "aft_screws": around(72, 2.5),
           "tail_ring_screws": clear_of(around(72, 2.5), [(phi, 1.2) for phi in (45, 135, 225, 315)])}
PREFIX = "s1_"


@glb("../GLB/exterior_first_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/exterior_first_stage.stl")
@step("../STEP/exterior_first_stage.step")
def exterior_first_stage():
    return component("first_stage", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    exterior_first_stage()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tail compartment of Rockot's first stage with its skirt, engine brackets and heat shield. Units mm, vehicle frame.

Drawn in Figure 2-1 of the user's guide: four large windows, a small one, the belt over the engines on each body axis, the scalloped edge of the
skirt and the two covers under the tank's end. Windows on the far side are placed by symmetry. Brackets, frames and the heat shield are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import LENGTH, R, R_FRM, R_STR, RI, SKIRT, TAIL, V, around, bars, clear_of, component, fit, opening, patch, ring, screws, slab
from engine_rd0233 import MOUNT
from stage1_feed import R_ENGINE

WINDOWS = [20.0, 110.0, 200.0, 290.0]           # view angles
WINDOW, SMALL = (27794.0, 516.0, 574.0), (27708.0, 285.0, 300.0)
SMALL_AT = 72.0
BRACKET = LENGTH + MOUNT                        # aft face of the brackets, where the engines hang
SHIELD = 28380.0
EDGE = [(28437, 0), (28555, 470), (28700, 650), (28700, -650), (28555, -470)]   # what the skirt's edge leaves free on each body axis


def scallops():
    prism = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, 1000, z) for x, z in EDGE], close=True)), amount=300, dir=(0, 1, 0))
    return [bd.Rot(a, 0, 0) * prism for a in (0, 90, 180, 270)]


SPEC = fit([
    ("shell", "tail_skin", "band_ivory", [ring("Skin", TAIL, SKIRT, RI, R, 1), opening("Windows", *WINDOW, WINDOWS, 60), opening("SmallWindow", *SMALL, SMALL_AT, 30)]),
    ("shell", "window_covers", "satin_black", [patch("Covers", *WINDOW, WINDOWS, -4, -11, 60), patch("SmallCover", *SMALL, SMALL_AT, -4, -11, 30)]),
    ("shell", "skirt", "band_ivory", [ring("Skirt", SKIRT, 28610, RI, R, 1), ("cut_part", "Scallops", scallops)]),
    ("shell", "tail_rings", "machined_steel", [ring("Front", TAIL, TAIL + 40, R_FRM, RI, 2), ring("Mount", BRACKET - 40, BRACKET, R_FRM, 1227, 2), ring("Skirt", SKIRT - 20, SKIRT + 30, R_FRM, 1227, 2), ring("SkirtFoot", SKIRT + 2, SKIRT + 30, 1227, RI, 0)]),
    ("shell", "tail_stringers", "anodised_alu", [bars("Stringer", TAIL + 40, 27500, R_STR, RI, 26)]),
    ("shell", "window_posts", "anodised_alu", [("part", "Post", slab, 27500, SKIRT + 2, 1227, RI, 13)]),
    ("engine_frame", "engine_brackets", "cast_alloy", [("fins", "Webs", [(27420, 1190), (27420, 1160), (BRACKET - 60, 690), (BRACKET - 20, 690), (BRACKET - 20, 1190)], 200, 1), ("cut_fins", "Between", [(27300, 1300), (27300, 600), (BRACKET - 20, 600), (BRACKET - 20, 1300)], 172, 1),
                                                       ("box", "Plate", (BRACKET - 10, 950, 0), (20, 520, 500)), ("cut_part", "Rings", slab, 27300, 28000, R_FRM, 1400, 14), ("cut_pins", "Relief", 27580, 850, 1300, 130, 1)]),
    ("engine_frame", "bracket_feet", "machined_steel", [("part", "Foot", slab, 27505, BRACKET - 40, 1180, 1227, 5), ("cut_part", "Seat", slab, 27505, BRACKET - 40, 1226.9, 1260, 14)]),
    ("heat_shield", "shield_plate", "hot_alloy", [ring("Shield", SHIELD, SHIELD + 8, 0, RI, 1), ("cut_axial_pins", "Openings", SHIELD + 4, R_ENGINE, 480, 40, 4)]),
    ("heat_shield", "shield_collars", "machined_steel", [("lathe", "Collar", [(SHIELD - 26, 228), (SHIELD + 34, 228), (SHIELD + 34, 240), (SHIELD - 26, 240)], 2, (0, R_ENGINE, 0), (1, 0, 0))]),
    ("heat_shield", "shield_ring", "machined_steel", [ring("Ring", SHIELD - 26, SHIELD, R_FRM, RI, 2)]),
    ("heat_shield", "shield_ribs", "machined_steel", [("box", "Rib", (SHIELD - 13, 645, 0), (26, 1086, 14))]),
    ("exterior", "axis_belts", "band_ivory", [patch("Belt", 28178, 194, 1030, 180, 20, 0, 0), patch("Edge", 28092, 22, 1030, 180, 27, 20, 0), patch("Edge2", 28264, 22, 1030, 180, 27, 20, 0)]),
    ("exterior", "jacking_points", "machined_steel", [patch("Lens", 28200, 150, 500, 180, 12, 0, 70), ("pins", "Port", 28170, 1255, 1274, 74, 1)]),
    ("exterior", "tail_covers", "band_ivory", [patch(f"Cover{i}", 27265, 400, 190, phi, 34, 0, 10) for i, phi in enumerate((-48, 48))] + [patch(f"Lip{i}", 27495, 60, 170, phi, 18, 0, 20) for i, phi in enumerate((-48, 48))]),
    ("exterior", "window_screws", "fastener", [screws(f"Head{i}", x, R - 3.9, 11) for i, x in enumerate(range(27580, 28010, 107))]),
    ("exterior", "tail_front_screws", "fastener", [screws("Front", TAIL + 20)]),
    ("exterior", "skirt_screws", "fastener", [screws("Skirt", SHIELD - 13)]),
], {"engine_brackets": ["bracket_feet"]})
FOUR = (4, 0)
REPEATS = {"tail_stringers": (48, 3.75), "window_posts": (4, 25), "engine_brackets": FOUR, "bracket_feet": FOUR, "shield_collars": FOUR, "shield_ribs": (4, 45), "axis_belts": FOUR, "jacking_points": (4, 45),
           "window_screws": [V(phi) + s for phi in WINDOWS for s in (-11.5, 11.5)], "tail_front_screws": clear_of(around(72, 2.5), [(-22, 4), (-48, 8), (48, 8), (0, 11), (180, 11)]), "skirt_screws": around(72, 2.5)}
WHOLE = {"shield_collars"}
PREFIX = "s1_"


@glb("../GLB/stage1_tail.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_tail.stl")
@step("../STEP/stage1_tail.step")
def stage1_tail():
    return component("tail_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_tail()

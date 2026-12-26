# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Conical 1194 clamp-band payload adapter of Rockot (user's guide, Figure 4-11). Units mm, vehicle frame.

Stated: 740 high from the Breeze-KM interface plane to the separation plane, interface ring 100 high with an outer diameter of
1,215, fittings on a circle of 2,038, umbilical connector supports either side. The flange section follows detail (b).
Plate thicknesses, the eight fittings' shape, the clamp-band shoes and the spring pushers are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import AXIS, DECK, component, fit, ring, screws, turned
from lib.shapes import flange_bolts

SEP = DECK - 740.0                              # separation plane of the spacecraft
CONE = SEP + 100.0                              # ring | casing
SLOPE = (1000.0 - 607.5) / (DECK - CONE)


def outer(x):
    return 607.5 + (x - CONE) * SLOPE


FITTING = [(6547, outer(6547)), (DECK - 4, outer(DECK - 4)), (DECK, outer(DECK - 4)), (DECK, 1050), (DECK - 26, 1050), (DECK - 60, 1008), (6547, outer(6547) + 34)]
CHANNEL = [(6540, outer(6540) + 12), (DECK - 26, outer(DECK - 26) + 12), (DECK - 26, 1100), (6540, 1100)]
SPEC = fit([
    ("interface_ring", "clamp_ring", "machined_steel", [
        ("lathe", "Ring", [(SEP, 565.5), (SEP + 13, 565.5), (SEP + 13, 594), (CONE - 12, 594), (CONE - 12, 570), (CONE, 570), (CONE, 607.5), (CONE - 10, 607.5), (CONE - 10, 599),
                           (SEP + 10, 599), (SEP + 5.7, 607.5), (SEP, 607.5)], 1.0)]),
    ("interface_ring", "clamp_band", "polished_steel", [ring("Band", SEP - 11, SEP + 11, 607.5, 613, 1)]),
    ("interface_ring", "clamp_band_shoes", "anodised_alu", [("box", "Shoe", (SEP, 616.5, 0), (24, 8, 96))]),
    ("interface_ring", "bolt_cutters", "dark_steel", [("box", "Cutter", (SEP, 630, 0), (46, 34, 120)), ("pins", "Port", SEP, 640, 662, 18, 1)]),
    ("interface_ring", "spring_pushers", "brass", [("axial_pins", "Barrel", SEP + 52, 572, 30, 78, 1), ("box", "Lug", (SEP + 52, 586, 0), (40, 16, 24))]),
    ("casing", "conical_casing", "band_ivory", [turned("Casing", [(CONE, 603.5), (CONE, 607.5), (DECK - 4, outer(DECK - 4)), (DECK - 4, outer(DECK - 4) - 5)])]),
    ("casing", "base_flange", "machined_steel", [ring("Flange", DECK - 4, DECK, 930, outer(DECK - 4), 1)]),
    ("casing", "casing_ribs", "anodised_alu", [("fins", "Rib", [(CONE + 30, outer(CONE + 30) - 5), (DECK - 4, outer(DECK - 4) - 5), (DECK - 4, outer(DECK - 4) - 45), (CONE + 30, outer(CONE + 30) - 25)], 4, 1)]),
    ("casing", "mating_fittings", "cast_alloy", [("fins", "Fitting", FITTING, 70, 1), ("cut_fins", "Channel", CHANNEL, 44, 1)]),
    ("casing", "mating_bolts", "fastener", flange_bolts("Mating", *AXIS, 1034, 16, 8, [(DECK - 26, -1)], 22.5)),
    ("casing", "ring_bolts", "fastener", flange_bolts("Ring", *AXIS, 582, 8, 48, [(CONE - 12, -1)], 3.75)),
    ("umbilicals", "connector_brackets", "anodised_alu", [
        ("fins", "Web", [(6190, outer(6190)), (6300, outer(6300)), (6150, 860), (6120, 860), (6120, 740)], 10, 1), ("box", "Shelf", (6115, 830, 0), (10, 110, 110))]),
    ("umbilicals", "connectors", "brass", [("axial_pins", "Shell", 6056, 830, 74, 108, 1), ("axial_pins", "Collar", 6040, 830, 96, 24, 1), ("axial_pins", "Pin", 5996, 830, 30, 12, 1)]),
    ("fasteners", "clamp_ring_screws", "fastener", [screws("Upper", SEP + 40, 599, 8), screws("Lower", SEP + 70, 599, 8)]),
], {"clamp_band_shoes": ["clamp_band"], "spring_pushers": ["clamp_ring"]})
REPEATS = {"clamp_band_shoes": [15 * i for i in range(24) if 15 * i not in (90, 105, 270, 285)], "bolt_cutters": [97.5, 277.5], "spring_pushers": (4, 45), "casing_ribs": (16, 11.25), "mating_fittings": (8, 22.5),
           "connector_brackets": (2, 0), "connectors": (2, 0), "clamp_ring_screws": (36, 5)}
WHOLE = {"clamp_ring", "clamp_band", "clamp_band_shoes", "bolt_cutters", "spring_pushers", "connector_brackets", "connectors", "ring_bolts", "clamp_ring_screws"}


@glb("../GLB/payload_adapter.glb", tolerance=0.5, angle=10)
@stl("../STL/payload_adapter.stl")
@step("../STEP/payload_adapter.step")
def payload_adapter():
    return component("payload_adapter", SPEC, REPEATS)


if __name__ == "__main__":
    payload_adapter()

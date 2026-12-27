# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Payload of the Sarmat as a plain placeholder: ten equal cones on a platform. Units mm, missile frame.

Published sources speak of ten heavy or more light payloads and give no drawing. The cones only fill the space under the fairing: their number is the one
most often stated; shape, size and places are made up, and they are solid blanks without any inner parts.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import FAIRING_END, component, fit, ring, turned

DECK = 4560.0                                   # front face of the platform
R_RING, N = 985.0, 10
SPEC = fit([
    ("platform", "payload_deck", "anodised_alu", [ring("Deck", DECK, DECK + 40, 0, 1330, 4), ("cut_axial_pins", "Holes", DECK + 20, 520, 220, 60, 6)]),
    ("platform", "payload_column", "machined_steel", [ring("Column", DECK + 40, FAIRING_END + 20, 300, 330, 2), ring("Foot", FAIRING_END, FAIRING_END + 20, 330, 390, 2)]),
    ("platform", "payload_struts", "machined_steel", [("pipe", f"Strut{s}", [(DECK + 30, R_RING, 40 * s), (FAIRING_END + 2, R_RING + 60, 230 * s)], 44) for s in (1, -1)]),
    ("platform", "payload_seats", "machined_steel", [("lathe", "Seat", [(DECK - 24, 0), (DECK - 24, 236), (DECK, 252), (DECK, 0)], 0, (0, R_RING, 0), (1, 0, 0))]),
    (None, "payload_blanks", "inert", [("lathe", "Blank", [(2780, 0), (2780, 40), (DECK - 24, 230), (DECK - 24, 0)], 12, (0, R_RING, 0), (1, 0, 0))]),
], {"payload_struts": ["payload_deck", "instrument_deck"]}, [(None, "instrument_deck", "", [ring("Deck", FAIRING_END, FAIRING_END + 24, 0, 1400)])])
TEN = (N, 9)
REPEATS = {"payload_struts": TEN, "payload_seats": TEN, "payload_blanks": TEN}
WHOLE = "all"
PREFIX = ""


@glb("../GLB/payload_placeholder.glb", tolerance=0.6, angle=10)
@stl("../STL/payload_placeholder.stl")
@step("../STEP/payload_placeholder.step")
def payload_placeholder():
    return component("payload_placeholder", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    payload_placeholder()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Nose of the Iskander missile, outside only: a solid body under the measured outline, with its painted rings, joint lines and stencils.
Units mm, missile frame.

Outline, rings and lines were read from the missile loaded and launched on 2 March 2018. The painted rings are set into the body, flush with
it. The words are those on the missile: "BANDAZH" (sling here), "OPORA" (support here) and "Ts.M" (centre of mass). Two small lines of text
near the tip cannot be read and are left out. The size of the letters and the number of screws are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import BLACK_RING, GROOVE, JOINT, NOSE_SEAM, SIDES, WHITE_RINGS, arcs, around, both, component, groove, layer, nose_body, screw, set_ring, stencil

SLING, MASS = ((820.0, 914.0), (2697.0, 2790.0)), 1466.0
SLING_HALF = (47.0, 23.0)                       # half the angle each pair of lines takes
SUPPORTS = ((1240.0, 1330.0, 51.0, 29.0), (2479.0, 2583.0, 39.6, 44.0))    # both lines of a support mark, the angle of its closed end, letters
SUPPORT_LONG = 36.0                             # angle they run on from there towards the strip (assumed)


def body():
    end = bd.Pos(JOINT[0] + 500, 0, 0) * bd.Cylinder(700, 1000, rotation=(0, 90, 0))
    return nose_body() - end - set_ring(BLACK_RING, 52) - set_ring(WHITE_RINGS[0], 60)


def supports():
    """Two lines with a double bar across their lower end, and the word between them."""
    out = []
    for x0, x1, end, letters in SUPPORTS:
        for a0, a1 in both(end, end + SUPPORT_LONG):
            s, closed = (1, a0) if a0 < 90 else (-1, a1)         # the closed end is the one farther from the strip
            out += arcs([(x0, (a0 + a1) / 2, SUPPORT_LONG / 2), (x1, (a0 + a1) / 2, SUPPORT_LONG / 2)], 5)
            for off in (0, 3.2):
                b = closed + s * off
                out.append(layer(x0 + 2.5, x1 - 2.5, 0, 1.0, *sorted((b, b + s * 1.6))))
            out += stencil("ОПОРА", (x0 + x1) / 2, closed + s * 21, letters)
    return out


def words():
    return [s for a in SIDES for x0, x1 in SLING for s in stencil("БАНДАЖ", (x0 + x1) / 2, a, 34)] + [s for a in SIDES for s in stencil("Ц.М", MASS - 32, a, 34)]


SPEC = [
    ("body", "nose_body", "iskander_olive", [("part", "Body", body), groove("Seam", NOSE_SEAM), groove("GrooveA", GROOVE - 7), groove("GrooveB", GROOVE + 7)]),
    ("rings", "black_ring", "iskander_marking", [("part", "Ring", set_ring, BLACK_RING, 52)]),
    ("rings", "white_ring", "marking_white", [("part", "Ring", set_ring, WHITE_RINGS[0], 60)]),
    ("stencils", "lines", "iskander_marking", [("part", "Lines", arcs, [(x, a, half) for a in SIDES for pair, half in zip(SLING, SLING_HALF) for x in pair] + [(MASS, a, 35.5) for a in (-3.0, 183.0)])]),
    ("stencils", "words", "iskander_marking", [("part", "Words", words)]),
    ("stencils", "supports", "iskander_marking", [("part", "Supports", supports)]),
    ("screws", "seam_screws", "iskander_olive", [("part", "Screw", screw, NOSE_SEAM + 32, 12)]),
]
REPEATS = {"seam_screws": around(16, 11.25)}
PREFIX = "nose_"


@glb("../GLB/nose_cone.glb", tolerance=0.3, angle=10)
@stl("../STL/nose_cone.stl")
@step("../STEP/nose_cone.step")
def nose_cone():
    return component("nose_cone", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    nose_cone()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The three belts round the Sarmat that guide it in its container, seen from outside. Units mm, missile frame.

The film of May 2026 shows each belt as a grey ring with a row of bright blocks behind it, dark in the gaps, and breaks at two view angles, about 100 and 190. Height,
brackets and screws are assumed, and so is the break where a belt meets a raceway.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import BELTS, R, RACEWAYS, V, component, sector, screws

H, H_BLOCK, H_BED = 34.0, 42.0, 10.0            # heights above the skin: ring, blocks, dark bed under the blocks
FRONT, STEP, BACK = -185.0, 15.0, 125.0         # stations from the belt's own: ring from FRONT to STEP, blocks to BACK
HALF = 7.0                                      # degrees left free either side of a raceway's middle
BREAKS = (190.0, 100.0)                         # view angles of the breaks seen in the film, 3 degrees wide
ENDS = [V(72) + HALF, V(-72) - HALF, V(-72) + HALF, *(e for phi in BREAKS for e in ((V(phi) - 252) % 360 + 250.5, (V(phi) - 252) % 360 + 253.5)), V(72) + 360 - HALF]
ARCS = list(zip(ENDS[::2], ENDS[1::2]))         # angles about X that a belt covers
END = 1.6                                       # degrees of each arc taken by its end bracket
BLOCKS = 28                                     # blocks round a belt: they stand about 330 apart in the film


def arcs(xs, r0, r1, trim=0.0):
    return [sector(b + xs[0], b + xs[1], R + r0, R + r1, a0 + trim, a1 - trim) for b in BELTS for a0, a1 in ARCS]


def brackets():
    return [sector(b + FRONT, b + BACK, R, R + H + 14, *a) for b in BELTS for a0, a1 in ARCS for a in ((a0, a0 + END), (a1 - END, a1))]


def spread(n):
    """Middle angles of steps along each arc, inside the brackets: about n round a belt, never closer than 266 / n degrees, so that blocks on a short arc stay apart."""
    return [a0 + END + (a1 - a0 - 2 * END) * (i + 0.5) / k for a0, a1 in ARCS
            for k in [min(round(n * (a1 - a0) / 360), int((a1 - a0 - 2 * END) * n / 266))] for i in range(k)]


SPEC = [
    ("rings", "rings", "launch_grey", [("part", "Rings", arcs, (FRONT, STEP), 0, H, END + 0.03)]),
    ("rings", "end_brackets", "lid_grey", [("part", "Brackets", brackets)]),
    ("blocks", "block_beds", "dark_steel", [("part", "Beds", arcs, (STEP, BACK), 0, H_BED, END + 0.03)]),
    ("blocks", "blocks", "body_white", [("part", f"Block{i}", sector, b + STEP + 5, b + BACK - 5, R + H_BED, R + H_BLOCK, -4.4, 4.4) for i, b in enumerate(BELTS)]),
    ("fasteners", "ring_screws", "fastener", [screws(f"Ring{i}", b + FRONT + 30, R + H) for i, b in enumerate(BELTS)]),
    ("fasteners", "block_screws", "fastener", [screws(f"Block{i}", b + (STEP + BACK) / 2, R + H_BLOCK, 18) for i, b in enumerate(BELTS)]),
]
REPEATS = {"blocks": spread(BLOCKS), "ring_screws": spread(2 * BLOCKS), "block_screws": spread(BLOCKS)}
PREFIX = "belt_"


@glb("../GLB/exterior_belts.glb", tolerance=0.8, angle=12)
@stl("../STL/exterior_belts.stl")
@step("../STEP/exterior_belts.step")
def exterior_belts():
    return component("support_belts", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    exterior_belts()

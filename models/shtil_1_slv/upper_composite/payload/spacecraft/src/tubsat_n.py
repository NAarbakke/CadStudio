# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tubsat-N and Tubsat-N1, the two satellites of the Technical University of Berlin that the Shtil-1 launched on 7 July 1998. Units mm, in their own frame:
x = 0 at the foot of Tubsat-N, X runs up through the stack.

Stated: Tubsat-N 320 x 320 x 104 and 8.5 kg, Tubsat-N1 on top of it 320 x 320 x 34 and about 3 kg. A picture of both (figures/habr_13.jpg) shows black sides, white corner
fittings, a pale box in the side, solar cells in two fields and long whip antennas. The antennas are folded round the bodies here; the inside is not shown.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from shtil_frame import component, fit

SIDE, H_N, H_N1 = 320.0, 104.0, 34.0
TOP = H_N + H_N1


def cells(x, nx, nz, gap):
    """Solar cells on the face at height x, in two fields with a bare strip of width `gap` between them."""
    py, pz = (SIDE - 24 - gap) / (2 * nx), (SIDE - 24) / nz
    return [bd.Pos(x, s * (gap / 2 + (i + 0.5) * py), (k - (nz - 1) / 2) * pz) * bd.Box(1.2, py - 3, pz - 3) for s in (1, -1) for i in range(nx) for k in range(nz)]


def plate(x0, x1, side):
    b = bd.Pos((x0 + x1) / 2, 0, 0) * bd.Box(x1 - x0, side, side)
    return bd.fillet(b.edges().filter_by(bd.Axis.X), 5)


SPEC = fit([
    ("tubsat_n", "n_base_plate", "anodised_alu", [("part", "Base", plate, 0, 8, SIDE)]),
    ("tubsat_n", "n_side_panels", "satin_black", [("box", f"Side{i}{s}", (54, 154 * s, 0) if i else (54, 0, 154 * s), (92, 10, 270) if i else (92, 270, 10)) for i in (0, 1) for s in (1, -1)] + [("cut_box", "Bay", (54, 154, -60), (70, 40, 90))]),
    ("tubsat_n", "n_corner_posts", "gelcoat_white", [("pin_row", f"Post{s}", (54, 146 * s, -146), (0, 0, 292), 2, (1, 0, 0), 22, 92) for s in (1, -1)]),
    ("tubsat_n", "n_battery_box", "band_ivory", [("box", "Box", (41, 118, -60), (66, 66, 86))]),
    ("tubsat_n", "n_electronics", "electronics", [("box", "Stack", (54, -30, 20), (92, 170, 190)), *[("box", f"Rail{i}", (54, -30, z), (92, 176, 4)) for i, z in enumerate((-40, 0, 40, 80))]]),
    ("tubsat_n", "n_top_plate", "anodised_alu", [("part", "Top", plate, 100, H_N, SIDE)]),
    ("tubsat_n", "n_antennas", "machined_steel", [("pipe", f"Whip{s}", [(30 + 12 * s, 162, -140 * s), (30 + 12 * s, 162, 140 * s)], 6) for s in (1, -1)] + [("pin_row", "Bases", (42, 163, -140), (-24, 0, 280), 2, (0, 1, 0), 14, 8)]),
    ("tubsat_n1", "n1_board_stack", "launcher_green", [("part", "Boards", plate, H_N, TOP - 6, SIDE - 4)]),
    ("tubsat_n1", "n1_edge_band", "cover_orange", [("part", "Band", plate, H_N + 8, H_N + 20, SIDE + 2), ("cut_part", "Boards", plate, H_N, TOP - 6, SIDE - 4)]),
    ("tubsat_n1", "n1_solar_panel", "satin_black", [("part", "Panel", plate, TOP - 6, TOP - 1.2, SIDE)]),
    ("tubsat_n1", "n1_solar_cells", "solar_cell", [("part", "Cells", cells, TOP - 0.6, 5, 9, 34)]),
    ("tubsat_n1", "n1_antenna_hub", "brass", [("pin_row", "Hub", (TOP + 4.4, 0, 0), (1, 0, 0), 1, (1, 0, 0), 22, 11.2)]),
    ("tubsat_n1", "n1_antennas", "machined_steel", [("pipe", f"Whip{s}", [(TOP + 4, 10.9 * s, 0), (TOP + 4, 150 * s, 0)], 5) for s in (1, -1)]),
], {"n_side_panels": ["n_corner_posts", "n_battery_box"], "n_antennas": ["n_side_panels"], "n1_antennas": ["n1_antenna_hub"]})
REPEATS = {}
WHOLE = "all"


@glb("../GLB/tubsat_n.glb", tolerance=0.1, angle=8)
@stl("../STL/tubsat_n.stl")
@step("../STEP/tubsat_n.step")
def tubsat_n():
    return component("spacecraft", SPEC, REPEATS)


if __name__ == "__main__":
    tubsat_n()

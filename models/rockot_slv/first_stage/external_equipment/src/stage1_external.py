# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Conduits, ports and covers on the outside of Rockot's first stage. Units mm, vehicle frame.

The long conduit is drawn in Figure 2-1 of the user's guide and shows as a dark line in all photographs, as does the end of the second stage's conduit just behind the
separation plane. The dark box between the two, the panel on axis III and four small ports half way down stand where two launch photographs show them.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import SEPARATION, R, component, conduit, patch, plate, ring, steps
from stage2_external import A_CONDUIT

A_LONG = -22.0
SHORT, LONG = (SEPARATION + 6, 11954.0), (12650.0, 27250.0)
PORTS = [36.0, 126.0, 216.0, 306.0]
SPEC = [
    (None, "long_conduit", "gunship_grey", [("part", "Conduit", conduit, *LONG, 34, A_LONG)]),
    (None, "short_conduit", "gunship_grey", [("part", "Conduit", conduit, *SHORT, 32, A_CONDUIT)]),
    (None, "conduit_clips", "machined_steel", [("part", "Clips", lambda: [c for x in steps(12850, 27100, 750) for c in plate(x, 34, 124, [A_LONG], 4, 0, 0, R)]), ("cut_part", "Conduit", conduit, LONG[0] - 10, LONG[1] + 10, 34, A_LONG)]),
    (None, "conduit_ends", "gunship_grey", [patch("Front", 12600, 100, 110, A_LONG, 40, 0, 20), patch("Aft", 27290, 80, 110, A_LONG, 40, 0, 20), patch("Short", 11990, 72, 110, A_CONDUIT, 38, 0, 20)]),
    (None, "cable_transition_box", "dark_steel", [patch("Box", 12090, 170, 190, -39, 52, 0, 24), patch("Flange", 12090, 220, 240, -39, 5, 0, 30)]),
    (None, "vent_panel", "satin_black", [patch("Panel", 12430, 217, 340, -90, 6, 0, 16)]),
    (None, "side_ports", "dark_steel", [patch("Ports", 21150, 120, 120, PORTS, 10, 0, 60)]),
    (None, "side_port_plugs", "brass", [patch("Plugs", 21150, 64, 64, PORTS, 18, 10, 32)]),
    (None, "joint_lines", "machined_steel", [ring(f"Line{i}", x - 8, x + 8, 1250, 1251.5, 0) for i, x in enumerate((19738, 26640))] + [("cut_part", "Conduit", conduit, LONG[0] - 10, LONG[1] + 10, 34, A_LONG)]),
]
REPEATS = {}
WHOLE = set()
PREFIX = "s1_"


@glb("../GLB/stage1_external.glb", tolerance=0.5, angle=10)
@stl("../STL/stage1_external.stl")
@step("../STEP/stage1_external.step")
def stage1_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_external()

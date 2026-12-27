# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tail section of the Iskander missile, outside only: skin, four fins and the equipment on the rear face."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import whole
from fins import fins
from rear_equipment import rear_equipment
from tail_skin import tail_skin


@glb("../GLB/tail_section.glb", tolerance=0.3, angle=10)
@stl("../STL/tail_section.stl")
@step("../STEP/tail_section.step")
def tail_section():
    return whole("tail_section", tail_skin().shape, fins().shape, rear_equipment().shape)


if __name__ == "__main__":
    tail_section()

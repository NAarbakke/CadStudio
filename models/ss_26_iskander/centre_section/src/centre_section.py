# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Centre section of the Iskander missile, outside only: plain middle body and cable strip."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import whole
from cable_strip import cable_strip
from motor_body import motor_body


@glb("../GLB/centre_section.glb", tolerance=0.3, angle=10)
@stl("../STL/centre_section.stl")
@step("../STEP/centre_section.step")
def centre_section():
    return whole("centre_section", motor_body().shape, cable_strip().shape)


if __name__ == "__main__":
    centre_section()

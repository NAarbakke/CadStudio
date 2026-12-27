# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Front section of the Iskander missile, outside only: nose and instrument section."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import whole
from instrument_section import instrument_section
from nose_cone import nose_cone


@glb("../GLB/front_section.glb", tolerance=0.3, angle=10)
@stl("../STL/front_section.stl")
@step("../STEP/front_section.step")
def front_section():
    return whole("front_section", nose_cone().shape, instrument_section().shape)


if __name__ == "__main__":
    front_section()

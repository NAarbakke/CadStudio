# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Upper composite of the Shtil-1, ahead of the joint at x = 2,906: instrument compartment, third stage and the payload behind its tank, which hangs in the
second stage's conical recess. Units mm, vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import whole
from instrument_compartment import instrument_compartment
from payload import payload
from third_stage import third_stage


@glb("../GLB/upper_composite.glb", tolerance=0.8, angle=12)
@stl("../STL/upper_composite.stl")
@step("../STEP/upper_composite.step")
def upper_composite():
    return whole("upper_composite", instrument_compartment().shape, third_stage().shape, payload().shape)


if __name__ == "__main__":
    upper_composite()

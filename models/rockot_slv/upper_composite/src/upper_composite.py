# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Upper composite of Rockot, which is put together on its own and set on the booster at x = 9,366 (user's guide, Figures 2-1 and 2-2):
fairing, spacecraft, adapter, Breeze-KM and the interstage it hangs in. Units mm, vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import whole
from breeze_km import breeze_km
from interstage import interstage
from payload_adapter import payload_adapter
from payload_fairing import payload_fairing
from spacecraft import spacecraft


@glb("../GLB/upper_composite.glb", tolerance=0.8, angle=12)
@stl("../STL/upper_composite.stl")
@step("../STEP/upper_composite.step")
def upper_composite():
    return whole("upper_composite", payload_fairing().shape, spacecraft().shape, payload_adapter().shape, breeze_km().shape, interstage().shape)


if __name__ == "__main__":
    upper_composite()

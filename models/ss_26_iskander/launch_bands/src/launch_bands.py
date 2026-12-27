# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The two launch bands of the Iskander missile, which drop off when it leaves the launcher."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import whole
from front_band import front_band
from rear_band import rear_band


@glb("../GLB/launch_bands.glb", tolerance=0.3, angle=10)
@stl("../STL/launch_bands.stl")
@step("../STEP/launch_bands.step")
def launch_bands():
    return whole("launch_bands", front_band().shape, rear_band().shape)


if __name__ == "__main__":
    launch_bands()

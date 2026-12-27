# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Swivelling nozzle of the 3D60 motor, sunk into the case, with its steering drives and the extension cone stowed round it. Units mm, missile
frame. The stowed cone and the bottles beside it are in the section of 19.12.2010, and the skirt that slides out is stated in the text
sources; contour, wall thicknesses, drives and guide rods are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component
from solid_stage import S2, nozzle

DRIVES = [0.0, 90.0, 180.0, 270.0]
SPEC, REPEATS = nozzle(S2, DRIVES)
WHOLE = {"push_lugs", "drive_feet", "steering_drives", "drive_rods", "guide_feet", "guide_rods", "guide_lugs", "gas_bottles", "bottle_straps", "bottle_valves"}
PREFIX = "s2_"


@glb("../GLB/nozzle_3d60.glb", tolerance=0.8, angle=12)
@stl("../STL/nozzle_3d60.stl")
@step("../STEP/nozzle_3d60.step")
def nozzle_3d60():
    return component("nozzle_3d60", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    nozzle_3d60()

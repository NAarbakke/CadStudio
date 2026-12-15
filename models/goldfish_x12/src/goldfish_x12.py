# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Goldfish X12 Explorer RIB (triple outboard).

Exterior display model; sources, assumptions and coordinates are in models/lib/goldfish.py. Units mm.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl

from lib.goldfish import build


@glb("../GLB/goldfish_x12.glb", tolerance=1.0, angle=14.3)
@stl("../STL/goldfish_x12.stl")
@step("../STEP/goldfish_x12.step")
def goldfish_x12():
    return build(autonomous=False)


if __name__ == "__main__":
    goldfish_x12()

# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""X-12 Autonomous: uncrewed Goldfish X12 with a notional sensor mast and air defence deck.

Exterior display model; sources, assumptions and coordinates are in models/lib/goldfish.py. Units mm.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl

from lib.goldfish import build


@glb("../GLB/goldfish_x12_autonomous.glb", tolerance=1.0, angle=14.3)
@stl("../STL/goldfish_x12_autonomous.stl")
@step("../STEP/goldfish_x12_autonomous.step")
def goldfish_x12_autonomous():
    return build(autonomous=True)


if __name__ == "__main__":
    goldfish_x12_autonomous()

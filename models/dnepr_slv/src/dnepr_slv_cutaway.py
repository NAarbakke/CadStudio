# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Dnepr-1 with a quarter of its shells and tanks left out, after Figure 4.1-1 of the user's guide. Units mm.

The same parts as dnepr_slv.py (sources and assumptions there). Between body axes I and IV the skins, frames, bulkheads and
propellant volumes are cut away; engines, spacecraft, avionics, bottles and pipes stay whole.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]

from cad import glb, step, stl
from dnepr_slv import cutaway_spec
from lib.materials import finishes, groups, recipes
from lib.shapes import assemble


@glb("../GLB/dnepr_slv_cutaway.glb", tolerance=1.0, angle=14.3)
@stl("../STL/dnepr_slv_cutaway.stl")
@step("../STEP/dnepr_slv_cutaway.step")
def dnepr_slv_cutaway():
    spec, repeats = cutaway_spec()
    return assemble(recipes(spec), "dnepr_slv_cutaway", groups(spec), finishes=finishes(spec), repeats=repeats)


if __name__ == "__main__":
    dnepr_slv_cutaway()

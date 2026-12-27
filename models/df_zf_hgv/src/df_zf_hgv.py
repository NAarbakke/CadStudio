# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""DF-ZF (WU-14) hypersonic glide vehicle of the DF-17 missile, exterior display model: an assembly of three assemblies. Units mm.

X runs aft from the nose tip, Y to starboard, Z up. This script only composes; every component is built in its own folder:

  nose_section/    nose_cap
  body/            main_body, side_covers, markings
  tail_section/    fins, base_cover

The paint is that of the live rounds shown by Chinese state television: light grey nose, dark body, small white squares, no lettering. The shape is that
of the vehicles shown on parade in 2019 and 2025, measured on eight photographs with solved cameras; the pictures of live rounds agree with it but are too
small to prove it. No size of the vehicle is published: the scale comes from the stated 11 m of the whole missile (profile/README.md).

Outside only: the bodies are solid, the base is closed by a plain plate, and nothing inside is modelled. src/df_zf_hgv_parade.py is the parade version.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from df_zf_frame import END, whole
from body import body
from nose_section import nose_section
from tail_section import tail_section
from vehicle_tree import GROUPS, REPEATS  # noqa: F401  (the report's parts list reads them here)


@glb("../GLB/df_zf_hgv.glb", tolerance=0.3, angle=8)
@stl("../STL/df_zf_hgv.stl")
@step("../STEP/df_zf_hgv.step")
def df_zf_hgv():
    nose, tail = nose_section().shape, tail_section().shape
    ends = nose.bounding_box(optimal=True).min.X, tail.bounding_box(optimal=True).max.X
    assert abs(ends[0]) < 0.5 and abs(ends[1] - END) < 0.5, ends
    return whole("df_zf_hgv", nose, body().shape, tail)


if __name__ == "__main__":
    df_zf_hgv()

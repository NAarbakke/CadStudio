# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""DF-ZF glide vehicle as shown on parade in Beijing in 2019 and 2025, exterior display model. Units mm.

The same shape as src/df_zf_hgv.py with a white nose and "DF-17" in large white letters on both sides. The flared adapter behind it is shown too, because
every parade photograph has it; it belongs to the booster.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from df_zf_frame import component, whole
from vehicle_tree import PARADE_TREE


@glb("../GLB/df_zf_hgv_parade.glb", tolerance=0.3, angle=8)
@stl("../STL/df_zf_hgv_parade.stl")
@step("../STEP/df_zf_hgv_parade.step")
def df_zf_hgv_parade():
    sections = [whole(section, *(component(name, getattr(module, "PARADE_SPEC", module.SPEC), module.PREFIX) for name, module in parts.items())) for section, parts in PARADE_TREE.items()]
    return whole("df_zf_hgv_parade", *sections)


if __name__ == "__main__":
    df_zf_hgv_parade()

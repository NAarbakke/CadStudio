# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""SS-27 / Topol-M: exterior display model. 11 parts in 4 sub-assemblies.

Ported from SystemsAnalysisTool models/assemblies/ss-27/build.py (Blender). Overall length (21.9 m) and
diameter (about 1.9 m) are the public CSIS figures (missilethreat.csis.org/missile/ss-27/). Proportions
along the body are measured from a published RVSN launch photograph (russianspaceweb.com/topolm.html).
Exterior shapes only: the internal stages are narrower than the shell and are not modelled. The joint
rings, ribs, raceway and nozzle are drawn by eye, and the finishes (lib/materials.py) are assumed.
Coordinates: standing on +Z with the base at z = 0. Units mm.
"""
import sys
from math import asin, cos, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl

from lib.metres import assembly, box, moved, span, turned

LENGTH = 21.9
R1, R = .955, .93            # first stage shell, and the shell above it
# Stations from the base, scaled from the launch photograph.
SKIRT, STAGE1_TOP, BAND_TOP = .55, 7.2, 8.35
STAGE2_TOP, ADAPTER_TOP, INSTRUMENT_TOP = 13.0, 17.1, 18.6


def shell(y0, y1, r, edge=.012):
    return turned([(y0, r - edge), (y0 + edge, r), (y1 - edge, r), (y1, r - edge)])


def ring(y, r, half=.035, lift=.006):
    """Narrow raised joint ring with rounded shoulders."""
    return turned([(y - half, r - .02), (y - half, r), (y - half + .01, r + lift), (y + half - .01, r + lift),
                   (y + half, r), (y + half, r - .02)])


def ribs(y0, y1, r, count, first=0.5):
    bar = box((r, (y0 + y1) / 2, 0), (.03, y1 - y0, .03))
    return [moved(bar, (0, 0, 0), (0, 1, 0), 360 * (k + first) / count) for k in range(count)]


def fairing():
    """Tangent ogive whose sharp point is cut off and rounded, as in the photograph."""
    length, tip_r = LENGTH - INSTRUMENT_TOP, .1
    rho = (R ** 2 + length ** 2) / (2 * R)

    def radius(t):  # t runs from the fairing base (0) to the theoretical point (length)
        return sqrt(max(0, rho ** 2 - t ** 2)) - (rho - R)

    cut = next(t for t in (length * i / 1999 for i in range(2000)) if radius(t) <= tip_r * 1.6)
    profile = [(INSTRUMENT_TOP, R - .01), (INSTRUMENT_TOP + .01, R)]
    profile += [(INSTRUMENT_TOP + cut * i / 24, radius(cut * i / 24)) for i in range(1, 25)]
    y_cut, r_cut = profile[-1]
    cap = LENGTH - y_cut
    profile += [(y_cut + cap * sin(a), r_cut * cos(a)) for a in (pi / 2 * i / 11 for i in range(1, 12))]
    return turned(profile, curve=(1, len(profile) - 1))


def spec():
    nozzle = turned([(-.33, 0), (-.33, .575), (-.32, .6), (-.3, .62), (-.22, .6), (0, .5), (.2, .38), (.4, .36)])
    band = turned([(STAGE1_TOP, R1 - .01), (STAGE1_TOP + .01, R1 + .008), (BAND_TOP - .3, R1 + .008),
                   (BAND_TOP - .01, R + .008), (BAND_TOP, R - .01)])
    conduit = [span(R1 - .06, R1 + .045, SKIRT + .4, STAGE2_TOP - .3, -.06, .06, .015)]
    n = max(2, int((STAGE2_TOP - SKIRT - .7) / 1.2))
    first, last = SKIRT + .7, STAGE2_TOP - .6
    straps = [span(R1 - .06, R1 + .052, y - .025, y + .025, -.07, .07, .006)
              for y in (first + (last - first) * i / (n - 1) for i in range(n))]
    return [
        ("first_stage", "first_stage_nozzle", "dark_steel", [nozzle]),
        ("front_section", "nose_fairing", "launch_olive", [fairing()]),
        ("front_section", "nose_joint_ring", "joint_ring", [ring(INSTRUMENT_TOP, R)]),
        ("third_stage", "third_stage_rings", "joint_ring", [ring(STAGE2_TOP, R), ring(14.7, R), ring(ADAPTER_TOP, R)]),
        ("second_stage", "second_stage_ring", "joint_ring", [ring(11.4, R)]),
        ("second_stage", "interstage_band", "interstage_bronze",
         [band] + ribs(STAGE1_TOP + .05, BAND_TOP - .35, R1 + .01, 36)
         + [ring(STAGE1_TOP + .03, R1 + .008, .025, .008), ring(BAND_TOP - .32, R1 + .008, .025, .008)]),
        ("second_stage", "raceway_straps", "joint_ring", straps),
        ("second_stage", "raceway", "launch_olive_dark", conduit),
        ("first_stage", "aft_skirt", "launch_olive_dark",
         [shell(0, SKIRT, R1 + .005), ring(SKIRT - .02, R1 + .005, .02, .004)] + ribs(.05, SKIRT - .05, R1 + .005, 24)),
        ("first_stage", "first_stage_shell", "launch_olive", [shell(SKIRT, STAGE1_TOP, R1)]),
        ("second_stage", "second_stage_shell", "launch_olive", [shell(BAND_TOP, STAGE2_TOP, R)]),
        ("third_stage", "third_stage_adapter", "launch_olive", [shell(STAGE2_TOP, ADAPTER_TOP, R)]),
        ("front_section", "instrument_section", "launch_olive_dark", [shell(ADAPTER_TOP, INSTRUMENT_TOP, R)]),
    ]


@glb("../GLB/ss_27.glb", tolerance=1.0, angle=8.6)
@stl("../STL/ss_27.stl")
@step("../STEP/ss_27.step")
def ss_27():
    return assembly(spec(), "SS-27 Topol-M")


if __name__ == "__main__":
    ss_27()

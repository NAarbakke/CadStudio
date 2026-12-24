# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3M22 Tsirkon launch booster (first stage), exterior display model. Units mm.

+X runs aft from the joint with the missile's rear section, Z is up. The raceways, base drums and vanes stand at 45°, 135°,
225° and 315°, in line with the rear section's four fin lands, so models/tsirkon_debris (tsirkon_rear_section) mates
with it when moved by x = -942.

What it is, front to back:
  - A collar. At the joint it has the rear section's outline: a Ø569 core with four flat-topped lands standing on it.
    Between the lands the wells run out on a cone, so by x = 110 it is a full Ø670 ring.
  - A motor case that tapers from the collar to Ø628, and an aft skirt behind a joint line.
  - Four raceways (cables and actuator rods, by Luftlage's labels). Each starts flush with the collar and stands proud
    only as the case tapers away under it, and ends in a separate box with a sloped tail. White panels flank each one.
  - At the base: the nozzle's dark shroud, four jet vanes in its mouth, and outside it four stepped drums on the vane shafts.

Where the numbers come from (profile/README.md): stations and widths are read off Luftlage fig. 3 (two flat views,
9.88 mm/px with Ø670 as the scale), and checked through the camera solved for fig. 1 (1.6 px rms) and against the
launch photograph. The joint with the rear section comes from that model. Expect about 10 mm on stations, 5 mm on widths.
Assumed: everything behind the skin and most of the base, since no picture shows the booster from behind: nozzle and vane
shapes, base plate, forward closure, and all screws and bolts. The case is hollow and the nozzle is closed by a plug: there is
no motor inside, and nothing here is a working design.
"""
import math
import sys
from pathlib import Path

MODELS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MODELS))                              # the shared lib/
sys.path.insert(0, str(MODELS / "tsirkon_debris/src"))       # the rear section it joins

import build123d as bd
from cad import glb, step, stl
from lib.shapes import build as recipe, flange_bolts, labelled
from tsirkon_debris import R, R_CORE, STATIONS, X_END, block, outline, post, section, station, top_points, tube, turned

R_CASE = 314.0
X_RING, X_COLLAR, X_TAPER = 110.0, 197.0, 322.0   # full Ø670 from here; collar ends; case reaches its own diameter
X_JOINT, X_SKIRT = 2117.0, 2478.0                 # case / skirt joint line; end of the skirt
R_FRONT = 333.5                                   # the case starts a little below the collar, which draws the joint line

RACE_W, RACE_R = 60.0, 329.0                      # half width, outer radius
X_SHOE, X_BREAK, X_TAIL, X_SLOPE, X_TAIL_END = 201.0, 339.0, 2277.5, 2367.0, 2427.0
R_TAIL = 317.0
PANEL_X, PANEL_ANGLES, PANEL_T = (323.0, 2276.0), (11.4, 28.8), 2.0

X_VANE = 2540.0                                   # vane shaft and drum centre
X_LIP, R_LIP = 2549.0, 148.0                      # nozzle lip
DRUM = ((170.0, 232.0, 52.0), (232.0, 250.0, 46.0), (250.0, 292.0, 55.0))   # radial steps: from, to, radius
VANE_R = (96.0, 132.0)

CASE_OUTLINE = [(X_COLLAR, R_FRONT), (X_TAPER, R_CASE), (X_JOINT - 0.5, R_CASE)]
PAINT, COLLAR, WHITE = "#A3A49D", "#A9AAA4", "#EDECE7"


def around(shape):
    return [shape.moved(station(a)) for a in STATIONS.values()]


def ring_of(shape, r, x, angles):
    """Copies of a part that stands on z = 0, set on the skin of radius r."""
    return bd.Compound([shape.moved(station(a) * bd.Location((x, 0, r))) for a in angles])


def screw_head(dia, i=0):
    """A flush slotted screw: the head stands 1 mm proud, 0.06 clear of the curved skin."""
    head = post(dia / 2, 0.06, 1.0)
    return head - block(-dia, dia, -0.8, 0.8, 0.45, 2).rotate(bd.Axis.Z, 25 + 47 * i % 180)


# --- collar --------------------------------------------------------------------------------------------------------

def collar():
    core = turned([(1, 0), (1, R_CORE), (X_RING, R), (X_COLLAR - 1.5, R), (X_COLLAR, R_FRONT), (X_COLLAR, 0)])
    land = block(1, X_RING + 1, -90, 90, 200, 340) & tube(1, X_RING + 1, 150, R)
    top = top_points(X_END)                                  # the rear section's flat facets, running out into the round ring
    (w0, n0), crease, (w3, n3) = top[0], top[1], top[-1]
    for (a, na), (b, nb), out in (((w0, n0), crease, -8), (crease, (w3, n3), 8)):
        slope = (nb - na) / (b - a)
        a, na, b, nb = (a + out, na + out * slope, b, nb) if out < 0 else (a, na, b + out, nb + out * slope)
        chip = [section(x, [(a, na + up), (b, nb + up), (b, nb + 40), (a, na + 40)]) for x, up in ((0.5, 0.0), (X_RING + 2, 5.6))]
        land -= bd.loft(chip, ruled=True)
    shape = core.fuse(*around(land))
    shape -= turned([(0, 0), (0, 273), (60, 273), (100, 300), (184, 300), (184, 286), (198, 286), (198, 0)])
    # room for what stands on the rear section's aft face: two bosses and a two-pronged bracket on each land
    sockets = [bd.Cylinder(15, 24, rotation=(0, 90, 0)).moved(bd.Location((11, w, n))) for w, n in ((64.0, 291.0), (-52.0, 299.0))]
    return shape.cut(*[s for tool in (*sockets, block(0, 44, -28, 14, 312, 350)) for s in around(tool)])


def forward_closure():
    """Plain dished cover inside the collar."""
    arc = [(100 + 95 * (1 - math.sqrt(1 - (r / 300) ** 2)) * 1.42, r) for r in range(0, 281, 20)]
    x_edge = arc[-1][0]
    dish = turned([*arc, (x_edge, 285.5), (x_edge + 22, 285.5), (x_edge + 22, 276), *[(x + 9, r - 4) for x, r in reversed(arc[1:])], (109, 0)])
    return dish.fuse(turned([(88, 0), (88, 42), (92, 46), (106, 46), (106, 0)]))


# --- case ----------------------------------------------------------------------------------------------------------

def case():
    return turned([*CASE_OUTLINE, (X_JOINT - 0.5, 311), (X_JOINT + 22, 311), (X_JOINT + 22, 300), (X_JOINT - 30, 300),
                   (X_JOINT - 40, 304), (345, 304), (212, 319), (212, 286), (X_COLLAR, 286)])


def skirt():
    return turned([(X_JOINT + 0.5, R_CASE), (X_SKIRT - 2, R_CASE), (X_SKIRT, R_CASE - 2), (X_SKIRT, 306), (X_SKIRT - 2, 304),
                   (X_JOINT + 23, 304), (X_JOINT + 23, 311), (X_JOINT + 0.5, 311)])


def panel():
    """One white panel, on the +w side of a raceway's centre line."""
    x0, x1 = PANEL_X
    strip = bd.Face(bd.Wire(bd.Polyline(*[(x, 0, r) for x, r in ((x0, R_CASE), (x1, R_CASE), (x1, R_CASE + PANEL_T), (x0, R_CASE + PANEL_T))],
                                        close=True).edges()))
    a0, a1 = PANEL_ANGLES
    return bd.revolve(strip, bd.Axis.X, a1 - a0).rotate(bd.Axis.X, -a1)


# --- raceways ------------------------------------------------------------------------------------------------------

def raceway(points):
    """A length of raceway: parallel side walls, a round top through the (x, r) points, its foot on the case."""
    x0, x1 = points[0][0], points[-1][0]
    shape = block(x0, x1, -RACE_W, RACE_W, 270, 345) & turned([(x0, 0), *points, (x1, 0)])
    shape -= turned([(X_COLLAR, 0), *CASE_OUTLINE, (X_SKIRT, R_CASE), (X_SKIRT, 0)])
    shape = shape.solids()[0]
    long = [e for e in shape.edges().filter_by(bd.Axis.X) if e.center().Z > RACE_R - 9]
    return bd.chamfer(long, 2.5) if len(long) == 2 else shape


def raceway_screws():
    tilt = math.degrees(math.asin(47 / RACE_R))
    main = [(x, s * tilt) for x in range(430, 2230, 196) for s in (-1, 1)]
    tail = [(x, s * tilt) for x in (2296, 2350) for s in (-1, 1)]
    return bd.Compound([screw_head(9, i).moved(bd.Location((0, 0, 0), (-a, 0, 0)) * bd.Location((x, 0, RACE_R)))
                        for i, (x, a) in enumerate(main + tail)])


# --- base ----------------------------------------------------------------------------------------------------------

def shaft_slot():
    return block(X_VANE - 13, X_LIP + 5, -13, 13, 130, 180)


def base_plate():
    return turned([(2452, 169), (2460, 169), (2460, 303.5), (2452, 303.5)])


def nozzle_shroud():
    ring = turned([(2440, 158), (X_LIP, 158), (X_LIP, 166), (X_LIP - 2, 168), (2468, 168), (2468, 204), (2460.0, 204), (2460.0, 168), (2440, 168)])
    return ring.cut(*around(shaft_slot()))


def nozzle_bell():
    inner = [(2230, 70), (2300, 92), (2400, 120), (2480, 137), (X_LIP, R_LIP)]
    bell = turned([*inner, *[(x, r + 9) for x, r in reversed(inner)]])
    return bell.cut(*around(shaft_slot()))


def nozzle_plug():
    """Domed cover that closes the bell: nothing is modelled behind it."""
    arc = [(2336 - 16 * (r / 97) ** 2, r) for r in range(0, 98, 97 // 8)]
    return turned([(2310, 0), *arc, (2320, 97), (2318, 96.5), (2310, 94)])


def vane():
    x0, x1 = 2506.0, 2584.0
    blade = bd.Face(bd.Wire(bd.Polyline(*[(x, w, VANE_R[0]) for x, w in ((x0, 0), (x0 + 18, -6), (x1 - 20, -6), (x1, -1.5), (x1, 1.5), (x1 - 20, 6), (x0 + 18, 6))],
                                        close=True).edges()))
    return bd.extrude(blade, amount=VANE_R[1] - VANE_R[0], dir=(0, 0, 1)).fuse(post(10, VANE_R[1] - 1, 169.5, x=X_VANE), post(17, 131, 134, x=X_VANE))


def drum():
    """Housing on the end of a vane shaft: a stepped drum whose face looks outward, hung from the base on a short mount."""
    shape = post(DRUM[0][2], *DRUM[0][:2], x=X_VANE).fuse(*[post(r, a, b, x=X_VANE) for a, b, r in DRUM[1:]])
    shape = bd.chamfer(shape.edges().filter_by(bd.GeomType.CIRCLE), 1.8)
    mount = outline([(2460, -40), (2470, -40), (2500, -26), (X_VANE, -26), (X_VANE, 26), (2500, 26), (2470, 40), (2460, 40)], 214, 280)
    lug = outline([(X_VANE, -17), (2604, -17), (2610, -11), (2610, 11), (2604, 17), (X_VANE, 17)], 222, 246)
    return shape.fuse(mount, lug) - post(5, 284, 300, x=X_VANE)


def base_bolts():
    free = [a for a in range(0, 360, 10) if min(abs((a - s + 180) % 360 - 180) for s in STATIONS.values()) > 12]
    bolt = recipe(flange_bolts("B", (0, 0, 0), (1, 0, 0), 0.001, 8, 1, [(2460, 1)]))
    return bd.Compound([bolt.moved(station(a) * bd.Location((0, 0, 290))) for a in free])


def build():
    groups = {}

    def add(group, label, shape, finish, tone):
        groups.setdefault(group, []).append(labelled(shape, label, tone, finish))

    every = lambda n, start=0.0: [start + 360 * i / n for i in range(n)]
    add("front_collar", "collar", collar(), "paint_grey", COLLAR)
    add("front_collar", "collar_screws", ring_of(screw_head(10), R, 180, every(32, 5.625)), "fastener", "#A7AAA9")
    add("front_collar", "collar_flange_bolts", recipe(flange_bolts("C", (0, 0, 0), (1, 0, 0), 292.5, 6, 32, [(184, -1)])), "fastener", "#BFC2C5")
    add("front_collar", "forward_closure", forward_closure(), "machined_steel", "#A9ACAF")

    add("motor_case", "case", case(), "paint_grey", PAINT)
    add("motor_case", "aft_skirt", skirt(), "paint_grey", PAINT)
    gaps = [a + 45 + d for a in STATIONS.values() for d in (-12, -4, 4, 12)]      # only between the white panels
    add("motor_case", "joint_screws", bd.Compound([ring_of(screw_head(10), R_CASE, x, gaps) for x in (X_JOINT - 18, X_JOINT + 18)]), "fastener", "#A7AAA9")
    white = panel()
    for k, a in STATIONS.items():
        for side, turn in (("a", 0.0), ("b", -sum(PANEL_ANGLES))):
            add("white_panels", f"panel_{k}{side}", white.rotate(bd.Axis.X, -turn).moved(station(a)), "gelcoat_white", WHITE)

    parts = [("shoe", raceway([(X_SHOE, R - 0.2), (X_BREAK - 0.5, RACE_R)]), "composite", "#857C6C"),
             ("duct", raceway([(X_BREAK, RACE_R), (X_TAIL - 1.5, RACE_R)]), "composite", "#857C6C"),
             ("tail_box", raceway([(X_TAIL + 1.5, RACE_R), (X_SLOPE, RACE_R), (X_TAIL_END, R_TAIL)]), "paint_olive", "#87887A"),
             ("screws", raceway_screws(), "fastener", "#8C8980")]
    for k, a in STATIONS.items():
        for name, shape, finish, tone in parts:
            add(f"raceway_{k}", f"raceway_{name}_{k}", shape.moved(station(a)), finish, tone)

    add("base", "base_plate", base_plate(), "cast_alloy", "#8E908C")
    add("base", "base_bolts", base_bolts(), "fastener", "#A7AAA9")
    add("base", "nozzle_shroud", nozzle_shroud(), "graphite", "#3B3D40")
    add("base", "nozzle_bell", nozzle_bell(), "graphite", "#46484C")
    add("base", "nozzle_plug", nozzle_plug(), "composite", "#8B7F68")
    for k, a in STATIONS.items():
        add("base", f"jet_vane_{k}", vane().moved(station(a)), "graphite", "#4B4D51")
        add("base", f"vane_drum_{k}", drum().moved(station(a)), "machined_steel", "#B9BCBC")
    whole = bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()], label="Tsirkon launch booster")
    size = whole.bounding_box().size
    assert abs(size.X - 2609) < 1 and abs(size.Y - 2 * R) < 1 and abs(size.Z - 2 * R) < 1, size
    return whole


@glb("../GLB/tsirkon_booster.glb", tolerance=0.3, angle=6)
@stl("../STL/tsirkon_booster.stl")
@step("../STEP/tsirkon_booster.step")
def tsirkon_booster():
    return build()


if __name__ == "__main__":
    tsirkon_booster()

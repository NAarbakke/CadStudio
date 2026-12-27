"""Outside of one stage of the Bulava: plain skin between two joints, paint, cable covers and screw rows. Units mm, missile frame.

Two paints: the plain dark coat of the missiles in service, and the checks of the flight tests.

Exterior display model: nothing stands behind the skin. Joints and paint rows are read from the drawing of 19.12.2010 and launch
photographs (profile/README.md); cable covers, screws and the skin's thickness are assumed.
"""
from math import radians, sin, sqrt

from bulava_frame import GAP, LIGHT_RINGS, LIGHT_WIDTH, OFF_RACEWAY, R, R_IN, R_SKIN, RACEWAYS, ROWS, around, clear_of, ring, screws, sector


def service_coat(x0, x1):
    """Dark coat between two joints, all the way round, with the lighter rings that fall between them."""
    out, a = [], x0 + GAP
    for x in (x for x in LIGHT_RINGS if x0 < x < x1):
        out += [("dark", "case_black", a, x - LIGHT_WIDTH / 2), ("light_ring", "canister_olive", x - LIGHT_WIDTH / 2, x + LIGHT_WIDTH / 2)]
        a = x + LIGHT_WIDTH / 2
    out.append(("dark_aft" if out else "dark", "case_black", a, x1 - GAP))
    return [("coat", f"coat_{label}", finish, [ring("Coat", a, b, R_SKIN, R, 0)]) for label, finish, a, b in out]


def paint_fields(x0, x1):
    """Flight-test coat between two joints as [(label, finish, ends, angles)]: two fields of each colour in every row, half a turn apart."""
    out = []
    for i, (a, b) in enumerate(zip(ROWS, ROWS[1:])):
        lo, hi = max(a, x0 + GAP), min(b, x1 - GAP)
        if lo < hi:
            for colour, finish, first in (("dark", "case_black", 90 * (i % 2)), ("white", "gelcoat_white", 90 * ((i + 1) % 2))):
                out.append((f"coat_{colour}_{i + 1}", finish, (lo, hi), [first, first + 180]))
    return out


def outer_skin(x0, x1):
    """Skin between two joints, with the dark line that shows in the gap of the coat at its front joint."""
    return [("skin", "skin", "case_black", [ring("Skin", x0, x1, R_IN, R_SKIN, 0)]),
            ("skin", "joint_line", "dark_steel", [ring("Line", x0, x0 + GAP, R_SKIN, R - 3, 0)])]


def external_equipment(x0, x1, rows, checks=False):
    """Coat, cable covers and screw rows of one section between its joints; `checks` for the flight-test paint."""
    spec, repeats = [] if checks else service_coat(x0, x1), {}
    for label, finish, (a, b), angles in paint_fields(x0, x1) if checks else ():
        spec.append(("coat", label, finish, [("part", "Field", sector, a, b, R_SKIN, R, 45)]))
        repeats[label] = angles
    n, z = max(2, round((x1 - x0 - 180) / 150)), (R + 9) * sin(radians(2.05))
    y = sqrt((R + 9) ** 2 - (z - 3.5) ** 2)     # the flat heads rest on the curved cover
    heads = [("pin_row", f"Row{s}", (x0 + 90, y + 1.5, s * z), ((x1 - x0 - 180) / n, 0, 0), n + 1, (0, 1, 0), 7, 3) for s in (1, -1)]
    spec += [("cable_covers", "raceway", "satin_black", [("part", "Base", sector, x0 + 50, x1 - 50, R, R + 9, 2.4), ("part", "Top", sector, x0 + 56, x1 - 56, R + 9, R + 19, 1.7)]),
             ("cable_covers", "raceway_ends", "dark_steel", [("part", f"End{i}", sector, a, a + 42, R, R + 24, 2.9) for i, a in enumerate((x0 + 8, x1 - 50))]),
             ("cable_covers", "raceway_screws", "fastener", heads)]
    repeats |= dict.fromkeys(("raceway", "raceway_ends", "raceway_screws"), list(RACEWAYS))
    for i, x in enumerate(rows, 1):
        spec.append(("skin_screws", f"screws_{i}", "fastener", [screws("Row", x)]))
        repeats[f"screws_{i}"] = clear_of(around(48, 3.75), OFF_RACEWAY)
    return spec, repeats

"""Where the four engines hang under the wing. Wing frame, mm.

Height and station of the engines from three photographs of the 2015 wing. The modelled installation is the one with a common shroud round
each pair; there the engines all but touch, so their axes are set 152 apart about the measured centre of the pair (y 502).
"""
import build123d as bd

X0, Z0, PAIR, HALF_GAP = -545.0, -121.0, 502.0, 76.0       # starter tip, axis below the tip's chord, centre of the pair, half the axes' distance
ROLL = 110.0                                    # turns the connector window down, as in the photographs
ENGINES = {"right_outer": PAIR + HALF_GAP, "right_inner": PAIR - HALF_GAP, "left_inner": HALF_GAP - PAIR, "left_outer": -PAIR - HALF_GAP}


def place(y):
    return bd.Pos(X0, y, Z0) * bd.Rot(ROLL, 0, 0)


def point(y, x, r, angle):
    """A point given in the engine's own frame by station, radius and angle, for the engine at y."""
    v = place(y) * bd.Rot(angle, 0, 0) * bd.Pos(x, r, 0)
    return tuple(v.position)

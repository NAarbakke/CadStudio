"""Stations and radii of the JetCat P400 that several of its components share. Engine frame, mm.

Outside contour: read from JetCat's dimension drawing (P400-PRO-GH-LN) at 4.654 px/mm between its printed dimensions, good to about
0.3 mm. Compressor 75 / 106 mm with 7 + 7 blades, 23 turbine blades and twelve 1 mm fuel tubes: published theses and papers, see
profile/README.md. Everything else inside is laid out for the stated 0.67 kg/s at pressure ratio 3.8 and 98,000 rpm, and is assumed.
"""
from math import cos, pi, radians, sin

HOOD = (59.1, 115.0)                            # purple hood
CASE = (115.0, 275.4)                           # pressure case
R_CASE, R_CASE_IN = 74.0, 72.8
CLAMP = (155.8, 185.9)                          # seat of the mounting clamp
FLANGE = (277.0, 284.5, 59.7)                   # turbine flange behind the case
EXIT = (376.0, 35.7)                            # nozzle exit: station and outer radius

# compressor: hub and shroud lines are quarter ellipses, so that the blade fibres are radial
X_IN, R_TIP, R_HUB, R_OUT = 80.0, 37.5, 12.0, 53.0
X_HUB, X_SHROUD = 113.0, 106.0                  # stations of the hub and shroud lines at the exit, 7 mm apart
TIP_GAP = 0.3


def hub(a):
    """(x, r) on the hub line; a runs from 0 at the inlet to pi / 2 at the exit."""
    return X_IN + (X_HUB - X_IN) * sin(a), R_OUT - (R_OUT - R_HUB) * cos(a)


def shroud(a, gap=0.0):
    return X_IN + (X_SHROUD - X_IN - gap) * sin(a), R_OUT + gap - (R_OUT - R_TIP) * cos(a)


def quarter(f, n=12, *args):
    return [f(pi / 2 * i / n, *args) for i in range(n + 1)]


# combustor and turbine
LINER = (142.0, 238.0, 67.0, 27.0)              # flame tube: front, rear, outer radius, inner radius
R_STICK = 56.5                                  # circle of the twelve vaporiser tubes
STICKS = 12
VANES, BLADES = 17, 23                          # nozzle guide vanes (assumed), turbine blades (published)
R_ROOT, R_TURBINE, R_SHROUD = 30.0, 44.8, 45.2  # turbine: blade root, blade tip, bore of the shroud
NGV_X, ROTOR_X = (245.0, 258.0), (262.0, 276.0)
TUNNEL = (14.5, 17.0)                           # shaft tunnel, inside and outside
BEARINGS = ((126.5, 134.5), (232.0, 240.0))     # 10 x 26 x 8 mm
FLANGE_SCREWS, CASE_SCREWS, HOOD_SCREWS, SLOTS = (3, 5.0), (5, 3.0), (3, 51.0), (5, 39.0)   # (number, first angle), from the drawing
FEED, LUBE, IGNITER = 13.3, 54.0, 285.0         # angles of the fuel feed, the bearing lubrication line and the igniter
WIRES = 262.0                                   # angle of the starter's leads
RING_X = 249.5                                  # fuel ring behind the flame tube


def along(angle, *points):
    """(x, y, z) of (x, r) points in the half plane at `angle`."""
    return [(x, r * cos(radians(angle)), r * sin(radians(angle))) for x, r in points]


# pipes that start under the hood and run through the compressor cover and the diffuser
FEED_PATH = along(FEED, (94.0, 69.4), (241.0, 69.4), (RING_X, R_STICK))
LUBE_PATH = along(LUBE, (94.0, 58.0), (124.0, 58.0), (124.5, 36.0), (130.5, 24.0), (130.5, 13.1))

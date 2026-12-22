"""Mandibular right lateral incisor (#26)."""
import numpy as np
import geom as G
from anatomy import Tooth, Pulp

TURN = lambda z: np.radians(12.0) * G.smoothstep(z, 0.3, 8.0)                       # the crown is turned on the root: its distal end goes lingually, along the arch


class Turned(G.Loft):
    """A loft whose outlines are turned about its axis by TURN(z)."""

    def radii(self, z, plain=False):
        z = np.atleast_1d(np.asarray(z, float))
        return np.stack([np.interp(G.THETA - a, G.THETA, R, period=2 * np.pi) for a, R in zip(TURN(z), super().radii(z, plain))])


def design():
    # outline, before the turn: mesial and distal in the facial view, facial and lingual in the mesial view
    XM = [(-13.8, 0.29), (-12.7, 0.55), (-11.5, 0.81), (-9.8, 1.10), (-7.6, 1.36), (-5.4, 1.53), (-3.2, 1.69), (-1.6, 1.79), (0.0, 1.845), (1.3, 1.84), (2.45, 1.82), (3.2, 1.98), (4.1, 2.23), (5.1, 2.45), (6.1, 2.61),
          (7.0, 2.70), (7.8, 2.71), (8.6, 2.68), (9.4, 2.61), (10.5, 2.47)]
    XD = [(-13.8, -1.42), (-12.7, -1.39), (-11.5, -1.40), (-9.8, -1.49), (-7.6, -1.61), (-5.4, -1.72), (-3.2, -1.82), (-1.6, -1.89), (0.0, -1.94), (1.0, -1.935), (1.75, -1.93), (2.5, -2.05), (3.4, -2.25), (4.4, -2.45), (5.4, -2.60), (6.4, -2.70),
          (7.2, -2.72), (8.0, -2.63), (8.7, -2.42), (9.3, -2.16), (10.5, -1.58)]
    YF = [(-13.8, 1.12), (-12.1, 1.56), (-10.5, 1.94), (-8.8, 2.27), (-7.1, 2.52), (-5.5, 2.70), (-3.8, 2.83), (-2.2, 2.90), (-1.1, 2.905), (0.0, 2.88), (0.5, 2.94), (1.0, 2.97), (1.5, 2.955), (2.3, 2.84), (3.5, 2.51), (4.7, 2.11),
          (5.9, 1.68), (7.0, 1.27), (8.1, 0.87), (9.3, 0.42), (10.5, -0.02)]
    YL = [(-13.8, -1.26), (-12.1, -1.68), (-10.5, -2.04), (-8.8, -2.36), (-7.1, -2.60), (-5.5, -2.77), (-3.8, -2.89), (-2.2, -2.955), (-1.1, -2.96), (0.0, -2.95), (0.5, -3.03), (1.0, -3.08), (1.5, -3.04), (2.2, -2.86), (3.0, -2.50), (3.8, -2.09),
          (4.8, -1.62), (5.8, -1.23), (6.8, -0.95), (7.8, -0.79), (8.8, -0.70), (9.7, -0.63), (10.5, -0.56)]
    nf, nl = [(-13.8, 2.0), (-9.8, 2.35), (-5.5, 2.5), (0, 2.35), (1.2, 2.45), (2.8, 2.75), (6, 2.95), (9.5, 3.2)], [(-13.8, 2.0), (-9.8, 2.3), (-5.5, 2.4), (0, 2.25), (1.2, 2.35), (2.8, 2.6), (6, 2.85), (9.5, 3.2)]
    centre = ([(-13.8, -0.51), (-12.7, -0.41), (-11.5, -0.29), (-9.8, -0.19), (-7.6, -0.12), (0, -0.02), (10, 0.0)], [(-13.8, -0.10), (0, 0.0), (4, 0.0), (8, -0.10), (10.5, -0.34)])
    taper = (lambda z: 0.13 - 0.04 * G.smoothstep(z, -4.0, 3.0), 0.0)              # the facial half is the broader one
    body = Turned((XM, XD, YF, YL), n=(nf, nf, nl, nl), centre=centre, tip=(-13.8, 3.3, 2.5), taper=taper,
                  features=[G.side('mesial', [(-12.9, 0.0), (-9.9, -0.21), (-6.6, -0.26), (-3.3, -0.17), (1.0, 0.0)], 1.12, -0.15), G.side('distal', [(-12.9, 0.0), (-9.9, -0.36), (-6.6, -0.45), (-3.3, -0.33), (0.5, 0.0)], 1.12, -0.15),
                            G.side('lingual', [(3.2, 0.0), (5.3, -0.08), (7.8, -0.09), (9.5, -0.03)], 1.05, 0.05),
                            G.side('lingual', [(-0.2, 0.0), (0.9, 0.07), (1.8, 0.09), (3.4, 0.0)], 0.75, -0.75)])             # the cingulum lies a little distal
    cej = G.around([(0, 2.64), (20, 2.44), (40, 1.80), (55, 1.05), (70, 0.36), (80, 0.10), (90, 0.03), (100, 0.08), (110, 0.27), (125, 0.76), (140, 1.30), (160, 1.78), (180, 1.92), (-160, 1.80), (-140, 1.34), (-125, 0.80),
                    (-110, 0.32), (-100, 0.13), (-90, 0.07), (-80, 0.14), (-70, 0.40), (-55, 1.09), (-40, 1.82), (-20, 2.44)])

    # enamel: the crown's dentin has the same outline, drawn in by the enamel's full thickness; that is reached gradually above the cervical line
    by = lambda rows, d: [(z, v + d) for z, v in rows]
    df, dl = [(0, 2.35), (1.2, 2.4), (2.8, 2.55), (6, 2.75), (9, 2.9)], [(0, 2.25), (1.2, 2.3), (2.8, 2.4), (6, 2.65), (9, 2.8)]
    dentin = Turned((by(XM, -0.73), by(XD, 0.80), by(YF, -0.70), by(YL, 0.58)), n=(df, df, dl, dl), centre=centre, taper=taper)

    def wall(t, up, z):
        neck = 1.0 - G.smoothstep(z, 3.5, 7.0)
        side, corner = np.cos(t) ** 2 * neck, np.sin(2 * t) ** 2 * neck            # sooner at the sides, later at the corners, where the line climbs beside the enamel
        return (1.0 - np.exp(-(up / (2.0 - (0.2 + 0.1 * np.cos(t)) * side + corner)) ** (0.9 + 0.3 * side)))
    flare = (lambda t: 0.09 + 0.02 * np.sin(2 * t) ** 2, 0.6)

    # incisal edge, over the distances along and across the turned crown
    a = float(TURN(9.0))
    along, across = lambda x, y: np.cos(a) * x + np.sin(a) * y, lambda x, y: -np.sin(a) * x + np.cos(a) * y
    edge = G.curve([(-3.4, 8.00), (-2.6, 8.72), (-1.9, 9.06), (-1.0, 9.30), (0.0, 9.45), (1.0, 9.52), (2.0, 9.52), (2.7, 9.42), (3.4, 9.20)], 0.35)
    mam = lambda u: 0.92 * G.gauss(u, 1.34, 0.52) + G.gauss(u, 0.06, 0.47) + 0.90 * G.gauss(u, -1.24, 0.52)      # the three mamelons
    ridge = lambda u: -0.18 - 0.02 * u * u                                         # it lies lingual of the root's axis
    level = lambda d: d * d / (1.0 + (d / 1.5) ** 2)
    fall = lambda u, v: 0.90 * level(v - ridge(u))
    top = G.Plane(lambda x, y: edge(along(x, y)) + 0.03 * (mam(0.78 * along(x, y)) - 0.8) - fall(along(x, y), across(x, y)),
                  under=lambda x, y: edge(along(x, y)) - 1.36 + 0.31 * mam(along(x, y)) - fall(along(x, y), across(x, y)))

    f = G.on_wall(body, 183, -13.45)                                               # apical foramen, a little short of the apex and distal of it
    rows = G.through([(-12.35, -0.23, -0.50, 0.15, -0.28), (-11.5, -0.12, -0.42, 0.21, -0.31), (-10.6, -0.03, -0.36, 0.27, -0.34), (-9.4, 0.05, -0.31, 0.33, -0.39), (-7.8, 0.12, -0.26, 0.41, -0.45), (-6.5, 0.16, -0.24, 0.53, -0.55), (-4.8, 0.19, -0.24, 0.71, -0.68),
                                  (-3.0, 0.21, -0.26, 0.77, -0.69), (-1.4, 0.26, -0.29, 0.78, -0.66), (0.0, 0.33, -0.35, 0.84, -0.69), (1.0, 0.34, -0.35, 0.85, -0.65), (2.1, 0.36, -0.37, 0.76, -0.51), (3.2, 0.46, -0.47, 0.57, -0.30),
                                  (4.2, 0.61, -0.62, 0.39, -0.16), (5.2, 0.73, -0.74, 0.25, -0.10), (6.2, 0.79, -0.80, 0.16, -0.07)], f, 0.25, 0.36)
    pulp = Pulp(Turned([[(r[0], r[i]) for r in rows] for i in (1, 2, 3, 4)], n=2.1),                                   # turned with the crown, its two horns too
                G.roof(4.80, [(0.56, 0.16, 5.50, 1.1, 0.3), (-0.57, -0.03, 5.32, 1.1, 0.3), (0.00, 0.07, 5.12, 0.6, 0.4)], 0.35), None, [], edge=(0.25, 0.5))
    targets = dict(crown_length=9.5, root_length=13.8, crown_md=5.6, cervix_md=3.9, crown_fl=6.2, cervix_fl=5.85, cej_mesial=2.5, cej_distal=1.8)
    return Tooth(body=body, cej=cej, flare=flare, top=top, rim=0.48, rim_in=0.28, dentin=dentin, wall=wall, pulp=pulp, skin=G.Ripple(26, 0.005, along=(0.05, 0.35)),
                 lo=(-3.8, -4.1, -14.5), hi=(3.8, 4.0, 10.4),
                 foramina=[f], mouth=0.14, section=dict(x=[0.0], y=[0.0, -0.2], z=[8.5, 7.5, 6.5, 5.5, 4.5, 3, 2, 1, 0, -2, -4, -6.5, -9, -11, -12.8]),
                 landmarks={}, targets=targets)

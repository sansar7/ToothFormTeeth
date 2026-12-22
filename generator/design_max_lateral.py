"""Maxillary right lateral incisor (#7)."""
import numpy as np
import geom as G
from anatomy import Tooth, Pulp


def design():
    # outline: mesial and distal in the facial view, facial and lingual in the mesial view
    XM = [(-13.2, -0.74), (-12.4, -0.31), (-11.5, 0.08), (-10.5, 0.48), (-9.5, 0.93), (-8.5, 1.29), (-7.5, 1.55), (-6.5, 1.76), (-4.0, 2.09), (-2.0, 2.26), (0.0, 2.39), (1.5, 2.38), (2.85, 2.35), (3.65, 2.56), (4.6, 2.86), (5.6, 3.11),
          (6.6, 3.215), (7.4, 3.215), (8.1, 3.10), (8.8, 2.90), (9.8, 2.55)]
    XD = [(-13.2, -2.40), (-12.4, -2.24), (-11.5, -2.05), (-10.5, -1.91), (-9.5, -1.87), (-8.5, -1.90), (-7.5, -1.97), (-6.5, -2.06), (-4.0, -2.26), (-2.0, -2.38), (0.0, -2.43), (1.0, -2.41), (1.8, -2.40), (2.7, -2.61), (3.6, -2.89), (4.6, -3.11),
          (5.6, -3.185), (6.4, -3.185), (7.1, -3.08), (7.75, -2.78), (8.3, -2.41), (8.9, -1.92), (9.8, -1.20)]
    YF = [(-13.2, 0.79), (-12.0, 1.05), (-11.0, 1.28), (-10.0, 1.54), (-8.5, 1.90), (-6.5, 2.25), (-4.0, 2.52), (-2.0, 2.63), (0.0, 2.69), (0.6, 2.775), (1.2, 2.82), (1.9, 2.82), (3.0, 2.74), (4.4, 2.51), (5.8, 2.16), (7.2, 1.74),
          (8.4, 1.32), (9.2, 1.02), (10.0, 0.72)]
    YL = [(-13.2, -1.35), (-12.0, -1.41), (-11.0, -1.52), (-10.0, -1.70), (-8.5, -2.00), (-6.5, -2.32), (-4.0, -2.58), (-2.0, -2.73), (-0.9, -2.755), (0.0, -2.765), (0.5, -2.94), (1.0, -3.08), (1.6, -3.16), (2.3, -3.13), (3.0, -3.03), (4.0, -2.87), (5.2, -2.60),
          (6.0, -2.36), (7.0, -2.02), (8.0, -1.68), (9.0, -1.34), (10.0, -1.05)]
    nf, nl = [(0, 2.15), (3, 2.4), (6, 2.55), (10, 2.7)], [(0, 1.95), (1.8, 2.0), (3.2, 2.2), (4.6, 2.6), (6, 2.9), (10, 3.0)]
    root = lambda flat, crown: [(-13, 2.0), (-7, flat), (-3.5, flat)] + crown      # the mesial side of the root is flatter, with fuller corners
    crown = lambda z: G.smoothstep(z, 0.0, 5.0)
    body = G.Loft((G.curve(XM, 0.65), G.curve(XD, 0.65), YF, YL), n=(root(2.35, nf), root(2.05, nf), root(1.95, nl), root(2.25, nl)), centre=([(-13.2, -1.50), (-12.4, -1.27), (-11.5, -1.00), (-10.5, -0.72), (-9.5, -0.50), (-8.5, -0.36), (-6.5, -0.23), (-4.0, -0.15), (0.0, -0.03), (10, 0.0)],
                                                                [(-13.2, -0.28), (-12.0, -0.18), (-10, -0.08), (0, -0.04), (3.0, 0.05), (5.0, 0.02), (8.0, -0.20), (10, -0.35)]),
                  tip=(-13.2, 2.8, 2.5), taper=(lambda z: 0.07 + 0.05 * crown(z), 0.0),
                  features=[G.side('facial', lambda z: -0.070 * G.smoothstep(z, 3.6, 7.2), 0.66, [(3, 0.80), (10, 1.05)]),       # two faint hollows part the incisal half into three lobes
                            G.side('facial', lambda z: -0.055 * G.smoothstep(z, 4.0, 7.4), 0.62, [(3, -0.85), (10, -1.10)]),
                            G.side('mesial', [(-11.0, 0.0), (-9.0, -0.37), (-6.6, -0.55), (-4.2, -0.47), (-2.0, -0.17), (0.0, 0.0)], 1.05, -0.10)])     # the long hollow of the mesial side
    cej = G.around([(0, 2.90), (25, 2.28), (50, 0.95), (70, 0.22), (90, 0.03), (110, 0.18), (130, 0.70), (155, 1.60), (180, 2.02), (-155, 1.62), (-130, 0.76), (-110, 0.24), (-90, 0.08), (-70, 0.28), (-50, 1.00), (-25, 2.30)])

    def wall(t, up, z):                                                            # labially 0.3, 0.55 and 0.8 mm at 1, 3 and 5 mm above the line, as published
        c = np.cos(t) ** 2                                                         # thinner at first on the proximal sides, thicker at the contacts, most distally
        edge = 1.0 - 0.16 * G.smoothstep(z, 5.5, 8.5) * (1.0 - c)                  # a little less again beside the thin incisal edge
        return edge * (0.95 + 0.05 * np.sin(t) + 0.32 * c - 0.10 * np.cos(t)) * ((0.30 - 0.13 * c) * (1.0 - np.exp(-up / 0.5)) + 0.86 * (1.0 - np.exp(-(up / 5.2) ** (1.9 - 0.4 * c))))
    flare = (lambda t: 0.11 + 0.02 * np.sin(t) + 0.04 * np.sin(2 * t) ** 2, 0.6)

    # lingual surface as y over (x, z): the floor of the fossa down to the cingulum, and the crests (place, height) of the two marginal ridges
    floor = G.curve([(0.0, -6.8), (1.2, -5.0), (2.0, -3.85), (2.5, -3.35), (3.0, -3.00), (3.5, -2.62), (4.0, -2.17), (4.5, -1.80), (5.2, -1.40), (6.0, -1.04), (7.0, -0.63), (8.0, -0.24), (9.0, 0.14), (10.0, 0.50)], 0.3)
    stand = lambda c: (lambda z: np.maximum(floor(z) - c(z), 0.0))
    mesial = G.curve([(2.4, 0.95), (3.0, 1.32), (3.6, 1.68), (4.2, 1.92), (5.2, 2.13), (6.5, 2.30), (8.0, 2.44), (10.0, 2.52)]), stand(G.curve([(1.2, -5.1), (2.0, -3.95), (2.6, -3.40), (3.1, -3.06), (3.6, -2.76), (4.2, -2.42), (5.0, -2.02), (6.0, -1.51), (7.0, -0.95), (8.0, -0.37), (9.0, 0.09), (10.0, 0.47)]))
    distal = G.curve([(2.4, -1.00), (3.0, -1.38), (3.6, -1.74), (4.2, -1.97), (5.2, -2.16), (6.2, -2.24), (7.4, -2.10), (8.5, -1.80), (10.0, -1.35)]), stand(G.curve([(1.2, -5.1), (2.0, -3.95), (2.6, -3.42), (3.1, -3.08), (3.6, -2.78), (4.2, -2.44), (5.0, -2.02), (6.0, -1.48), (7.0, -0.91), (8.0, -0.34), (9.0, 0.10), (10.0, 0.49)]))

    def lingual(x, z, pit=0.12):
        y = floor(z) - 0.02 * x * x * (1.0 - G.smoothstep(z, 6.0, 9.0))
        for c, h in (mesial, distal):
            y = y - h(z) * np.exp(-np.abs((x - c(z)) / 1.12) ** 2.2)
        y = y - 0.05 * np.exp(-((x - 0.25) / 0.40) ** 2) * G.smoothstep(z, 3.9, 5.0) * (1.0 - G.smoothstep(z, 5.5, 8.0))        # a faint ridge from the cingulum into the fossa
        y = y + 0.09 * np.exp(-((x + 0.10) / 0.60) ** 2 - ((z - 4.35) / 0.60) ** 2)                 # the fossa deepens towards a small pit above the cingulum
        return y + pit * np.exp(-((x + 0.10) / 0.27) ** 2 - ((z - 4.05) / 0.31) ** 2)

    def lingual_dentin(x, z):
        e = 0.05
        f = lambda x, z: lingual(x, z, 0.0)
        gx = (f(x + e, z) - f(x - e, z)) / (2 * e); gz = (f(x, z + e) - f(x, z - e)) / (2 * e)
        return f(x, z) + (0.62 - 0.14 * G.smoothstep(z, 6.0, 8.5)) * np.sqrt(1.0 + np.minimum(gx * gx + gz * gz, 4.0))
    back = G.Plane(lingual, under=lingual_dentin)

    edge = G.curve([(-4.0, 6.64), (-3.0, 7.90), (-2.2, 8.56), (-1.2, 9.06), (0.0, 9.36), (1.0, 9.49), (2.0, 9.48), (2.9, 9.32), (4.0, 8.94)], 0.4)
    mam = lambda x: G.gauss(x, 1.55, 0.60) + 0.9 * G.gauss(x, 0.10, 0.56) + 0.95 * G.gauss(x, -1.30, 0.60)       # the three mamelons
    ridge = lambda x: 0.44 - 0.040 * x * x
    level = lambda d: d * d / (1.0 + (d / 1.5) ** 2)                               # falls away from the edge, then levels off
    top = G.Plane(lambda x, y: edge(x) + 0.04 * (mam(0.8 * x) - 0.8) - 0.45 * level(y - ridge(x)) + 0.08 * (y - ridge(x)),
                  under=lambda x, y: edge(x) - 1.40 + 0.36 * mam(x) - 0.9 * level(y - ridge(x)))

    f = G.on_wall(body, 215, -12.90)                                               # apical foramen, a little short of the apex, distal and lingual of it
    pulp = Pulp(G.rows(G.through([(-11.8, -0.93, -1.27, 0.10, -0.41), (-10.55, -0.53, -0.93, 0.23, -0.42), (-9.25, -0.21, -0.72, 0.34, -0.47), (-7.75, 0.00, -0.61, 0.44, -0.54), (-6.6, 0.09, -0.57, 0.48, -0.56), (-5.3, 0.16, -0.56, 0.52, -0.59),
                                  (-4.0, 0.26, -0.55, 0.58, -0.63), (-2.6, 0.36, -0.54, 0.68, -0.68), (-1.3, 0.45, -0.55, 0.77, -0.67), (0.0, 0.59, -0.60, 0.80, -0.60), (1.0, 0.64, -0.65, 0.79, -0.44), (2.0, 0.70, -0.71, 0.75, -0.19), (3.0, 0.81, -0.82, 0.69, 0.08),
                                  (4.0, 0.93, -0.94, 0.62, 0.22), (5.0, 1.02, -1.03, 0.58, 0.28), (6.0, 1.08, -1.09, 0.56, 0.32)], f, 0.34, 0.46), n=2.1),
                G.roof(4.32, [(0.76, 0.42, 4.98, 1.2, 0.3), (-0.76, 0.42, 4.70, 1.2, 0.3)], 0.45), None, [], edge=(0.30, 0.5))
    targets = dict(crown_length=9.4, root_length=13.2, crown_md=6.7, cervix_md=4.9, crown_fl=6.2, cervix_fl=5.5, cej_mesial=2.8, cej_distal=1.9)
    return Tooth(body=body, cej=cej, flare=flare, top=top, back=back, rim=0.55, rim_in=0.25, back_rim=0.90, back_rim_in=0.56, wall=wall, plan=True, pulp=pulp, skin=G.Ripple(7, 0.006, along=(0.05, 0.35)),
                 lo=(-4.3, -4.2, -13.9), hi=(4.3, 4.1, 10.3),
                 foramina=[f], section=dict(x=[0.0], y=[0.0, 0.4], z=[8.5, 7.5, 6.5, 5.5, 4.5, 3.5, 2.5, 1.5, 0.5, -1, -3, -6, -8, -10, -12]),
                 landmarks={}, targets=targets)

"""Designed maxillary right central incisor (Universal #8), from textbook form and dimensions."""
import numpy as np
from toothgen import (Grid, Loft, curve, cap, corner, bump, smoothstep, smax, dome, to_distance, tissues,
                      surface_texture, noise1d, F32)

SEED = 800

INFO = dict(key='incisor', universal=8, arch='upper', name='Maxillary right central incisor',
            targets=dict(crown_length=10.8, root_length=13.0, crown_md=8.5, cervix_md=7.0,
                         crown_fl=7.0, cervix_fl=6.0, cej_mesial=3.5, cej_distal=2.5))


def build(h=0.1):
    H, R = 10.5, 13.0                       # the crown outlines below are drawn for a 10.5 mm crown
    HC = 10.8                               # and stretched to this crown length (Wheeler 10.5, Woelfel 11.2)
    S = HC / H
    g = Grid((-5.3, -4.7, -R - 0.9), (5.3, 4.7, HC + 0.9), h)
    x, y = g.x, g.y
    z = np.where(g.z > 0, g.z / S, g.z)

    # The incisal edge is nearly straight and a little shorter distally.
    edge = H - 0.30 * smoothstep(-x, -1.5, 4.2)
    ze = z + (H - edge) * smoothstep(z, 5.0, 10.0)

    # --- facial-view outlines (x against height): the proximal outlines converge from the contacts to the cervical line
    XM = curve([(-13.0, 0.30), (-11.5, 0.85), (-9.5, 1.45), (-7.0, 2.05), (-4.5, 2.60), (-2.0, 3.02), (0.0, 3.28),
                (1.5, 3.32), (3.3, 3.38), (4.8, 3.72), (6.5, 4.04), (8.0, 4.17), (8.9, 4.22), (9.7, 4.17), (10.5, 4.02), (11.5, 3.95)])
    XD = curve([(-13.0, -1.20), (-11.5, -1.65), (-9.5, -2.10), (-7.0, -2.55), (-4.5, -2.95), (-2.0, -3.20), (0.0, -3.34),
                (1.5, -3.36), (2.6, -3.38), (4.0, -3.74), (5.5, -4.03), (6.5, -4.14), (7.3, -4.17), (8.6, -4.11), (11.5, -3.99)])
    # --- proximal-view outlines (y against height); the incisal ridge sits a little labial of the root axis
    YF = curve([(-13.0, 0.85), (-11.5, 1.40), (-9.5, 1.98), (-7.0, 2.46), (-4.5, 2.76), (-2.0, 2.92), (0.0, 2.98),
                (0.8, 3.22), (1.8, 3.36), (3.0, 3.33), (4.5, 3.12), (6.0, 2.74), (7.5, 2.22), (9.0, 1.56),
                (10.0, 1.12), (10.5, 0.90), (11.5, 0.80)])
    YL = curve([(-13.0, -0.85), (-11.5, -1.45), (-9.5, -2.06), (-7.0, -2.56), (-4.5, -2.82), (-2.0, -2.94), (0.0, -2.97),
                (1.0, -3.38), (2.2, -3.62), (3.2, -3.42), (4.2, -2.92), (5.2, -2.28), (6.2, -1.68), (7.2, -1.16),
                (8.2, -0.80), (9.2, -0.56), (10.0, -0.40), (10.5, -0.32), (11.5, -0.28)])

    xm = XM(ze) - corner(ze, H, 0.60)
    xd = XD(ze) + corner(ze, H, 1.70)
    yf = YF(ze)
    yl = YL(ze)

    lam = curve([(-13, 0.50), (-3, 0.54), (0, 0.55), (3, 0.58), (6, 0.60), (9, 0.55), (11, 0.50)])(ze)
    nf = curve([(-13, 2.0), (-6, 2.15), (0, 2.3), (3, 2.5), (6, 2.7), (9, 2.9), (11, 2.9)])(ze)
    nl = curve([(-13, 2.0), (-6, 1.85), (0, 1.75), (2, 1.8), (4, 2.0), (6, 2.3), (9, 2.6), (11, 2.6)])(ze)
    crown = smoothstep(ze, 0.0, 4.0)
    body = Loft(xm, xd, yf, yl, mu=0.5, lam=lam, n=(nf + 0.25 * crown, nf - 0.10 * crown, nl, nl))
    # the cingulum sits a little distal of the crown's centre
    xw = x + 0.30 * bump(z, 2.4, 1.8) * smoothstep(-y, 0.5, 2.5)
    d = to_distance(body.evaluate(xw, y), h)
    ux, uy = body.directions()
    labial = smoothstep(uy, 0.15, 0.70)
    lingual = smoothstep(-uy, 0.15, 0.70)

    # --- lingual fossa: a spoon-shaped hollow between the marginal ridges, cingulum and incisal ridge
    wf = curve([(3.0, 0.8), (4.2, 1.5), (5.5, 2.1), (7.0, 2.6), (9.0, 3.0), (11, 3.1)])(ze)
    gx = np.clip(1.0 - ((x + 0.12) / wf) ** 2, 0.0, 1.0) ** 1.6       # a smooth dish that rises evenly to the marginal ridges
    gz = smoothstep(ze, 2.9, 6.2) * (1.0 - 0.65 * smoothstep(ze, 8.2, 10.3))
    fossa = gx * gz * lingual
    d = d + 0.62 * fossa
    # --- two shallow labial developmental depressions between the three labial lobes
    gl = smoothstep(ze, 3.5, 8.0)
    d = d + 0.045 * (bump(x - 0.02 * (ze - 6), 1.40, 0.55) + bump(x + 0.02 * (ze - 6), -1.50, 0.55)) * gl * labial

    # --- incisal ridge: a narrow, slightly rounded table
    roof = z - (edge - 0.30 * (y - 0.29) ** 2)
    d = smax(d, roof, 0.30)
    d = smax(d, dome(x, y, z, -0.45, 0.0, -R, 0.80, 1.4, top=False), 0.25)      # blunt apex

    # --- cervical line: curves incisally 3.5 mm mesially and 2.5 mm distally
    cej = 3.20 * np.maximum(ux, 0) ** 2.5 + 2.40 * np.maximum(-ux, 0) ** 2.5
    hc = z - cej
    d = (d - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)          # enamel stands a hair proud of the root
    d = surface_texture(g, d, hc, SEED, perikymata=0.0009)        # grooves about 1.8 um deep (measured median)
    prox = np.abs(ux) ** 3                                                         # 1 on the proximal surfaces
    # incisal enamel about even along the edge, a little thicker over the two grooves between the three labial
    # lobes, so the dentin rises to three low mamelons; thinner lining the lingual fossa
    mam = bump(x - 0.02 * (ze - 6), 1.40, 0.55) + bump(x + 0.02 * (ze - 6), -1.50, 0.55)
    T = (0.62 + 0.23 * smoothstep(uy, -0.6, 0.6) + 0.12 * prox + (0.06 * mam + 0.03) * smoothstep(ze, 7.4, 9.6)) * (1.0 - 0.20 * fossa)
    T = T * (1.0 - 0.20 * np.maximum(ux, 0.0) ** 3 * smoothstep(ze, 5.0, 7.5))     # thinner at the mesial contact area
    ramp = 0.5 * (1 - (1 - np.clip(hc / 8.5, 0, 1)) ** 1.5) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / 1.5))
    t = np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)
    t = t.astype(F32)
    del ux, uy, labial, lingual, cej, ramp, T, mam, fossa

    # --- pulp: fan-shaped chamber with three horns, one tapering canal
    zs = np.where(g.zs > 0, g.zs / S, g.zs).astype(F32)
    xc = curve([(-13, -0.45), (-9, -0.25), (-4, -0.10), (0, 0.0), (6, 0.0)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 20)
    yc = curve([(-13, 0.0), (0, 0.0), (2.0, -0.02), (3.5, 0.10), (4.5, 0.33), (5.5, 0.62)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 21)
    horn = 0.95 * (bump(x, 1.10, 0.36) + bump(x, -1.12, 0.36)) + 0.40 * bump(x, 0.0, 0.34)
    top = 4.55
    zp = z - horn * smoothstep(z, 3.0, top)
    WX = curve([(-12.5, 0.14), (-12.0, 0.15), (-11.0, 0.18), (-8.0, 0.27), (-6.5, 0.35), (-3.0, 0.58), (0.0, 0.92),
                (2.0, 1.16), (3.6, 1.42), (4.6, 1.52), (6, 1.52)], smooth=0.25)
    WY = curve([(-12.5, 0.15), (-12.0, 0.17), (-11.0, 0.235), (-8.0, 0.38), (-6.5, 0.45), (-3.0, 0.62), (0.0, 0.80),
                (1.5, 0.78), (3.0, 0.56), (4.0, 0.34), (4.6, 0.20), (6, 0.16)], smooth=0.25)
    pend = cap(z + 12.5, 0.3)
    slim = 1.0 - 0.24 * smoothstep(z, -9.5, -6.0)             # published pulp volumes are smaller than a first draft
    wx = (WX(zp) * slim - corner(zp, top, 0.30)) * pend
    wy = WY(zp) * slim * pend
    pn_f = curve([(-13, 2.0), (-4, 2.0), (0, 2.4), (5, 2.4)])(zs)
    pn_l = curve([(-13, 2.0), (-4, 2.0), (0, 1.8), (5, 2.2)])(zs)
    pl = Loft(xc + wx, xc - wx, yc + wy, yc - wy, n=(pn_f, pn_f, pn_l, pn_l))
    pulp = to_distance(pl.evaluate(x, y), h)
    pulp = smax(pulp, zp - top, 0.25)
    wall = curve([(-13, 0.30), (-12, 0.42), (-10, 0.65), (-6, 0.9), (11, 0.9)])(zs)

    fields = tissues(g, d, d, t, pulp, wall, seed=SEED, scallop=0.006)
    path = dict(fl=lambda q: np.interp(q, g.zs, xc), md=lambda X, Z: np.interp(Z, g.zs, yc))
    return dict(grid=g, fields=fields, info=INFO, section_path=path)

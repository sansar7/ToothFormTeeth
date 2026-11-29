"""Designed mandibular right canine (Universal #27), from textbook form and dimensions. Built the way the
maxillary canine is (design_canine.py); the crown is longer and narrower, its mesial outline runs straight
on from the root, the cingulum and lingual ridge are faint, and the root is flattened with proximal grooves."""
import numpy as np
from toothgen import (Grid, Loft, curve, cap, bump, smoothstep, smax, dome, to_distance, tissues,
                      surface_texture, noise1d, F32)

SEED = 2700
INFO = dict(key='man_canine', family='canine', universal=27, arch='lower', name='Mandibular right canine',
            targets=dict(crown_length=11.0, root_length=15.95, crown_md=6.9, cervix_md=5.35,
                         crown_fl=7.6, cervix_fl=7.2, cej_mesial=2.5, cej_distal=1.0))


def build(h=0.1):
    H, R = 11.0, 15.95
    g = Grid((-4.7, -4.9, -R - 0.9), (4.4, 4.8, H + 0.9), h)
    x, y, z, zs = g.x, g.y, g.z, g.zs

    # --- labial view: the mesial outline is nearly straight with the root; short mesial cusp ridge, long distal one
    XM = curve([(-15.95, -0.30), (-14.5, 0.25), (-12.0, 0.85), (-9.0, 1.38), (-6.0, 1.80), (-3.0, 2.20), (-1.0, 2.50),
                (0.0, 2.65), (2.0, 2.90), (4.0, 3.10), (6.0, 3.24), (7.8, 3.30), (8.6, 3.28), (9.3, 2.92), (10.0, 2.15),
                (10.6, 1.40), (11.0, 0.95), (12.0, 0.95)], smooth=0.30)
    XD = curve([(-15.95, -1.20), (-14.5, -1.55), (-12.0, -1.90), (-9.0, -2.12), (-6.0, -2.30), (-3.0, -2.50), (-1.0, -2.64),
                (0.0, -2.70), (1.5, -2.90), (3.5, -3.25), (5.5, -3.52), (6.6, -3.60), (7.3, -3.60), (8.0, -3.38), (8.8, -2.70),
                (9.6, -1.90), (10.4, -1.25), (11.0, -0.85), (12.0, -0.85)], smooth=0.30)
    # --- proximal view: less bulky than the upper canine (the lingual lean of the incisal half is added below)
    YF = curve([(-15.95, 0.60), (-14.5, 1.38), (-12.0, 2.15), (-9.0, 2.70), (-6.0, 3.12), (-3.0, 3.45), (-1.0, 3.58),
                (0.0, 3.60), (1.0, 3.78), (2.4, 3.86), (4.0, 3.66), (5.6, 3.24), (7.2, 2.64), (8.6, 2.08), (9.8, 1.52),
                (10.5, 1.22), (11.0, 1.05), (12.0, 1.05)], smooth=0.30)
    YL = curve([(-15.95, -0.60), (-14.5, -1.38), (-12.0, -2.15), (-9.0, -2.73), (-6.0, -3.16), (-3.0, -3.48), (-1.0, -3.60),
                (0.0, -3.62), (1.2, -3.74), (2.6, -3.72), (3.8, -3.30), (5.0, -2.66), (6.2, -1.98), (7.4, -1.32), (8.6, -0.82),
                (9.8, -0.46), (11.0, -0.28), (12.0, -0.28)], smooth=0.30)
    xm, xd, yf, yl = XM(zs), XD(zs), YF(zs), YL(zs)

    mu = curve([(-15.95, 0.50), (0, 0.50), (3, 0.53), (7, 0.55), (11, 0.50)])(zs)
    lam = curve([(-15.95, 0.50), (-3, 0.51), (0, 0.52), (4, 0.54), (7, 0.55), (11, 0.50)])(zs)
    n_mf = curve([(-15.95, 2.0), (-8, 2.1), (0, 2.15), (3, 2.2), (6, 2.2), (9, 2.0), (11, 2.0)])(zs)
    n_df = curve([(-15.95, 2.0), (-8, 2.1), (0, 2.10), (3, 1.95), (6, 1.85), (9, 1.9), (11, 2.0)])(zs)
    n_l = curve([(-15.95, 2.0), (-8, 1.9), (0, 1.85), (3, 1.9), (6, 2.1), (9, 2.1), (11, 2.0)])(zs)
    body = Loft(xm, xd, yf, yl, mu=mu, lam=lam, n=(n_mf, n_df, n_l, n_l))
    # the crown leans lingually from the cervical third up, evenly, so the cusp tip sits a little lingual of the root
    # axis; and it is turned a little distolingually: the distal cusp ridge lies lingual of the tip (sampled further facially)
    y = y + 0.62 * smoothstep(z, 1.0, H + 1.5) + 0.55 * smoothstep(-x, 0.3, 3.3) * smoothstep(z, 4.0, 9.5)
    d = to_distance(body.evaluate(x, y), h)
    ux, uy = body.directions()
    labial = smoothstep(uy, 0.10, 0.65)
    lingual = smoothstep(-uy, 0.10, 0.65)

    # --- lingual: a faint lingual ridge with a shallow fossa on each side
    gz = smoothstep(z, 3.8, 6.8) * (1.0 - smoothstep(z, 8.6, 10.3))
    wide = curve([(3.8, 0.85), (6.5, 1.30), (9.0, 1.10), (11, 0.6)])(zs)
    cm = curve([(3.8, 1.00), (6.5, 1.50), (9.0, 1.25), (11, 0.7)])(zs)
    dish = lambda u: np.clip(1.0 - u * u, 0.0, 1.0) ** 2
    d = d + 0.17 * gz * lingual * (dish((x - cm) / wide) + dish((x + cm + 0.10) / (wide * 1.08)))
    # --- labial: a low labial ridge between two faint depressions
    gl = smoothstep(z, 3.2, 7.0) * (1.0 - smoothstep(z, 9.6, 10.6))
    d = d + 0.07 * gl * labial * (bump(x, 1.60, 0.58) + bump(x, -1.70, 0.66))
    d = d + 0.08 * bump(z, 2.8, 1.7) * smoothstep(-ux, 0.45, 0.85) * smoothstep(uy, -0.2, 0.5)
    # --- root: developmental depressions on the mesial and distal surfaces, the distal one deeper
    groove = smoothstep(-z, 1.5, 4.0) * (1.0 - smoothstep(-z, 10.5, 13.8))
    d = d + groove * bump(uy, 0.0, 0.32) * (0.28 * smoothstep(ux, 0.6, 0.9) + 0.40 * smoothstep(-ux, 0.6, 0.9))

    d = smax(d, dome(x, y, z, 0.0, 0.38, H, 0.72, 0.56, ky=1.6), 0.30)      # cusp tip, blunter than the upper canine's
    d = smax(d, dome(x, y, z, -0.75, 0.0, -R, 0.50, 1.6, top=False), 0.25)

    cej = 2.47 * np.maximum(ux, 0) ** 2.5 + 1.40 * np.maximum(-ux, 0) ** 2.5
    hc = z - cej
    d = (d - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)
    d = surface_texture(g, d, hc, SEED, perikymata=0.0018)
    T = 0.70 + 0.20 * smoothstep(uy, -0.6, 0.6) + 0.22 * smoothstep(z, 8.4, 10.4) + 0.24 * np.abs(ux) ** 3     # thicker at the contacts
    ramp = 0.5 * (1 - (1 - np.clip(hc / 9.2, 0, 1)) ** 1.5) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / 1.8))
    t = (np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)).astype(F32)
    del ux, uy, labial, lingual, cej, ramp, T

    # --- pulp: one horn towards the cusp; a canal that is wide labiolingually and round near the apex
    xc = curve([(-15.95, -0.75), (-12.0, -0.48), (-8.5, -0.22), (-4.0, -0.07), (0.0, 0.0), (2.0, -0.02), (4.0, -0.08), (6.5, -0.05)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 20)
    yc = curve([(-15.95, 0.0), (-8.0, 0.04), (0.0, 0.0), (2.5, 0.02), (4.4, 0.12), (5.9, 0.30)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 21)
    WX = curve([(-15.35, 0.14), (-14.95, 0.165), (-13.95, 0.20), (-11.0, 0.25), (-8.0, 0.31), (-4.0, 0.42), (0.0, 0.58),
                (2.2, 0.72), (3.8, 0.56), (5.0, 0.28), (5.9, 0.10)], smooth=0.25)
    WY = curve([(-15.35, 0.15), (-14.95, 0.225), (-13.95, 0.26), (-11.0, 0.34), (-8.0, 0.50), (-4.0, 0.72), (0.0, 0.90),
                (2.2, 0.86), (3.8, 0.60), (5.0, 0.30), (5.9, 0.10)], smooth=0.25)
    pend = cap(zs + 15.35, 0.3) * cap(5.9 - zs, 0.22)
    wx = WX(zs) * pend; wy = WY(zs) * pend
    pl = Loft(xc + wx, xc - wx, yc + wy, yc - wy, n=(2.0, 2.0, 2.0, 2.0))
    pulp = to_distance(pl.evaluate(x, y), h)
    wall = curve([(-15.95, 0.30), (-14.95, 0.42), (-12.95, 0.65), (-8.0, 0.88), (12, 0.88)])(zs)

    fields = tissues(g, d, d, t, pulp, wall, seed=SEED, scallop=0.005)
    path = dict(fl=lambda q: np.interp(q, g.zs, xc), md=lambda X, Z: np.interp(Z, g.zs, yc))
    return dict(grid=g, fields=fields, info=INFO, section_path=path)

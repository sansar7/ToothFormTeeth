"""Designed maxillary right canine (Universal #6), from textbook form and dimensions."""
import numpy as np
from toothgen import (Grid, Loft, curve, cap, bump, smoothstep, smax, dome, to_distance, tissues,
                      surface_texture, noise1d, F32)

SEED = 600

INFO = dict(key='canine', universal=6, arch='upper', name='Maxillary right canine',
            targets=dict(crown_length=10.3, root_length=16.7, crown_md=7.5, cervix_md=5.5,
                         crown_fl=8.0, cervix_fl=7.0, cej_mesial=2.5, cej_distal=1.5))


def build(h=0.1):
    H, R = 10.0, 17.0                       # the outlines below are drawn for a 10 mm crown and a 17 mm root
    HC, RC = 10.3, 16.7                     # and stretched to these lengths (Wheeler 10.0 / 17.0, Woelfel 10.6 / 16.5)
    SC, SR = HC / H, RC / R
    g = Grid((-4.9, -5.1, -RC - 0.9), (4.7, 4.9, HC + 0.9), h)
    x, y = g.x, g.y
    z = np.where(g.z > 0, g.z / SC, g.z / SR)
    zs = np.where(g.zs > 0, g.zs / SC, g.zs / SR).astype(F32)

    # --- facial-view outlines: cusp tip on the root axis, short mesial and long distal cusp ridge,
    #     mesial contact at the junction of the incisal and middle thirds, distal contact lower
    XM = curve([(-17.0, -0.35), (-15.5, 0.25), (-13.0, 0.95), (-10.0, 1.55), (-7.0, 1.95), (-4.0, 2.28), (-1.5, 2.60),
                (0.0, 2.75), (2.0, 3.10), (4.0, 3.38), (6.0, 3.53), (6.9, 3.55), (7.6, 3.36), (8.5, 2.38),
                (9.4, 1.22), (10.0, 0.45), (11.0, 0.45)], smooth=0.30)
    XD = curve([(-17.0, -1.25), (-15.5, -1.60), (-13.0, -1.95), (-10.0, -2.18), (-7.0, -2.33), (-4.0, -2.48), (-1.5, -2.68),
                (0.0, -2.75), (1.5, -2.98), (3.0, -3.50), (4.5, -3.88), (5.2, -3.95), (6.2, -3.78), (6.9, -3.42),
                (8.0, -2.33), (9.0, -1.34), (10.0, -0.35), (11.0, -0.35)], smooth=0.30)
    # --- proximal-view outlines: bulky labiolingually, cusp tip labial of the root axis
    YF = curve([(-17.0, 0.55), (-15.5, 1.20), (-13.0, 1.95), (-10.0, 2.55), (-7.0, 3.00), (-4.0, 3.34), (-1.5, 3.50),
                (0.0, 3.54), (1.0, 3.74), (2.5, 3.90), (4.0, 3.74), (5.5, 3.34), (7.0, 2.72), (8.5, 1.98),
                (9.4, 1.42), (10.0, 1.05), (11.0, 1.05)], smooth=0.30)
    YL = curve([(-17.0, -0.55), (-15.5, -1.20), (-13.0, -1.95), (-10.0, -2.60), (-7.0, -3.05), (-4.0, -3.36), (-1.5, -3.50),
                (0.0, -3.54), (1.2, -3.92), (2.8, -4.10), (4.0, -3.72), (5.0, -3.00), (6.0, -2.18), (7.0, -1.42),
                (8.0, -0.72), (9.0, -0.08), (10.0, 0.35), (11.0, 0.35)], smooth=0.30)

    xm, xd, yf, yl = XM(zs), XD(zs), YF(zs), YL(zs)

    mu = curve([(-17, 0.50), (0, 0.50), (3, 0.54), (7, 0.56), (10, 0.50)])(zs)        # labial ridge slightly mesial
    lam = curve([(-17, 0.50), (-3, 0.52), (0, 0.53), (4, 0.55), (7, 0.56), (10, 0.50)])(zs)
    n_mf = curve([(-17, 2.0), (-8, 2.1), (0, 2.15), (3, 2.2), (6, 2.2), (9, 2.0), (10, 2.0)])(zs)
    n_df = curve([(-17, 2.0), (-8, 2.1), (0, 2.10), (3, 1.95), (6, 1.85), (9, 1.9), (10, 2.0)])(zs)
    n_l = curve([(-17, 2.0), (-8, 1.9), (0, 1.85), (3, 1.9), (6, 2.1), (9, 2.1), (10, 2.0)])(zs)
    body = Loft(xm, xd, yf, yl, mu=mu, lam=lam, n=(n_mf, n_df, n_l, n_l))
    d = to_distance(body.evaluate(x, y), h)
    ux, uy = body.directions()
    labial = smoothstep(uy, 0.10, 0.65)
    lingual = smoothstep(-uy, 0.10, 0.65)

    # --- lingual: a lingual ridge from cusp tip to cingulum between two shallow fossae, bounded by the marginal ridges
    gz = smoothstep(z, 3.6, 6.4) * (1.0 - smoothstep(z, 7.8, 9.5))
    wide = curve([(3.5, 0.95), (6.0, 1.45), (8.5, 1.20), (10, 0.7)])(zs)
    cm = curve([(3.5, 1.15), (6.0, 1.70), (8.5, 1.40), (10, 0.8)])(zs)
    dish = lambda u: np.clip(1.0 - u * u, 0.0, 1.0) ** 2
    d = d + 0.44 * gz * lingual * (dish((x - cm) / wide) + dish((x + cm + 0.12) / (wide * 1.08)))
    # --- labial: the middle lobe stands out as a low labial ridge between two shallow depressions
    gl = smoothstep(z, 3.0, 6.5) * (1.0 - smoothstep(z, 8.8, 9.8))
    d = d + gl * labial * (0.15 * (bump(x, 1.75, 0.60) + bump(x, -1.80, 0.70)) - 0.04 * bump(x, 0.15, 0.70))
    # --- the distal half of the crown is drawn out: a slight hollow in the distolabial cervical third
    d = d + 0.10 * bump(z, 2.6, 1.6) * smoothstep(-ux, 0.45, 0.85) * smoothstep(uy, -0.2, 0.5)
    # --- root: longitudinal grooves on the mesial and distal surfaces, the mesial one deeper
    groove = smoothstep(-z, 1.5, 4.0) * (1.0 - smoothstep(-z, 11.0, 14.5))
    d = d + groove * bump(uy, 0.0, 0.32) * (0.34 * smoothstep(ux, 0.6, 0.9) + 0.28 * smoothstep(-ux, 0.6, 0.9))

    d = smax(d, dome(x, y, z, 0.05, 0.70, H, 0.65, 0.60, ky=0.6), 0.30)      # rounded cusp tip
    d = smax(d, dome(x, y, z, -0.80, 0.0, -R, 0.50, 1.6, top=False), 0.25)   # tapered apex

    # --- cervical line: curves incisally 2.5 mm mesially and 1.5 mm distally
    cej = 2.25 * np.maximum(ux, 0) ** 2.5 + 1.45 * np.maximum(-ux, 0) ** 2.5
    hc = z - cej
    d = (d - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)
    d = surface_texture(g, d, hc, SEED, perikymata=0.0021)        # grooves about 4.2 um deep (measured median)
    T = 0.92 + 0.26 * smoothstep(uy, -0.6, 0.6) + 0.25 * smoothstep(z, 7.5, 9.5)     # thicker towards the cusp
    ramp = 0.5 * (1 - (1 - np.clip(hc / 8.5, 0, 1)) ** 1.5) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / 1.8))
    t = np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)
    t = t.astype(F32)
    del ux, uy, labial, lingual, cej, ramp, T

    # --- pulp: one horn toward the cusp; the canal is wide labiolingually and round near the apex
    xc = curve([(-17, -0.80), (-13, -0.50), (-9, -0.24), (-4, -0.08), (0, 0.0), (2.0, -0.03), (4.0, -0.15), (6, -0.15)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 20)
    yc = curve([(-17, 0.0), (0, 0.0), (2.5, 0.04), (4.0, 0.28), (5.2, 0.58)])(zs) + 0.03 * noise1d(zs, 4.0, SEED + 21)
    WX = curve([(-16.4, 0.14), (-16.0, 0.145), (-15.0, 0.22), (-12.0, 0.25), (-8.5, 0.34), (-4.0, 0.48), (0.0, 0.66),
                (2.0, 0.80), (3.4, 0.62), (4.4, 0.30), (5.1, 0.10)], smooth=0.25)
    WY = curve([(-16.4, 0.15), (-16.0, 0.155), (-15.0, 0.29), (-12.0, 0.315), (-8.5, 0.48), (-4.0, 0.68), (0.0, 0.86),
                (2.0, 0.84), (3.4, 0.60), (4.4, 0.30), (5.1, 0.10)], smooth=0.25)
    pend = cap(zs + 16.4, 0.3) * cap(5.1 - zs, 0.22)
    wx = WX(zs) * pend; wy = WY(zs) * pend
    pl = Loft(xc + wx, xc - wx, yc + wy, yc - wy, n=(2.0, 2.0, 2.0, 2.0))
    pulp = to_distance(pl.evaluate(x, y), h)
    wall = curve([(-17, 0.30), (-16, 0.42), (-14, 0.65), (-9, 0.9), (11, 0.9)])(zs)

    fields = tissues(g, d, d, t, pulp, wall, seed=SEED, scallop=0.005)
    path = dict(fl=lambda q: np.interp(q, g.zs, xc), md=lambda X, Z: np.interp(Z, g.zs, yc))
    return dict(grid=g, fields=fields, info=INFO, section_path=path)

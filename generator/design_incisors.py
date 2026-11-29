"""Designed incisors after the first: maxillary lateral (#7), mandibular central (#25) and lateral (#26),
from textbook form and dimensions. build(h, variant). Built the way the maxillary central incisor is
(design_incisor.py): lofted outlines of the labial and proximal views, a lingual fossa between marginal
ridges, an incisal ridge, a fan-shaped pulp with horns and one tapering canal."""
import numpy as np
from toothgen import (Grid, Loft, curve, cap, corner, bump, smoothstep, smax, dome, to_distance, tissues,
                      surface_texture, noise1d, F32)


def _info(key, universal, name, arch, **targets):
    return dict(key=key, family='incisor', universal=universal, arch=arch, name=name, targets=targets)


MAX_LATERAL = dict(
    info=_info('max_lateral', 7, 'Maxillary right lateral incisor', 'upper', crown_length=9.4, root_length=13.2, crown_md=6.6,
               cervix_md=4.9, crown_fl=6.1, cervix_fl=5.3, cej_mesial=3.0, cej_distal=2.0),
    seed=700, H=9.4, R=13.2, lo=(-4.3, -4.2), hi=(4.3, 4.1),
    XM=[(-13.2, -0.35), (-12.0, 0.15), (-10.0, 0.72), (-7.5, 1.25), (-5.0, 1.68), (-2.5, 2.05), (0.0, 2.40), (1.5, 2.41),
        (2.9, 2.46), (4.2, 2.82), (5.4, 3.14), (6.5, 3.26), (7.4, 3.20), (8.4, 2.98), (9.4, 2.80), (10.4, 2.70)],
    XD=[(-13.2, -1.25), (-12.0, -1.60), (-10.0, -1.95), (-7.5, -2.18), (-5.0, -2.33), (-2.5, -2.42), (0.0, -2.46), (1.0, -2.46),
        (2.0, -2.47), (3.0, -2.70), (4.0, -3.04), (4.8, -3.26), (5.4, -3.32), (6.4, -3.22), (7.5, -2.98), (9.4, -2.60), (10.4, -2.50)],
    YF=[(-13.2, 0.55), (-12.0, 1.05), (-10.0, 1.60), (-7.5, 2.08), (-5.0, 2.38), (-2.5, 2.56), (0.0, 2.63), (0.8, 2.84),
        (1.7, 2.95), (2.8, 2.92), (4.2, 2.72), (5.6, 2.36), (7.0, 1.86), (8.2, 1.36), (9.0, 1.02), (9.4, 0.86), (10.4, 0.76)],
    YL=[(-13.2, -0.55), (-12.0, -1.05), (-10.0, -1.62), (-7.5, -2.12), (-5.0, -2.42), (-2.5, -2.60), (0.0, -2.67), (1.0, -3.02),
        (2.0, -3.20), (2.9, -3.02), (3.8, -2.56), (4.8, -1.98), (5.8, -1.46), (6.8, -1.02), (7.8, -0.70), (8.6, -0.50),
        (9.4, -0.34), (10.4, -0.30)],
    corner_m=0.95, corner_d=2.30, edge_drop=(0.55, -1.0, 3.2), edge_y=0.26, edge_slope=(4.5, 9.0),
    lam=[(-13.2, 0.50), (-3, 0.54), (0, 0.55), (3, 0.58), (5.5, 0.60), (8, 0.55), (10.4, 0.50)],
    nf=[(-13.2, 2.0), (-6, 2.1), (0, 2.2), (3, 2.3), (5.5, 2.45), (8, 2.6), (10.4, 2.6)],
    nl=[(-13.2, 2.0), (-6, 1.85), (0, 1.75), (2, 1.8), (4, 2.0), (5.5, 2.3), (8, 2.5), (10.4, 2.5)], n_add=(0.20, -0.12),
    cingulum_shift=0.25, cingulum_z=(2.2, 1.6),
    fossa=dict(depth=0.95, wf=[(2.8, 0.60), (3.8, 1.10), (5.0, 1.55), (6.5, 1.95), (8.2, 2.25), (10.4, 2.30)], x0=-0.10,
               z=(3.0, 6.2, 7.4, 9.1), keep=0.72),
    pit=(-0.10, 3.30, 0.11, 0.26),                     # small lingual pit where the fossa meets the cingulum
    labial=(0.035, 1.05, -1.12, 0.42, 3.2, 7.2), twist=0.0, bend=(0.55, 4.5), root_grooves=(0.05, 0.07, 2.0, 4.5, 9.0, 12.0),
    apex=(-0.80, 0.0, 0.55, 1.5), cej=(2.95, 1.95), perikymata=0.0010,
    enamel=dict(base=0.55, labial=0.20, prox=0.30, incisal=0.06, mamelon=0.15, fossa=0.35, zi=(6.4, 8.5), span=7.6, rise=2.5),
    pulp=dict(xc=[(-13.2, -0.78), (-10.0, -0.50), (-6.0, -0.22), (-2.0, -0.05), (0.0, 0.0), (6.0, 0.0)],
              yc=[(-13.2, 0.0), (0.0, 0.0), (2.0, -0.02), (3.2, 0.08), (4.2, 0.28), (5.0, 0.48)],
              horns=[(0.78, 0.75, 0.30), (-0.80, 0.75, 0.30), (0.0, 0.30, 0.30)], top=4.05, rise=(2.6, 4.05), slim=0.88,
              WX=[(-12.7, 0.13), (-12.2, 0.16), (-11.2, 0.165), (-8.2, 0.235), (-6.0, 0.30), (-3.0, 0.45), (0.0, 0.68), (2.0, 0.90),
                  (3.4, 1.08), (4.1, 1.12), (5.5, 1.12)],
              WY=[(-12.7, 0.15), (-12.2, 0.21), (-11.2, 0.29), (-8.2, 0.385), (-6.0, 0.44), (-3.0, 0.56), (0.0, 0.70), (1.4, 0.68),
                  (2.7, 0.48), (3.6, 0.28), (4.1, 0.18), (5.5, 0.15)],
              end=-12.7, pn=[(-13.2, 2.0), (-4, 2.0), (0, 2.3), (5, 2.3)],
              wall=[(-13.2, 0.30), (-12.2, 0.42), (-10.2, 0.62), (-6.0, 0.85), (11, 0.85)]),
    scallop=0.006,
)

MAN_CENTRAL = dict(
    info=_info('man_central', 25, 'Mandibular right central incisor', 'lower', crown_length=9.0, root_length=12.55, crown_md=5.15,
               cervix_md=3.5, crown_fl=5.9, cervix_fl=5.35, cej_mesial=3.0, cej_distal=2.0),
    seed=2500, H=9.0, R=12.55, lo=(-3.5, -3.9), hi=(3.5, 3.8),
    XM=[(-12.55, -0.15), (-11.5, 0.20), (-9.5, 0.62), (-7.0, 0.98), (-4.5, 1.28), (-2.0, 1.55), (0.0, 1.74), (1.5, 1.95),
        (3.5, 2.22), (5.5, 2.42), (7.4, 2.55), (8.2, 2.57), (9.0, 2.50), (10.0, 2.45)],
    XD=[(-12.55, -0.85), (-11.5, -1.05), (-9.5, -1.28), (-7.0, -1.45), (-4.5, -1.60), (-2.0, -1.72), (0.0, -1.78), (1.5, -1.98),
        (3.5, -2.24), (5.5, -2.44), (7.3, -2.57), (8.1, -2.59), (9.0, -2.52), (10.0, -2.47)],
    YF=[(-12.55, 0.50), (-11.5, 1.00), (-9.5, 1.65), (-7.0, 2.18), (-4.5, 2.50), (-2.0, 2.63), (0.0, 2.66), (0.8, 2.82),
        (1.6, 2.90), (2.8, 2.78), (4.2, 2.42), (5.6, 1.95), (7.0, 1.46), (8.2, 1.02), (9.0, 0.70), (10.0, 0.30)],
    YL=[(-12.55, -0.50), (-11.5, -1.00), (-9.5, -1.65), (-7.0, -2.20), (-4.5, -2.52), (-2.0, -2.66), (0.0, -2.69), (1.0, -2.88),
        (1.9, -3.00), (2.9, -2.80), (3.9, -2.36), (4.9, -1.86), (5.9, -1.42), (6.9, -1.06), (7.9, -0.78), (9.0, -0.52),
        (10.0, -0.24)],
    corner_m=0.35, corner_d=0.45, edge_drop=(0.08, -0.5, 2.2), edge_y=0.06, edge_slope=(4.5, 8.6),
    lam=[(-12.55, 0.50), (0, 0.50), (3, 0.52), (6, 0.52), (10, 0.50)],
    nf=[(-12.55, 2.0), (-6, 2.1), (0, 2.25), (3, 2.5), (6, 2.8), (10, 3.0)],
    nl=[(-12.55, 2.0), (-6, 1.9), (0, 1.8), (2, 1.85), (4, 2.1), (6, 2.5), (10, 2.8)], n_add=(0.0, 0.0),
    cingulum_shift=0.0, cingulum_z=(2.0, 1.6),
    fossa=dict(depth=0.30, wf=[(2.6, 0.50), (3.8, 0.90), (5.2, 1.30), (7.0, 1.65), (10.0, 1.80)], x0=0.0, z=(2.6, 5.8, 7.0, 8.6), keep=0.7),
    labial=(0.02, 0.85, -0.85, 0.36, 3.5, 7.5), twist=0.0, lean=(0.25, 1.5), root_grooves=(0.22, 0.24, 1.5, 3.5, 7.5, 10.5), trim_md=0.05,
    apex=(-0.50, 0.0, 0.42, 1.5), cej=(2.68, 2.0), perikymata=0.0010,
    enamel=dict(base=0.50, labial=0.14, prox=0.0, incisal=0.12, mamelon=0.14, fossa=0.30, contact=(0.03, 0.08), zi=(6.4, 8.3), span=7.2, rise=1.5),
    pulp=dict(xc=[(-12.55, -0.50), (-9.5, -0.33), (-6.0, -0.14), (-2.0, -0.04), (0.0, 0.0), (6.0, 0.0)],
              yc=[(-12.55, 0.0), (0.0, -0.01), (2.0, -0.04), (3.2, 0.02), (4.2, 0.12), (5.0, 0.20)],
              horns=[(0.48, 0.60, 0.24), (-0.50, 0.60, 0.24)], top=4.15, rise=(2.8, 4.15), slim=0.93,
              WX=[(-12.0, 0.11), (-11.55, 0.125), (-10.55, 0.125), (-7.55, 0.145), (-5.0, 0.19), (-2.5, 0.27), (0.0, 0.36), (2.0, 0.50),
                  (3.4, 0.66), (4.2, 0.72), (5.5, 0.72)],
              WY=[(-12.0, 0.15), (-11.55, 0.185), (-10.55, 0.26), (-7.55, 0.405), (-5.0, 0.50), (-2.5, 0.62), (0.0, 0.72), (1.5, 0.68),
                  (2.8, 0.48), (3.7, 0.28), (4.2, 0.18), (5.5, 0.15)],
              end=-12.0, pn=[(-12.55, 2.0), (5, 2.0)],
              wall=[(-12.55, 0.28), (-11.5, 0.40), (-9.5, 0.50), (-6.0, 0.64), (0.0, 0.80), (11, 0.80)]),
    scallop=0.005,
)

MAN_LATERAL = dict(
    info=_info('man_lateral', 26, 'Mandibular right lateral incisor', 'lower', crown_length=9.45, root_length=13.75, crown_md=5.6,
               cervix_md=3.9, crown_fl=6.3, cervix_fl=5.7, cej_mesial=3.0, cej_distal=2.0),
    seed=2600, H=9.45, R=13.75, lo=(-3.8, -4.1), hi=(3.8, 4.0),
    XM=[(-13.75, -0.20), (-12.6, 0.20), (-10.5, 0.68), (-8.0, 1.05), (-5.0, 1.40), (-2.5, 1.68), (0.0, 1.92), (1.5, 2.14),
        (3.5, 2.42), (5.6, 2.64), (7.6, 2.78), (8.5, 2.80), (9.45, 2.72), (10.5, 2.68)],
    XD=[(-13.75, -1.00), (-12.6, -1.20), (-10.5, -1.45), (-8.0, -1.62), (-5.0, -1.78), (-2.5, -1.90), (0.0, -1.97), (1.5, -2.18),
        (3.5, -2.46), (5.4, -2.68), (7.0, -2.80), (7.9, -2.82), (9.45, -2.70), (10.5, -2.65)],
    YF=[(-13.75, 0.50), (-12.6, 1.05), (-10.5, 1.75), (-8.0, 2.28), (-5.0, 2.62), (-2.5, 2.78), (0.0, 2.83), (0.8, 3.00),
        (1.7, 3.08), (3.0, 2.95), (4.5, 2.55), (6.0, 2.04), (7.4, 1.52), (8.6, 1.06), (9.45, 0.72), (10.5, 0.30)],
    YL=[(-13.75, -0.50), (-12.6, -1.05), (-10.5, -1.75), (-8.0, -2.30), (-5.0, -2.66), (-2.5, -2.82), (0.0, -2.87), (1.0, -3.08),
        (2.0, -3.22), (3.0, -3.02), (4.0, -2.56), (5.1, -2.02), (6.2, -1.54), (7.2, -1.16), (8.3, -0.84), (9.45, -0.54),
        (10.5, -0.24)],
    corner_m=0.40, corner_d=0.85, edge_drop=(0.25, -0.6, 2.5), edge_y=0.07, edge_slope=(4.8, 9.0),
    lam=[(-13.75, 0.50), (0, 0.50), (3, 0.52), (6, 0.52), (10.5, 0.50)],
    nf=[(-13.75, 2.0), (-6, 2.1), (0, 2.25), (3, 2.5), (6, 2.8), (10.5, 3.0)],
    nl=[(-13.75, 2.0), (-6, 1.9), (0, 1.8), (2, 1.85), (4, 2.1), (6, 2.5), (10.5, 2.8)], n_add=(0.05, -0.08),
    cingulum_shift=0.12, cingulum_z=(2.1, 1.6),
    fossa=dict(depth=0.30, wf=[(2.7, 0.55), (3.9, 0.98), (5.4, 1.42), (7.2, 1.80), (10.5, 1.95)], x0=-0.05, z=(2.7, 6.0, 7.3, 9.0), keep=0.7),
    labial=(0.02, 0.92, -0.95, 0.38, 3.6, 7.8), twist=7.0, lean=(0.28, 1.5), root_grooves=(0.24, 0.28, 1.5, 3.5, 8.0, 11.5), trim_md=0.04,
    apex=(-0.60, 0.0, 0.44, 1.5), cej=(2.67, 1.88), perikymata=0.0010,
    enamel=dict(base=0.50, labial=0.15, prox=0.06, incisal=0.12, mamelon=0.14, fossa=0.30, contact=(0.12, 0.06), zi=(6.8, 8.7), span=7.6, rise=1.5),
    pulp=dict(xc=[(-13.75, -0.60), (-10.5, -0.38), (-6.5, -0.16), (-2.0, -0.04), (0.0, 0.0), (6.0, 0.0)],
              yc=[(-13.75, 0.0), (-7.0, 0.04), (0.0, -0.01), (2.0, -0.04), (3.4, 0.02), (4.4, 0.12), (5.2, 0.20)],
              horns=[(0.52, 0.62, 0.25), (-0.55, 0.62, 0.25)], top=4.35, rise=(3.0, 4.35),
              WX=[(-13.2, 0.11), (-12.75, 0.125), (-11.75, 0.13), (-8.75, 0.155), (-5.5, 0.20), (-2.5, 0.29), (0.0, 0.39), (2.0, 0.54),
                  (3.5, 0.72), (4.4, 0.78), (5.7, 0.78)],
              WY=[(-13.2, 0.15), (-12.75, 0.185), (-11.75, 0.26), (-8.75, 0.41), (-5.5, 0.52), (-2.5, 0.65), (0.0, 0.76), (1.5, 0.72),
                  (2.9, 0.50), (3.9, 0.29), (4.4, 0.18), (5.7, 0.15)],
              end=-13.2, pn=[(-13.75, 2.0), (5, 2.0)],
              wall=[(-13.75, 0.28), (-12.7, 0.40), (-10.7, 0.56), (-6.5, 0.72), (0.0, 0.82), (11, 0.82)]),
    scallop=0.005,
)


def _incisor(h, S):
    H, R, seed = S['H'], S['R'], S['seed']
    g = Grid((S['lo'][0], S['lo'][1], -R - 0.9), (S['hi'][0], S['hi'][1], H + 0.9), h)
    x, y, z, zs = g.x, g.y, g.z, g.zs
    if S['twist']:                                # the crown is turned a little distolingually on its root
        th = np.radians(S['twist']) * smoothstep(z, 0.5, H)          # (sampling turned by -th: the distal (-x) end goes lingual)
        x, y = np.cos(th) * x + np.sin(th) * y, -np.sin(th) * x + np.cos(th) * y
    if S.get('lean'):                             # the incisal ridge leans a little lingually, over the root axis
        a, z0 = S['lean']
        y = y + a * smoothstep(z, z0, H)
    bend = 0.0
    if S.get('bend'):                             # the apical part of the root curves distally (the canal follows it)
        amt, L = S['bend']
        bend = amt * np.clip((-R + L - zs) / L, 0.0, 1.0) ** 2
    # incisal edge: nearly straight, a little shorter distally
    drop, x0, x1 = S['edge_drop']
    edge = H - drop * smoothstep(-x, x0, x1)
    ze = z + (H - edge) * smoothstep(z, *S['edge_slope'])
    XM, XD, YF, YL = [curve(S[k]) for k in ('XM', 'XD', 'YF', 'YL')]
    trim = S.get('trim_md', 0.0) * smoothstep(ze, 0.5, 3.0)                    # fine adjustment of the crown's width
    xm = XM(ze) - corner(ze, H, S['corner_m']) - trim
    xd = XD(ze) + corner(ze, H, S['corner_d']) + trim
    lam = curve(S['lam'])(ze); nf = curve(S['nf'])(ze); nl = curve(S['nl'])(ze)
    crown = smoothstep(ze, 0.0, 4.0)
    body = Loft(xm, xd, YF(ze), YL(ze), mu=0.5, lam=lam, n=(nf + S['n_add'][0] * crown, nf + S['n_add'][1] * crown, nl, nl))
    cz, cw = S['cingulum_z']
    xw = x + S['cingulum_shift'] * bump(z, cz, cw) * smoothstep(-y, 0.5, 2.5) + bend   # cingulum a little distal of centre
    d = to_distance(body.evaluate(xw, y), h)
    ux, uy = body.directions()
    labial = smoothstep(uy, 0.15, 0.70); lingual = smoothstep(-uy, 0.15, 0.70)

    # lingual fossa between the marginal ridges, cingulum and incisal ridge
    fo = S['fossa']
    wf = curve(fo['wf'])(ze)
    gx = np.clip(1.0 - ((x - fo['x0']) / wf) ** 2, 0.0, 1.0) ** 2
    z0, z1, z2, z3 = fo['z']
    gz = smoothstep(ze, z0, z1) * (1.0 - fo['keep'] * smoothstep(ze, z2, z3))
    fossa = gx * gz * lingual
    d = d + fo['depth'] * fossa
    if 'pit' in S:
        px, pz, depth, rad = S['pit']
        d = d + depth * np.exp(-((x - px) ** 2 + ((ze - pz) / 1.6) ** 2) / rad ** 2) * lingual
    # two shallow labial developmental depressions between the three labial lobes
    amp, xa, xb, wl, l0, l1 = S['labial']
    d = d + amp * (bump(x - 0.02 * (ze - 6), xa, wl) + bump(x + 0.02 * (ze - 6), xb, wl)) * smoothstep(ze, l0, l1) * labial
    # root: longitudinal depressions on the proximal surfaces
    gm, gd, a0, a1, b0, b1 = S['root_grooves']
    groove = smoothstep(-z, a0, a1) * (1.0 - smoothstep(-z, b0, b1))
    d = d + groove * bump(uy, 0.0, 0.30) * (gm * smoothstep(ux, 0.6, 0.9) + gd * smoothstep(-ux, 0.6, 0.9))

    roof = z - (edge - 0.30 * (y - S['edge_y']) ** 2)                # incisal ridge: a narrow, slightly rounded table
    d = smax(d, roof, 0.30)
    ax, ay, ar, asl = S['apex']
    d = smax(d, dome(x + bend, y, z, ax, ay, -R, ar, asl, top=False), 0.25)

    cm, cd = S['cej']
    cej = cm * np.maximum(ux, 0) ** 2.5 + cd * np.maximum(-ux, 0) ** 2.5
    hc = z - cej
    d = (d - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)
    d = surface_texture(g, d, hc, seed, perikymata=S['perikymata'])
    e = S['enamel']
    prox = np.abs(ux) ** 3
    # incisal enamel about even along the edge, a little thicker over the two grooves between the three
    # labial lobes, so the dentin rises to three low mamelons
    mam = bump(x - 0.02 * (ze - 6), xa, wl) + bump(x + 0.02 * (ze - 6), xb, wl)
    T = (e['base'] + e['labial'] * smoothstep(uy, -0.6, 0.6) + e['prox'] * prox
         + (e['incisal'] * (1.0 - 0.85 * prox) + e['mamelon'] * mam) * smoothstep(ze, *e['zi'])) * (1.0 - e['fossa'] * fossa)   # thinner lining the lingual fossa
    cm_, cd_ = e.get('contact', (0.0, 0.0))                                                          # at the contact areas: (mesial, distal)
    T = T * (1.0 - (cm_ * np.maximum(ux, 0.0) ** 3 + cd_ * np.maximum(-ux, 0.0) ** 3) * smoothstep(ze, e['zi'][0] - 1.5, e['zi'][0] + 0.5))
    ramp = 0.5 * (1 - (1 - np.clip(hc / e['span'], 0, 1)) ** 1.5) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / e['rise']))
    t = (np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)).astype(F32)
    del ux, uy, labial, lingual, cej, ramp, T, prox, mam, fossa

    # pulp: fan-shaped chamber with horns, one tapering canal
    P = S['pulp']
    xc = curve(P['xc'])(zs) - bend + 0.03 * noise1d(zs, 4.0, seed + 20)
    yc = curve(P['yc'])(zs) + 0.03 * noise1d(zs, 4.0, seed + 21)
    horn = sum(a * bump(x, hx, w) for hx, a, w in P['horns'])
    top = P['top']
    zp = z - horn * smoothstep(z, *P['rise'])
    pend = cap(z - P['end'], 0.3)
    slim = P.get('slim', 1.0)
    wx = (curve(P['WX'], smooth=0.25)(zp) * slim - corner(zp, top, 0.30)) * pend
    wy = curve(P['WY'], smooth=0.25)(zp) * slim * pend
    pn = curve(P['pn'])(zs)
    pl = Loft(xc + wx, xc - wx, yc + wy, yc - wy, n=(pn, pn, pn, pn))
    pulp = smax(to_distance(pl.evaluate(x, y), h), zp - top, 0.25)
    wall = curve(P['wall'])(zs)
    fields = tissues(g, d, d, t, pulp, wall, seed=seed, scallop=S['scallop'])
    path = dict(fl=lambda q: np.interp(q, g.zs, xc), md=lambda X, Z: np.interp(Z, g.zs, yc))
    return dict(grid=g, fields=fields, info=S['info'], section_path=path)


VARIANTS = {'max_lateral': MAX_LATERAL, 'man_central': MAN_CENTRAL, 'man_lateral': MAN_LATERAL}


def build(h=0.1, variant='max_lateral'):
    return _incisor(h, VARIANTS[variant])

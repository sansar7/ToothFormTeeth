"""Designed mandibular right first molar (Universal #30), from textbook form and dimensions."""
import numpy as np
from toothgen import (Grid, Loft, curve, bump, smoothstep, smin, smax, dome, to_distance, tissues,
                      polyline_distance, surface_texture, noise, noise2d, F32)
import kit as K

SEED = 3000
INFO = dict(key='molar', universal=30, arch='lower', name='Mandibular right first molar',
            targets=dict(crown_length=7.5, root_length=14.0, crown_md=11.0, cervix_md=9.0,
                         crown_fl=10.5, cervix_fl=9.0, cej_mesial=1.0, cej_distal=0.0))

# Cusp tips (x mesial, y buccal), height above the buccal cervical line, inner slope, direction of the
# triangular ridge (towards the central groove) and the gentler slope along that ridge.
CUSPS = dict(
    MB=dict(tip=(3.00, 2.60), h=7.50, slope=0.84, ridge=(-0.5, -2.9), ridge_slope=0.55),
    DB=dict(tip=(-1.10, 2.90), h=7.30, slope=0.84, ridge=(0.3, -3.1), ridge_slope=0.42),
    D=dict(tip=(-4.25, 1.15), h=6.55, slope=0.88, ridge=(1.0, -1.7), ridge_slope=0.52),
    ML=dict(tip=(2.90, -3.30), h=8.25, slope=0.92, ridge=(-0.6, 3.1), ridge_slope=0.65),
    DL=dict(tip=(-2.75, -3.55), h=7.95, slope=0.92, ridge=(0.6, 3.1), ridge_slope=0.58),
)
GROOVES = dict(   # primary developmental grooves on the occlusal table: path, depth, half-width
    central=([(4.15, -0.35), (3.0, -0.20), (1.6, -0.10), (0.7, -0.20), (-0.3, -0.42), (-1.3, -0.30),
              (-2.3, -0.35), (-3.2, -0.60), (-4.1, -0.75)], 0.28, 0.23),
    mesiobuccal=([(0.7, -0.20), (0.85, 1.2), (1.00, 2.6), (1.05, 3.6), (1.05, 5.2)], 0.27, 0.25),
    distobuccal=([(-2.3, -0.35), (-2.7, 0.9), (-3.05, 2.2), (-3.30, 3.3), (-3.6, 4.8)], 0.24, 0.24),
    lingual=([(-0.3, -0.42), (-0.10, -1.8), (0.05, -3.0), (0.10, -4.0), (0.10, -5.6)], 0.25, 0.24),
)
SUPPLEMENTAL = [   # shallow grooves that run up the inclines beside the triangular ridges: path, depth
    ([(3.3, -0.18), (3.75, 0.85), (3.95, 1.65)], 0.12), ([(1.6, -0.10), (1.95, 0.85), (2.05, 1.60)], 0.11),
    ([(3.0, -0.20), (3.60, -1.25), (3.90, -2.05)], 0.12), ([(1.6, -0.10), (1.78, -1.15), (1.70, -2.05)], 0.10),
    ([(-1.3, -0.30), (-0.55, 0.85), (-0.30, 1.55)], 0.11), ([(-2.3, -0.35), (-1.95, 0.75), (-1.80, 1.50)], 0.10),
    ([(-1.3, -0.30), (-1.75, -1.35), (-1.85, -2.15)], 0.11), ([(-0.10, -1.80), (-0.70, -2.30), (-1.00, -2.75)], 0.08),
    ([(-3.2, -0.60), (-3.65, -1.60), (-3.70, -2.35)], 0.11), ([(-3.2, -0.60), (-3.65, 0.20), (-3.75, 0.70)], 0.10),
    ([(0.85, 1.20), (0.35, 1.70), (0.05, 2.05)], 0.07), ([(0.05, -3.0), (0.60, -3.25), (1.05, -3.30)], 0.06),
    ([(4.15, -0.35), (4.60, 0.65), (4.70, 1.25)], 0.11), ([(4.15, -0.35), (4.55, -1.35), (4.55, -2.05)], 0.11),
    ([(4.15, -0.35), (4.90, -0.45), (5.60, -0.50)], 0.07),                       # mesial marginal groove
    ([(-4.1, -0.75), (-4.55, 0.0), (-4.60, 0.45)], 0.10), ([(-4.1, -0.75), (-4.50, -1.65), (-4.40, -2.25)], 0.10),
    ([(-4.1, -0.75), (-4.90, -0.85), (-5.70, -0.90)], 0.07),                     # distal marginal groove
]
PITS = [((0.0, -0.33), 0.10, 0.55), ((4.0, -0.35), 0.18, 0.50), ((-4.0, -0.74), 0.16, 0.50)]


def occlusal_table(g):
    """Height of the occlusal surface over (x, y): cusp mounds and marginal ridges meeting in
    valleys, then (second result) the same with the fissures and pits cut in.

    Nothing on a natural occlusal table is straight or symmetric, so the plan is laid out on
    gently warped coordinates (fissures wander), every cusp's inclines carry their own low lobes,
    the triangular ridges are full, and the enamel has fine crenulations."""
    X, Y = g.xs[:, None].astype(np.float64), g.ys[None, :].astype(np.float64)
    X = X + 0.15 * noise2d(g, 3.0, SEED + 30) + 0.05 * noise2d(g, 1.2, SEED + 31)
    Y = Y + 0.15 * noise2d(g, 3.0, SEED + 32) + 0.05 * noise2d(g, 1.2, SEED + 33)
    Z = None
    for i, c in enumerate(CUSPS.values()):
        dx, dy = X - c['tip'][0], Y - c['tip'][1]
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        da = np.angle(np.exp(1j * (ang - np.arctan2(c['ridge'][1], c['ridge'][0]))))
        s = c['slope'] - (c['slope'] - c['ridge_slope']) * np.exp(-(da / 0.55) ** 2)
        s = s * (1.0 + 0.055 * np.sin(3 * ang + 1.7 * i + 0.4) + 0.035 * np.sin(5 * ang + 2.9 * i + 1.1))
        m = c['h'] - s * 2.4 * ((np.sqrt(r * r + 0.6 ** 2) / 2.4) ** 1.38 - (0.6 / 2.4) ** 1.38)   # domed tip, inclines steepen outwards
        m = m + 0.10 * np.exp(-(da / 0.45) ** 2) * np.exp(-((r - 1.6) / 1.0) ** 2)                  # full triangular ridge
        Z = m if Z is None else smax(Z, m, 0.30)
    for pts, hgt, slope in (([(4.95, 2.3), (5.05, -0.3), (4.85, -3.0)], 6.80, 0.95),      # mesial marginal ridge
                            ([(-5.05, 0.4), (-5.15, -1.2), (-4.75, -3.1)], 6.15, 0.95)):  # distal marginal ridge
        dist, _ = polyline_distance(X, Y, pts)
        m = hgt - slope * (np.sqrt(dist * dist + 0.5 ** 2) - 0.5)
        Z = smax(Z, m, 0.30)
    Z = Z + 0.020 * noise2d(g, 1.0, SEED + 34) + 0.007 * noise2d(g, 0.45, SEED + 35)       # crenulations
    vary = 0.85 + 0.22 * noise2d(g, 1.6, SEED + 36)
    cut = np.zeros_like(Z)
    for pts, depth, w in GROOVES.values():
        dist, _ = polyline_distance(X, Y, pts)
        cut = np.maximum(cut, depth * vary * np.exp(-(dist / w) ** 2))
    for pts, depth in SUPPLEMENTAL:
        dist, par = polyline_distance(X, Y, pts)
        cut = np.maximum(cut, 0.85 * depth * vary * (1.0 - 0.75 * par) * np.exp(-(dist / 0.21) ** 2))
    for (px, py), depth, w in PITS:
        cut = cut + depth * np.exp(-((X - px) ** 2 + (Y - py) ** 2) / w ** 2)
    return Z, Z - cut


def top_field(g, Z):
    gx, gy = np.gradient(Z, g.h)
    return ((g.z - Z[:, :, None]) / np.sqrt(1.0 + gx * gx + gy * gy)[:, :, None]).astype(F32)


def build(h=0.1):
    H = 7.5
    g = Grid((-6.5, -6.2, -14.9), (6.3, 6.1, 9.4), h)
    x, y, z = g.x, g.y, g.z
    zs = g.zs

    # ------------------------------------------------ axial walls of the crown and the root trunk
    XM = curve([(-4.5, 4.00), (-3.0, 4.14), (-1.5, 4.28), (0.0, 4.42), (1.0, 4.70), (2.5, 5.08), (4.0, 5.31),
                (5.2, 5.38), (6.3, 5.23), (7.0, 5.00), (8.0, 4.60), (9.5, 4.30)])(zs)
    XD = curve([(-4.5, -4.28), (-3.0, -4.30), (-1.5, -4.34), (0.0, -4.42), (1.0, -4.72), (2.5, -5.17), (4.0, -5.47),
                (4.7, -5.52), (5.8, -5.37), (6.5, -5.05), (7.5, -4.45), (9.5, -3.90)])(zs)
    YB = curve([(-4.5, 3.98), (-2.0, 4.22), (0.0, 4.38), (0.8, 4.84), (1.8, 5.08), (3.0, 4.95), (4.5, 4.50),
                (6.0, 3.84), (7.0, 3.32), (7.5, 3.02), (8.0, 2.74), (9.5, 2.20)])(zs)
    YL = curve([(-4.5, -3.98), (-2.0, -4.20), (0.0, -4.34), (1.0, -4.46), (2.5, -4.88), (4.2, -5.20), (5.5, -5.12),
                (6.5, -4.86), (7.5, -4.40), (8.5, -3.82), (9.5, -3.30)])(zs)
    crown = smoothstep(z, 0.0, 3.0)
    xw = x * (1.0 + 0.055 * crown * (-y / 5.0))          # the crown converges lingually
    yw = y * (1.0 + 0.050 * crown * (-x / 5.5))          # and is narrower buccolingually at the distal
    mu = curve([(-4.5, 0.50), (0, 0.52), (3, 0.60), (9.5, 0.62)])(zs)
    lam = curve([(-4.5, 0.50), (0, 0.50), (3, 0.55), (9.5, 0.55)])(zs)
    n_mb = curve([(-4.5, 2.6), (0, 2.7), (3, 2.8), (9.5, 2.8)])(zs)
    n_db = curve([(-4.5, 2.6), (0, 2.5), (3, 2.35), (9.5, 2.35)])(zs)
    n_dl = curve([(-4.5, 2.6), (0, 2.5), (3, 2.6), (9.5, 2.7)])(zs)
    n_ml = curve([(-4.5, 2.6), (0, 2.7), (3, 2.65), (9.5, 2.65)])(zs)
    walls = Loft(XM, XD, YB, YL, mu=mu, lam=lam, n=(n_mb, n_db, n_dl, n_ml))
    dW = to_distance(walls.evaluate(xw, yw), h)
    ux, uy = walls.directions()
    buccal = smoothstep(uy, 0.35, 0.80)
    lingual = smoothstep(-uy, 0.35, 0.80)

    # grooves that run over the cusp ridges onto the buccal and lingual surfaces, and the buccal pit
    dWs = dW                                                                   # walls before the grooves
    gb = 0.30 * smoothstep(z, 3.7, 5.6)
    cutw = buccal * (gb * bump(x, 1.05, 0.50) + 0.22 * np.exp(-((x - 1.05) ** 2 + (z - 3.85) ** 2) / 0.42 ** 2))
    cutw = cutw + smoothstep(uy, 0.2, 0.6) * 0.24 * smoothstep(z, 4.8, 6.2) * bump(ux, -0.56, 0.085)
    cutw = cutw + lingual * 0.26 * smoothstep(z, 5.2, 6.8) * bump(x, 0.10, 0.50)
    dW = dW + cutw
    # root trunk: shallow buccal and lingual depressions that lead to the furcation
    trunk_hollow = (0.25 * smoothstep(-z, 0.9, 3.0)) * bump(x, 0.0, 1.0) * (buccal + lingual)
    dW = dW + trunk_hollow
    dWs = dWs + trunk_hollow

    # ------------------------------------------------ occlusal table
    Zs, Zc = occlusal_table(g)
    top_s = top_field(g, Zs)
    top_c = top_field(g, Zc)

    # ------------------------------------------------ roots
    # mesial root: broad buccolingually, flattened mesiodistally, running mesially at first and then curving distally
    # through its apical half (the canal turns about 20 degrees)
    xMo = curve([(0.0, 4.50), (-2.0, 4.32), (-4.0, 4.15), (-6.0, 4.07), (-8.0, 3.95), (-10.0, 3.60), (-12.0, 3.10),
                 (-13.3, 2.32), (-14.0, 1.88), (-15.0, 1.88)][::-1])(zs) - 0.08
    xMi = curve([(0.0, -0.40), (-2.65, -0.30), (-3.15, 0.0), (-3.65, 0.33), (-4.3, 0.62), (-5.1, 0.90), (-6.0, 1.10),
                 (-8.0, 1.26), (-10.0, 0.80), (-12.0, 0.30), (-13.3, 0.00), (-14.0, -0.10), (-15.0, -0.10)][::-1], smooth=0.2)(zs)
    bM = curve([(0.0, 4.36), (-2.0, 4.22), (-4.0, 4.05), (-6.0, 3.80), (-8.0, 3.55), (-10.0, 3.12), (-12.0, 2.52),
                (-13.3, 1.92), (-14.0, 1.52), (-15.0, 1.52)][::-1])(zs)
    rm = Loft(xMo, xMi, bM - 0.05, -bM - 0.05, n=(2.6, 2.3, 2.3, 2.6))
    dM = to_distance(rm.evaluate(x, y), h)
    mx, my = rm.directions()
    hollow = smoothstep(-z, 3.6, 5.5) * (1.0 - smoothstep(-z, 11.0, 13.5)) * bump(my, 0.0, 0.50)
    dM = dM + hollow * (0.85 * smoothstep(-mx, 0.3, 0.9) + 0.28 * smoothstep(mx, 0.3, 0.9))
    dM = smax(dM, dome(x, y, z, 0.90, -0.05, -14.0, 0.85, 1.5, top=False, ky=0.30), 0.25)
    # distal root: straighter, rounder, inclined distally, about a millimetre shorter
    xDi = curve([(0.0, 0.40), (-2.65, 0.30), (-3.15, 0.0), (-3.65, -0.35), (-4.3, -0.68), (-5.1, -1.02), (-6.0, -1.35),
                 (-8.0, -1.80), (-10.0, -2.22), (-12.0, -2.78), (-13.0, -3.10), (-14.0, -3.10)][::-1], smooth=0.2)(zs)
    xDo = curve([(0.0, -4.50), (-2.0, -4.40), (-4.0, -4.35), (-6.0, -4.45), (-8.0, -4.72), (-10.0, -5.02), (-12.0, -5.10),
                 (-13.0, -4.95), (-14.0, -4.95)][::-1])(zs) + 0.08
    bD = curve([(0.0, 4.26), (-2.0, 4.05), (-4.0, 3.75), (-6.0, 3.35), (-8.0, 3.00), (-10.0, 2.62), (-12.0, 1.98),
                (-13.0, 1.50), (-14.0, 1.50)][::-1])(zs)
    rd = Loft(xDi, xDo, bD - 0.10, -bD - 0.10, n=(2.2, 2.4, 2.4, 2.2))
    dD = to_distance(rd.evaluate(x, y), h)
    qx, qy = rd.directions()
    dD = dD + 0.20 * smoothstep(-z, 3.6, 5.5) * (1.0 - smoothstep(-z, 9.5, 12.0)) * bump(qy, 0.0, 0.50) * smoothstep(qx, 0.3, 0.9)
    dD = smax(dD, dome(x, y, z, -4.02, -0.10, -13.0, 0.70, 1.6, top=False, ky=0.40), 0.25)
    roots = smin(dM, dD, 0.30)
    del mx, my, qx, qy, hollow
    # the trunk morphs from the crown's cervical outline into the two roots; they part at the furcation
    w = smoothstep(-z, 0.8, 3.3)
    outer_s = smax((1.0 - w) * dWs + w * roots, top_s, 0.60)
    outer = smax((1.0 - w) * dW + w * roots, top_c, 0.60)
    del roots, dM, dD, dW, dWs, top_s, top_c, w

    # ------------------------------------------------ cervical line and enamel thickness
    cej = 0.70 * np.maximum(ux, 0) ** 2.5 + 0.85 * smoothstep(-uy, -0.85, 0.85)      # 1 mm mesially, higher lingually
    cej = cej - 0.30 * bump(x, 0.0, 1.0) * (buccal + 0.8 * lingual)                  # dips towards the furcation
    hc = z - cej
    outer = (outer - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)
    outer_s = (outer_s - 0.04 * smoothstep(hc, -0.10, 0.25)).astype(F32)
    tex = surface_texture(g, np.zeros(g.shape, F32), hc, SEED, perikymata=0.0012)
    outer = outer + tex; outer_s = outer_s + tex
    del tex
    T_wall = 1.25 + 0.20 * smoothstep(uy, -0.5, 0.5)                                 # lingual 1.25, buccal 1.45
    T_wall = T_wall + 0.12 * np.maximum(ux, 0.0) ** 3 + 0.05 * np.maximum(-ux, 0.0) ** 3   # a little more at the contact areas
    # enamel is thinnest right over each dentin horn and thickens down the inclines (cusp-tip sections measure about
    # 1-1.6 mm); the mesiobuccal cusp, the first to form and to wear, has the thinnest tip
    r_all = [np.sqrt((x - c['tip'][0]) ** 2 + (y - c['tip'][1]) ** 2) for c in CUSPS.values()]
    r_tip = np.minimum.reduce(r_all)
    tip_t = np.where(r_all[0] <= r_tip, 0.82, 0.95)
    T_occ = tip_t + (1.40 - tip_t) * smoothstep(r_tip, 0.6, 2.0)
    T = T_wall + (T_occ - T_wall) * smoothstep(z, 4.6, 6.4)
    # the marginal ridges are ridges of dentin too: thinner enamel along their crests keeps the junction from flattening there
    d_mr = np.minimum(polyline_distance(g.xs[:, None, None], g.ys[None, :, None], [(4.95, 2.3), (5.05, -0.3), (4.85, -3.0)])[0],
                      polyline_distance(g.xs[:, None, None], g.ys[None, :, None], [(-5.05, 0.4), (-5.15, -1.2), (-4.75, -3.1)])[0])
    T = T * (1.0 - 0.20 * np.exp(-(d_mr / 1.0) ** 2) * smoothstep(z, 5.55, 6.3))       # (the crests; not the contact areas below them)
    del r_tip, r_all, tip_t, T_occ, d_mr
    ramp = 0.5 * (1 - (1 - np.clip(hc / 5.5, 0, 1)) ** 1.6) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / 1.8))
    t = (np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)).astype(F32)
    del ux, uy, buccal, lingual, cej, ramp, T, T_wall

    # ------------------------------------------------ pulp chamber, horns and three canals
    # Chamber: a reduced copy of the crown, trapezoid in plan (broader buccolingually at the mesial), whose walls
    # converge to a floor drawn through the three orifices. The roof sags between five broad-based horns that
    # point at the cusp tips, the mesial pair highest. The floor is convex, with a groove from the mesiobuccal to
    # the mesiolingual orifice and one from there to the distal orifice; the canals funnel out of its angles and
    # taper all the way to their apices, each one separate.
    chamber = K.chamber(g, h, dict(
        centre=(0.20, -0.05), half_md=(2.30, 2.55), half_bl=(1.56, 1.56), bl_by_x=0.094, n=2.5, roof=1.14, floor=-0.40,
        floor_drop=0.40, floor_outline=[(1.86, 1.22), (1.86, -1.32), (-1.52, -0.72), (-1.52, 0.52)], floor_margin=0.40,
        orifices=[(1.88, 1.20), (1.88, -1.30), (-1.58, -0.10)],
        floor_grooves=[((1.88, 1.20), (1.88, -1.30), 0.14, 0.40), ((1.88, -0.05), (-1.58, -0.10), 0.08, 0.40)]),
        [((1.70, 1.15, 1.00), (2.40, 2.00, 3.45), 0.68, 0.15),        # mesiobuccal
         ((1.65, -1.30, 1.00), (2.35, -2.25, 3.65), 0.68, 0.15),      # mesiolingual
         ((-0.80, 1.00, 1.00), (-0.95, 1.90, 2.60), 0.62, 0.15),      # distobuccal
         ((-1.25, -1.10, 1.00), (-1.90, -2.20, 2.85), 0.62, 0.15),    # distolingual
         ((-1.75, 0.35, 1.00), (-2.80, 0.80, 2.20), 0.50, 0.14)])     # distal

    # mesial canals: out of the chamber mesially, then curving distally with the root
    xmc = curve([(-13.4, 1.12), (-12.0, 1.62), (-10.0, 2.18), (-8.0, 2.60), (-6.0, 2.62), (-4.0, 2.38), (-2.0, 2.05), (-0.6, 1.88), (0.5, 1.85)])
    ymb = curve([(-13.4, 0.92), (-12.0, 1.15), (-8.0, 1.52), (-4.0, 1.64), (-2.5, 1.50), (-1.2, 1.28), (-0.6, 1.20), (0.5, 1.20)])
    yml = lambda q: -ymb(q) - 0.10
    r_bl = curve([(-13.4, 0.19), (-13.0, 0.20), (-12.0, 0.21), (-9.0, 0.30), (-5.0, 0.33), (-3.0, 0.37), (-1.6, 0.41), (-0.6, 0.46), (0.4, 0.47)], smooth=0.25)
    r_md = curve([(-13.4, 0.105), (-13.0, 0.105), (-12.0, 0.13), (-9.0, 0.16), (-5.0, 0.21), (-3.0, 0.25), (-1.6, 0.31), (-0.6, 0.41), (0.4, 0.42)], smooth=0.25)
    c_mb = K.canal(g, xmc, ymb, r_md, r_bl, 0.10, -13.4)
    c_ml = K.canal(g, xmc, yml, r_md, r_bl, 0.10, -13.4)
    xdc = curve([(-12.4, -3.98), (-10.0, -3.58), (-8.0, -3.22), (-6.0, -2.82), (-4.0, -2.42), (-2.0, -1.98), (-0.6, -1.58), (0.5, -1.50)])
    ydc = lambda q: np.full_like(np.asarray(q, float), -0.10)
    d_bl = curve([(-12.4, 0.22), (-12.0, 0.23), (-11.0, 0.25), (-8.0, 0.535), (-5.0, 0.75), (-3.0, 0.85), (-1.6, 0.90), (-0.6, 0.94), (0.4, 0.95)], smooth=0.25)
    d_md = curve([(-12.4, 0.17), (-12.0, 0.175), (-11.0, 0.18), (-8.0, 0.295), (-5.0, 0.33), (-3.0, 0.37), (-1.6, 0.43), (-0.6, 0.50), (0.4, 0.51)], smooth=0.25)
    c_d = K.canal(g, xdc, ydc, d_md, d_bl, 0.10, -12.4)
    pulp = smin(chamber, np.minimum(np.minimum(c_mb, c_ml), c_d), 0.50)
    wall = curve([(-14.5, 0.28), (-13.0, 0.40), (-11.0, 0.62), (-7.0, 0.85), (-2.0, 1.0), (10, 1.0)])(zs)

    fields = tissues(g, outer, outer_s, t, pulp, wall, seed=SEED, scallop=0.007)
    def md_path(X, Z):                       # through the buccal horns, the mesiobuccal canal and the distal canal
        low = smoothstep(-Z, 0.0, 1.6); mes = smoothstep(X, -0.8, 0.8)
        return mes * (1.25 * (1.0 - low) + low * ymb(Z)) + (1.0 - mes) * (-0.10)
    path = dict(fl=lambda q: xmc(q), md=md_path)
    return dict(grid=g, fields=fields, info=INFO, section_path=path, section_z=(5.0, 0.4, -1.5, -6.0, -10.5))

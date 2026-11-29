"""Designed molars after the mandibular first: maxillary first, second and third (#3, #2, #1) and
mandibular second and third (#31, #32), from textbook form and dimensions. build(h, variant).

Built the way the mandibular first molar is (design_molar.py): axial walls of the crown and root
trunk as one loft, an occlusal table of cusp mounds and ridges with fissures cut in, roots as
separate lofts that the trunk morphs into, a pulp chamber with slender horns and one tapering
canal per orifice. The roots part under a designed furcation roof, so each furcation entrance
sits at its recorded distance from the cervical line."""
import numpy as np
from toothgen import (Grid, Loft, curve, bump, smoothstep, smin, smax, dome, to_distance, tissues, F32)
import kit as K
import specs_molars as SP


def _walls(g, h, S):
    zs = g.zs
    W = S['walls']
    sx, sy = W.get('scale', (1.0, 1.0))
    XM, XD, YB, YL = [curve(W[k])(zs) * f for k, f in (('XM', sx), ('XD', sx), ('YB', sy), ('YL', sy))]
    crown = smoothstep(g.z, 0.0, 3.0)
    kx, ky, shear = W['converge']
    xw = g.x * (1.0 + kx * crown * (-g.y / W['half_bl'])) - shear * crown * g.y    # lingual convergence; rhomboid shear
    yw = g.y * (1.0 + ky * crown * (-g.x / W['half_md']))                           # narrower buccolingually at the distal
    n = [curve(v)(zs) for v in W['n']]
    loft = Loft(XM, XD, YB, YL, mu=curve(W['mu'])(zs), lam=curve(W['lam'])(zs), n=n)
    dW = to_distance(loft.evaluate(xw, yw), h)
    ux, uy = loft.directions()
    return dW, ux, uy


def _wall_features(g, S, ux, uy):
    """(smooth, cut): displacements of the walls that belong to the tooth before its fissures
    (root trunk depressions, the cusp of Carabelli) and those that are grooves and pits."""
    x, y, z = g.x, g.y, g.z
    buccal = smoothstep(uy, 0.35, 0.80); lingual = smoothstep(-uy, 0.35, 0.80)
    mesial = smoothstep(ux, 0.35, 0.80); distal = smoothstep(-ux, 0.35, 0.80)
    side = {'buccal': buccal, 'lingual': lingual, 'mesial': mesial, 'distal': distal}
    smooth = np.zeros(g.shape, F32); cut = np.zeros(g.shape, F32)
    for f in S['wall_features']:
        kind = f[0]
        if kind == 'groove':                      # a developmental groove running down a buccal or lingual surface
            _, where, x0, depth, z0, z1, w = f
            cut += side[where] * depth * smoothstep(z, z0, z1) * bump(x, x0, w)
        elif kind == 'pit':
            _, where, x0, z0, depth, rad = f
            cut += side[where] * depth * np.exp(-((x - x0) ** 2 + (z - z0) ** 2) / rad ** 2)
        elif kind == 'bump':                      # an accessory cusp or tubercle (stands out from the wall)
            _, where, x0, z0, height, rx, rz = f
            smooth -= side[where] * height * np.exp(-(((x - x0) / rx) ** 2 + ((z - z0) / rz) ** 2))
        elif kind == 'trunk':                     # depression of the root trunk that leads to a furcation
            _, where, c0, depth, z0, z1, w = f
            along = x if where in ('buccal', 'lingual') else y
            smooth += side[where] * depth * smoothstep(-z, z0, z1) * bump(along, c0, w)
        elif kind == 'hollow':                    # a shallow depression of a crown surface
            _, where, c0, zc, depth, w, wz = f
            along = x if where in ('buccal', 'lingual') else y
            smooth += side[where] * depth * bump(along, c0, w) * bump(z, zc, wz)
    return smooth, cut


def _root(g, h, R):
    zs = g.zs
    c = lambda k, s=0.30: curve(sorted(R[k]), smooth=s)(zs)
    cx, cy, a, b = c('cx'), c('cy'), c('a'), c('b')
    loft = Loft(cx + a, cx - a, cy + b, cy - b, n=R.get('n', (2.3, 2.3, 2.3, 2.3)))
    d = to_distance(loft.evaluate(g.x, g.y), h)
    rx, ry = loft.directions()
    for (ax, ay), depth, z0, z1, z2, z3 in R.get('hollows', ()):          # longitudinal depressions of a root face
        along = ax * rx + ay * ry; across = -ay * rx + ax * ry
        d = d + depth * smoothstep(-g.z, z0, z1) * (1.0 - smoothstep(-g.z, z2, z3)) * bump(across, 0.0, 0.50) * smoothstep(along, 0.3, 0.9)
    ax, ay, az, rad, slope, ky = R['apex']
    return smax(d, dome(g.x, g.y, g.z, ax, ay, az, rad, slope, top=False, ky=ky), 0.25)


def _pulp(g, h, P):
    """Chamber, horns and canals. The chamber floor is drawn through the canal orifices, so every canal leaves from
    an angle of the floor; the canals stay separate (the ideal form: no isthmus or other connection between them)."""
    zs = g.zs
    C = dict(P['chamber'])
    curves = {}; full = {}
    for name, N in P['canals'].items():
        xc, yc = curve(N['xc']), curve(N['yc'])
        full[name] = (xc, yc, curve(N['r_md'], smooth=0.25), curve(N['r_bl'], smooth=0.25))
        curves[name] = (xc, yc)
    cen, pts = orifice_plan_for(P, full, C['floor'])
    C.setdefault('floor_outline', K.hull(pts))
    C.setdefault('orifices', list(cen.values()))
    if C.get('floor_grooves') == 'auto':                                  # the grooves that join neighbouring orifices
        out = C['floor_outline']
        C['floor_grooves'] = [(out[i], out[(i + 1) % len(out)], 0.10, 0.38) for i in range(len(out))]
    ch = K.chamber(g, h, C, P['horns'])
    canals = None
    for name, N in P['canals'].items():
        xc, yc, rmd, rbl = full[name]
        ca = K.canal(g, xc, yc, rmd, rbl, N['top'], N['bottom'])
        canals = ca if canals is None else np.minimum(canals, ca)
    return smin(ch, canals, 0.50).astype(F32), curve(P['wall'])(zs), curves


def orifice_plan_for(P, full, floor):
    """Orifice centres and floor-outline points, taken where the canals cross the level just under the floor."""
    return K.orifice_plan({k: v for k, v in full.items() if P['canals'][k]['top'] > floor - 0.5}, floor - 0.35)


def _molar(h, S):
    seed = S['seed']
    g = Grid(S['lo'], S['hi'], h)
    x, y, z = g.x, g.y, g.z
    dW, ux, uy = _walls(g, h, S)
    smooth, cut = _wall_features(g, S, ux, uy)
    dWs = dW + smooth
    dWc = dWs + cut
    del dW, smooth, cut
    O = S['occlusal']
    Zs, Zc = K.occlusal_table(g, seed, O['cusps'], O['ridges'], O['grooves'], O['supplemental'], O['pits'],
                              crenulation=O.get('crenulation', (0.020, 0.007)))
    top_s = K.top_field(g, Zs); top_c = K.top_field(g, Zc)

    # roots, and the web of dentin between them down to the furcation roof
    roots = None
    for R in S['roots']:
        d = _root(g, h, R)
        roots = d if roots is None else smin(roots, d, S.get('root_blend', 0.30))
    F = S['furcation']
    if F is not None:
        c0, cxk, cyk, dome_h, dome_r, (fx, fy) = F['plane'] + (F['centre'],)
        zf = c0 + cxk * x + cyk * y + dome_h * np.exp(-((x - fx) ** 2 + (y - fy) ** 2) / dome_r ** 2)   # height of the furcation roof
        web = smax(dWs + F['inset'], zf - z, F.get('round', 0.5))
        if 'apex' in F:                                                   # fused roots: the walls run on as one root body
            ax, ay, az, rad, slope, ky = F['apex']
            web = smax(web, dome(x, y, z, ax, ay, az, rad, slope, top=False, ky=ky), 0.35)
        if roots is None:
            roots = web
        else:
            web = smax(web, roots - F.get('reach', 1.5), 0.5)             # only between the roots, never beyond them
            roots = smin(roots, web, F.get('blend', 0.8))                 # the roof arches from root to root
        del web, zf
    w = smoothstep(-z, *S['morph'])
    outer_s = smax((1.0 - w) * dWs + w * roots, top_s, S.get('rim', 0.60))
    outer = smax((1.0 - w) * dWc + w * roots, top_c, S.get('rim', 0.60))
    del roots, dWs, dWc, top_s, top_c, w

    C = S['cej']
    cej = C['mesial'] * np.maximum(ux, 0) ** 2.5 + C['distal'] * np.maximum(-ux, 0) ** 2.5 + C['lingual'] * smoothstep(-uy, -0.85, 0.85)
    buccal = smoothstep(uy, 0.35, 0.80); lingual = smoothstep(-uy, 0.35, 0.80)
    for x0, depth, wd, kb, kl in C.get('dips', ()):                       # the line dips towards a furcation
        cej = cej - depth * bump(x, x0, wd) * (kb * buccal + kl * lingual)
    hc = z - cej
    outer, outer_s = K.finish_surface(g, (outer, outer_s), hc, seed, S['perikymata'])
    E = S['enamel']
    pm_, pd_ = E['prox'] if isinstance(E.get('prox'), tuple) else (E.get('prox', 0.0),) * 2           # thinner at the mesial and distal contacts
    prox = 1.0 - np.where(ux >= 0, pm_, pd_) * np.abs(ux) ** 3
    T_wall = (E['wall_l'] + (E['wall_b'] - E['wall_l']) * smoothstep(uy, -0.5, 0.5)) * prox
    tips = [c['tip'] for c in O['cusps'].values()]
    r_all = [np.sqrt((x - t[0]) ** 2 + (y - t[1]) ** 2) for t in tips]
    r_tip = np.minimum.reduce(r_all)
    tip_t = np.zeros(r_tip.shape, F32)                                    # enamel is thinnest right over each dentin horn
    for r_k, c in zip(r_all, O['cusps'].values()):
        tip_t = np.where(r_k <= r_tip, c.get('enamel_tip', E['tip']), tip_t)
    T_occ = tip_t + (E['incline'] - tip_t) * smoothstep(r_tip, 0.6, 2.0)
    del r_all, tip_t
    T = T_wall + (T_occ * prox - T_wall) * smoothstep(z, E['z0'], E['z1'])
    # the marginal ridges are ridges of dentin too: thinner enamel along their crests keeps the junction from flattening there
    d_mr = np.minimum.reduce([K.polyline_distance(g.xs[:, None, None], g.ys[None, :, None], np.asarray(rd['pts'], float)[:, :2])[0]
                              for rd in O['ridges'] if rd['slope'] >= 0.9])
    hr = min(float(np.asarray(rd['pts'], float)[:, 2].min()) for rd in O['ridges'] if rd['slope'] >= 0.9)      # the crests; not the contact areas below them
    T = T * (1.0 - E.get('ridge_thin', 0.20) * np.exp(-(d_mr / 1.0) ** 2) * smoothstep(z, hr - 0.65, hr + 0.1))
    del d_mr
    t = K.enamel_map(hc, T, E['span'])
    del ux, uy, buccal, lingual, cej, T, T_wall, T_occ, r_tip, prox

    pulp, wall, curves = _pulp(g, h, S['pulp'])
    fields = tissues(g, outer, outer_s, t, pulp, wall, seed=seed, scallop=S['scallop'])
    path = S['section'](curves)
    lm = dict(S['landmarks'], cusps={k: c['tip'] for k, c in O['cusps'].items()})
    return dict(grid=g, fields=fields, info=S['info'], section_path=path, section_z=S['section_z'], landmarks=lm)


def build(h=0.1, variant='max_m1'):
    return _molar(h, SP.SPECS[variant])

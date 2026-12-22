"""Measures a built designed tooth, so each recorded dimension is checked on the result, not assumed.

    python3 -B generator/measure.py <tooth key from teeth.py> [voxel mm]

Everything is measured from the fields and the shared-boundary meshes in the design frame (x mesial,
y facial, z occlusal, millimetres, z = 0 at the facial cervical line). Widths and wall thicknesses are
taken along straight lines through the canal centre, with the surface located between voxels.
"""
import sys, os, importlib
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))


def _interval(vals, coords, near=None):
    """(lo, hi) of the run where vals < 0 that contains `near` (or the longest run), located between samples."""
    neg = vals < 0
    if not neg.any():
        return None
    idx = np.nonzero(neg)[0]
    cut = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cut + 1]]; ends = np.r_[idx[cut], idx[-1]]
    if near is None:
        k = int(np.argmax(ends - starts))
    else:
        j = int(np.argmin(np.abs(coords - near)))
        inside = np.nonzero((starts <= j) & (ends >= j))[0]
        k = int(inside[0]) if len(inside) else int(np.argmin(np.minimum(np.abs(coords[starts] - near), np.abs(coords[ends] - near))))
    a, b = int(starts[k]), int(ends[k])
    lo = coords[a] if a == 0 else coords[a - 1] + (coords[a] - coords[a - 1]) * vals[a - 1] / (vals[a - 1] - vals[a])
    hi = coords[b] if b == len(coords) - 1 else coords[b] + (coords[b + 1] - coords[b]) * vals[b] / (vals[b] - vals[b + 1])
    return float(lo), float(hi)


class Probe:
    def __init__(self, res):
        self.g = res['grid']; self.F = res['fields']
        self.xs = self.g.xs.astype(np.float64); self.ys = self.g.ys.astype(np.float64); self.zs = self.g.zs.astype(np.float64)

    def i(self, x): return int(np.clip(round((x - self.g.lo[0]) / self.g.h), 0, len(self.xs) - 1))
    def j(self, y): return int(np.clip(round((y - self.g.lo[1]) / self.g.h), 0, len(self.ys) - 1))
    def k(self, z): return int(np.clip(round((z - self.g.lo[2]) / self.g.h), 0, len(self.zs) - 1))

    def along_x(self, name, y, z, near=None): return _interval(self.F[name][:, self.j(y), self.k(z)].astype(np.float64), self.xs, near)
    def along_y(self, name, x, z, near=None): return _interval(self.F[name][self.i(x), :, self.k(z)].astype(np.float64), self.ys, near)
    def along_z(self, name, x, y, near=None): return _interval(self.F[name][self.i(x), self.j(y), :].astype(np.float64), self.zs, near)

    def centroid(self, name, z, box=None):
        m = self.F[name][:, :, self.k(z)] < 0
        if box is not None:
            keep = np.zeros_like(m)
            keep[self.i(box[0]):self.i(box[1]) + 1, self.j(box[2]):self.j(box[3]) + 1] = True
            m = m & keep
        if not m.any():
            return None
        lab, count = ndi.label(m)                      # a second canal or an isthmus may cross the box: measure the largest piece
        if count > 1:
            sizes = np.bincount(lab.ravel()); sizes[0] = 0
            m = lab == sizes.argmax()
        ii, jj = np.nonzero(m)
        return float(self.xs[ii].mean()), float(self.ys[jj].mean()), float(m.sum() * self.g.h ** 2)

    def section(self, z, box=None):
        """Root or crown section at height z through the canal centre: outer widths, canal widths, dentin walls."""
        c = self.centroid('pulp', z, box)
        out = {}
        if c is None:
            c = self.centroid('body', z, box)
            if c is None:
                return out
        cx, cy = c[0], c[1]
        ox = self.along_x('outer', cy, z, cx); oy = self.along_y('outer', cx, z, cy)
        bx = self.along_x('body', cy, z, cx); by = self.along_y('body', cx, z, cy)
        px = self.along_x('pulp', cy, z, cx); py = self.along_y('pulp', cx, z, cy)
        if ox and oy:
            out.update(md=ox[1] - ox[0], fl=oy[1] - oy[0])
        if px and py and bx and by:
            out.update(pulp_md=px[1] - px[0], pulp_fl=py[1] - py[0], wall_mesial=bx[1] - px[1], wall_distal=px[0] - bx[0],
                       wall_facial=by[1] - py[1], wall_lingual=py[0] - by[0], pulp_area=c[2])
        return out


def _area(p):
    v, f = p['v'], p['f']
    return float(0.5 * np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum())


def _volume(p_list):
    vol = 0.0
    for p, outward in p_list:
        v, f = p['v'], (p['f'] if outward else p['f'][:, ::-1])
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        vol += float((a * np.cross(b - a, c - a)).sum() / 6.0)
    return vol


ORDER = ['mb', 'mb2', 'db', 'ml', 'dl', 'd', 'b', 'l', 'p', 'mesial', 'distal', 'buccal', 'palatal']
ROOT_KEY = {'mb': 'mb_root', 'db': 'db_root', 'p': 'palatal_root', 'mesial': 'mesial_root', 'distal': 'distal_root',
            'buccal': 'buccal_root', 'palatal': 'palatal_root'}
CANAL_ROOT = {'mb2': 'mb', 'ml': 'mesial'}


def _pair(a, b):
    a, b = sorted((a, b), key=ORDER.index)
    return '%s_%s' % (a, b)


def _in_box(v, box):
    return (v[:, 0] >= box[0]) & (v[:, 0] <= box[1]) & (v[:, 1] >= box[2]) & (v[:, 1] <= box[3])


def _climb(v, x, y, step=0.35):
    """The summit reached from (x, y) by going to the highest point within `step` again and again: a cusp's own tip, though a
    ridge near it stands higher."""
    p = np.array([x, y, -99.0])
    while True:
        near = v[(v[:, 0] - p[0]) ** 2 + (v[:, 1] - p[1]) ** 2 < step ** 2]; q = near[np.argmax(near[:, 2])]
        if q[2] <= p[2]:
            return p
        p = q


def _cusped(m, res, P, pr, crown, crown_top, zf, zl, line):
    """Premolars and molars: cusps, occlusal table, enamel at set places, pulp chamber, furcations,
    roots, canals and orifices, located from the design's landmarks and measured on the built tooth."""
    info = res['info']; lm = res['landmarks']; F = pr.F; g = pr.g
    ES, RS, DJ, PW = P['enamel_surface'], P['root_surface'], P['dej'], P['pulp_wall']
    ev, ed, en = ES['v'], ES['depth'], ES['n']
    pv, rv = PW['v'], RS['v']
    prem = info['family'] == 'premolar'
    short = lambda k: ({'B': 'b', 'L': 'l'}.get(k, k.lower()))
    long_ = lambda k: ({'B': 'buccal', 'L': 'lingual'}.get(k, k.lower()))
    at = lambda p_: float(ed[np.argmin(((ev - np.asarray(p_)) ** 2).sum(axis=1))])
    tips = {}
    for name, (cx, cy) in ((k, c[:2]) for k, c in lm['cusps'].items()):
        tips[short(name)] = _climb(ev, cx, cy)
        m['cusp_height_%s' % long_(name)] = float(tips[short(name)][2])
        m['cusp_tip_x_%s' % long_(name)] = float(tips[short(name)][0]); m['cusp_tip_y_%s' % long_(name)] = float(tips[short(name)][1])
        m['enamel_cusp_tip_%s' % long_(name)] = at(tips[short(name)])
    names = list(tips)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            m['intercusp_' + _pair(names[i], names[j])] = float(np.linalg.norm(tips[names[i]] - tips[names[j]]))
    bref = 'b' if 'b' in tips else 'mb'
    lref = 'l' if 'l' in tips else 'ml'
    m['occlusal_table_bl'] = float(tips[bref][1] - tips[lref][1])
    m['occlusal_table_fraction'] = m['occlusal_table_bl'] / m['crown_fl']
    if prem:
        m['lingual_cusp_below_buccal'] = float(tips[bref][2] - tips[lref][2])
        a, b = tips[bref], None
        sil = lambda sign: max((q[0] * sign, q) for q in crown[np.abs(crown[:, 2] - (a[2] - 1.5)) < 0.08])[1]
        pa, pb = sil(1.0), sil(-1.0)                                    # buccal cusp angle in the buccal view
        va = np.array([pa[0] - a[0], pa[2] - a[2]]); vb = np.array([pb[0] - a[0], pb[2] - a[2]])
        m['cusp_angle_deg'] = float(np.degrees(np.arccos(va @ vb / np.linalg.norm(va) / np.linalg.norm(vb))))
    else:
        m['lingual_cusp_above_buccal'] = float(tips[lref][2] - tips[bref][2])
    fx, fy = lm.get('fossa') or lm['pits'][0]
    pit = pr.along_z('outer', fx, fy, 4.0)[1]
    m['central_fossa_height'] = pit
    for n_ in (bref, lref):
        m['central_fossa_below_%s_cusp' % ({'b': 'buccal', 'l': 'lingual'}.get(n_, n_))] = float(tips[n_][2] - pit)
    m['enamel_central_fossa'] = at((fx, fy, pit))
    # enamel: greatest thickness on the outer faces, mean over the occlusal basin, at the contacts
    low = min(t[2] for t in tips.values())
    xs_ = np.array([t[0] for t in tips.values()]); ys_ = np.array([t[1] for t in tips.values()])
    if prem:
        band = (np.abs(ev[:, 0]) < 2.0) & (ev[:, 2] > 2.5) & (ev[:, 2] < low - 0.9)
        m['enamel_lateral_buccal'] = float(ed[band & (en[:, 1] > 0.6)].max()); m['enamel_lateral_lingual'] = float(ed[band & (en[:, 1] < -0.6)].max())
        basin = (np.abs(ev[:, 0] - fx) < 1.6) & (ev[:, 1] > ys_.min() + 1.0) & (ev[:, 1] < ys_.max() - 1.0) & (ev[:, 2] > 3.5)
    else:
        for nm_, x0, x1 in (('mesial_cusps', fx + 0.9, xs_.max() + 1.2), ('distal_cusps', xs_.min() - 0.8, fx - 0.7)):
            band = (ev[:, 0] > x0) & (ev[:, 0] < x1) & (ev[:, 2] > 2.5) & (ev[:, 2] < low - 0.5)
            m['enamel_lateral_buccal_%s' % nm_] = float(ed[band & (en[:, 1] > 0.6)].max()); m['enamel_lateral_lingual_%s' % nm_] = float(ed[band & (en[:, 1] < -0.6)].max())
        basin = (ev[:, 0] > xs_.min() + 0.9) & (ev[:, 0] < xs_.max() - 0.9) & (ev[:, 1] > ys_.min() + 1.2) & (ev[:, 1] < ys_.max() - 1.2) & (ev[:, 2] > 3.5)
    m['enamel_occlusal_basin_mean'] = float(ed[basin].mean())
    m['enamel_proximal_mesial'] = at(crown[np.argmax(crown[:, 0])]); m['enamel_proximal_distal'] = at(crown[np.argmin(crown[:, 0])])
    if 'marginal' in lm:
        for nm_, (mx, my) in lm['marginal'].items():
            m['%s_marginal_ridge_height' % nm_] = pr.along_z('outer', mx, my, 4.0)[1]

    # ---- pulp horns
    cz = pr.along_z('pulp', *lm.get('chamber', (0.0, 0.0)), near=0.3)
    roof = cz[1]
    for name, t in tips.items():
        sel = pv[((pv[:, 0] - t[0]) ** 2 + (pv[:, 1] - t[1]) ** 2 < 1.9 ** 2) & (pv[:, 2] > min(roof, 2.0) - 0.2)]
        if len(sel):
            horn = sel[np.argmax(sel[:, 2])]
            ln = {'b': 'buccal', 'l': 'lingual'}.get(name, name)
            m['pulp_horn_height_%s' % ln] = float(horn[2])
            m['pulp_horn_to_cusp_tip_%s' % ln] = float(np.linalg.norm(horn - t))
            oz = pr.along_z('outer', horn[0], horn[1], horn[2])
            m['pulp_horn_to_occlusal_surface_%s' % ln] = float(oz[1] - horn[2])
    m['pulp_horn_highest'] = float(pv[:, 2].max())
    if single_rooted(lm):
        return
    # ---- pulp chamber of a multi-canal tooth
    floor = cz[0]
    ref = float(tips[bref][2])
    m['cusp_to_pulp_roof'] = ref - roof; m['cusp_to_pulp_floor'] = ref - floor; m['chamber_height'] = roof - floor
    m['fossa_to_pulp_roof'] = pit - roof; m['fossa_to_pulp_floor'] = pit - floor       # some studies measure from the central fossa
    mid = 0.5 * (float(tips[bref][2]) + float(tips[lref][2]))
    if prem:                                    # some studies measure from the midpoint between the two cusp tips
        m['cuspmid_to_pulp_roof'] = mid - roof; m['cuspmid_to_pulp_floor'] = mid - floor
    cxp, cyp = lm.get('chamber', (0.0, 0.0))
    zmid = 0.5 * (roof + floor)
    cx_ = pr.along_x('pulp', cyp, zmid, cxp); cy_ = pr.along_y('pulp', cxp, zmid, cyp)
    m['chamber_md'] = cx_[1] - cx_[0]; m['chamber_bl'] = cy_[1] - cy_[0]
    cr = pr.along_x('pulp', cyp, roof - 0.35, cxp); cf = pr.along_x('pulp', cyp, floor + 0.25, cxp)
    m['chamber_md_roof'] = cr[1] - cr[0]; m['chamber_md_floor'] = cf[1] - cf[0]
    m['pulp_chamber_volume_mm3'] = float(((F['pulp'] < 0) & (g.z > floor)).sum() * g.h ** 3)
    for hk in [k for k in m if k.startswith('pulp_horn_height_')]:
        m['floor_to_%s_horn' % hk[len('pulp_horn_height_'):]] = m[hk] - floor
    s0 = pr.section(0.0)
    for kk in ('md', 'fl'):
        if kk in s0:
            m['root_%s_cej' % kk] = s0[kk]
    # ---- furcation and root trunk
    fur = None
    if lm.get('furcation'):
        fur = pr.along_z('outer', lm['furcation'][0], lm['furcation'][1], -1.0)[0]
        m['pulp_floor_to_furcation'] = floor - fur; m['pulp_roof_to_furcation'] = roof - fur; m['cusp_to_furcation'] = ref - fur
        m['furcation_below_facial_cej'] = zf - fur; m['fossa_to_furcation'] = pit - fur
        if prem:
            m['cuspmid_to_furcation'] = mid - fur
        for nm_, (tx, ty) in lm.get('trunk', {}).items():
            e = pr.along_z('outer', tx, ty, -1.0)
            cl = line[np.argmin((line[:, 0] - tx) ** 2 + (line[:, 1] - ty) ** 2)]
            if e:
                m['root_trunk_%s' % nm_] = float(cl[2] - e[0])
    # ---- roots
    apex = {}
    for nm_, box in lm.get('roots', {}).items():
        sel = rv[_in_box(rv, box) & (rv[:, 2] < (fur - 1.0 if fur is not None else -3.0))]
        if not len(sel):
            continue
        apex[nm_] = sel[np.argmin(sel[:, 2])]
        m['%s_length' % ROOT_KEY[nm_]] = float(-apex[nm_][2])

        def widest(zz, box=box):
            sl = F['outer'][pr.i(box[0]):pr.i(box[1]) + 1, pr.j(box[2]):pr.j(box[3]) + 1, pr.k(zz)] < 0
            return float(sl.sum(axis=0).max() * g.h), float(sl.sum(axis=1).max() * g.h)
        m['%s_md_3mm_above_apex' % ROOT_KEY[nm_]], m['%s_bl_3mm_above_apex' % ROOT_KEY[nm_]] = widest(apex[nm_][2] + 3.0)
        if fur is not None:
            m['%s_md_2mm_below_furcation' % ROOT_KEY[nm_]], m['%s_bl_2mm_below_furcation' % ROOT_KEY[nm_]] = widest(fur - 2.0)
    rn = list(apex)
    for i in range(len(rn)):
        for j in range(i + 1, len(rn)):
            a, b = apex[rn[i]], apex[rn[j]]
            m['interapical_' + _pair(rn[i], rn[j])] = float(np.linalg.norm(a - b))
            if fur is not None:
                o = np.array([lm['furcation'][0], lm['furcation'][1], fur]); va, vb = a - o, b - o
                m['root_divergence_%s_deg' % _pair(rn[i], rn[j])] = float(np.degrees(np.arccos(va @ vb / np.linalg.norm(va) / np.linalg.norm(vb))))
    # ---- canals: diameters 1, 2 and 5 mm from the apex, length from the chamber floor, thinnest wall
    for nm_, box in lm.get('canals', {}).items():
        sel = pv[_in_box(pv, box) & (pv[:, 2] < floor - 1.5)]
        if not len(sel):
            continue
        bottom = float(sel[:, 2].min())
        root = CANAL_ROOT.get(nm_, nm_)
        if root not in apex and nm_ == 'mb' and 'mesial' in apex:
            root = 'mesial'
        ap = float(apex[root][2]) if root in apex else float(rv[:, 2].min())     # fused roots: the one apex of the root body
        m['canal_length_%s' % nm_] = floor - bottom
        m['canal_end_to_apex_%s' % nm_] = bottom - ap
        for mm in (1, 2, 5):
            c = pr.centroid('pulp', ap + mm, box)
            if c is None:
                continue
            px_ = pr.along_x('pulp', c[1], ap + mm, c[0]); py_ = pr.along_y('pulp', c[0], ap + mm, c[1])
            if px_ and py_:
                m['canal_%s_md_%dmm' % (nm_, mm)] = px_[1] - px_[0]; m['canal_%s_bl_%dmm' % (nm_, mm)] = py_[1] - py_[0]
        if fur is not None:
            for depth in (2, 4):
                zz = fur - depth
                c = pr.centroid('pulp', zz, box)
                if c is None:
                    continue
                ox = pr.along_x('outer', c[1], zz, c[0]); px_ = pr.along_x('pulp', c[1], zz, c[0])
                oy = pr.along_y('outer', c[0], zz, c[1]); py_ = pr.along_y('pulp', c[0], zz, c[1])
                if ox and px_ and oy and py_:
                    m['dentin_min_wall_%s_%dmm_below_furcation' % (nm_, depth)] = min(ox[1] - px_[1], px_[0] - ox[0], oy[1] - py_[1], py_[0] - oy[0])
    # ---- orifices, 1 mm below the chamber floor
    zo = floor - 1.0
    cen = {nm_: pr.centroid('pulp', zo, box) for nm_, box in lm.get('orifices', lm.get('canals', {})).items()}
    cen = {k: c for k, c in cen.items() if c is not None}
    on = list(cen)
    for i in range(len(on)):
        for j in range(i + 1, len(on)):
            m['orifice_' + _pair(on[i], on[j])] = float(np.hypot(cen[on[i]][0] - cen[on[j]][0], cen[on[i]][1] - cen[on[j]][1]))
    # ---- deepest proximal concavity of a two-rooted premolar's trunk
    if prem and fur is not None:
        best = 0.0
        for zz in np.arange(fur + 0.6, -0.8, 0.4):
            sl = F['outer'][:, :, pr.k(zz)] < 0
            last = np.where(sl.any(axis=0), sl.shape[0] - 1 - sl[::-1].argmax(axis=0), -1)   # most mesial voxel in each buccolingual column
            cols = last[last >= 0].astype(float) * g.h
            third = len(cols) // 3
            if third > 2:
                best = max(best, float(min(cols[:third].max(), cols[2 * third:].max()) - cols[third:2 * third].min()))
        m['mesial_root_concavity'] = best


# ------------------------------------------------------------------ the crown's outline, seen from the side and from the front
def _silhouette(F, axis, u):
    """For every height the first and the last place inside the tooth along `u`, seen through it along the other level axis."""
    M = F.min(axis=axis)
    lo = np.full(M.shape[1], np.nan); hi = lo.copy()
    for k in range(M.shape[1]):
        c = M[:, k]; i = np.nonzero(c < 0)[0]
        if len(i) and i[0] > 0 and i[-1] < len(c) - 1:
            a, b = i[0], i[-1]
            lo[k] = u[a - 1] + (u[a] - u[a - 1]) * c[a - 1] / (c[a - 1] - c[a]); hi[k] = u[b] + (u[b + 1] - u[b]) * c[b] / (c[b] - c[b + 1])
    return lo, hi


def _profile(z, r, zc, top, lean, part):
    """One side of an outline: r is the distance outwards at the heights z, zc the cervical line's height on that side, top
    that of its edge or cusp tip, lean how far the crown's axis leans outwards (mm per mm). Everything is taken along and
    square to that axis. Returns the greatest bulge beyond the cervical line, its height above it, and in degrees: how the
    crown leaves the line (up to half that height), how the root arrives at it (its last 1.2 mm) and how the wall falls
    back towards the axis above the bulge (over the part `part` of the way up to the top)."""
    ok = np.isfinite(r); z, r = z[ok], r[ok]
    c = 1.0 / np.sqrt(1.0 + lean * lean); s = lean * c
    up, out = z * c + r * s, r * c - z * s
    u0, o0 = np.interp(zc, z, up), np.interp(zc, z, out)
    u1 = np.interp(top - 0.05, z, up)
    crest = (z > zc) & (up < u0 + 0.93 * (u1 - u0)); i = np.nonzero(crest)[0][int(np.argmax(out[crest]))]
    height = up[i] - u0

    def slope(a, b):
        q = (up >= a) & (up <= b)
        return float(np.degrees(np.arctan(np.polyfit(up[q], out[q], 1)[0])))
    away = float(np.degrees(np.arctan((np.interp(u0 + 0.5 * height, up, out) - o0) / (0.5 * height))))
    return out[i] - o0, height, away, slope(u0 - 1.2, u0 - 0.1), -slope(up[i] + part[0] * (u1 - up[i]), up[i] + part[1] * (u1 - up[i]))


def _crown_profiles(m, pr, line, near, ev, anterior):
    """The crown's outline as Hisamitsu (1974) measured it on photographs of unworn teeth. Angles are against the crown's
    axis in that view: the line from the middle of the tooth's width at the cervical line to the middle of its width a third
    of the crown's height below the edge or the cusp tips."""
    zs = pr.zs; top = float(ev[:, 2].max())
    level = lambda a, w, f: float(f(line[near(a, w)][:, 2]))
    zf, zl, zm, zd = level(90, 12, np.median), level(-90, 12, np.median), level(0, 12, np.max), level(180, 12, np.max)
    y0, y1 = float(ev[:, 1].min()), float(ev[:, 1].max()); third = 0.3 * (y1 - y0)
    tf, tl = (top, top) if anterior else (float(ev[ev[:, 1] > y1 - third][:, 2].max()), float(ev[ev[:, 1] < y0 + third][:, 2].max()))
    yl, yf = _silhouette(pr.F['outer'], 0, pr.ys); xd, xm = _silhouette(pr.F['outer'], 1, pr.xs)
    at = lambda q, z: float(np.interp(z, zs[np.isfinite(q)], q[np.isfinite(q)]))

    def lean(lo, zlo, hi, zhi):
        z0 = (zlo + zhi) / 2; z1 = z0 + (top - z0) * 2 / 3
        return ((at(lo, z1) + at(hi, z1)) - (at(lo, zlo) + at(hi, zhi))) / 2 / (z1 - z0)
    ky, kx = lean(yl, zl, yf, zf), lean(xd, zd, xm, zm)
    m['crown_axis_leans_lingually_deg'] = -float(np.degrees(np.arctan(ky)))
    for name, r, zc, t, k, part in (('facial', yf, zf, tf, ky, (0.10, 0.60)), ('lingual', -yl, zl, tl, -ky, (0.10, 0.45) if anterior else (0.10, 0.60)),
                                    ('mesial', xm, zm, top, kx, (0.1, 0.6)), ('distal', -xd, zd, top, -kx, (0.1, 0.6))):
        bulge, height, away, root, wall = _profile(zs, r, zc, t, k, part)
        m['crown_bulge_beyond_cej_%s' % name] = bulge; m['emergence_angle_%s_deg' % name] = away
        if name in ('facial', 'lingual'):
            m['height_of_contour_above_cej_%s' % name] = height; m['bulge_to_root_angle_%s_deg' % name] = away - root; m['wall_angle_above_crest_%s_deg' % name] = wall
        else:
            m['contact_level_above_cej_%s' % name] = height


def _cervical_surface(line, xs, ys):
    """Height, over the grid (x, y), of the smooth surface that the closed cervical line spans, like a film across the neck:
    each harmonic of the line's height falls off towards the middle with its own power of the distance."""
    c = (line[:, :2].max(axis=0) + line[:, :2].min(axis=0)) / 2; d = line[:, :2] - c
    a = np.arctan2(d[:, 1], d[:, 0]); o = np.argsort(a); t = np.linspace(-np.pi, np.pi, 180, endpoint=False)
    R = np.interp(t, a[o], np.hypot(d[:, 0], d[:, 1])[o], period=2 * np.pi); k = np.fft.rfft(np.interp(t, a[o], line[o, 2], period=2 * np.pi)) / 180.0
    X, Y = np.meshgrid(xs - c[0], ys - c[1], indexing='ij'); T = np.arctan2(Y, X)
    r = np.minimum(np.hypot(X, Y) / np.interp(T, t, R, period=2 * np.pi), 1.0)
    return k[0].real + sum(2.0 * r ** n * (k[n] * np.exp(1j * n * (T + np.pi))).real for n in range(1, 13))


# ------------------------------------------------------------------ relief of the occlusal surface
def _top_surface(F, zs):
    """Height of the uppermost surface over the grid (x, y); far below where there is none."""
    n = F.shape[2]; inside = F < 0
    k = n - 1 - inside[:, :, ::-1].argmax(axis=2); has = inside.any(axis=2) & (k < n - 1); k = np.minimum(k, n - 2)
    a, b = (np.take_along_axis(F, (k + d)[:, :, None], axis=2)[:, :, 0].astype(float) for d in (0, 1))
    return np.where(has, zs[k] + (zs[1] - zs[0]) * a / np.where(has, a - b, 1.0), -99.0)


def _pass_height(H, a, b):
    """The highest level at which two summits are still joined: the lowest point of the best way from one to the other."""
    lo, hi = -20.0, float(min(H[a], H[b]))
    for _ in range(16):
        mid = 0.5 * (lo + hi); lab = ndi.label(H >= mid)[0]
        lo, hi = (mid, hi) if lab[a] == lab[b] and lab[a] else (lo, mid)
    return lo


def _summit(H, pr, x, y, radius):
    """Grid place of the highest point within `radius` of (x, y)."""
    r = (pr.xs[:, None] - x) ** 2 + (pr.ys[None, :] - y) ** 2
    return np.unravel_index(int(np.argmax(np.where(r < radius ** 2, H, -99.0))), H.shape)


def _levelled(H, pr, cusps):
    """Heights over the plane through three cusps (places on the grid), measured square to it."""
    P = np.array([[pr.xs[i], pr.ys[j], 1.0] for i, j in cusps]); p, q, r = np.linalg.solve(P, np.array([H[c] for c in cusps]))
    h = (H - (p * pr.xs[:, None] + q * pr.ys[None, :] + r)) / np.sqrt(1.0 + p * p + q * q)
    return np.where(H > -90, h, -20.0)


def _relief(m, pr, lm, arch):
    """Molars: heights above the deepest point of the central fossa with the plane of three cusps level, for the enamel surface
    and for the junction under it (edj_), as Kanazawa, Sekikawa and Ozaki measured them on hardly worn teeth; and the central pit
    as Iwakura, Shimada and Inoue found it with a ball of 1 mm and a needle. A notch or a marginal ridge is the lowest point of
    the crest between its two cusps."""
    cusps = lm['cusps']; fx, fy = lm.get('fossa', (0.0, 0.0))[:2]
    names = [k for k in ('MB', 'DB', 'D', 'ML', 'DL') if k in cusps]
    last = 'D' if 'D' in cusps else 'DB'                                  # the last buccal cusp, from which the distal marginal ridge runs
    basin = (pr.xs[:, None] - fx) ** 2 + (pr.ys[None, :] - fy) ** 2 < 1.3 ** 2
    for pre, field in (('', 'outer'), ('edj_', 'body')):
        H = _top_surface(pr.F[field], pr.zs)
        tip = {k: _summit(H, pr, cusps[k][0], cusps[k][1], 0.9) for k in names}
        plane = ('MB', 'ML', 'DB') if arch == 'upper' or 'DL' not in tip else ('MB', 'ML', 'DL')
        h = _levelled(H, pr, [tip[k] for k in plane])
        pit = float(ndi.gaussian_filter(h, 0.10 / pr.g.h)[basin].min())       # a moire picture does not see into the narrowest creases
        flat = {k: np.array([pr.xs[t[0]], pr.ys[t[1]]]) for k, t in tip.items()}
        if arch == 'lower':
            m[pre + 'central_fossa_below_mb_ml_dl_cusp_plane'] = -pit
            for k in ('DB', 'D'):
                if k in tip:
                    m['%scusp_height_%s_above_central_fossa' % (pre, k.lower())] = float(h[tip[k]]) - pit
            for name, a, b in (('mb_groove_notch', 'MB', 'DB'), ('db_groove_notch', 'DB', 'D'), ('lingual_notch', 'ML', 'DL'),
                               ('mesial_marginal_ridge', 'MB', 'ML'), ('distal_marginal_ridge', last, 'DL')):
                if a in tip and b in tip:
                    m['%s%s_above_central_fossa' % (pre, name)] = _pass_height(h, tip[a], tip[b]) - pit
        for a, b in (('MB', 'ML'), ('DB', 'DL'), ('ML', 'DL'), ('MB', 'D')):
            if a in tip and b in tip and '%sintercusp_%s_%s' % (pre, a.lower(), b.lower()) not in m:
                m['%sintercusp_%s_%s' % (pre, a.lower(), b.lower())] = float(np.linalg.norm(flat[a] - flat[b]))
        if not pre:
            ball = 0.5; n = int(np.ceil(ball / pr.g.h)); (i0, i1), (j0, j1) = (np.nonzero(basin.any(axis=d))[0][[0, -1]] for d in (1, 0))
            best = np.full((i1 + 1 - i0, j1 + 1 - j0), -20.0)
            for di in range(-n, n + 1):
                for dj in range(-n, n + 1):
                    d2 = (di * di + dj * dj) * pr.g.h ** 2
                    if d2 <= ball * ball:
                        best = np.maximum(best, h[i0 + di:i1 + 1 + di, j0 + dj:j1 + 1 + dj] + np.sqrt(ball * ball - d2) - ball)
            rest, deep = float(best.min()), float(h[basin].min())                 # where the ball's lowest point comes to rest; the pit's bottom
            m['central_pit_below_three_cusp_plane'] = -rest
            m['central_pit_opening_angle_deg'] = float(np.degrees(2 * np.arcsin(ball / (ball + max(rest - deep, 0.0)))))


def _premolar_relief(m, pr, lm):
    """Premolars: the lingual cusp above its own cervical line, the groove below the line through the two cusp tips, the slopes of the
    cusps' inner faces against the level, and the angle of the buccal cusp's ridges seen from the side."""
    c = lm['cusps']; lingual = next((c[k] for k in ('L', 'P', 'ML') if k in c), None)
    if 'B' not in c or lingual is None:
        return
    H = _top_surface(pr.F['outer'], pr.zs)
    b, l = (_summit(H, pr, q[0], q[1], 0.9) for q in (c['B'], lingual))
    P, Q = (np.array([pr.xs[t[0]], pr.ys[t[1]], H[t]]) for t in (b, l))
    m['lingual_cusp_height_above_cej'] = float(Q[2] - m['cej_lingual_level'])
    t = np.linspace(0, 1, 121)[1:-1]; way = P[None] + t[:, None] * (Q - P)[None]
    z = ndi.map_coordinates(H, [(way[:, 0] - pr.xs[0]) / pr.g.h, (way[:, 1] - pr.ys[0]) / pr.g.h], order=1)
    k = int(np.argmin(z)); m['groove_midpoint_below_cusp_tip_line'] = float((way[:, 2] - z).max())
    run = lambda T: float(np.hypot(*(way[k, :2] - T[:2])))
    m['buccal_cusp_inner_slope_deg'] = float(np.degrees(np.arctan((P[2] - z[k]) / run(P)))); m['lingual_cusp_inner_slope_deg'] = float(np.degrees(np.arctan((Q[2] - z[k]) / run(Q))))


def single_rooted(lm):
    return lm.get('roots') == 1


def measure(res, P):
    """Returns ({name: millimetres}, cervical-line points)."""
    info = res['info']; key = info['key']
    family = info.get('family') or key                      # incisor, canine, premolar or molar
    legacy_molar = key in ('molar', 'man_m1')               # the mandibular first molar keeps its own measuring code
    single = family in ('incisor', 'canine') or (family == 'premolar' and res.get('landmarks', {}).get('roots') == 1)
    anterior = family in ('incisor', 'canine')
    pr = Probe(res); F = pr.F; g = pr.g
    ES, RS, DJ, PW = P['enamel_surface'], P['root_surface'], P['dej'], P['pulp_wall']
    v = np.concatenate([ES['v'], RS['v']])
    m = {}
    molar = family == 'molar'

    # ---------------- whole tooth
    top_all = float(v[:, 2].max())
    crown_top = float(ES['v'][ES['v'][:, 1] > 0.5][:, 2].max()) if molar else top_all
    m['crown_length'] = crown_top
    m['root_length'] = float(-v[:, 2].min())
    m['overall_length'] = crown_top - float(v[:, 2].min())
    crown = v[v[:, 2] > 0.5]
    m['crown_md'] = float(crown[:, 0].max() - crown[:, 0].min())
    m['crown_fl'] = float(crown[:, 1].max() - crown[:, 1].min())
    shared = np.intersect1d(ES['gid'], RS['gid'])                      # the cervical line: the vertices the enamel surface shares with the root surface
    line = ES['v'][np.searchsorted(ES['gid'], shared)]
    m['cervix_md'] = float(line[:, 0].max() - line[:, 0].min())        # callipers on the line itself, at its mesial and distal (facial and lingual) points
    m['cervix_fl'] = float(line[:, 1].max() - line[:, 1].min())
    cerv = v[np.abs(v[:, 2]) < 0.12]
    m['contact_mesial_height'] = float(crown[np.argmax(crown[:, 0]), 2]); m['contact_distal_height'] = float(crown[np.argmin(crown[:, 0]), 2])
    m['facial_crest_height'] = float(crown[np.argmax(crown[:, 1]), 2]); m['lingual_crest_height'] = float(crown[np.argmin(crown[:, 1]), 2])
    m['facial_crest_bulge'] = float(crown[:, 1].max() - cerv[:, 1].max()); m['lingual_crest_bulge'] = float(cerv[:, 1].min() - crown[:, 1].min())

    # cervical line
    ang = np.degrees(np.arctan2(line[:, 1], line[:, 0]))
    near = lambda a0, w: np.abs((ang - a0 + 180) % 360 - 180) < w
    zf, zl = float(np.median(line[near(90, 25)][:, 2])), float(np.median(line[near(-90, 25)][:, 2]))
    m['cej_facial_level'] = zf; m['cej_lingual_level'] = zl
    m['cej_curve_mesial'] = float(line[near(0, 15)][:, 2].max() - (zf + zl) / 2)
    m['cej_curve_distal'] = float(line[near(180, 15)][:, 2].max() - (zf + zl) / 2)

    _crown_profiles(m, pr, line, near, ES['v'], anterior)
    if molar:
        _relief(m, pr, res['landmarks'], info['arch'])
    elif family == 'premolar':
        _premolar_relief(m, pr, res['landmarks'])

    # ---------------- tissues as wholes
    m['enamel_volume_mm3'] = _volume([(ES, True), (DJ, False)])
    m['dentin_volume_mm3'] = _volume([(RS, True), (DJ, True), (PW, False)])
    m['pulp_volume_mm3'] = _volume([(PW, True)])
    m['tooth_volume_mm3'] = _volume([(ES, True), (RS, True)])
    m['enamel_surface_area_mm2'] = _area(ES); m['dej_area_mm2'] = _area(DJ); m['root_surface_area_mm2'] = _area(RS); m['pulp_surface_area_mm2'] = _area(PW)
    m['enamel_average_thickness'] = m['enamel_volume_mm3'] / m['dej_area_mm2']            # volume over junction area
    m['enamel_thickness_max'] = float(ES['depth'].max())
    # crown dentin + pulp inside the enamel cap: the part of the dentin body above the smooth surface spanned by the cervical line
    body_crown = float(((F['body'] < 0) & (g.z > _cervical_surface(line, pr.xs, pr.ys)[:, :, None])).sum() * g.h ** 3)
    m['crown_dentin_pulp_volume_mm3'] = body_crown
    m['enamel_relative_thickness'] = 100.0 * m['enamel_average_thickness'] / body_crown ** (1.0 / 3.0)

    apex = float(v[:, 2].min())
    if single:
        # ---------------- single-rooted teeth
        m['edge_to_pulp_roof'] = top_all - float(PW['v'][:, 2].max())
        m['enamel_over_dentin_tip'] = top_all - float(DJ['v'][:, 2].max())
        m['pulp_length'] = float(PW['v'][:, 2].max() - PW['v'][:, 2].min())
        m['canal_end_to_apex'] = float(PW['v'][:, 2].min()) - apex
        ev, ed = ES['v'], ES['depth']
        at = lambda p: float(ed[np.argmin(((ev - np.asarray(p)) ** 2).sum(axis=1))])     # enamel thickness at a surface point
        for mm in (1, 3, 5):       # labial and lingual enamel above the facial cervical line, at the crown's centre
            o = pr.along_y('outer', 0.0, zf + mm)
            if o:
                m['enamel_labial_%dmm' % mm] = at((0.0, o[1], zf + mm)); m['enamel_lingual_%dmm' % mm] = at((0.0, o[0], zf + mm))
        xm_ = crown[np.argmax(crown[:, 0])]; xd_ = crown[np.argmin(crown[:, 0])]
        m['enamel_proximal_mesial'] = at(xm_); m['enamel_proximal_distal'] = at(xd_)
        third = crown_top / 3.0
        for nm, zz in (('cervical_third', third * 0.5), ('middle_third', third * 1.5), ('incisal_third', third * 2.5)):
            xs_ = crown[np.abs(crown[:, 2] - zz) < 0.15]
            m['crown_md_%s' % nm] = float(xs_[:, 0].max() - xs_[:, 0].min()); m['crown_fl_%s' % nm] = float(xs_[:, 1].max() - xs_[:, 1].min())
        if anterior:
            e1 = crown[np.abs(crown[:, 2] - (crown_top - 1.0)) < 0.1]
            m['incisal_thickness_1mm_below'] = float(e1[:, 1].max() - e1[:, 1].min())
            # lingual fossa: how far the lingual surface at the crown's centre sits behind the marginal ridges, mid-crown
            zz = crown_top * 0.6
            ring = crown[(np.abs(crown[:, 2] - zz) < 0.08) & (crown[:, 1] < np.median(crown[np.abs(crown[:, 2] - zz) < 0.08][:, 1]))]
            centre = ring[np.abs(ring[:, 0] - np.median(ring[:, 0])) < 0.5][:, 1].min() if len(ring) else np.nan
            m['lingual_fossa_depth'] = float(centre - ring[:, 1].min()) if len(ring) else 0.0
        # root and canal at set levels below the facial cervical line and near the apex
        L = -apex
        for nm, zz in (('cej', 0.0), ('2mm', -2.0), ('4mm', -4.0), ('5mm', -5.0), ('6mm', -6.0), ('8mm', -8.0), ('10mm', -10.0), ('mid_root', -L / 2.0), ('apical_third', -L * 5.0 / 6.0),
                       ('midway_to_4mm', -(L - 4.0) / 2.0)):                              # halfway from the cervical line to 4 mm from the apex
            s = pr.section(zz)
            for kk in ('md', 'fl', 'pulp_md', 'pulp_fl', 'wall_mesial', 'wall_distal', 'wall_facial', 'wall_lingual'):
                if kk in s:
                    m['%s_%s' % (kk if kk.startswith(('pulp', 'wall')) else 'root_' + kk, nm)] = s[kk]
        for mm in (1, 2, 3, 4, 5):
            s = pr.section(apex + mm)
            if mm == 4:
                for kk in ('wall_mesial', 'wall_distal', 'wall_facial', 'wall_lingual'):
                    if kk in s:
                        m['%s_4mm_from_apex' % kk] = s[kk]
            if 'pulp_md' in s:
                m['canal_md_%dmm' % mm] = s['pulp_md']; m['canal_fl_%dmm' % mm] = s['pulp_fl']
            if 'md' in s:
                m['root_md_%dmm_from_apex' % mm] = s['md']; m['root_fl_%dmm_from_apex' % mm] = s['fl']
        # Kvaal's radiographic ratios: pulp width over root width (mesiodistal view) at the cervical line (A),
        # mid-root (C) and midway between them (B); tooth and pulp length ratios
        for nm, zz in (('a', 0.0), ('b', -L / 4.0), ('c', -L / 2.0)):
            s = pr.section(zz)
            if 'pulp_md' in s:
                m['kvaal_width_ratio_%s' % nm] = s['pulp_md'] / s['md']
        m['kvaal_pulp_to_tooth_length'] = m['pulp_length'] / m['overall_length']
        m['kvaal_pulp_to_root_length'] = m['pulp_length'] / m['root_length']
        m['crown_to_root_ratio'] = m['root_length'] / m['crown_length']
        # facial-view angles
        tip = ES['v'][np.argmax(ES['v'][:, 2])]
        if family == 'canine':
            sil = lambda sign: max((p[0] * sign, p) for p in crown[np.abs(crown[:, 2] - (crown_top - 2.0)) < 0.08])[1]
            a, b = sil(1.0), sil(-1.0)
            va = np.array([a[0] - tip[0], a[2] - tip[2]]); vb = np.array([b[0] - tip[0], b[2] - tip[2]])
            m['cusp_angle_deg'] = float(np.degrees(np.arccos(va @ vb / np.linalg.norm(va) / np.linalg.norm(vb))))
            m['cusp_tip_labial_of_axis'] = float(tip[1])
        # labial surface angle: tangent to the labial outline at mid-crown against the long axis
        if anterior:
            lab = lambda zz: float(crown[np.abs(crown[:, 2] - zz) < 0.08][:, 1].max())
            m['labial_surface_angle_deg'] = float(np.degrees(np.arctan2(lab(crown_top * 0.5 - 1.0) - lab(crown_top * 0.5 + 1.0), 2.0)))
    if family in ('premolar', 'molar') and not legacy_molar:
        _cusped(m, res, P, pr, crown, crown_top, zf, zl, line)
    if legacy_molar:
        # ---------------- mandibular first molar
        tips = {}
        ev = ES['v']
        for name, c in res['landmarks']['cusps'].items():
            sel = ev[(ev[:, 0] - c[0]) ** 2 + (ev[:, 1] - c[1]) ** 2 < 1.2 ** 2]
            tips[name] = sel[np.argmax(sel[:, 2])]
            m['cusp_height_%s' % name.lower()] = float(tips[name][2])
        dist = lambda a, b: float(np.linalg.norm(tips[a] - tips[b]))
        for a, b in (('MB', 'ML'), ('DB', 'DL'), ('MB', 'DB'), ('ML', 'DL'), ('DB', 'D'), ('MB', 'DL'), ('DB', 'ML')):
            m['intercusp_%s_%s' % (a.lower(), b.lower())] = dist(a, b)
        m['occlusal_table_bl'] = float(tips['MB'][1] - tips['ML'][1])
        m['occlusal_table_fraction'] = m['occlusal_table_bl'] / m['crown_fl']
        m['lingual_cusp_above_buccal'] = float(tips['ML'][2] - tips['MB'][2])
        pit = pr.along_z('outer', 0.0, -0.33, 4.0)[1]
        m['central_fossa_below_mb_cusp'] = float(tips['MB'][2] - pit); m['central_fossa_below_ml_cusp'] = float(tips['ML'][2] - pit)
        m['central_fossa_height'] = pit
        m['mesial_marginal_ridge_height'] = pr.along_z('outer', 5.0, -0.3, 4.0)[1]
        m['distal_marginal_ridge_height'] = pr.along_z('outer', -5.1, -1.0, 4.0)[1]
        # enamel: at each cusp tip (shortest distance to the junction), on the sides at mid-crown, in the central fossa
        ed = ES['depth']
        for name, t in tips.items():
            m['enamel_cusp_tip_%s' % name.lower()] = float(ed[np.argmin(((ev - t) ** 2).sum(axis=1))])
        at = lambda p: float(ed[np.argmin(((ev - np.asarray(p)) ** 2).sum(axis=1))])     # enamel thickness at a surface point
        en = ES['n']
        for nm, x0, x1 in (('mesial_cusps', 1.6, 4.2), ('distal_cusps', -3.2, -0.4)):       # greatest thickness on the outer faces
            band = (ev[:, 0] > x0) & (ev[:, 0] < x1) & (ev[:, 2] > 2.5) & (ev[:, 2] < 6.2)
            m['enamel_lateral_buccal_%s' % nm] = float(ed[band & (en[:, 1] > 0.6)].max()); m['enamel_lateral_lingual_%s' % nm] = float(ed[band & (en[:, 1] < -0.6)].max())
        basin = (np.abs(ev[:, 0]) < 3.0) & (ev[:, 1] > -2.0) & (ev[:, 1] < 1.6)
        m['enamel_occlusal_basin_mean'] = float(ed[basin].mean())
        zz = 4.8
        o = pr.along_x('outer', 0.0, zz)
        m['enamel_proximal_mesial'] = at((o[1], 0.0, zz)); m['enamel_proximal_distal'] = at((o[0], 0.0, zz))
        pitv = np.argmin((ev[:, 0] - 0.0) ** 2 + (ev[:, 1] + 0.33) ** 2 + (ev[:, 2] - pit) ** 2)
        m['enamel_central_fossa'] = float(ed[pitv])
        # pulp chamber
        cz = pr.along_z('pulp', 0.2, 0.0, 0.5)
        roof, floor = cz[1], cz[0]
        mb = float(tips['MB'][2])
        m['cusp_to_pulp_roof'] = mb - roof; m['cusp_to_pulp_floor'] = mb - floor; m['chamber_height'] = roof - floor
        fur = pr.along_z('outer', 0.0, 0.0, -1.0)[0]
        m['pulp_floor_to_furcation'] = floor - fur; m['pulp_roof_to_furcation'] = roof - fur; m['cusp_to_furcation'] = mb - fur
        m['furcation_below_facial_cej'] = zf - fur
        zmid = (roof + floor) / 2.0
        cx = pr.along_x('pulp', 0.0, zmid, 0.2); cy_m = pr.along_y('pulp', 1.6, zmid, 0.0); cy_d = pr.along_y('pulp', -1.4, zmid, 0.0)
        m['chamber_md'] = cx[1] - cx[0]; m['chamber_bl_mesial'] = cy_m[1] - cy_m[0]; m['chamber_bl_distal'] = cy_d[1] - cy_d[0]
        pv = PW['v']
        for name, t in tips.items():
            sel = pv[((pv[:, 0] - t[0]) ** 2 + (pv[:, 1] - t[1]) ** 2 < 1.9 ** 2) & (pv[:, 2] > roof - 0.2)]
            if len(sel):
                horn = sel[np.argmax(sel[:, 2])]
                m['pulp_horn_height_%s' % name.lower()] = float(horn[2])
                m['pulp_horn_to_cusp_tip_%s' % name.lower()] = float(np.linalg.norm(horn - t))
                dz = pr.along_z('body', horn[0], horn[1], horn[2])
                m['dentin_over_pulp_horn_%s' % name.lower()] = float(dz[1] - horn[2])
                oz = pr.along_z('outer', horn[0], horn[1], horn[2])
                m['pulp_horn_to_occlusal_surface_%s' % name.lower()] = float(oz[1] - horn[2])
        m['pulp_horn_highest'] = float(pv[:, 2].max())
        if 'pulp_horn_height_mb' in m and 'pulp_horn_height_db' in m:
            m['floor_to_mesial_horn'] = m['pulp_horn_height_mb'] - floor; m['floor_to_distal_horn'] = m['pulp_horn_height_db'] - floor
        m['pulp_chamber_volume_mm3'] = float(((F['pulp'] < 0) & (g.z > floor)).sum() * g.h ** 3)
        cr = pr.along_x('pulp', 0.0, roof - 0.35, 0.2); cf = pr.along_x('pulp', 0.0, floor + 0.25, 0.2)
        m['chamber_md_roof'] = cr[1] - cr[0]; m['chamber_md_floor'] = cf[1] - cf[0]
        # roots: trunk, lengths, divergence, sections and walls
        fb = pr.along_z('outer', 0.0, 2.6, -1.0); fl_ = pr.along_z('outer', 0.0, -2.6, -1.0)
        m['root_trunk_buccal'] = zf - fb[0]; m['root_trunk_lingual'] = zl - fl_[0]
        rv = RS['v']
        ma = rv[rv[:, 0] > 0.5]; da = rv[rv[:, 0] < -2.0]
        apex_m = ma[np.argmin(ma[:, 2])]; apex_d = da[np.argmin(da[:, 2])]
        m['mesial_root_length'] = float(-apex_m[2]); m['distal_root_length'] = float(-apex_d[2])
        m['interapical_distance'] = float(np.linalg.norm(apex_m - apex_d))
        boxes = {'mesial': (0.0, 6.0, -6.0, 6.0), 'distal': (-6.5, -0.6, -6.0, 6.0)}       # the mesial root curves distally: its apex is near x = 0.9

        def widest(zz, box):          # greatest mesiodistal thickness and buccolingual width of one root at a level
            sl = F['outer'][pr.i(box[0]):pr.i(box[1]) + 1, pr.j(box[2]):pr.j(box[3]) + 1, pr.k(zz)] < 0
            return float(sl.sum(axis=0).max() * g.h), float(sl.any(axis=0).sum() * g.h)
        for nm, box, ap in (('mesial', boxes['mesial'], apex_m[2]), ('distal', boxes['distal'], apex_d[2])):
            m['%s_root_md_3mm_above_apex' % nm], m['%s_root_bl_3mm_above_apex' % nm] = widest(ap + 3.0, box)
            m['%s_root_md_greatest_2mm_below_furcation' % nm], m['%s_root_bl_2mm_below_furcation' % nm] = widest(fur - 2.0, box)
        # depth of the hollow on the furcation side of the mesial root, 2.7 mm below the furcation
        zz = fur - 2.7
        sl = F['outer'][pr.i(0.0):pr.i(6.0) + 1, :, pr.k(zz)] < 0
        first = np.where(sl.any(axis=0), sl.argmax(axis=0), -1)
        cols = first[first >= 0].astype(float) * g.h
        jj = np.nonzero(first >= 0)[0]
        third = len(cols) // 3
        m['mesial_root_distal_concavity'] = float(cols[third:2 * third].max() - min(cols[:third].min(), cols[2 * third:].min())) if third > 2 else 0.0
        for depth in (1, 2, 3, 4, 5, 7, 9):
            zz = fur - depth
            for nm, box in boxes.items():
                c = pr.centroid('outer', zz, box)
                if c is None:
                    continue
                ox = pr.along_x('outer', c[1], zz, c[0]); oy = pr.along_y('outer', c[0], zz, c[1])
                m['%s_root_md_%dmm_below_furcation' % (nm, depth)] = ox[1] - ox[0]; m['%s_root_bl_%dmm_below_furcation' % (nm, depth)] = oy[1] - oy[0]
            for nm, box, side in (('mb', (0.6, 6.0, 0.15, 6.0), 'mesial'), ('ml', (0.6, 6.0, -6.0, -0.15), 'mesial'), ('distal', (-6.5, -0.6, -6.0, 6.0), 'distal')):
                c = pr.centroid('pulp', zz, box)
                if c is None:
                    continue
                ox = pr.along_x('outer', c[1], zz, c[0]); px = pr.along_x('pulp', c[1], zz, c[0])
                furc = px[0] - ox[0] if side == 'mesial' else ox[1] - px[1]         # wall facing the furcation
                outer = ox[1] - px[1] if side == 'mesial' else px[0] - ox[0]
                m['dentin_%s_furcal_wall_%dmm_below_furcation' % (nm, depth)] = furc
                m['dentin_%s_outer_wall_%dmm_below_furcation' % (nm, depth)] = outer
        m['danger_zone_min_mb'] = min(val for kk, val in m.items() if kk.startswith('dentin_mb_furcal_wall') and int(kk.split('_')[4][0]) <= 5)
        for nm, box, ap in (('mb', (0.6, 6.0, 0.15, 6.0), apex_m[2]), ('ml', (0.6, 6.0, -6.0, -0.15), apex_m[2]), ('distal', (-6.5, -0.6, -6.0, 6.0), apex_d[2])):
            for mm in (1, 2, 5):
                c = pr.centroid('pulp', ap + mm, box)
                if c is None:
                    continue
                px = pr.along_x('pulp', c[1], ap + mm, c[0]); py = pr.along_y('pulp', c[0], ap + mm, c[1])
                m['canal_%s_md_%dmm' % (nm, mm)] = px[1] - px[0]; m['canal_%s_bl_%dmm' % (nm, mm)] = py[1] - py[0]
        zo = floor - 1.5                                                             # orifice level: 1.5 mm below the chamber floor
        cen = {nm: pr.centroid('pulp', zo, box) for nm, box in (('mb', (0.6, 6.0, 0.15, 6.0)), ('ml', (0.6, 6.0, -6.0, -0.15)), ('d', (-6.5, -0.6, -6.0, 6.0)))}
        if all(cen.values()):
            dd = lambda a, b: float(np.hypot(cen[a][0] - cen[b][0], cen[a][1] - cen[b][1]))
            m['orifice_mb_ml'] = dd('mb', 'ml'); m['orifice_mb_d'] = dd('mb', 'd'); m['orifice_ml_d'] = dd('ml', 'd')
            pd_ = pr.along_y('pulp', cen['d'][0], zo, cen['d'][1]); pdx = pr.along_x('pulp', cen['d'][1], zo, cen['d'][0])
            m['distal_orifice_bl'] = pd_[1] - pd_[0]; m['distal_orifice_md'] = pdx[1] - pdx[0]
        m['canal_length_mb'] = float(floor - pv[pv[:, 0] > 0.5][:, 2].min()); m['canal_length_distal'] = float(floor - pv[pv[:, 0] < -1.0][:, 2].min())
    return {k: round(float(val), 3) for k, val in m.items()}, line


def main():
    import argparse
    sys.path.insert(0, HERE)
    import teeth as TEETH
    import multimesh as MM
    ap = argparse.ArgumentParser(description='Builds one tooth type and prints every measurement that the design record '
                                 'would hold (crown and root dimensions, cervical line, cusps, enamel thickness, volumes and '
                                 'areas, pulp, canals, dentin walls, furcations), measured on the built tooth. Writes nothing.')
    ap.add_argument('key', help='tooth-type key of teeth.py, for example max_m1')
    ap.add_argument('voxel', nargs='?', type=float, default=0.1, help='voxel size in mm (default 0.1; the published records use 0.05)')
    a = ap.parse_args()
    if a.key not in TEETH.TYPES:
        ap.error('unknown tooth key %r (known: %s)' % (a.key, ', '.join(TEETH.ORDER)))
    res = TEETH.build(a.key, a.voxel)
    P = res['patches']
    P['enamel_surface']['depth'] = MM.depth_to(P['enamel_surface'], P['dej'])
    out, _ = measure(res, P)
    for k, val in out.items():
        print('%-46s %8.3f' % (k, val))


if __name__ == '__main__':
    main()

"""Shared parts for the cusped designed teeth (premolars and the molars added after the first three):
the occlusal table, pulp horns and canals, and the finishing steps every tooth goes through."""
import numpy as np
from toothgen import (curve, bump, smoothstep, smin, smax, polyline_distance, smooth_path, surface_texture, noise2d, F32)


def occlusal_table(g, seed, cusps, ridges=(), grooves=(), supplemental=(), pits=(), warp=(0.15, 0.05),
                   crenulation=(0.020, 0.007), blend=0.30):
    """Height of the occlusal surface over (x, y), without and with its fissures and pits.

    cusps         {name: dict(tip=(x, y), h, slope, ridge=(dx, dy), ridge_slope[, round, ridge_width, ridge_full, stretch])}
                  a domed mound whose inclines steepen outwards; `ridge` is the direction of the
                  triangular ridge, which descends at the gentler `ridge_slope`
    ridges        dict(pts=[(x, y, height), ...], slope[, round, closed, smooth]): the rim of the occlusal table
                  (cusp ridges and marginal ridges, a closed loop), oblique and transverse ridges
    grooves       (path, depth, half-width): developmental grooves
    supplemental  (path, depth): shallow grooves that fade along their length
    pits          ((x, y), depth, radius)
    The plan is laid out on gently warped coordinates so that nothing is straight or symmetric."""
    X, Y = g.xs[:, None].astype(np.float64), g.ys[None, :].astype(np.float64)
    X = X + warp[0] * noise2d(g, 3.0, seed + 30) + warp[1] * noise2d(g, 1.2, seed + 31)
    Y = Y + warp[0] * noise2d(g, 3.0, seed + 32) + warp[1] * noise2d(g, 1.2, seed + 33)
    Z = None
    for i, c in enumerate(cusps.values()):
        sx, sy = c.get('stretch', (1.0, 1.0))                      # a cusp drawn out along its cusp ridges
        dx, dy = (X - c['tip'][0]) / sx, (Y - c['tip'][1]) / sy
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        da = np.angle(np.exp(1j * (ang - np.arctan2(c['ridge'][1], c['ridge'][0]))))
        s = c['slope'] - (c['slope'] - c['ridge_slope']) * np.exp(-(da / c.get('ridge_width', 0.55)) ** 2)
        s = s * (1.0 + 0.055 * np.sin(3 * ang + 1.7 * i + 0.4) + 0.035 * np.sin(5 * ang + 2.9 * i + 1.1))
        r0 = c.get('round', 0.6)
        m = c['h'] - s * 2.4 * ((np.sqrt(r * r + r0 ** 2) / 2.4) ** 1.38 - (r0 / 2.4) ** 1.38)
        m = m + c.get('ridge_full', 0.10) * np.exp(-(da / 0.45) ** 2) * np.exp(-((r - 1.6) / 1.0) ** 2)
        Z = m if Z is None else smax(Z, m, blend)
    for rd in ridges:
        pts = np.asarray(rd['pts'], float)
        if rd.get('closed'):                                        # the rim of the occlusal table: a closed loop
            pts = np.concatenate([pts, pts[:1]])
        if rd.get('smooth'):
            pts = smooth_path(pts, n=rd['smooth'], smooth=rd.get('sigma', 1.2))
        dist, par = polyline_distance(X, Y, pts[:, :2])
        seg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))]
        hgt = np.interp(par, seg / seg[-1], pts[:, 2])
        rad = rd.get('round', 0.5)
        Z = smax(Z, hgt - rd['slope'] * (np.sqrt(dist * dist + rad ** 2) - rad), rd.get('blend', blend))
    Z = Z + crenulation[0] * noise2d(g, 1.0, seed + 34) + crenulation[1] * noise2d(g, 0.45, seed + 35)
    vary = 0.85 + 0.22 * noise2d(g, 1.6, seed + 36)
    cut = np.zeros_like(Z)
    for pts, depth, w in grooves:
        dist, _ = polyline_distance(X, Y, pts)
        cut = np.maximum(cut, depth * vary * np.exp(-(dist / w) ** 2))
    for pts, depth in supplemental:
        dist, par = polyline_distance(X, Y, pts)
        cut = np.maximum(cut, 0.85 * depth * vary * (1.0 - 0.75 * par) * np.exp(-(dist / 0.21) ** 2))
    for (px, py), depth, w in pits:
        cut = cut + depth * np.exp(-((X - px) ** 2 + (Y - py) ** 2) / w ** 2)
    return Z, Z - cut


def top_field(g, Z):
    """Distance-like field of the volume under a height map (positive above it)."""
    gx, gy = np.gradient(Z, g.h)
    return ((g.z - Z[:, :, None]) / np.sqrt(1.0 + gx * gx + gy * gy)[:, :, None]).astype(F32)


def cone(g, a, b, ra, rb):
    """Rounded cone from point a (radius ra) to point b (radius rb): pulp horns and canal branches."""
    x, y, z = g.x, g.y, g.z
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a
    t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / float(ab @ ab), 0.0, 1.0)
    d = np.sqrt((x - (a[0] + t * ab[0])) ** 2 + (y - (a[1] + t * ab[1])) ** 2 + (z - (a[2] + t * ab[2])) ** 2)
    return (d - (ra + t * (rb - ra))).astype(F32)


def canal(g, xc, yc, rx, ry, top, bottom, turn=None):
    """Canal with an elliptical section (radii rx mesiodistal, ry faciolingual) about a centre line
    x = xc(z), y = yc(z), between two levels. `turn` (radians as a function of z) rotates the section."""
    zs = g.zs
    dx = g.x - xc(zs); dy = g.y - yc(zs)
    if turn is not None:
        c, s = np.cos(turn(zs)), np.sin(turn(zs))
        dx, dy = c * dx + s * dy, -s * dx + c * dy
    q = (dx / rx(zs)) ** 2 + (dy / ry(zs)) ** 2
    f = (np.sqrt(q) - 1.0) * np.minimum(rx(zs), ry(zs))
    return smax(smax(f, g.z - top, 0.2), -(g.z - bottom), 0.15).astype(F32)


def horn(g, a, b, ra, rb, flare=1.5):
    """Pulp horn: a prolongation of the chamber roof towards a cusp tip. From a broad base at a (radius ra, inside
    the chamber) it narrows with concave sides to a fine rounded tip at b (radius rb); flare = 1 is a plain cone."""
    x, y, z = g.x, g.y, g.z
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a
    t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / float(ab @ ab), 0.0, 1.0)
    d = np.sqrt((x - (a[0] + t * ab[0])) ** 2 + (y - (a[1] + t * ab[1])) ** 2 + (z - (a[2] + t * ab[2])) ** 2)
    return (d - (rb + (ra - rb) * (1.0 - t) ** flare)).astype(F32)


def polygon(x, y, pts, k=0.5):
    """Distance-like field of a convex polygon in plan (negative inside), its corners rounded: the outline of a
    chamber floor drawn through the canal orifices."""
    pts = np.asarray(pts, float)
    area = 0.5 * float(np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1]))
    if area < 0:
        pts = pts[::-1]
    f = None
    for (x0, y0), (x1, y1) in zip(pts, np.roll(pts, -1, axis=0)):
        L = np.hypot(x1 - x0, y1 - y0)
        d = ((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / L          # distance outside this edge
        f = d if f is None else smax(f, d, k)
    return f


def hull(points):
    """Convex hull of plan points, counter-clockwise."""
    pts = sorted(set((float(a), float(b)) for a, b in points))
    def half(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def orifice_plan(canals, level):
    """Where each canal's centre line crosses a level: {name: (x, y)}, and the points the chamber floor is drawn
    through (a canal that is a ribbon buccolingually gives two)."""
    cen = {}; pts = []
    for name, (xc, yc, rmd, rbl) in canals.items():
        cx, cy = float(xc(level)), float(yc(level)); a, b = float(rmd(level)), float(rbl(level))
        cen[name] = (cx, cy)
        pts += [(cx, cy)] if b < 1.5 * a else [(cx, cy + (b - a)), (cx, cy - (b - a))]
    return cen, pts


def chamber(g, h, C, horns):
    """Pulp chamber of a tooth with more than one canal: a reduced copy of the crown above, drawn in to the canal
    orifices below.

    Outline   at roof level a rounded four-sided outline (centre, half_md, half_bl, n, md_by_y, bl_by_x: wider
              towards one side); at floor level the polygon through the orifices (floor_outline, widened by
              floor_margin). The walls run straight from one to the other, so they converge towards the floor and
              the orifices sit in the angles where the walls meet the floor.
    Roof      level `roof` under the central fossa, rising by a share (roof_rise) of each horn's height towards its
              base, so the roof sags between the horns as the junction above it does.
    Floor     level `floor` in the middle, convex: it falls by floor_drop towards the walls, by orifice_dip into each
              orifice, and carries the developmental grooves that join the orifices (floor_grooves: from, to, depth, width).
    Horns     (base, tip, base radius, tip radius[, flare]) broad-based, each pointing at its cusp tip."""
    from toothgen import to_distance
    x, y, z = g.x, g.y, g.z
    x0, y0 = C['centre']
    am, ad = C['half_md']; bf, bl = C['half_bl']
    A = np.where(x >= x0, am, ad) * (1.0 + C.get('md_by_y', 0.0) * (y - y0))
    B = np.where(y >= y0, bf, bl) * (1.0 + C.get('bl_by_x', 0.0) * (x - x0))
    nn = C['n']
    top = to_distance(np.broadcast_to(((np.abs((x - x0) / A) ** nn + np.abs((y - y0) / B) ** nn) ** (1.0 / nn) - 1.0), g.shape).astype(F32), h)
    low = polygon(x, y, C['floor_outline'], C.get('floor_round', 0.5)) - C.get('floor_margin', 0.45)
    roof, floor = C['roof'], C['floor']
    s = np.clip((z - floor) / (roof - 0.3 - floor), 0.0, 1.0)
    wall = s * top + (1.0 - s) * low
    del top, s
    rise = np.zeros(np.broadcast(x, y).shape, F32)                         # the roof rises towards each horn
    for hn in horns:
        a, b = hn[0], hn[1]
        rise = np.maximum(rise, C.get('roof_rise', 0.14) * (b[2] - roof) * np.exp(-((x - a[0]) ** 2 + (y - a[1]) ** 2) / C.get('roof_reach', 1.25) ** 2))
    rim = np.sqrt(((x - x0) / (0.5 * (am + ad))) ** 2 + ((y - y0) / (0.5 * (bf + bl))) ** 2)
    base = floor - C['floor_drop'] * smoothstep(rim, 0.25, 1.0)             # the floor is highest in the middle
    for ox, oy in C.get('orifices', C['floor_outline']):                    # and funnels into each orifice
        base = base - C.get('orifice_dip', 0.30) * np.exp(-((x - ox) ** 2 + (y - oy) ** 2) / 0.55 ** 2)
    for (gx, gy), (hx, hy), depth, w in C.get('floor_grooves', ()):         # grooves of the floor that join the orifices
        t = np.clip(((x - gx) * (hx - gx) + (y - gy) * (hy - gy)) / ((hx - gx) ** 2 + (hy - gy) ** 2), 0.0, 1.0)
        base = base - depth * np.exp(-((x - gx - t * (hx - gx)) ** 2 + (y - gy - t * (hy - gy)) ** 2) / w ** 2)
    ch = smax(smax(wall, z - (roof + rise), C.get('roof_round', 0.40)), -(z - base), C.get('floor_round_z', 0.40))
    for hn in horns:
        ch = smin(ch, horn(g, *hn), C.get('horn_blend', 0.40))
    return ch.astype(F32)


def flip_curve(points):
    """Control points listed crown to apex, returned in the ascending order `curve` needs."""
    return sorted(points)


def enamel_map(hc, T, span, rise=1.8, power=1.6):
    """Enamel thickness per voxel: `T` on the crown, feathering to nothing at the cervical line
    (hc = height above it), slightly negative below, plus the small step of the enamel margin."""
    ramp = 0.5 * (1 - (1 - np.clip(hc / span, 0, 1)) ** power) + 0.5 * (1 - np.exp(-np.clip(hc, 0, None) / rise))
    return (np.where(hc > 0, T * ramp, 0.5 * hc) + 0.13 * smoothstep(hc, -0.04, 0.16)).astype(F32)


def finish_surface(g, fields, hc, seed, perikymata):
    """Enamel stands a hair proud of the root; then the natural relief of each surface."""
    proud = 0.04 * smoothstep(hc, -0.10, 0.25)
    tex = surface_texture(g, np.zeros(g.shape, F32), hc, seed, perikymata=perikymata)
    return [(f - proud + tex).astype(F32) for f in fields]


def ribbon(g, h, xc, yc, rx, ry, waist=1.0):
    """Canal or chamber with an oval section about the centre line (xc, yc), all arrays over z:
    radii rx (mesiodistal) and ry (faciolingual). waist < 1 pinches the middle of the oval
    (a ribbon or figure-of-eight canal). Returns a distance-like field, open at both ends."""
    from toothgen import to_distance
    dx = g.x - xc; dy = g.y - yc
    u2 = np.clip((dy / ry) ** 2, 0.0, 1.0)
    q = (dx / (rx * (waist + (1.0 - waist) * u2))) ** 2 + (dy / ry) ** 2
    return to_distance((np.sqrt(q) - 1.0).astype(F32), h)

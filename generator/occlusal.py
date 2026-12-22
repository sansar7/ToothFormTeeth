"""Occlusal tables, built the way they form: every cusp is a mound carried by its own ridges (the triangular ridge,
the mesial and distal arms of the crest line, accessory ridges), convex across; neighbouring mounds meet in narrow
creases, and those creases are the developmental grooves. Between the ridges of one cusp run shallower supplemental
grooves that fade as they climb. The dentin beneath follows from the enamel: it runs under the surface at the enamel's
own thickness at each place, so its ridges come out lower and sharper, and its valleys smooth."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
import geom as G


class Ridge:
    """A ridge along control points (x, y, height), convex across: it falls by `slope` (tangent) beside its rounded
    back (`round`, mm) and ever steeper further out (`swell`, per mm). Each may be a pair: at its start, at its end."""

    def __init__(self, ctrl, slope=0.48, round=0.45, swell=0.18):
        self.path = G.spline_path(ctrl, 0.03)
        pair = lambda v: v if isinstance(v, (tuple, list)) else (v, v)
        self.slope, self.round, self.swell = pair(slope), pair(round), pair(swell)

    def height(self, X, Y):
        d, par = G.path_distance(X, Y, self.path)
        z = np.interp(par, np.linspace(0, 1, len(self.path)), self.path[:, 2])
        s, r, b = (v[0] + (v[1] - v[0]) * par for v in (self.slope, self.round, self.swell))
        far = np.minimum(d, 3.0)
        return z - s * (np.sqrt(d * d + r * r) - r) - b * far * far


class Table:
    """The occlusal surface as the union of its cusps."""

    def __init__(self, seed=1, wander=0.12, wave=(1.3, 4.5), fissure=(0.20, 0.16), fine=(0.10, 0.12), climb=(0.7, 2.2), soft=0.20, blend=0.45,
                 even=(1.0, 1.45), thick=1.25, reach=1.5, soft_in=0.10):
        """wander, wave: how far (mm) the plan strays from the drawn lines, and over what wavelengths
        fissure: depth of the developmental grooves below the meeting of the mounds, and their half-width (mm)
        fine: the same for supplemental grooves, which fade between the depths `climb` below the cusp's tip
        soft, soft_in: smoothing of the mounds of the enamel and of the dentin (mm); blend: rounding within a cusp
        even: thickness of the enamel under the grooves and on the inclines of the cusps (mm)
        thick: its thickness at the tips of the cusps (mm; or a pair, there and on that cusp's inclines), which holds for about
        `reach` (mm) around a tip; may be given per cusp"""
        self.cusps, self.pits, self.lines, self.bridges, self.extra, self.dips, self.spots = [], [], [], [], [], [], []
        self.seed, self.wander, self.wave = seed, wander, wave
        self.fissure, self.fine, self.climb, self.soft, self.blend = fissure, fine, climb, soft, blend
        self.even, self.thick, self.reach, self.soft_in = even, thick, reach, soft_in
        self.bottom = 0.10                                                         # height over which the bottom of a crease is rounded

    def cusp(self, name, *ridges, minor=(), thick=None, tip=None, tuck=(0.0, 0.0), peak=0.0):
        """ridges: its main ridges, the first starting at the tip; minor: accessory ridges, set off by supplemental grooves;
        tuck: how far the dentin's horn and its ridges stand off the enamel's (mm, along x and y); peak: how far the horn's
        pointed end rises above the surface that runs beneath the enamel (mm)."""
        main = [r if isinstance(r, Ridge) else Ridge(r) for r in ridges]
        self.cusps.append(dict(name=name, main=main, minor=[r if isinstance(r, Ridge) else Ridge(r, 0.55, 0.30, 0.25) for r in minor], thick=thick, tuck=tuck, peak=peak,
                               tip=main[0].path[0] if tip is None else np.array(tip, float)))
        return self

    def pit(self, x, y, depth=0.12, width=0.30):
        self.pits.append((x, y, depth, width)); return self

    def line(self, ctrl, depth=0.08, width=0.14, fade=(0.0, 0.8)):
        """A supplemental groove drawn over the surface: path (x, y)."""
        self.lines.append((G.spline_path(ctrl, 0.03)[:, :2], depth, width, fade)); return self

    def notch(self, x, y, depth, radius=0.9):
        """Where a groove crosses the crest line between two cusps, the dentin's crest dips deeper than the enamel's."""
        self.dips.append((x, y, depth, radius)); return self

    def enamel(self, x, y, thick, radius=1.2):
        """The enamel's thickness (mm) around a point of the table, as on a marginal ridge."""
        self.spots.append((x, y, thick, radius)); return self

    def bridge(self, x, y, radius=0.8, share=0.35):
        """Where a ridge crosses from cusp to cusp (an oblique, transverse or marginal ridge) the groove over it is shallower."""
        self.bridges.append((x, y, radius, share)); return self

    def tips(self):
        return {c['name']: tuple(float(q) for q in c['tip']) for c in self.cusps}

    # ---------------------------------------------------------------- evaluation
    def _plan(self, xs, ys):
        X, Y = np.meshgrid(np.asarray(xs, float), np.asarray(ys, float), indexing='ij')
        if not self.wander:
            return X, Y
        a, b = G.Ripple2D(self.seed + 1, self.wander, self.wave), G.Ripple2D(self.seed + 2, self.wander, self.wave)
        return X + a(X, Y), Y + b(X, Y)

    def _mounds(self, x, y, h):
        """Each cusp's mound over the grid, smoothed, with its tip at the height asked for."""
        out = []
        for c in self.cusps:
            m = cut = None
            for r in c['main']:
                q = r.height(x, y); m = q if m is None else G.smax(m, q, self.blend)
            for r in c['minor']:
                q = r.height(x, y)
                if self.fine[0]:
                    e = np.exp(-(np.sqrt((m - q) ** 2 + self.bottom ** 2) - self.bottom) / (1.1 * self.fine[1]))
                    cut = e if cut is None else np.maximum(cut, e)
                m = G.smax(m, q, self.blend)
            if self.soft > 0:
                m = gaussian_filter(m, self.soft / h, mode='nearest')
            want = c['tip'][2]
            near = np.hypot(x - c['tip'][0], y - c['tip'][1]) < 0.6
            m = m + (want - (float(m[near].max()) if near.any() else want))
            if cut is not None:
                m = m - self.fine[0] * cut * G.smoothstep(want - m, *self.climb)
            out.append(m)
        return out

    def on_grid(self, xs, ys):
        h = float(xs[1] - xs[0])
        x, y = self._plan(xs, ys)
        M = np.sort(np.stack(self._mounds(x, y, h)), axis=0)[::-1]
        e = self.bottom
        D = np.sqrt((M[0] - M[1]) ** 2 + e * e)                                    # how far the two highest mounds are from meeting
        H = 0.5 * (M[0] + M[1] + D)
        depth, width = self.fissure
        near = np.exp(-(D - e) / (1.3 * width))
        if len(M) > 2:
            near = np.minimum(np.hypot(near, 0.6 * np.exp(-(np.sqrt((M[0] - M[2]) ** 2 + e * e) - e) / (1.3 * width))), 1.25)
        for bx, by, r, share in self.bridges:
            near = near * (1.0 - (1.0 - share) * np.exp(-((x - bx) ** 2 + (y - by) ** 2) / (r * r)))
        H = H - depth * near
        for px, py, dp, w in self.pits:
            H = H - dp * np.exp(-(np.sqrt((x - px) ** 2 + (y - py) ** 2 + 0.06 ** 2) - 0.06) / w)
        cut = np.zeros_like(H)
        for s, dp, w, fade in self.lines:
            d, par = G.path_distance(x, y, s)
            d = np.sqrt(d * d + 0.05 ** 2) - 0.05
            L = 0.03 * max(len(s) - 1, 1)
            k = dp * (G.smoothstep(par * L, 0.0, fade[0]) if fade[0] > 0 else 1.0) * (G.smoothstep((1 - par) * L, 0.0, fade[1]) if fade[1] > 0 else 1.0)
            cut = np.maximum(cut, k * G.groove_profile(d, w))
        H = H - cut
        for f in self.extra:
            H = H + f(xs[:, None], ys[None, :])
        return H

    @property
    def under(self):
        return _Dentin(self)


def crest_line(body, top, below=0.0, step=0.1):
    """Height, less `below`, at which a crown's walls (a Loft) meet its occlusal table, as a function of direction."""
    q = np.arange(-7.0, 7.0 + step, step); H = RegularGridInterpolator((q, q), top.on_grid(q, q))
    zs = np.arange(3.0, 9.5, 0.05); t = G.THETA[:-1:20]; R = body.radii(zs)[:, :-1:20]; cx, cy = body.centre(zs)
    x, y = (np.clip(c[:, None] + R * f(t), -7.0, 7.0) for c, f in ((cx, np.cos), (cy, np.sin)))
    d = zs[:, None] - H((x, y)); k = np.maximum(np.argmax(d >= 0, axis=0), 1); i = np.arange(len(t))
    z = zs[k - 1] + 0.05 * np.clip(d[k - 1, i] / np.minimum(d[k - 1, i] - d[k, i], -1e-6), 0.0, 1.0)
    z = gaussian_filter1d(z, 1.6, mode='wrap') - below                             # over about eight degrees
    return G.around(list(zip(np.degrees(t), z)))


def _beneath(H, t, h):
    """The surface that lies everywhere at the distance t (a value for every point of H) beneath the height map H: ridges come
    out sharper and lower than above, and creases as smooth valleys."""
    n = int(np.ceil(float(t.max()) / h)); P = np.pad(H, n, mode='edge'); T = np.pad(t, n, mode='edge') ** 2; out = np.full(H.shape, np.inf)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            d2 = (i * i + j * j) * h * h
            if d2 > float(t.max()) ** 2:
                continue
            a = slice(n + i, n + i + H.shape[0]), slice(n + j, n + j + H.shape[1]); r2 = T[a] - d2
            out = np.where(r2 > 0, np.minimum(out, P[a] - np.sqrt(np.maximum(r2, 0.0))), out)
    return out


class _Dentin:
    def __init__(self, table):
        self.t = table

    def on_grid(self, xs, ys):
        T = self.t; h = float(xs[1] - xs[0]); x, y = T._plan(xs, ys)
        N = np.stack(T._mounds(x, y, h)); M = np.sort(N, axis=0)[::-1]; H = 0.5 * (M[0] + M[1] + np.sqrt((M[0] - M[1]) ** 2 + T.bottom ** 2))
        pair = lambda v, other: v if isinstance(v, (tuple, list)) else (v, other)
        groove, incline = pair(T.even, T.even)
        share = np.exp((N - M[0]) / 0.15)                                          # each point belongs to the cusp that carries it
        own = [pair(c['thick'], incline)[1] for c in T.cusps]
        incline = np.tensordot(np.array(own, float), share, 1) / share.sum(axis=0)
        near = np.exp(-(M[0] - M[1]) / 0.45)                                       # 1 in a groove, falling over the lower half millimetre of the inclines
        for bx, by, r, part in T.bridges:                                          # but not where a ridge carries on from cusp to cusp
            near = near * (1.0 - (1.0 - part) * np.exp(-((x - bx) ** 2 + (y - by) ** 2) / (r * r)))
        t = incline + (groove - incline) * near
        for px, py, k, r in T.spots:
            t = t + (k - t) * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * r))
        for c in T.cusps:
            k = pair(c['thick'] if c['thick'] is not None else T.thick, None)[0]
            t = t + (k - t) * np.exp(-((x - c['tip'][0]) ** 2 + (y - c['tip'][1]) ** 2) / T.reach ** 2)
        D = gaussian_filter(_beneath(H, t, h), T.soft_in / h, mode='nearest')
        u, v = np.zeros_like(D), np.zeros_like(D)                                  # the horns stand a little inside the cusp tips
        for c in T.cusps:
            a, b = c['tuck']; e = np.exp(-((x - c['tip'][0] - a) ** 2 + (y - c['tip'][1] - b) ** 2) / 1.7 ** 2)
            u, v = u + a * e, v + b * e
        if u.any() or v.any():
            i, j = np.meshgrid(np.arange(D.shape[0], dtype=float), np.arange(D.shape[1], dtype=float), indexing='ij')
            D = map_coordinates(D, (i - u / h, j - v / h), order=1, mode='nearest', prefilter=False)
        for c in T.cusps:
            if c['peak']:
                r = np.sqrt((x - c['tip'][0] - c['tuck'][0]) ** 2 + (y - c['tip'][1] - c['tuck'][1]) ** 2 + 0.15 ** 2) - 0.15
                D = D + c['peak'] * np.exp(-r / 0.55)
        for px, py, depth, r in T.dips:
            D = D - depth * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * r))
        return D

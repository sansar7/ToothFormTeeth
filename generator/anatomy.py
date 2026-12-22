"""Assembles a tooth from its parts: crown walls and occlusal sheet, enamel thickness, roots, pulp."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import RectBivariateSpline, interp1d
from scipy.ndimage import gaussian_filter1d, map_coordinates
import geom as G
import surface as S

F32 = np.float32
WORKERS = 8


class Tooth:
    """The parts of one tooth. Everything is optional except `body`.

    body     Loft: the crown's walls and, below the cervical line, the root trunk (or the whole of a single root)
    cej      function of direction: height of the cervical line
    flare    (swelling of the enamel just above the cervical line, mm, function of direction; its height scale, mm)
    top      Sheet over (x, y): occlusal table or incisal edge;  rim: width of the rounding where it meets the walls
    back     Sheet over (x, z): the lingual surface of a front tooth (y above it is inside);  back_rim: rounding
    wall     enamel thickness of the walls, normal to them: function (theta, height above the cervical line, z);  plan=False
             takes it along the radius instead
    dentin   Loft: the dentin's own outline in the crown, for a design that draws it; `wall` is then the share (0 to 1) of the
             enamel between the two outlines that is reached at each height above the cervical line
    cap      enamel thickness over the top sheet, normal to it: function (x, y)
    roots    Lofts, joined with roundings `fork` (function of z); they divide the body between the heights `morph`. Below the
             cervical line the body is the silhouette of the whole root complex: draw the roots a little wider than it
             in the trunk, so that the trunk's outline stays the body's, and let them taper inside it further down
    pulp     see Pulp. Wherever it would come closer than `film` to the outside it stops, so a canal drawn through the
             root's surface ends just under it
    foramina points (x, y, z) on the root's surface where canals open: each gets a small dimple of radius `mouth`
    echo     how far a canal's outline takes up the uneven part of the root's outline around it (0 to 1): it draws in beside a
             groove, widens where the root is wider and turns with it, while its widths stay as drawn
    ease     the dentin runs through the cervical line without a corner: where the enamel's wedge would turn it inwards there,
             the turn is spread over about twice this height, mm (0 leaves the corner)
    wedge    the enamel is at least this thick for each millimetre above the cervical line, up to 0.45 mm (mm per mm)
    skin     irregularity of the outer surface over (theta, z), as Ripple gives it
    lines    GrowthLines on the enamel of the walls
    """

    def __init__(self, **k):
        self.flare, self.roots, self.pulp, self.back, self.top, self.dentin = None, [], None, None, None, None
        self.rim, self.back_rim, self.fork, self.morph = 0.9, 0.6, 1.0, (-0.6, -3.0)
        self.rim_in, self.back_rim_in = 0.45, 0.45
        self.skin = None                                                          # irregularity of the outer surface (theta, z)
        self.landmarks, self.targets, self.section = {}, {}, None                 # for measuring and drawing it: see measure.py
        self.trim, self.foramina, self.film, self.mouth = None, (), 0.11, 0.20
        self.plan, self.lines, self.step = False, None, 0.1
        self.echo = 1.0
        self.ease = 0.45
        self.wedge = 0.22
        self.__dict__.update(k)
        self.fork = G.as_curve(self.fork)

    # ---------------------------------------------------------------- tables of the walls
    def cej_height(self, p):
        """Height of points above the cervical line."""
        p = np.asarray(p, float)
        cx, cy = self.body.centre(p[:, 2])
        return p[:, 2] - self.cej(np.arctan2(p[:, 1] - cy, p[:, 0] - cx))

    def walls(self, zs):
        z = np.asarray(zs, float)[:, None]
        t = G.THETA[None, :]
        base = self.body.radii(zs)
        inner = self.body.radii(zs, plain=True)
        hc = z - self.cej(t)
        up = np.maximum(hc, 0.0)
        if self.flare is not None:
            b, s = self.flare
            sw = b(t) * (1.0 - np.exp(-up / s))
            base, inner = base + sw, inner + sw
        if self.dentin is not None:
            thick = self.wall(t, up, z) * np.maximum(self.body.radii(zs, plain=True) - self.dentin.radii(zs), 0.0)
        else:
            lean = np.gradient(inner, zs, axis=0) + self._drift(zs)
            turn = G.turning(inner) / np.maximum(inner, 0.3) if self.plan else 0.0
            thick = self.wall(t, up, z) * np.sqrt(1.0 + np.minimum(lean ** 2, 4.0) + np.minimum(turn ** 2, 1.0))
        thick = np.where(hc > 0, thick, 0.0)
        core = np.where(hc > 0, np.maximum(inner - thick, 0.05), base)
        if self.ease:
            core = np.where(hc > 0, np.minimum(core + self._turn(core, base, hc, zs) * up * np.exp(-up / self.ease), inner), core)
        if self.skin is not None:
            base = base + self.skin(t, z)
            core = np.where(hc > 0, core, base)
        if self.lines is not None:
            base = base + np.where(hc > 0, self.lines(t, hc, z, self.step), 0.0)
        return base, core, hc

    @staticmethod
    def _turn(core, base, hc, zs):
        """How sharply the dentin's wall would turn inwards at the cervical line (mm per mm, for each direction)."""
        a, b = np.gradient(core, zs, axis=0), np.gradient(base, zs, axis=0)
        k = np.array([np.interp(-0.15, hc[:, i], b[:, i]) - np.interp(0.25, hc[:, i], a[:, i]) for i in range(hc.shape[1])])
        return gaussian_filter1d(np.clip(k, 0.0, 0.5), 6, mode='wrap')[None, :]

    def _drift(self, zs):
        """How fast the body's centre moves outwards with height, in each direction (mm per mm)."""
        cx, cy = self.body.centre(np.asarray(zs, float))
        return np.gradient(cx, zs)[:, None] * G.COS[None] + np.gradient(cy, zs)[:, None] * G.SIN[None]

    def bind(self, R, zs):
        cx, cy = self.body.centre(np.asarray(zs, float))
        lean = np.gradient(R, zs, axis=0) + self._drift(zs)
        w = 1.0 / np.sqrt(1.0 + lean ** 2 + (G.turning(R) / np.maximum(R, 0.2)) ** 2)
        return dict(zs=zs, R=R, q=self.body.closing(np.asarray(zs, float)), w=w, cx=cx, cy=cy, closed=self.body.tip is not None or self.body.cap is not None)

    # ---------------------------------------------------------------- fields over a grid
    def fields(self, g):
        zs, X, Y = g.zs, g.xs[:, None], g.ys[None, :]
        self.step = float(zs[1] - zs[0])
        ro, rc, _ = self.walls(zs)
        To, Tc = self.bind(ro, zs), self.bind(rc, zs)
        if self.top is not None:
            H = self.top.on_grid(g.xs, g.ys)
            wH = G.sheet_slope(H, g.xs, g.ys)
            Hs = self.top.under if getattr(self.top, 'under', None) is not None else None
            if Hs is not None:
                Hd = Hs.on_grid(g.xs, g.ys)
            else:
                Hd = _offset_down(self.top, g, self.cap)
            wD = G.sheet_slope(Hd, g.xs, g.ys)
        if self.back is not None:
            L = self.back.on_grid(g.xs, g.zs); wL = G.sheet_slope(L, g.xs, g.zs)
            Ld = self.back.under.on_grid(g.xs, g.zs); wLd = G.sheet_slope(Ld, g.xs, g.zs)
        RT = [r.bind(zs) for r in self.roots]
        if self.skin is not None:
            for i, T in enumerate(RT):
                T['R'] = T['R'] + 1.5 * self.skin(G.THETA[None, :] + 1.7 * i, np.asarray(zs)[:, None])
        k_f = self.fork(zs)
        wr = 1.0 - G.smoothstep(zs, self.morph[1], self.morph[0]) if self.roots else np.zeros(len(zs))
        PT = self.pulp.bind(g) if self.pulp is not None else None
        low = float(np.min(self.cej(G.THETA)))
        outer = np.empty(g.shape, F32); core = np.empty(g.shape, F32); pulp = np.empty(g.shape, F32) if PT else None

        def one(k):
            z = zs[k]
            pol = G.polar(X, Y, To['cx'][k], To['cy'][k])
            a, b = G.loft_slice(To, k, X, Y, pol), G.loft_slice(Tc, k, X, Y, pol)
            if self.top is not None:
                a = G.smax(a, (z - H) * wH, self.rim); b = G.smax(b, (z - Hd) * wD, self.rim_in)
            if self.back is not None:
                a = G.smax(a, (L[:, k][:, None] - Y) * wL[:, k][:, None], self.back_rim)
                b = G.smax(b, (Ld[:, k][:, None] - Y) * wLd[:, k][:, None], self.back_rim_in)
            if self.trim is not None:
                a, b = self.trim(X, Y, z, a, b)
            if wr[k] > 0:
                u = None
                for T in RT:
                    r = G.loft_slice(T, k, X, Y)
                    u = r if u is None else G.smin(u, r, float(k_f[k]))
                u = G.smax(u, a - 0.03, 0.35)                                      # the roots stay within the body's outline, which is the tooth's silhouette
                a = G.lerp(a, u, wr[k]); b = G.lerp(b, u, wr[k])
            for px, py, pz in self.foramina:
                if abs(z - pz) < 4 * self.mouth:
                    a = G.smax(a, 0.8 * self.mouth - np.sqrt((X - px) ** 2 + (Y - py) ** 2 + (z - pz) ** 2), 0.5 * self.mouth); b = np.maximum(b, a)
            if self.wedge and z > low:                                             # the enamel's edge: thin, but nowhere without thickness
                up = z - self.cej(np.arctan2(Y - To['cy'][k], X - To['cx'][k]))
                b = np.maximum(b, a + self.wedge * np.clip(up, 0.0, 0.45))
            outer[:, :, k], core[:, :, k] = a, np.maximum(b, a)

        def inside(k):
            pulp[:, :, k] = G.smax(self.pulp.slice(PT, k, X, Y), core[:, :, k] + self.film, 0.10)           # a canal's end at its foramen, a little rounded
        with ThreadPoolExecutor(WORKERS) as ex:
            list(ex.map(one, range(len(zs))))
            if PT:
                if self.echo:
                    for T in self.pulp.long_spaces(PT):
                        _follow(T, core, g, self.echo)
                list(ex.map(inside, range(len(zs))))
        return dict(outer=outer, body=core, pulp=pulp)


def _follow(T, core, g, share, every=0.25, reach=4.6):
    """Lets a canal (the table T of its loft) take up the form of the root around it. At each level the wall of dentin is
    measured all round the canal, and four plain features of the root are read from it: how far it is turned, whether it is
    wider on one side (a teardrop), hollowed on one side (a kidney) or grooved on both (an hourglass). The canal's outline
    takes each up by `share` of its size, less in a narrow or nearly round canal and never by more than a third of the canal's
    radius there; its widths stay as drawn, and near the foramen, where canals are round, all of it dies away."""
    zs, h = g.zs, g.h
    ks = np.unique(np.round(np.arange(0, len(zs) - 1e-6, max(every / h, 1.0))).astype(int)); ks = ks[ks < len(zs)]
    s = np.arange(0.0, reach, 0.06)[:, None]
    C, S1 = G.COS[None, :-1:8], G.SIN[None, :-1:8]                                   # every two degrees is enough
    K, on, long = np.zeros((len(ks), 4)), np.zeros(len(ks), bool), np.zeros(len(ks))
    for i, k in enumerate(ks):
        cx, cy, R = T['cx'][k], T['cy'][k], T['R'][k][:-1:8]
        F = core[:, :, k]
        at = lambda x, y: map_coordinates(F, [(x - g.xs[0]) / h, (y - g.ys[0]) / h], order=1, mode='nearest')
        if T['q'][k] <= 0 or at(np.array([cx]), np.array([cy]))[0] > -0.25:
            continue
        f = at(cx + s * C, cy + s * S1)
        j = np.argmax(f >= 0, axis=0); j = np.where((f >= 0).any(axis=0), np.maximum(j, 1), len(s) - 1)
        c = np.arange(f.shape[1]); f0, f1 = f[j - 1, c], f[j, c]
        out = s[j - 1, 0] + 0.06 * np.clip(-f0 / np.maximum(f1 - f0, 1e-6), 0.0, 1.0)
        A, B = np.abs(R * C[0]).max(), np.abs(R * S1[0]).max()
        phi = np.arctan2(R * S1[0] / B, R * C[0] / A)
        long[i] = np.clip((B - A) / (0.12 * np.sqrt(A * B)), -1.0, 1.0)              # which way it is longer, and whether clearly so
        psi = phi if long[i] >= 0 else phi - np.pi / 2                               # from the middle of a long side
        wall = out - R; wall = wall - np.median(wall); most = np.where(wall < 0, 0.6, 0.3); wall = most * np.tanh(wall / most)      # a near wall counts more than a far one
        w = np.abs(np.gradient(np.unwrap(phi)))
        M = np.stack([np.ones_like(psi)] + [q(m * psi) for m in (1, 2, 3, 4) for q in (np.cos, np.sin)], 1)
        fit = np.linalg.solve((M * w[:, None]).T @ M, (M * w[:, None]).T @ wall)
        r = np.sqrt(A * B)
        K[i], on[i] = np.array([fit[4], fit[6], fit[5], min(fit[7], 0.0)]) * r / (r + 0.6), True
    if on.sum() < 3:
        return
    first, last = np.flatnonzero(on)[[0, -1]]
    K[:first], K[last + 1:], long[:first], long[last + 1:] = K[first], K[last], long[first], long[last]
    step = h * np.median(np.diff(ks)); K, long = (gaussian_filter1d(a, 0.5 / step, axis=0, mode='nearest') for a in (K, long))
    K, long = (interp1d(zs[ks], a, axis=0, bounds_error=False, fill_value=(a[0], a[-1]))(zs) for a in (K, long))
    K = K * (share * G.smoothstep(np.abs(long), 0.0, 1.0) * G.smoothstep(zs, zs[ks[first]] + 0.8, zs[ks[first]] + 3.0))[:, None]
    R = T['R']; x, y = R * G.COS[None], R * G.SIN[None]
    A, B = np.abs(x).max(axis=1, keepdims=True), np.abs(y).max(axis=1, keepdims=True)
    drawn = [(a.min(axis=1, keepdims=True), a.max(axis=1, keepdims=True)) for a in (x, y)]
    psi = np.arctan2(y / B, x / A) - np.where(long < 0, np.pi / 2, 0.0)[:, None]
    turn, drop, kidney, waist = (K[:, i:i + 1] for i in range(4))
    c, t = np.cos(psi), np.sin(psi)
    d = 2 * turn * t * c + 4 * drop * t * c * c + 2 * kidney * c ** 3 + 2.4 * waist * c ** 4
    q = R + 0.33 * R * np.tanh(d / (0.33 * R))
    x, y = q * G.COS[None], q * G.SIN[None]
    x, y = (lo + (a - a.min(axis=1, keepdims=True)) * (hi - lo) / np.maximum(np.ptp(a, axis=1, keepdims=True), 1e-9) for a, (lo, hi) in zip((x, y), drawn))      # the widths as drawn
    a, r = np.arctan2(y, x), np.hypot(x, y)
    for k in np.flatnonzero(np.abs(d).max(axis=1) > 1e-4):
        o = np.argsort(a[k, :-1]); q[k] = np.interp(G.THETA, a[k, :-1][o], r[k, :-1][o], period=2 * np.pi)
    T['R'] = R = q
    lean = np.gradient(R, zs, axis=0) + np.gradient(T['cx'], zs)[:, None] * G.COS[None] + np.gradient(T['cy'], zs)[:, None] * G.SIN[None]
    T['w'] = 1.0 / np.sqrt(1.0 + lean ** 2 + (G.turning(R) / np.maximum(R, 0.15)) ** 2)


def _offset_down(top, g, cap):
    """The dentin under an occlusal sheet: the smooth sheet lowered by the enamel's thickness across it."""
    x, y = g.xs, g.ys
    H = top.on_grid(x, y) if not hasattr(top, 'dentin') else top.dentin(x, y)
    w = G.sheet_slope(H, x, y)
    return H - cap(x[:, None], y[None, :]) / np.maximum(w, 0.45)


class Pulp:
    """Chamber, horns and canals.

    chamber  Loft, or None;  roof, floor: Sheets over (x, y) that close it (roof minus floor is its height)
    canals   list of (Loft, rounding where it leaves the chamber or the canal before it)
    """

    def __init__(self, chamber=None, roof=None, floor=None, canals=(), k=0.35, edge=(0.6, 0.6), within=None):
        self.chamber, self.roof, self.floor, self.canals, self.k, self.edge = chamber, roof, floor, list(canals), k, edge
        self.within = within

    def bind(self, g):
        T = dict(c=self.chamber.bind(g.zs) if self.chamber is not None else None, canals=[(c.bind(g.zs), k) for c, k in self.canals])
        for name in ('roof', 'floor'):
            s = getattr(self, name)
            if s is not None:
                H = s.on_grid(g.xs, g.ys); T[name] = (H, G.sheet_slope(H, g.xs, g.ys))
        T['zs'] = g.zs
        return T

    def long_spaces(self, T):
        """The tables of the canals and, where one space runs from the horns to the foramen, of that."""
        return [c for c, _ in T['canals']] + ([T['c']] if T['c'] is not None and 'floor' not in T else [])

    def slice(self, T, k, X, Y):
        z = T['zs'][k]; f = None
        if T['c'] is not None:
            f = G.loft_slice(T['c'], k, X, Y)
            if 'roof' in T:
                f = G.smax(f, (z - T['roof'][0]) * T['roof'][1], self.edge[0])
            if 'floor' in T:
                f = G.smax(f, (T['floor'][0] - z) * T['floor'][1], self.edge[1])
        for C, r in T['canals']:
            c = G.loft_slice(C, k, X, Y)
            f = c if f is None else G.smin(f, c, r)
        return f


# ------------------------------------------------------------------------------------------------ surfaces
def surfaces(tooth, h, pulp=True, relax=4, grid=None, gap=0.6):
    """The four interfaces of the tooth (see multimesh.py) as {name: dict(v, n, f, gid)}, with the fields and the grid
    they come from. The enamel surface, the root surface and the junction are cut along the cervical line and
    zipped to one shared polyline, so they meet there without a gap, a step or a ragged edge."""
    g = grid or G.Grid(tooth.lo, tooth.hi, h)
    F = tooth.fields(g)
    fo, fc = S.Sampled(F['outer'], g.lo, h), S.Sampled(F['body'], g.lo, h)
    v, t = S.extract(F['outer'], g.lo, h); v, t = S.largest(v, t); v = S.relax(v, t, fo, relax)
    eps = gap * h
    ve, te, edge, _ = S.cut(v, t, fo, tooth.cej_height, eps, h)
    line = S.cut(v, t, fo, tooth.cej_height, 0.0, h)[3](ve[edge], 8)               # the cervical line, one point under each vertex of the enamel's edge
    axis = [float(c) for c in tooth.body.centre(np.array(0.5))]
    vr, tr, er, _ = S.cut(v, t, fo, lambda p: -tooth.cej_height(p), eps, h)
    vc, tc = S.extract(F['body'], g.lo, h); vc, tc = S.largest(vc, tc); vc = S.relax(vc, tc, fc, relax)
    vj, tj, ej, _ = S.cut(vc, tc, fc, tooth.cej_height, eps, h)
    m = len(line)
    out, next_id = {}, m
    for name, vv, tt, ee, field in (('enamel_surface', ve, te, edge, fo), ('root_surface', vr, tr, er, fo), ('dej', vj, tj, ej, fc)):
        V = np.concatenate([line, vv])
        T = np.concatenate([tt + m, S.zip_loops(V, ee + m, np.arange(m), axis)])
        N = S.normals(V, field, t=T)
        N = _edge_normals(V, N, m, h)
        V, T, N, ids = S.compact(V, T, N, np.concatenate([np.arange(m), next_id + np.arange(len(vv))]))
        next_id += len(vv)
        out[name] = dict(v=V, n=N, f=T.astype(np.int64), gid=ids)
    if pulp and F['pulp'] is not None:
        fp = S.Sampled(F['pulp'], g.lo, h)
        vp, tp = S.extract(F['pulp'], g.lo, h); vp, tp = S.largest(vp, tp); vp = S.relax(vp, tp, fp, relax)
        out['pulp_wall'] = dict(v=vp, n=S.normals(vp, fp, t=tp), f=tp.astype(np.int64), gid=next_id + np.arange(len(vp)))
    return out, F, g


def _edge_normals(V, N, m, h):
    """The directions `N` of a surface whose first `m` vertices are its cervical edge. The sampled field rounds the corner
    between two surfaces over about a step of the grid, so the directions found there belong to neither of them. Near the
    edge a surface therefore takes the direction it has a little further in: enamel and root meet at a clean line."""
    d = cKDTree(V[:m]).query(V)[0]; near, far = 1.5 * h, 3.5 * h
    close, ring = np.nonzero(d < near)[0], np.nonzero((d >= near) & (d < far))[0]
    q, i = cKDTree(V[ring]).query(V[close], k=24)
    w = np.exp(-(q / (1.6 * h)) ** 2) + 1e-9
    inner = (w[..., None] * N[ring][i]).sum(1); inner /= np.sqrt((inner * inner).sum(1))[:, None]
    s = np.clip((near - d[close]) / (0.5 * near), 0.0, 1.0); s = (s * s * (3.0 - 2.0 * s))[:, None]
    n = N[close]; n[d[close] < 1e-9] = inner[d[close] < 1e-9]
    n = n * (1.0 - s) + inner * s; N = N.copy(); N[close] = n / np.sqrt((n * n).sum(1))[:, None]
    return N

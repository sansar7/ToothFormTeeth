"""Geometry kernel of the designed teeth (third generation).

A tooth is described by a few smooth, implicit surfaces and by nothing that was scanned, traced or fitted:

* polar lofts, closed outlines around an axis that change along it (crown walls, roots, chamber, canals);
* sheets, height fields drawn through feature curves (occlusal tables, lingual surfaces, incisal edges, roofs
  and floors of the pulp chamber). A ridge is a curve the sheet passes over smoothly; a groove is a curve it
  is creased along, with full, convex lobes on both sides, which is how enamel that grew outwards from the
  dentin meets in a natural groove.

Everything is in millimetres in the design frame: x mesial, y facial, z occlusal, z = 0 at the facial
cervical line. A field is negative inside, and close to a distance near its zero surface.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

THETA = np.linspace(-np.pi, np.pi, 1441)          # samples of every polar outline (0.25 degrees); both ends are the same direction
COS, SIN = np.cos(THETA), np.sin(THETA)


# ------------------------------------------------------------------------------------------------ curves
def curve(points, soft=0.35):
    """Smooth function through (z, value) points: monotone between them, then softened over `soft` mm so that
    reflections run across the control points without a seam."""
    p = sorted((float(a), float(b)) for a, b in points)
    z, v = np.array([q[0] for q in p]), np.array([q[1] for q in p])
    if len(p) == 1:
        return lambda q: np.full_like(np.asarray(q, float), v[0])
    base = PchipInterpolator(z, v)
    d0, d1 = float(base(z[0], 1)), float(base(z[-1], 1))
    step, pad = 0.02, 4.0 * max(soft, 0.02) + 0.1
    g = np.arange(z[0] - pad, z[-1] + pad + step, step)
    y = np.where(g < z[0], v[0] + d0 * (g - z[0]), np.where(g > z[-1], v[-1] + d1 * (g - z[-1]), base(np.clip(g, z[0], z[-1]))))
    if soft > 0:
        y = gaussian_filter1d(y, soft / step, mode='nearest')
    s0, s1 = (y[1] - y[0]) / step, (y[-1] - y[-2]) / step

    def f(q):
        q = np.asarray(q, float)
        out = np.interp(q, g, y)
        return np.where(q < g[0], y[0] + s0 * (q - g[0]), np.where(q > g[-1], y[-1] + s1 * (q - g[-1]), out))
    return f


def as_curve(v, soft=0.35):
    """Accept a number, a list of (z, value) points or a function."""
    if callable(v):
        return v
    if np.isscalar(v):
        return lambda q: np.full_like(np.asarray(q, float), float(v))
    return curve(v, soft)


def held(v, soft=0.35):
    """The same, but a list of points keeps its end values beyond its ends (features of a wall)."""
    if callable(v) or np.isscalar(v):
        return as_curve(v, soft)
    v = sorted(v)
    (a, fa), (b, fb) = v[0], v[-1]
    return curve([(a - 2.0, fa), (a - 1.0, fa)] + list(v) + [(b + 1.0, fb), (b + 2.0, fb)], soft)       # flat beyond the ends, without a kink


def around(points, power=1.0):
    """Smooth periodic function of direction through (degrees, value) points: 0 mesial, 90 facial, 180 distal,
    -90 lingual. Monotone between points."""
    p = sorted(((a + 180.0) % 360.0 - 180.0, float(b)) for a, b in points)
    a = np.array([q[0] for q in p]); v = np.array([q[1] for q in p])
    A = np.concatenate([a - 360.0, a, a + 360.0]); W = np.concatenate([v, v, v])
    f = PchipInterpolator(np.radians(A), W)
    t = np.linspace(-np.pi, np.pi, 2881)
    y = gaussian_filter1d(f(t[:-1]), 10, mode='wrap')           # 1.25 degrees: takes the seam out of the second derivative
    y = np.append(y, y[0])
    return lambda q: np.interp((np.asarray(q, float) + np.pi) % (2 * np.pi) - np.pi, t, y)


def turning(R):
    """Change of a radius with direction (per radian) for rows of radii over THETA, whose first and last columns are one direction."""
    q = np.concatenate([R[:, -2:-1], R, R[:, 1:2]], axis=1)
    return (q[:, 2:] - q[:, :-2]) / (2.0 * (THETA[1] - THETA[0]))


def smoothstep(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * t * (t * (6.0 * t - 15.0) + 10.0)


def gauss(x, c, s):
    return np.exp(-((x - c) / s) ** 2)


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


# ------------------------------------------------------------------------------------------------ smooth set operations
def smax(a, b, k):
    """Maximum (intersection) whose edge is rounded over a width k (C2)."""
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * h * (k / 6.0)


def smin(a, b, k):
    return -smax(-a, -b, k)


def lerp(a, b, w):
    return a + (b - a) * w


# ------------------------------------------------------------------------------------------------ natural irregularity
class Ripple:
    """Low, smooth irregularity over (direction, height): a sum of a few waves, periodic around the tooth."""

    def __init__(self, seed, amplitude, around=(1, 6), along=(0.15, 0.9), count=26):
        r = np.random.default_rng(seed)
        self.m = r.integers(around[0], around[1] + 1, count)
        self.q = r.uniform(along[0], along[1], count) * r.choice([-1, 1], count)
        self.p = r.uniform(0, 2 * np.pi, count)
        w = r.uniform(0.5, 1.0, count)
        self.a = amplitude * w / np.sqrt(0.5 * np.sum(w * w))

    def __call__(self, theta, z):
        out = np.zeros(np.broadcast(theta, z).shape)
        for m, q, p, a in zip(self.m, self.q, self.p, self.a):
            out += a * np.cos(m * theta + 2 * np.pi * q * z + p)
        return out


class Ripple2D:
    """The same over a plane; wavelengths in mm."""

    def __init__(self, seed, amplitude, wavelength=(0.8, 3.0), count=30):
        r = np.random.default_rng(seed)
        k = 2 * np.pi / np.exp(r.uniform(np.log(wavelength[0]), np.log(wavelength[1]), count))
        a = r.uniform(0, 2 * np.pi, count)
        self.kx, self.ky = k * np.cos(a), k * np.sin(a)
        self.p = r.uniform(0, 2 * np.pi, count)
        w = r.uniform(0.5, 1.0, count) / k
        self.a = amplitude * w / np.sqrt(0.5 * np.sum(w * w))

    def __call__(self, x, y):
        out = np.zeros(np.broadcast(x, y).shape)
        for kx, ky, p, a in zip(self.kx, self.ky, self.p, self.a):
            out += a * np.cos(kx * x + ky * y + p)
        return out


class GrowthLines:
    """Perikymata: shallow grooves that run round the crown, closest together and parallel to the cervical line beside
    it, flattening, widening out and fading higher up, as on the enamel of young teeth.
    depth in mm; spacing (at the cervical line, its increase per mm above it); fade: heights above the line between which
    they die away. A grid too coarse to hold them leaves them out."""

    def __init__(self, seed, depth=0.0025, spacing=(0.18, 0.018), fade=(3.0, 7.5), side=0.55):
        r = np.random.default_rng(seed)
        self.depth, self.spacing, self.fade, self.side = depth, spacing, fade, side
        self.p, self.q, self.m = r.uniform(0, 2 * np.pi, 8), r.uniform(0.07, 0.43, 8), r.integers(0, 4, 8)

    def __call__(self, t, up, z, step):
        cej = z - up
        s = np.maximum(z - cej * np.exp(-np.maximum(up, 0.0) / 3.0), 0.0) + 0.02 * np.cos(2 * t + self.p[0]) + 0.012 * np.cos(5 * t + self.p[1])
        p0, b = self.spacing
        turn = np.log1p(np.maximum(b * s / p0, 0.0)) / b                          # grooves counted from the cervical line
        own = sum(np.cos(2 * np.pi * q * turn + m * t + p) for q, m, p in zip(self.q, self.m, self.p)) / 4.0     # each groove a little deeper or shallower
        a = self.depth * np.clip(0.75 + 0.45 * own, 0.15, 1.4) * smoothstep(up, 0.10, 0.45) * (1.0 - smoothstep(up, *self.fade))
        a = a * (self.side + (1.0 - self.side) * np.maximum(np.sin(t), 0.0) ** 1.5) * smoothstep((p0 + b * s) / step, 2.6, 3.8)
        return -a * (0.5 + 0.5 * np.cos(2 * np.pi * turn)) ** 1.6


class Wander:
    """A line round the tooth, such as the cervical line, with a faint natural unevenness: `size` (mm, root mean square)
    over wavelengths of a quarter to an eighteenth of the way round."""

    def __init__(self, line, seed, size=0.02, turns=(4, 18)):
        r = np.random.default_rng(seed); k = np.arange(turns[0], turns[1] + 1)
        a = r.normal(size=len(k)) / k ** 1.4; a = a * size / np.sqrt(0.5 * np.sum(a * a)); p = r.uniform(0, 2 * np.pi, len(k))
        self.line, self.at = line, np.linspace(0.0, 2 * np.pi, 1441)
        self.off = sum(ai * np.cos(ki * self.at + pi) for ai, ki, pi in zip(a, k, p))

    def __call__(self, t):
        return self.line(t) + np.interp(np.mod(t, 2 * np.pi), self.at, self.off)


# ------------------------------------------------------------------------------------------------ polar lofts
class Loft:
    """Closed outlines around an axis. At height z the outline is a four-part superellipse with its own reach
    mesially, distally, facially and lingually (absolute positions) and its own corner fullness in each
    quadrant, plus any features (grooves, depressions, lobes) given as changes of radius.

    extents: mesial, distal, facial, lingual, each a number, points or function of z.
    n:       corner exponents: mesiofacial, distofacial, distolingual, mesiolingual (2 is an ellipse).
    tip:     (z_end, length): closes the lower end in a rounded cone of that length.
    cap:     (z_end, length): closes the upper end likewise.
    """

    def __init__(self, extents, n=2.4, centre=None, tip=None, cap=None, features=(), soft=0.35, shear=0.0, taper=(0.0, 0.0)):
        self.E = [as_curve(e, soft) for e in extents]
        n = n if isinstance(n, (tuple, list)) and len(n) == 4 and not _is_points(n) else (n,) * 4
        self.n = [as_curve(q, soft) for q in n]
        self.c = None if centre is None else (as_curve(centre[0], soft), as_curve(centre[1], soft))
        self.tip, self.cap, self.features = tip, cap, list(features)
        self.shear = as_curve(shear, soft)
        self.taper = (as_curve(taper[0], soft), as_curve(taper[1], soft))         # mesiodistal width against y, faciolingual width against x

    def centre(self, z):
        if self.c is not None:
            return self.c[0](z), self.c[1](z)
        return 0.5 * (self.E[0](z) + self.E[1](z)), 0.5 * (self.E[2](z) + self.E[3](z))

    def closing(self, z):
        """Square of the closing factor: 1 along the loft, 0 at its rounded ends, negative beyond them."""
        q = np.ones_like(z)
        for end, sign in ((self.tip, 1.0), (self.cap, -1.0)):
            if end is not None:
                z0, length = end[0], end[1]
                power = end[2] if len(end) > 2 else 2.0
                u = sign * (z - z0) / length                                   # 0 at the end, 1 where the rounding starts
                v = np.where(u >= 1, 1.0, 1.0 - np.abs(1.0 - np.minimum(u, 1.0)) ** power)
                v = np.where(u < 0, power * u, v)
                q = np.minimum(q, v)
        return q

    def radii(self, z, plain=False):
        """Radius of the outline for every height z (rows) and every direction of THETA (columns)."""
        z = np.atleast_1d(np.asarray(z, float))[:, None]
        cx, cy = self.centre(z)
        xm, xd, yf, yl = (e(z) for e in self.E)
        am, ad, bf, bl = (np.maximum(v, 0.02) for v in (xm - cx, cx - xd, yf - cy, cy - yl))
        sh = self.shear(z)
        ux, uy = COS[None, :] - sh * SIN[None, :], SIN[None, :]
        a = np.where(ux >= 0, am, ad)
        b = np.where(uy >= 0, bf, bl)
        q = [np.maximum(np.cos(THETA - np.radians(t)), 0.0)[None, :] ** 2 for t in (45, 135, -135, -45)]
        n = sum(w * f(z) for w, f in zip(q, self.n))
        R = (np.abs(ux / a) ** n + np.abs(uy / b) ** n) ** (-1.0 / n)
        tx, ty = self.taper[0](z), self.taper[1](z)
        if np.any(tx) or np.any(ty):                                             # narrower towards one side: solved for the radius in a few rounds
            across = lambda u, p, q: q + (p - q) * smoothstep(u, -0.4, 0.4)      # so that the outline does not bend where two quadrants meet
            sa, sb = across(ux, am, ad), across(uy, bf, bl)
            for _ in range(4):
                fx = 1.0 + tx * np.clip(R * uy / sb, -1.2, 1.2)
                fy = 1.0 + ty * np.clip(R * ux / sa, -1.2, 1.2)
                R = (np.abs(ux / (a * fx)) ** n + np.abs(uy / (b * fy)) ** n) ** (-1.0 / n)
        d = 0.0
        for f in self.features:
            f = getattr(f, 'inner', f) if plain else f
            d = d + f(THETA[None, :], z, R)
        return np.maximum(R + d, 0.03)

    def bind(self, zs, plain=False):
        """Tables for the given heights: radius, slope factor, axis."""
        zs = np.asarray(zs, float)
        R = self.radii(zs, plain)
        q = self.closing(zs)[:, None]
        e = 0.02
        Rz = (self.radii(zs + e, plain) - self.radii(zs - e, plain)) / (2 * e)
        Rt = turning(R)
        cx, cy = self.centre(zs)
        cxz = (self.centre(zs + e)[0] - self.centre(zs - e)[0]) / (2 * e)
        cyz = (self.centre(zs + e)[1] - self.centre(zs - e)[1]) / (2 * e)
        lean = Rz + cxz[:, None] * COS[None, :] + cyz[:, None] * SIN[None, :]
        w = 1.0 / np.sqrt(1.0 + lean ** 2 + (Rt / np.maximum(R, 0.15)) ** 2)
        return dict(zs=zs, R=R, q=q[:, 0], w=w, cx=cx, cy=cy, closed=self.tip is not None or self.cap is not None)


def _is_points(v):
    try:
        return all(len(q) == 2 and np.isscalar(q[0]) for q in v)
    except TypeError:
        return False


def polar(X, Y, cx, cy):
    """Direction and distance of every point of a slice from the axis, and the place of each in the THETA table."""
    dx, dy = X - cx, Y - cy
    rho = np.hypot(dx, dy)
    t = (np.arctan2(dy, dx) + np.pi) * ((len(THETA) - 1) / (2 * np.pi))
    i = np.minimum(t.astype(np.int32), len(THETA) - 2)
    return rho, i, t - i


def look(row, i, f):
    return row[i] + (row[i + 1] - row[i]) * f


def loft_slice(T, k, X, Y, pol=None):
    """Field of a bound loft over the slice at its k-th height."""
    rho, i, f = polar(X, Y, T['cx'][k], T['cy'][k]) if pol is None else pol
    R = look(T['R'][k], i, f)
    w = look(T['w'][k], i, f)
    q = T['q'][k]
    if not T['closed'] or q >= 1.0:
        return (rho - R) * w
    Q = R * R * q                                                               # near a rounded end the outline shrinks as an ellipsoid does
    return (rho * rho - Q) / np.maximum(rho + np.sqrt(max(q, 0.0)) * R, 0.35 * R + 0.05) * w


# ------------------------------------------------------------------------------------------------ features of a loft
def lobe(theta0, sigma, height):
    """Broad swelling (or, negative, hollow) around a direction in degrees; its height may vary along the loft."""
    t0, s, h = held(theta0), held(sigma), held(height)
    return lambda t, z, R: h(z) * np.exp(-(wrap(t - np.radians(t0(z))) / np.radians(s(z))) ** 2)


def spot(theta0, z0, radius, height, power=2.0, inner=0.0):
    """Rounded swelling (or hollow) at one place of the wall; radius in mm (a number, or around and along). The dentin
    under it follows by the share `inner`."""
    ra, rl = radius if isinstance(radius, (tuple, list)) else (radius, radius)
    f = lambda t, z, R: height * np.exp(-(((wrap(t - np.radians(theta0)) * R) / ra) ** 2 + ((z - z0) / rl) ** 2) ** (power / 2))
    f.inner = lambda t, z, R: inner * f(t, z, R)
    return f


def crease(path, depth, width, lobes=0.0):
    """Developmental groove down a wall: path of directions (degrees) against height, depth against height. The wall
    is creased along it and swells on both sides (`lobes` mm)."""
    p, d, w = held(path), held(depth, 0.2), held(width)

    def f(t, z, R):
        s = np.abs(wrap(t - np.radians(p(z)))) * R
        k = np.maximum(d(z), 0.0)
        g = -k * groove_profile(s, w(z))
        return g + lobes * k * np.exp(-((s - 2.6 * w(z)) / (1.6 * w(z))) ** 2) if lobes else g
    return f


def groove_profile(d, w):
    """1 at the bottom of a groove, 0 far from it: a crease with convex flanks that also spreads into a gentle valley.
    Its very bottom is rounded (about 0.04 mm), as an open fissure is."""
    d = np.sqrt(d * d + 0.04 ** 2) - 0.04
    return 0.55 * np.exp(-d / (0.55 * w)) + 0.45 * np.exp(-(d / (1.9 * w)) ** 1.5)


# ------------------------------------------------------------------------------------------------ sheets
def spline_path(ctrl, step=0.03):
    """Smooth curve through control points of any dimension, sampled every `step` mm of its plan length."""
    P = np.asarray(ctrl, float)
    if len(P) == 1:
        return P
    d = np.sqrt(((P[1:, :2] - P[:-1, :2]) ** 2).sum(1)) ** 0.5                    # centripetal: no loops between uneven points
    t = np.concatenate([[0], np.cumsum(np.maximum(d, 1e-6))])
    f = CubicSpline(t, P, bc_type='natural') if len(P) > 2 else (lambda q: P[0] + (P[1] - P[0]) * (np.asarray(q)[:, None] / t[-1]))
    fine = f(np.linspace(0, t[-1], 400))
    s = np.concatenate([[0], np.cumsum(np.sqrt((np.diff(fine[:, :2], axis=0) ** 2).sum(1)))])
    m = max(int(np.ceil(s[-1] / step)), 1) + 1
    q = np.linspace(0, s[-1], m)
    return np.stack([np.interp(q, s, fine[:, j]) for j in range(P.shape[1])], 1)


def path_distance(X, Y, path):
    """Distance of every point of a grid to a sampled path, and the position along it (0 to 1)."""
    pts = np.stack([np.broadcast_to(X, np.broadcast(X, Y).shape).ravel(), np.broadcast_to(Y, np.broadcast(X, Y).shape).ravel()], 1)
    P = path[:, :2]
    d, i = cKDTree(P).query(pts)
    par = i / max(len(P) - 1, 1)
    best = d
    for a, b in ((-1, 0), (0, 1)):                                                 # exact distance to the two segments that meet at the nearest sample
        i0, i1 = np.clip(i + a, 0, len(P) - 1), np.clip(i + b, 0, len(P) - 1)
        A, B = P[i0], P[i1]
        ab = B - A
        L = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((pts - A) * ab).sum(1) / L, 0, 1)
        e = np.sqrt(((pts - A - ab * t[:, None]) ** 2).sum(1))
        par = np.where(e < best, (i0 + t * (i1 - i0)) / max(len(P) - 1, 1), par)
        best = np.minimum(best, e)
    shape = np.broadcast(X, Y).shape
    return best.reshape(shape), par.reshape(shape)


def _tps(r2):
    return 0.5 * r2 * np.log(np.maximum(r2, 1e-18))


class Sheet:
    """Height field through feature curves. Heights are given where the anatomy is known (cusp tips, ridge
    crests, bottoms of grooves and fossae); between them the sheet bends as little as it can (thin-plate
    spline). Grooves add a crease of their own depth, compensated so that their bottoms keep the given height."""

    def __init__(self, stiffness=0.004):
        self.P, self.V, self.W = [], [], []
        self.G, self.B = [], []
        self.stiffness = stiffness
        self.extra = []

    def point(self, x, y, h, weight=1.0):
        self.P.append((x, y)); self.V.append(h); self.W.append(weight)

    def line(self, ctrl, weight=1.0, step=0.40):
        """Ridge crest or any curve of known height: control points (x, y, height)."""
        s = spline_path(ctrl, 0.02)
        L = 0.02 * (len(s) - 1)
        m = max(int(round(L / step)), 1) + 1
        for q in np.linspace(0, len(s) - 1, m).round().astype(int):
            self.point(*s[q], weight)

    def groove(self, ctrl, depth, width=0.30, fade=(0.0, 0.0), weight=1.0, step=0.40, fixed=True):
        """Groove along control points (x, y, height), or (x, y) where it only modulates the surface it crosses.
        depth: how much deeper the crease is than the smooth surface; fade: mm over which it dies out at each end."""
        s = spline_path(ctrl, 0.03)
        self.G.append((s[:, :2], depth if not np.isscalar(depth) else float(depth), width, fade))
        if fixed and s.shape[1] > 2:
            self.line(ctrl, weight, step)

    def pit(self, x, y, h, depth, width):
        self.G.append((np.array([[x, y]]), float(depth), width, (0.0, 0.0)))
        if h is not None:
            self.point(x, y, h, 1.0)

    def bump(self, ctrl, height, width):
        """Low rounded ridge laid over the sheet (accessory ridges): path (x, y), height and half-width; negative for a hollow."""
        self.B.append((spline_path(ctrl, 0.03)[:, :2], height, width)); return self

    def creases(self, X, Y):
        total = 0.0
        for s, depth, width, fade in self.G:
            d, par = path_distance(X, Y, s)
            L = 0.03 * max(len(s) - 1, 1)
            D = np.interp(par, np.linspace(0, 1, len(depth)), depth) if not np.isscalar(depth) else depth
            if fade[0] > 0:
                D = D * smoothstep(par * L, 0.0, fade[0])
            if fade[1] > 0:
                D = D * smoothstep((1 - par) * L, 0.0, fade[1])
            total = total + (D * groove_profile(d, width)) ** 3.5
        return total ** (1 / 3.5) if len(self.G) else np.zeros(np.broadcast(X, Y).shape)

    def bumps(self, X, Y):
        out = np.zeros(np.broadcast(X, Y).shape)
        for s, height, width in self.B:
            d, par = path_distance(X, Y, s)
            taper = smoothstep(par, 0.0, 0.25) * smoothstep(1 - par, 0.0, 0.25) if len(s) > 1 else 1.0
            out += height * taper * np.exp(-(d / width) ** 2)
        return out

    def solve(self):
        P, V, W = np.array(self.P, float), np.array(self.V, float), np.array(self.W, float)
        key = np.round(P / 0.12).astype(int)                                       # merge constraints that fall on one another
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = np.ravel(inv)
        w = np.bincount(inv, W)
        P = np.stack([np.bincount(inv, W * P[:, j]) / w for j in (0, 1)], 1)
        V = np.bincount(inv, W * V) / w
        t = V + self.creases(P[:, 0], P[:, 1])
        n = len(P)
        r2 = ((P[:, None] - P[None]) ** 2).sum(-1)
        A = np.zeros((n + 3, n + 3))
        A[:n, :n] = _tps(r2) + np.diag(self.stiffness * n / 100.0 / np.maximum(w, 1e-3))
        A[:n, n], A[:n, n + 1:], A[n, :n], A[n + 1:, :n] = 1, P, 1, P.T
        self.c = np.linalg.solve(A, np.concatenate([t, np.zeros(3)]))
        self.Q = P
        return self

    def smooth(self, X, Y):
        """The sheet without its creases."""
        shape = np.broadcast(X, Y).shape
        x = np.broadcast_to(X, shape).ravel(); y = np.broadcast_to(Y, shape).ravel()
        out = np.empty(len(x))
        n = len(self.Q)
        for a in range(0, len(x), 20000):
            q = slice(a, a + 20000)
            r2 = (x[q, None] - self.Q[None, :, 0]) ** 2 + (y[q, None] - self.Q[None, :, 1]) ** 2
            out[q] = _tps(r2) @ self.c[:n] + self.c[n] + self.c[n + 1] * x[q] + self.c[n + 2] * y[q]
        return out.reshape(shape)

    def on_grid(self, xs, ys, coarse=0.10):
        """Height over the grid xs by ys (the smooth part is drawn at `coarse` mm and interpolated)."""
        from scipy.interpolate import RectBivariateSpline
        cx = np.arange(xs[0] - coarse, xs[-1] + 2 * coarse, coarse); cy = np.arange(ys[0] - coarse, ys[-1] + 2 * coarse, coarse)
        s = RectBivariateSpline(cx, cy, self.smooth(cx[:, None], cy[None, :]), kx=3, ky=3, s=0)(xs, ys)
        H = s - self.creases(xs[:, None], ys[None, :]) + self.bumps(xs[:, None], ys[None, :])
        for f in self.extra:
            H = H + f(xs[:, None], ys[None, :])
        return H


def sheet_slope(H, xs, ys):
    """Factor that turns a vertical difference to the sheet into a distance."""
    gx, gy = np.gradient(H, xs, ys)
    return 1.0 / np.sqrt(1.0 + gx * gx + gy * gy)


# ------------------------------------------------------------------------------------------------ grid
class Grid:
    def __init__(self, lo, hi, h):
        self.h = float(h)
        self.lo = np.floor(np.asarray(lo, float) / h) * h
        self.shape = tuple(int(np.ceil((b - a) / h)) + 1 for a, b in zip(self.lo, hi))
        self.xs, self.ys, self.zs = (self.lo[i] + self.h * np.arange(self.shape[i]) for i in range(3))
        self.x, self.y, self.z = self.xs[:, None, None], self.ys[None, :, None], self.zs[None, None, :]

    def points(self, ijk):
        return self.lo + self.h * np.asarray(ijk, float)


# ------------------------------------------------------------------------------------------------ building blocks
def side(name, height, half_width, offset=0.0, power=2.0):
    """Swelling (or, negative, hollow) of one flat side of a loft: `height` mm along the side's normal, over
    `half_width` mm across it, `offset` mm from the middle. For the long hollows of flattened roots."""
    h, w, c = held(height), held(half_width), held(offset)
    lat, nor, sg = {'mesial': (SIN, COS, 1), 'distal': (SIN, COS, -1), 'facial': (COS, SIN, 1), 'lingual': (COS, SIN, -1)}[name]

    def f(t, z, R):
        n = np.clip(sg * nor, 0.0, 1.0)[None, :]
        u = (R * lat[None, :] - c(z)) / w(z)
        return h(z) * np.exp(-np.abs(u) ** power) * smoothstep(n, 0.05, 0.45) / np.maximum(n, 0.45)
    return f


def furrow(name, path, depth, width, lobes=0.0):
    """Developmental groove down one side of the crown: `path` gives its place across the side (mm) against height."""
    p, d, w = held(path), held(depth, 0.2), held(width)
    lat, nor, sg = {'mesial': (SIN, COS, 1), 'distal': (SIN, COS, -1), 'facial': (COS, SIN, 1), 'lingual': (COS, SIN, -1)}[name]

    def make(profile):
        def f(t, z, R):
            n = np.clip(sg * nor, 0.0, 1.0)[None, :]
            s = np.abs(R * lat[None, :] - p(z))
            return -np.maximum(d(z), 0.0) * profile(s, w(z)) * smoothstep(n, 0.1, 0.5) / np.maximum(n, 0.5)
        return f
    g = make(groove_profile)
    g.inner = make(lambda s, w: 0.55 * np.exp(-(s / (2.2 * w)) ** 2))               # the dentin only dips under it
    return g


def tube(path, md, fl, n=2.0, tip=None, cap=None, soft=0.45, features=()):
    """A canal: its middle (z, x, y) and its mesiodistal and faciolingual diameters (z, mm)."""
    cx = curve([(q[0], q[1]) for q in path], soft); cy = curve([(q[0], q[2]) for q in path], soft)
    a, b = as_curve(md, soft), as_curve(fl, soft)
    return Loft((lambda z: cx(z) + 0.5 * a(z), lambda z: cx(z) - 0.5 * a(z), lambda z: cy(z) + 0.5 * b(z), lambda z: cy(z) - 0.5 * b(z)),
                n, centre=(cx, cy), tip=tip, cap=cap, features=features)


def canal(path, foramen, md, fl, n=2.0, cap=None, soft=0.45, features=()):
    """A canal from the chamber to its foramen: `path` (z, x, y) down to a millimetre or two short of it, then through the
    foramen (x, y, z) and a little beyond, where Tooth.film ends it just under the root's surface."""
    p = sorted(path)
    fx, fy, fz = foramen
    z, x, y = p[0]
    k = 0.5 / max(z - fz, 0.3)
    return tube([(fz - 0.5, fx + k * (fx - x), fy + k * (fy - y)), (fz, fx, fy)] + p, md, fl, n, None, cap, soft, features)


class Plane:
    """A height field given by a formula of (x, y), with the formula of the dentin's own surface under it."""

    def __init__(self, f, under=None):
        self.f, self.under = f, (Plane(under) if under is not None else None)

    def on_grid(self, xs, ys):
        X, Y = np.meshgrid(np.asarray(xs, float), np.asarray(ys, float), indexing='ij')
        return self.f(X, Y)


def through(table, foramen, md, fl):
    """Rows (z, mesial, distal, facial, lingual) of a single canal, carried on through its foramen (x, y, z) and a little
    beyond, where Tooth.film ends it just under the root's surface; md, fl: diameters there."""
    r = sorted(table)
    fx, fy, fz = foramen
    x, y = 0.5 * (r[0][1] + r[0][2]), 0.5 * (r[0][3] + r[0][4])
    k = 0.5 / max(r[0][0] - fz, 0.3)
    at = lambda z, x, y: (z, x + 0.5 * md, x - 0.5 * md, y + 0.5 * fl, y - 0.5 * fl)
    return [at(fz - 0.5, fx + k * (fx - x), fy + k * (fy - y)), at(fz, fx, fy)] + r


def roof(base, horns, k=0.7):
    """Roof of a pulp chamber: a surface `base` (a height or a formula of x and y) out of which the horns rise as broad-based
    peaks: (x, y, height of the tip, steepness of its flanks[, rounding of its tip])."""
    b = base if callable(base) else (lambda x, y: np.full(np.broadcast(x, y).shape, float(base)))

    def f(x, y):
        H = b(x, y)
        for q in horns:
            e = q[4] if len(q) > 4 else 0.22
            H = smax(H, q[2] - q[3] * (np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + e * e) - e), k)
        return H
    return Plane(f)


def rows(table, **k):
    """A loft from rows (z, mesial, distal, facial, lingual): one line for each level of a root, a chamber or a canal."""
    return Loft([[(r[0], r[i]) for r in table] for i in (1, 2, 3, 4)], **k)


def tubercle(name, groove, x0, out, width=1.1, below=1.7, depth=0.10):
    """An accessory cuspule on one side of the crown (such as a cusp of Carabelli). `groove` sets it off from the cusp that
    carries it, as (place across the side, height) from end to end; just beneath, the cuspule swells to `out` mm at x0 across
    the side (half-width `width`), its free tip under the highest part of the groove, and runs out into the wall over `below` mm.
    On the dentin it is a lower, softer rise."""
    line = held(groove, 0.35)
    lat, nor, sg = {'mesial': (SIN, COS, 1), 'distal': (SIN, COS, -1), 'facial': (COS, SIN, 1), 'lingual': (COS, SIN, -1)}[name]

    def make(out, depth, rise, drop):
        def f(t, z, R):
            n = np.clip(sg * nor, 0.0, 1.0)[None, :]
            s = R * lat[None, :]; u = np.abs(s - x0) / width
            slope = (line(s + 0.05) - line(s - 0.05)) / 0.1
            d = (line(s) - drop - z) / np.sqrt(1.0 + slope ** 2)                      # distance beneath the groove
            e = np.maximum(d, 0.0)
            swell = out * np.exp(-u ** 2.2) * (1.0 - np.exp(-(e / rise) ** 1.5)) * np.exp(-(np.maximum(d - 1.2 * rise, 0.0) / below) ** 1.8)
            return (swell - depth * np.exp(-(u / 1.7) ** 4) * groove_profile(np.abs(d), 0.26)) * smoothstep(n, 0.1, 0.5) / np.maximum(n, 0.5)
        return f
    g = make(out, depth, 0.45, 0.0)
    g.inner = make(0.6 * out, 0.0, 0.9, 0.7)
    return g


def enamel(facial, lingual, mesial, distal, cej, rim=None, radius=4.5, soft=None):
    """Thickness of the enamel on a crown's walls, for Tooth.wall: (distance, thickness) points in mm for each of the four sides,
    from (0, 0) at the cervical line, held beyond the last; between the sides it changes smoothly around the tooth.
    cej: height of the cervical line (function of direction); where the line climbs (on a crown of this `radius`), the distance
    from it is less than the height above it. With `rim`, the height of the dentin's rim (function of direction), distances are
    shares of the way from the line to the rim, and run on past 1."""
    soft = (0.30 if rim is None else 0.05) if soft is None else soft

    def side(p):
        p = sorted(p); (a, fa), (b, fb) = p[:2]
        return held([(a - 0.5, fa - 0.5 * (fb - fa) / (b - a))] + p, soft)          # straight on below the line, so that softening keeps the wedge's slope
    F, L, M, D = side(facial), side(lingual), side(mesial), side(distal)
    climb = lambda t: (cej(t + 0.02) - cej(t - 0.02)) / (0.04 * radius)

    def f(t, up, z):
        c, s = np.cos(t), np.sin(t)
        q = 1.0 / np.sqrt(1.0 + climb(t) ** 2); w = up * (q + (1.0 - q) * smoothstep(up, 0.5, 4.0))
        if rim is not None:
            w = w / np.maximum(rim(t) - cej(t), 1.0)
        return np.maximum(np.where(c > 0, M(w), D(w)) * c * c + np.where(s > 0, F(w), L(w)) * s * s, 0.0)
    return f


def on_wall(loft, theta, z):
    """The point (x, y, z) of a loft's surface in a direction (degrees) at height z, its rounded ends included."""
    q = float(np.sqrt(max(float(loft.closing(np.array([float(z)]))[0]), 0.0)))
    R = float(np.interp(np.radians(theta), THETA, loft.radii(np.array([float(z)]))[0])) * q
    cx, cy = (float(np.ravel(c)[0]) for c in loft.centre(np.array([float(z)])))
    return cx + R * np.cos(np.radians(theta)), cy + R * np.sin(np.radians(theta)), float(z)

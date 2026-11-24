"""Procedural tooth designer: shared machinery.

A tooth is designed as implicit fields on a regular grid in an anatomical frame
(x = mesial, y = facial, z = occlusal, millimetres, z = 0 at the facial cervical line):

  outer   signed distance-like field of the whole tooth (negative inside)
  enamel  the outer field minus everything deeper than the local enamel thickness
  dentin  the body inside the enamel-dentin junction and the root surface, minus the pulp
  pulp    chamber, horns and canals

Bodies are lofted cross-sections whose four silhouettes (mesial, distal, facial and lingual
outlines, as drawn in the five standard views of a dental anatomy atlas) are smooth curves
through control points; every cross-section is a superellipse with its own roundness per
line angle. Surface anatomy (fossae, ridges, grooves) is added as displacements in
millimetres. Nothing here is measured from a scan.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from skimage import measure

F32 = np.float32


class Grid:
    def __init__(self, lo, hi, h):
        self.h = float(h)
        self.lo = np.asarray(lo, float)
        self.n = np.ceil((np.asarray(hi, float) - self.lo) / h).astype(int) + 1
        self.xs, self.ys, self.zs = [(self.lo[i] + h * np.arange(self.n[i])).astype(F32) for i in range(3)]
        self.x = self.xs[:, None, None]
        self.y = self.ys[None, :, None]
        self.z = self.zs[None, None, :]
        self.shape = tuple(int(v) for v in self.n)

    def zeros(self):
        return np.zeros(self.shape, F32)


# ---------------------------------------------------------------- scalar helpers

def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def curve(points, smooth=0.35, step=0.02):
    """Shape-preserving curve through (t, value) control points, lightly smoothed so that
    its curvature is continuous. Constant beyond its ends."""
    pts = np.asarray(points, float)
    t, v = pts[:, 0], pts[:, 1]
    f = PchipInterpolator(t, v)
    pad = 4 * smooth + step
    tt = np.arange(t[0] - pad, t[-1] + pad + step, step)
    vv = f(np.clip(tt, t[0], t[-1]))
    if smooth > 0:
        vv = ndi.gaussian_filter1d(vv, smooth / step, mode='nearest')

    def ev(q):
        return np.interp(q, tt, vv).astype(F32)
    return ev


def cap(dist, length):
    """Elliptical closing factor: 0 at a tip, 1 once `length` away from it."""
    s = np.clip(dist / length, 0.0, 1.0)
    return np.sqrt(s * (2.0 - s)).astype(F32)


def corner(z, top, radius):
    """Inset of an outline that rounds a corner of the given radius under a flat top."""
    s = np.clip((z - (top - radius)) / radius, 0.0, 1.0)
    return (radius * (1.0 - np.sqrt(np.clip(1.0 - s * s, 0.0, 1.0)))).astype(F32)


# ---------------------------------------------------------------- lofted body

class Loft:
    """Lofted superellipse cross-sections.

    xm, xd, yf, yl: outline coordinates (mesial, distal, facial, lingual) per z sample.
    mu, lam: where the facial/lingual crests sit mesiodistally and where the mesial/distal
    crests sit faciolingually, as fractions of the section (0.5 = centred).
    n: roundness exponents for the mesiofacial, distofacial, distolingual and mesiolingual
    line angles (2 = elliptical, larger = squarer, smaller = more triangular).
    Every argument may be a 1-D array over z or an array broadcastable to the grid.
    """

    def __init__(self, xm, xd, yf, yl, mu=0.5, lam=0.5, n=(2.2, 2.2, 2.2, 2.2)):
        self.xm, self.xd, self.yf, self.yl, self.mu, self.lam, self.n = xm, xd, yf, yl, mu, lam, n

    def evaluate(self, X, Y):
        eps = F32(2e-3)
        cx = self.xd + self.mu * (self.xm - self.xd)
        cy = self.yl + self.lam * (self.yf - self.yl)
        am = np.maximum(self.xm - cx, eps); ad = np.maximum(cx - self.xd, eps)
        bf = np.maximum(self.yf - cy, eps); bl = np.maximum(cy - self.yl, eps)
        dx = X - cx; dy = Y - cy
        ux = dx / np.where(dx >= 0, am, ad)
        uy = dy / np.where(dy >= 0, bf, bl)
        del dx, dy
        ang = np.arctan2(uy, ux)
        tq = (ang - np.pi / 4) / (np.pi / 2)
        k = np.floor(tq)
        w = tq - k; w = w * w * (3 - 2 * w)
        k = k.astype(np.int8) % 4
        n_mf, n_df, n_dl, n_ml = self.n
        order = [n_mf, n_df, n_dl, n_ml]
        nn = np.zeros(np.broadcast(ux, uy).shape, F32)
        for q in range(4):
            a = order[q]; b = order[(q + 1) % 4]
            sel = (k == q)
            nn += sel * (a * (1 - w) + b * w)
        del tq, k, w, ang
        rho = (np.abs(ux) ** nn + np.abs(uy) ** nn) ** (1.0 / nn)
        self.ux, self.uy, self.rho = ux, uy, rho
        # beyond a closed tip the section has no extent: keep it outside (never a needle on the axis)
        dead = ((self.xm - self.xd) < 4 * eps) | ((self.yf - self.yl) < 4 * eps)
        return np.where(dead, F32(4.0), rho - 1.0).astype(F32)

    def directions(self):
        """Unit-ish direction of each voxel around the section: (mesial+, facial+)."""
        r = np.maximum(self.rho, 1e-3)
        return self.ux / r, self.uy / r


def to_distance(f, h, clip=6.0):
    """First-order distance estimate f / |grad f| (accurate near the surface)."""
    gx, gy, gz = np.gradient(f, h)
    mag = np.sqrt(gx * gx + gy * gy + gz * gz)
    del gx, gy, gz
    d = f / np.maximum(mag, 1e-4)
    return np.clip(d, -clip, clip).astype(F32)


def exact_sdf(d, grid, inside_only=True, outside_band=0.6):
    """Euclidean signed distance from the zero surface of `d`, by nearest surface sample.
    Keeps the first-order estimate within 1.5 voxels of the surface."""
    h = grid.h
    v, f, _, _ = measure.marching_cubes(d, 0.0, spacing=(h, h, h))
    # densify the samples: face centroids
    pts = np.concatenate([v, v[f].mean(axis=1)]) + grid.lo
    tree = cKDTree(pts)
    mask = d < (0.0 if inside_only else outside_band)
    idx = np.nonzero(mask)
    q = np.stack([grid.xs[idx[0]], grid.ys[idx[1]], grid.zs[idx[2]]], axis=1)
    dist, _ = tree.query(q, workers=-1)
    out = d.copy()
    est = d[idx]
    exact = np.sign(est) * dist.astype(F32)
    w = smoothstep(np.abs(est), 1.0 * h, 2.5 * h)
    out[idx] = est * (1 - w) + exact * w
    return out


# ---------------------------------------------------------------- polylines (grooves, ridges)

def polyline_distance(px, py, pts, pz=None):
    """Distance from points to a polyline; returns (distance, arclength parameter 0..1)."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    total = seg.sum(); acc = 0.0
    best = None; par = None
    for i in range(len(pts) - 1):
        a = pts[i]; b = pts[i + 1]; ab = b - a; L2 = float(ab @ ab)
        if pz is None:
            t = ((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / L2
            t = np.clip(t, 0, 1)
            d = np.sqrt((px - (a[0] + t * ab[0])) ** 2 + (py - (a[1] + t * ab[1])) ** 2)
        else:
            t = ((px - a[0]) * ab[0] + (py - a[1]) * ab[1] + (pz - a[2]) * ab[2]) / L2
            t = np.clip(t, 0, 1)
            d = np.sqrt((px - (a[0] + t * ab[0])) ** 2 + (py - (a[1] + t * ab[1])) ** 2 + (pz - (a[2] + t * ab[2])) ** 2)
        s = (acc + t * seg[i]) / total
        if best is None:
            best = d; par = s
        else:
            closer = d < best
            best = np.where(closer, d, best); par = np.where(closer, s, par)
        acc += seg[i]
    return best, par


def smooth_path(points, n=60, smooth=2.0):
    """Resample a control polyline into a smooth path."""
    pts = np.asarray(points, float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    t = np.linspace(0, seg[-1], n)
    out = np.stack([PchipInterpolator(seg, pts[:, i])(t) for i in range(pts.shape[1])], axis=1)
    if smooth > 0:
        inner = ndi.gaussian_filter1d(out, smooth, axis=0, mode='nearest')
        inner[0] = out[0]; inner[-1] = out[-1]
        out = inner
    return out


# ---------------------------------------------------------------- meshes

def extract(field, grid, smooth_normals=True):
    """Closed triangle mesh of the zero surface of `field` (negative inside), with outward
    normals taken from the field's gradient."""
    h = grid.h
    v, f, n, _ = measure.marching_cubes(field, 0.0, spacing=(h, h, h))
    v = v.astype(np.float64) + grid.lo
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    vol = float((a * fn).sum() / 6.0)
    if vol < 0:
        f = f[:, ::-1].copy(); fn = -fn; vol = -vol
    # gradient normals should agree with the faces
    vn = np.zeros_like(v)
    for i in range(3):
        np.add.at(vn, f[:, i], fn)
    flip = np.sign((n * vn).sum(axis=1)); flip[flip == 0] = 1
    n = n * flip[:, None]
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return dict(v=v, f=f.astype(np.int64), n=n.astype(np.float64), volume=vol)


def mesh_stats(m):
    v, f = m['v'], m['f']
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    _, counts = np.unique(e, axis=0, return_counts=True)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1).sum()
    return dict(vertices=int(len(v)), triangles=int(len(f)), open_edges=int((counts == 1).sum()),
                nonmanifold_edges=int((counts > 2).sum()), area=float(area), volume=float(m['volume']))


# ---------------------------------------------------------------- tissues

def tissues(grid, outer, outer_smooth, t_enamel, pulp_raw, wall_min, dej_round=0.10, seed=None, scallop=0.006):
    """Split a designed tooth into enamel, dentin and pulp.

    outer         final tooth surface field (fissures and all)
    outer_smooth  the surface enamel thickness is measured from (the tooth before its fissures)
    t_enamel      enamel thickness in mm, per voxel; negative below the cervical line
    pulp_raw      designed pulp field
    wall_min      least dentin thickness kept around the pulp (scalar or per-voxel)
    """
    h = grid.h
    sdf = exact_sdf(outer_smooth, grid)
    dej = sdf + t_enamel
    dej = ndi.gaussian_filter(dej, dej_round / h).astype(F32)
    if seed is not None:
        # the junction is not a perfect offset of the surface: gentle unevenness plus fine scalloping
        dej += 0.022 * noise(grid, 2.2, seed + 10) + scallop * noise(grid, 0.36, seed + 11)
        # the pulp is soft tissue: an irregular, slightly lumpy wall
        pulp_raw = pulp_raw + 0.016 * noise(grid, 1.1, seed + 12) + 0.006 * noise(grid, 0.40, seed + 13)
    body = np.maximum(outer, dej)                      # dentin with the pulp space still filled
    body_sdf = exact_sdf(body, grid)
    pulp = np.maximum(pulp_raw, body_sdf + wall_min).astype(F32)
    # the pulp is one space: drop any detached speck (the sampling can leave flat flakes just beyond a horn tip)
    lab, count = ndi.label(pulp < 0, structure=np.ones((3, 3, 3), bool))
    if count > 1:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        stray = (lab > 0) & (lab != sizes.argmax())
        pulp = np.where(stray, np.maximum(np.abs(pulp), 0.5 * h), pulp).astype(F32)
    enamel = np.maximum(outer, -dej).astype(F32)
    dentin = np.maximum(body, -pulp).astype(F32)
    return dict(outer=outer, enamel=enamel, dentin=dentin, pulp=pulp, dej=dej, body=body)


def dome(x, y, z, cx, cy, ztip, radius, slope, top=True, ky=1.0):
    """Rounded-cone cap with its tip at (cx, cy, ztip), positive outside: tip radius `radius`,
    sides falling away at `slope` (mm per mm). Intersected with a loft that runs past the
    tip, it rounds a cusp tip (top) or a root apex (bottom) and leaves the rest alone."""
    r2 = (x - cx) ** 2 + ky * (y - cy) ** 2
    c = radius * slope * slope
    s = 1.0 if top else -1.0
    return ((s * (z - ztip) - c + np.sqrt(c * c + slope * slope * r2)) / np.sqrt(1.0 + slope * slope)).astype(F32)


# ---------------------------------------------------------------- natural irregularity and texture

def noise(grid, wavelength, seed):
    """Smooth random field with unit standard deviation and the given feature size (mm).
    Coarse features are generated on a fixed lattice in millimetres, so they do not depend
    on the grid's resolution; features finer than about 8 voxels are generated on the grid."""
    rng = np.random.default_rng(seed)
    sigma = wavelength / 4.5
    step = wavelength / 8.0
    if step <= grid.h * 1.01:
        a = rng.standard_normal(grid.shape).astype(F32)
        a = ndi.gaussian_filter(a, sigma / grid.h, mode='wrap')
        return (a / a.std()).astype(F32)
    ext = np.asarray(grid.shape) * grid.h
    n = np.ceil(ext / step).astype(int) + 4
    a = rng.standard_normal(tuple(n)).astype(F32)
    a = ndi.gaussian_filter(a, sigma / step, mode='wrap')
    a /= a.std()
    idx = [np.arange(grid.shape[i]) * (grid.h / step) + 1.0 for i in range(3)]
    out = ndi.map_coordinates(a, np.meshgrid(*idx, indexing='ij'), order=1, mode='nearest')
    return out.astype(F32)


def noise2d(grid, wavelength, seed):
    """Smooth random field over (x, y) with unit standard deviation, on a fixed lattice in mm."""
    rng = np.random.default_rng(seed)
    step = wavelength / 8.0
    n = [int(np.ceil(grid.shape[i] * grid.h / step)) + 4 for i in range(2)]
    a = ndi.gaussian_filter(rng.standard_normal(tuple(n)), (wavelength / 4.5) / step, mode='wrap')
    a /= a.std()
    idx = [np.arange(grid.shape[i]) * (grid.h / step) + 1.0 for i in range(2)]
    return ndi.map_coordinates(a, np.meshgrid(*idx, indexing='ij'), order=1, mode='nearest')


def noise1d(t, wavelength, seed):
    rng = np.random.default_rng(seed)
    step = wavelength / 8.0
    lo = float(np.min(t)) - wavelength; n = int((float(np.max(t)) - lo) / step) + 16
    a = ndi.gaussian_filter1d(rng.standard_normal(n), (wavelength / 4.5) / step, mode='wrap')
    a /= a.std()
    return np.interp(t, lo + step * np.arange(n), a).astype(F32)


def surface_texture(grid, d, enamel_height, seed, perikymata=0.0017):
    """Adds the natural relief of each outer surface to a tooth field.

    enamel_height: height above the cervical line (mm), positive on the crown.
      whole tooth   a faint large-scale unevenness (no natural tooth is a perfect loft)
      enamel        smooth, with very gentle waviness and faint perikymata (fine horizontal
                    ridges, strongest in the cervical third)
      root          cementum: a finer, matte roughness and slight longitudinal unevenness
    Amplitudes are a few to a few tens of micrometres; dimensions do not change measurably."""
    h = grid.h
    on_enamel = smoothstep(enamel_height, -0.05, 0.25)
    out = d + 0.028 * noise(grid, 5.0, seed)
    out += on_enamel * 0.007 * noise(grid, 1.6, seed + 1)
    out += (1.0 - on_enamel) * (0.009 * noise(grid, 1.3, seed + 2) + 0.003 * noise(grid, 0.32, seed + 3))
    if perikymata > 0 and h <= 0.061:
        wav = 0.20
        phase = (enamel_height + 0.30 * noise(grid, 2.5, seed + 4) + 0.05 * noise(grid, 0.8, seed + 5)) * (2.0 * np.pi / wav)
        fade = on_enamel * (0.25 + 0.75 * np.exp(-np.clip(enamel_height, 0, None) / 3.0))
        out += perikymata * fade * np.sin(phase)       # groove depth = 2 x this amplitude
    return out.astype(F32)

"""Conforming multi-tissue surfaces for a designed tooth.

Every voxel is air, enamel, dentin or pulp. One vertex is placed in every grid cell that
holds more than one of them and one quad on every grid edge that joins two different ones
(surface nets), so the four interfaces

    enamel_surface  air | enamel      the crown
    root_surface    air | dentin      the root (cementum-covered dentin)
    dej             enamel | dentin   the enamel-dentin junction
    pulp_wall       dentin | pulp     the wall of the chamber and canals

meet along shared vertices: the cervical line is one polyline that the enamel surface, the
root surface and the junction all end on. A tissue is the union of its interfaces, so the
enamel, dentin and pulp solids are closed and fit together with no gap or overlap.
Vertices are then moved onto the exact surface of the field that defines their interface.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

AIR, ENAMEL, DENTIN, PULP = 0, 1, 2, 3
PATCHES = {(AIR, ENAMEL): 'enamel_surface', (AIR, DENTIN): 'root_surface', (ENAMEL, DENTIN): 'dej', (DENTIN, PULP): 'pulp_wall'}
# tissue -> interfaces that bound it; True = the interface's stored normal already points out of the tissue
TISSUES = {'enamel': (('enamel_surface', True), ('dej', False)),
           'dentin': (('root_surface', True), ('dej', True), ('pulp_wall', False)),
           'pulp': (('pulp_wall', True),),
           'surface': (('enamel_surface', True), ('root_surface', True))}


def labels(outer, dej, pulp):
    L = np.zeros(outer.shape, np.int8)
    inside = outer < 0
    L[inside] = DENTIN
    L[inside & (dej > 0)] = ENAMEL
    L[inside & (pulp < 0)] = PULP
    return L


def _sample(field, grid, pts):
    return ndi.map_coordinates(field, ((pts - grid.lo) / grid.h).T, order=1, mode='nearest')


def _gradient(field, grid, pts, step):
    g = np.empty_like(pts)
    for a in range(3):
        e = np.zeros(3); e[a] = step
        g[:, a] = (_sample(field, grid, pts + e) - _sample(field, grid, pts - e)) / (2 * step)
    return g


def build(grid, outer, dej, pulp):
    """Returns {patch name: dict(v, n, f, gid)}; gid are vertex ids shared between patches."""
    h = grid.h
    nx, ny, nz = grid.shape
    L = labels(outer, dej, pulp)
    fields = {(AIR, ENAMEL): outer, (AIR, DENTIN): outer, (ENAMEL, DENTIN): dej, (DENTIN, PULP): pulp, (AIR, PULP): outer}
    cell_ids, points, pairs, flips = [], [], [], []
    for a in range(3):
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3
        s0[a] = slice(0, -1); s1[a] = slice(1, None)
        A = L[tuple(s0)]; B = L[tuple(s1)]
        idx = np.nonzero(A != B)
        la = A[idx].astype(np.int64); lb = B[idx].astype(np.int64)
        lo = np.minimum(la, lb); hi = np.maximum(la, lb)
        hi_idx = list(idx); hi_idx[a] = idx[a] + 1; hi_idx = tuple(hi_idx)
        t = np.full(len(la), 0.5)
        for (pl, ph), fld in fields.items():
            sel = (lo == pl) & (hi == ph)
            if sel.any():
                f0 = fld[tuple(i[sel] for i in idx)].astype(np.float64)
                f1 = fld[tuple(i[sel] for i in hi_idx)].astype(np.float64)
                den = f0 - f1
                den[np.abs(den) < 1e-12] = 1e-12
                t[sel] = np.clip(f0 / den, 0.02, 0.98)
        p = np.stack([grid.lo[i] + h * idx[i] for i in range(3)], axis=1)
        p[:, a] += h * t
        b, c = (a + 1) % 3, (a + 2) % 3
        quad = []
        for db, dc in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            ci = [None, None, None]
            ci[a] = idx[a]; ci[b] = idx[b] + db; ci[c] = idx[c] + dc
            assert ci[b].min() >= 0 and ci[c].min() >= 0, 'surface touches the grid boundary'
            quad.append((ci[0] * (ny - 1) + ci[1]) * (nz - 1) + ci[2])
        cell_ids.append(np.stack(quad, axis=1)); points.append(p)
        pairs.append(lo * 4 + hi); flips.append(la < lb)
    cell_ids = np.concatenate(cell_ids); points = np.concatenate(points)
    pairs = np.concatenate(pairs); flips = np.concatenate(flips)
    uniq, inv = np.unique(cell_ids.ravel(), return_inverse=True)
    inv = inv.reshape(-1, 4)
    cnt = np.bincount(inv.ravel(), minlength=len(uniq)).astype(np.float64)
    V = np.stack([np.bincount(inv.ravel(), weights=np.repeat(points[:, i], 4), minlength=len(uniq)) for i in range(3)], axis=1) / cnt[:, None]
    quads = np.where(flips[:, None], inv[:, ::-1], inv)       # normals point towards the outer (lower-numbered) tissue
    stray = int(((pairs != 1) & (pairs != 2) & (pairs != 6) & (pairs != 11)).sum())
    # which interfaces each vertex belongs to: 1 = outer surface (crown or root), 2 = junction, 4 = pulp wall
    member = np.zeros(len(uniq), np.int8)
    per_patch = {}
    for (pl, ph), name in PATCHES.items():
        q = quads[pairs == pl * 4 + ph]
        gid = np.unique(q)
        member[gid] |= 1 if pl == AIR else (2 if ph == DENTIN else 4)
        per_patch[name] = (q, gid, fields[(pl, ph)])
    # Move every vertex onto the exact surface that defines it. A vertex on the cervical line belongs to
    # the outer surface and to the junction; it follows the outer surface, and all three interfaces share it.
    for bit, fld in ((1, outer), (2, dej), (4, pulp)):
        sel = np.nonzero((member & 1) > 0 if bit == 1 else member == bit)[0]
        v = V[sel]
        for _ in range(3):
            g = _gradient(fld, grid, v, h)
            val = _sample(fld, grid, v)
            step = val[:, None] * g / np.maximum((g * g).sum(axis=1), 1e-9)[:, None]
            ln = np.linalg.norm(step, axis=1, keepdims=True)
            v = v - step * np.minimum(1.0, 0.5 * h / np.maximum(ln, 1e-12))
        V[sel] = v
    out = {}
    for name, (q, gid, fld) in per_patch.items():
        v = V[gid].copy()
        n = _gradient(fld, grid, v, 1.5 * h)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        local = np.searchsorted(gid, q)
        d02 = np.linalg.norm(v[local[:, 0]] - v[local[:, 2]], axis=1)
        d13 = np.linalg.norm(v[local[:, 1]] - v[local[:, 3]], axis=1)
        alt = d13 < d02
        t1 = np.where(alt[:, None], local[:, [0, 1, 3]], local[:, [0, 1, 2]])
        t2 = np.where(alt[:, None], local[:, [1, 2, 3]], local[:, [0, 2, 3]])
        out[name] = dict(v=v, n=n, f=np.concatenate([t1, t2]).astype(np.int64), gid=gid)
    out['_stray_faces'] = stray
    return out


def tissue_mesh(patches, tissue):
    """Closed mesh of one tissue (or the whole outer surface) with outward normals."""
    vs, ns, fs, gs = [], [], [], []
    base = 0
    for name, outward in TISSUES[tissue]:
        p = patches[name]
        vs.append(p['v']); ns.append(p['n'] if outward else -p['n'])
        fs.append((p['f'] if outward else p['f'][:, ::-1]) + base); gs.append(p['gid'])
        base += len(p['v'])
    v = np.concatenate(vs); f = np.concatenate(fs)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    vol = float((a * np.cross(b - a, c - a)).sum() / 6.0)
    return dict(v=v, n=np.concatenate(ns), f=f, gid=np.concatenate(gs), volume=vol)


def closed_report(m):
    """Counts edges that are not shared by exactly two triangles (by shared vertex id)."""
    g = m['gid'][m['f']]
    e = np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]])
    e = np.sort(e, axis=1)
    key = e[:, 0] * (int(e.max()) + 1) + e[:, 1]
    _, counts = np.unique(key, return_counts=True)
    v, f = m['v'], m['f']
    area = 0.5 * np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum()
    return dict(vertices=int(len(np.unique(m['gid']))), triangles=int(len(f)), open_edges=int((counts == 1).sum()),
                overshared_edges=int((counts > 2).sum()), area_mm2=round(float(area), 2), volume_mm3=round(m['volume'], 2))


def depth_to(patch, target):
    """Distance from each vertex of one interface to the nearest point of another (mm)."""
    f = target['f']; tv = target['v']
    pts = np.concatenate([tv, tv[f].mean(axis=1)])
    return cKDTree(pts).query(patch['v'], workers=-1)[0].astype(np.float32)

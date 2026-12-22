"""The four interfaces of a tooth and the solids they enclose.

    enamel_surface  air | enamel      the crown
    root_surface    air | dentin      the root (cementum-covered dentin)
    dej             enamel | dentin   the enamel-dentin junction
    pulp_wall       dentin | pulp     the wall of the chamber and canals

The first three meet along one shared polyline, the cervical line, so a tissue is the union of its interfaces: the
enamel, dentin and pulp solids are closed and fit together with no gap or overlap (anatomy.surfaces builds them).
"""
import numpy as np
from scipy.spatial import cKDTree

NAMES = ('enamel_surface', 'root_surface', 'dej', 'pulp_wall')
# tissue -> interfaces that bound it; True = the interface's stored normal already points out of the tissue
TISSUES = {'enamel': (('enamel_surface', True), ('dej', False)),
           'dentin': (('root_surface', True), ('dej', True), ('pulp_wall', False)),
           'pulp': (('pulp_wall', True),),
           'surface': (('enamel_surface', True), ('root_surface', True))}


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

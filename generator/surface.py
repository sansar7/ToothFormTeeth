"""Triangle meshes from the implicit surfaces: closed, manifold, with evenly sized triangles whose vertices lie on
the surface, and cut cleanly along the cervical line.

The mesher is a dual one (one vertex per sheet of surface in every grid cell), so a cell crossed by two walls,
such as two canals that run close together, still gives two separate surfaces."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
FACES = [(0, 2, 6, 4), (1, 3, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6), (0, 1, 3, 2), (4, 5, 7, 6)]


def _tables():
    """For each of the 256 cell configurations: which sheet every crossed edge belongs to. On a face crossed four times
    the inside corners are kept apart; both cells that share the face decide it the same way."""
    index = {frozenset(e): i for i, e in enumerate(EDGES)}
    comp = -np.ones((256, 12), np.int8)
    count = np.zeros(256, np.int8)
    for code in range(256):
        inside = [(code >> c) & 1 for c in range(8)]
        link = {i: [] for i, (a, b) in enumerate(EDGES) if inside[a] != inside[b]}
        for f in FACES:
            e = [index[frozenset((f[i], f[(i + 1) % 4]))] for i in range(4)]
            x = [i for i in range(4) if e[i] in link]
            if len(x) == 2:
                link[e[x[0]]].append(e[x[1]]); link[e[x[1]]].append(e[x[0]])
            elif len(x) == 4:
                for c in range(4):
                    if inside[f[c]]:
                        a, b = e[c - 1], e[c]
                        link[a].append(b); link[b].append(a)
        n = 0
        for s in link:
            if comp[code, s] >= 0:
                continue
            todo = [s]
            while todo:
                q = todo.pop()
                if comp[code, q] < 0:
                    comp[code, q] = n
                    todo += link[q]
            n += 1
        count[code] = n
    return comp, count


COMP, COUNT = _tables()


def extract(f, lo, h, repair=4):
    """Surface f = 0 of a sampled field (negative inside) as (vertices, triangles); triangles face outwards."""
    for attempt in range(repair + 1):
        v, q = _dual(f)
        bad = _crowded(q)
        if not len(bad) or attempt == repair:
            break
        cells = np.unique(np.floor(v[bad]).astype(int), axis=0)                      # two sheets share an edge: close the smaller gap
        for i, j, k in cells:
            b = f[i:i + 2, j:j + 2, k:k + 2]
            a = np.unravel_index(np.argmin(np.abs(b)), b.shape)
            b[a] = -b[a] if abs(b[a]) > 1e-6 else 1e-3 * h
    d0 = ((v[q[:, 0]] - v[q[:, 2]]) ** 2).sum(1); d1 = ((v[q[:, 1]] - v[q[:, 3]]) ** 2).sum(1)
    t = np.where((d0 <= d1)[:, None, None], q[:, [[0, 1, 2], [0, 2, 3]]], q[:, [[0, 1, 3], [1, 2, 3]]]).reshape(-1, 3)
    return np.asarray(lo) + h * v, t


def _dual(f):
    s = f < 0
    nx, ny, nz = f.shape
    code = np.zeros((nx - 1, ny - 1, nz - 1), np.uint8)
    for c in range(8):
        i, j, k = c & 1, (c >> 1) & 1, (c >> 2) & 1
        code |= s[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k].astype(np.uint8) << c
    cells = np.flatnonzero((code > 0) & (code < 255))
    codes = code.ravel()[cells]
    first = np.concatenate([[0], np.cumsum(COUNT[codes], dtype=np.int64)])
    n = int(first[-1])
    I, J, K = np.unravel_index(cells, code.shape)
    total, num = np.zeros((n, 3)), np.zeros(n)
    for e, (a, b) in enumerate(EDGES):
        m = COMP[codes, e] >= 0
        o = np.array([[a & 1, (a >> 1) & 1, (a >> 2) & 1], [b & 1, (b >> 1) & 1, (b >> 2) & 1]])
        A = f[I[m] + o[0, 0], J[m] + o[0, 1], K[m] + o[0, 2]].astype(float)
        B = f[I[m] + o[1, 0], J[m] + o[1, 1], K[m] + o[1, 2]].astype(float)
        t = (A / (A - B))[:, None]
        p = np.stack([I[m], J[m], K[m]], 1) + o[0] + t * (o[1] - o[0])
        i = first[:-1][m] + COMP[codes[m], e]
        for q in range(3):
            total[:, q] += np.bincount(i, p[:, q], minlength=n)
        num += np.bincount(i, minlength=n)
    v = total / num[:, None]
    quads = []
    dims = code.shape
    for axis in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][axis]
        a = [slice(1, -1)] * 3; b = [slice(1, -1)] * 3
        a[axis], b[axis] = slice(0, -1), slice(1, None)
        sa, sb = s[tuple(a)], s[tuple(b)]
        x = np.flatnonzero(sa != sb)
        P = list(np.unravel_index(x, sa.shape))
        for q in range(3):
            if q != axis:
                P[q] = P[q] + 1
        out = sa.ravel()[x]                                                       # inside first: the surface faces along the axis
        ids = []
        for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = [p.copy() for p in P]
            c[u] += du; c[w] += dw
            pos = np.searchsorted(cells, np.ravel_multi_index(c, dims))
            off = [0, 0, 0]; off[u], off[w] = -du, -dw
            local = (off[1] + 2 * off[2]) if axis == 0 else (4 + off[0] + 2 * off[2]) if axis == 1 else (8 + off[0] + 2 * off[1])
            ids.append(first[pos] + COMP[codes[pos], local])
        q = np.stack(ids, 1)
        q[~out] = q[~out][:, ::-1]
        quads.append(q)
    return v, np.concatenate(quads)


def _crowded(q):
    e = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return np.unique(u[c > 2])


class Sampled:
    """A field on a grid, read anywhere (cubic where asked), with its gradient."""

    def __init__(self, f, lo, h):
        self.f, self.lo, self.h = f, np.asarray(lo, float), float(h)

    def __call__(self, p):
        return map_coordinates(self.f, ((np.asarray(p, float) - self.lo) / self.h).T, order=1, mode='nearest', prefilter=False).astype(float)

    def gradient(self, p, e=0.5):
        e = e * self.h
        g = [(self(p + d) - self(p - d)) / (2 * e) for d in np.eye(3) * e]
        return np.stack(g, 1)


def project(v, field, steps=3, limit=1.0):
    """Newton steps onto the surface, each no longer than `limit` cells."""
    for _ in range(steps):
        g = field.gradient(v)
        d = -field(v)[:, None] * g / np.maximum((g * g).sum(1), 1e-3)[:, None]
        L = np.sqrt((d * d).sum(1))[:, None]
        v = v + d * np.minimum(1.0, limit * field.h / np.maximum(L, 1e-12))
    return v


def adjacency(n, t):
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    i, j = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]])
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)).tocsr()
    A.data[:] = 1.0
    return A


def relax(v, t, field, rounds=4, strength=0.5, hold=None):
    """Even out the triangles by sliding vertices along the surface towards the middle of their neighbours."""
    A = adjacency(len(v), t)
    deg = np.asarray(A.sum(1)).ravel()[:, None]
    for _ in range(rounds):
        n = field.gradient(v)
        n /= np.maximum(np.sqrt((n * n).sum(1)), 1e-9)[:, None]
        d = A @ v / deg - v
        d -= n * (d * n).sum(1)[:, None]
        if hold is not None:
            d[hold] = 0.0
        v = project(v + strength * d, field, 1)
    return project(v, field, 2)


def normals(v, field, e=0.6, t=None):
    """The surface's directions at its vertices. With the triangles `t`, a vertex whose neighbours face very different ways, as
    at the bottom of a crease about as narrow as a triangle, takes their mean, so that the crease does not glitter."""
    g = field.gradient(v, e)
    n = g / np.maximum(np.sqrt((g * g).sum(1)), 1e-12)[:, None]
    if t is None:
        return n
    A = adjacency(len(v), t); around = A @ n; count = np.asarray(A.sum(1)).ravel()[:, None]
    m = np.sqrt((around * around).sum(1))[:, None] / count                         # 1 where the neighbours agree
    w = np.clip((0.995 - m) / 0.03, 0.0, 1.0)
    n = n * (1.0 - w) + w * (n + around) / (count + 1.0)
    return n / np.maximum(np.sqrt((n * n).sum(1)), 1e-12)[:, None]


def compact(v, t, *more):
    used = np.zeros(len(v), bool); used[t.ravel()] = True
    m = np.cumsum(used) - 1
    return (v[used], m[t]) + tuple(q[used] for q in more)


def largest(v, t):
    """The largest connected piece."""
    c = connected_components(adjacency(len(v), t), directed=False)[1]
    k = np.bincount(c[t[:, 0]]).argmax()
    return compact(v, t[c[t[:, 0]] == k])


# ------------------------------------------------------------------------------------------------ the cut along the cervical line
def cut(v, t, field, height, level, h):
    """The part of a surface above `level` of a height function, cut exactly along it, and its open edge in order."""
    def g(p):
        return height(p) - level

    def slope(p, e=1e-3):
        return np.stack([(height(p + d) - height(p - d)) / (2 * e) for d in np.eye(3) * e], 1)

    def onto(p, rounds=4):                                                         # to the curve where the surface meets the level
        for _ in range(rounds):
            n = field.gradient(p); a = field(p)
            s = slope(p); b = g(p)
            nn, ns, ss = (n * n).sum(1), (n * s).sum(1), (s * s).sum(1)
            det = np.maximum(nn * ss - ns * ns, 1e-9)
            x, y = -(a * ss - b * ns) / det, -(b * nn - a * ns) / det
            d = n * x[:, None] + s * y[:, None]
            L = np.sqrt((d * d).sum(1))[:, None]
            p = p + d * np.minimum(1.0, 0.5 * h / np.maximum(L, 1e-12))
        return p
    v = v.copy()
    d = g(v)
    near = np.flatnonzero(np.abs(d) < 0.35 * h)
    if len(near):
        moved = onto(v[near])
        ok = np.sqrt(((moved - v[near]) ** 2).sum(1)) < 0.75 * h
        v[near[ok]] = moved[ok]
        d[near[ok]] = 0.0
    s = np.sign(d).astype(int)
    S = s[t]
    keep = t[(S >= 0).all(1) & (S > 0).any(1)]
    mixed = t[(S > 0).any(1) & (S < 0).any(1)]
    if len(mixed):
        Sm = s[mixed]
        e = np.sort(np.concatenate([mixed[:, [0, 1]], mixed[:, [1, 2]], mixed[:, [2, 0]]]), 1)
        e = np.unique(e[s[e[:, 0]] * s[e[:, 1]] < 0], axis=0)
        w = (d[e[:, 0]] / (d[e[:, 0]] - d[e[:, 1]]))[:, None]
        new = onto(v[e[:, 0]] * (1 - w) + v[e[:, 1]] * w)
        base = len(v)
        ids = {(a, b): base + i for i, (a, b) in enumerate(map(tuple, e))}
        v = np.concatenate([v, new])
        out = []
        for tri, sg in zip(mixed, Sm):
            poly = []
            for i in range(3):
                a, b = int(tri[i]), int(tri[(i + 1) % 3])
                if sg[i] >= 0:
                    poly.append(a)
                if sg[i] * sg[(i + 1) % 3] < 0:
                    poly.append(ids[(min(a, b), max(a, b))])
            if len(poly) == 4 and ((v[poly[0]] - v[poly[2]]) ** 2).sum() > ((v[poly[1]] - v[poly[3]]) ** 2).sum():
                poly = poly[1:] + poly[:1]
            for i in range(1, len(poly) - 1):
                out.append((poly[0], poly[i], poly[i + 1]))
        keep = np.concatenate([keep, np.array(out, int).reshape(-1, 3)])
    keep = keep[(keep[:, 0] != keep[:, 1]) & (keep[:, 1] != keep[:, 2]) & (keep[:, 2] != keep[:, 0])]
    v, keep = largest(v, keep)
    return v, keep, open_edge(keep), onto


def open_edge(t):
    """Vertices of the open edge of a patch, in the direction its triangles run."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    u, i, c = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True)
    b = e[i[c == 1]]
    nxt = {}
    for p, q in b:
        nxt.setdefault(int(p), []).append(int(q))
    loops, left = [], {p: list(q) for p, q in nxt.items()}
    while left:
        s = next(iter(left)); loop = [s]; p = s
        while True:
            q = left[p].pop()
            if not left[p]:
                del left[p]
            if q == s:
                break
            loop.append(q); p = q
            if p not in left:
                break
        loops.append(loop)
    return np.array(max(loops, key=len))


def zip_loops(v, a, b, axis):
    """Triangles between two loops that run side by side (indices into v), facing as the patch whose open edge is `a`."""
    def angle(i):
        return np.arctan2(v[i, 1] - axis[1], v[i, 0] - axis[0])
    ta = np.unwrap(angle(a))
    a = a if ta[-1] > ta[0] else a[::-1]
    flipped = ta[-1] < ta[0]
    tb = np.unwrap(angle(b))
    b = b if tb[-1] > tb[0] else b[::-1]
    a = np.roll(a, -int(np.argmin(angle(a)))); b = np.roll(b, -int(np.argmin(angle(b))))
    ta, tb = np.unwrap(angle(a)), np.unwrap(angle(b))
    A, B = np.append(a, a[0]), np.append(b, b[0])
    ta, tb = np.append(ta, ta[0] + 2 * np.pi), np.append(tb, tb[0] + 2 * np.pi)
    i = j = 0
    out = []
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and ta[i + 1] - ta[0] * 0 <= tb[j + 1]):
            out.append((A[i + 1], A[i], B[j])); i += 1
        else:
            out.append((A[i], B[j], B[j + 1])); j += 1
    out = np.array(out)
    return out[:, ::-1] if flipped else out


def closed(t):
    """(open edges, edges shared by more than two triangles, edges used twice in one direction)."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    _, c = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    _, d = np.unique(e, axis=0, return_counts=True)
    return int((c == 1).sum()), int((c > 2).sum()), int((d > 1).sum())


def volume(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    return float((a * np.cross(b, c)).sum() / 6.0)

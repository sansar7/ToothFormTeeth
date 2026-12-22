"""Pictures of the designed teeth: shaded views, contour maps and section drawings (NumPy, SciPy and Pillow only).

Views are orthographic. A picture is rasterized from the meshes, then lit by a soft studio: an ambient light dimmed
where the surface is enclosed (found from the depth image), a key light with its shadow, a fill light and, on enamel, the
reflection of a softbox. Sections are drawn straight from the fields, so their edges are exact."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

F32 = np.float32
BG = np.array([0.105, 0.115, 0.135])
INK = (205, 210, 220)
# colour in linear light, gloss (0-1)
LOOK = {'enamel_surface': ((0.80, 0.775, 0.70), 1.0), 'root_surface': ((0.66, 0.51, 0.31), 0.30), 'dej': ((0.77, 0.58, 0.31), 0.35),
        'pulp_wall': ((0.62, 0.075, 0.06), 0.8), 'plain': ((0.72, 0.69, 0.62), 0.6)}
TISSUE = {'enamel': np.array([0.93, 0.93, 0.90]), 'dentin': np.array([0.87, 0.74, 0.50]), 'pulp': np.array([0.78, 0.22, 0.20])}

# View = (image right, image up, towards the camera) in the design frame (mesial, facial, occlusal), as an upper or a lower
# RIGHT tooth looks. Mesial, facial and occlusal follow one another right-handed in an upper right tooth and
# left-handed in a lower right one, so the lower teeth are drawn with the opposite hand.
_TOWARDS = {'facial': ((0, 1, 0), (1, 0, 0)), 'lingual': ((0, -1, 0), (1, 0, 0)), 'mesial': ((1, 0, 0), (0, 1, 0)), 'distal': ((-1, 0, 0), (0, 1, 0))}


def view(name, upper, turn=0.0, lift=0.0, crown_up=False):
    """A standard view of an upper or a lower right tooth. Upper teeth are drawn root up, lower teeth crown up, as anatomy
    atlases draw them, unless crown_up. turn: degrees round the tooth, towards the mesial from the facial and lingual views and
    towards the facial from the others; lift: degrees towards the occlusal."""
    hand = 1.0 if upper else -1.0
    z = np.array([0, 0, 1.0])
    if name == 'occlusal':
        t, u = z, np.array([0, hand, 0])
    else:
        t, side = [np.array(a, float) for a in _TOWARDS[name]]
        a, b = np.radians(turn), np.radians(lift)
        t = np.cos(a) * t + np.sin(a) * side
        t, u = np.cos(b) * t + np.sin(b) * z, np.cos(b) * z - np.sin(b) * t
        if upper and not crown_up:
            u = -u
    return tuple(hand * np.cross(u, t)), tuple(u), tuple(t)


def extent(patches, names, w, pad=0.4, zmin=None):
    """Bounds of the named interfaces in a view, with a margin."""
    r, u, _ = [np.array(a, float) for a in w]
    V = np.concatenate([patches[n]['v'] if zmin is None else patches[n]['v'][patches[n]['v'][:, 2] > zmin] for n in names])
    X, Y = V @ r, V @ u
    return X.min() - pad, X.max() + pad, Y.min() - pad, Y.max() + pad


def rasterize(patches, names, w, px, bounds, front=True):
    """(normal image in the camera's frame, depth towards the camera, index into names or -1) at px millimetres per pixel."""
    r, u, t = [np.array(a, float) for a in w]
    hand = np.sign(np.dot(np.cross(r, u), t))
    x0, x1, y0, y1 = bounds
    W, H = int(np.ceil((x1 - x0) / px)), int(np.ceil((y1 - y0) / px))
    depth = np.full(H * W, -1e9, F32); normal = np.zeros((H * W, 3), F32); part = np.full(H * W, -1, np.int8)
    for q, name in enumerate(names):
        p = patches[name]
        sx, sy, Z = ((p['v'] @ r - x0) / px).astype(F32), ((y1 - p['v'] @ u) / px).astype(F32), (p['v'] @ t).astype(F32)
        f = p['f']; fx, fy = sx[f], sy[f]
        area = (fx[:, 1] - fx[:, 0]) * (fy[:, 2] - fy[:, 0]) - (fx[:, 2] - fx[:, 0]) * (fy[:, 1] - fy[:, 0])
        keep = (area * hand < -1e-9) if front else (np.abs(area) > 1e-9)           # the image's y runs down, so front faces turn negative
        f, fx, fy, area = f[keep], fx[keep], fy[keep], area[keep]
        ax, ay = np.floor(fx.min(1)).astype(int), np.floor(fy.min(1)).astype(int)
        bx, by = np.floor(fx.max(1)).astype(int), np.floor(fy.max(1)).astype(int)
        fz = Z[f]; hits = []
        for dy in range(int((by - ay).max()) + 1):
            py = ay + dy; oky = (py <= by) & (py >= 0) & (py < H)
            for dx in range(int((bx - ax).max()) + 1):
                qx = ax + dx
                i = np.nonzero(oky & (qx <= bx) & (qx >= 0) & (qx < W))[0]
                if not len(i):
                    continue
                cx, cy = qx[i] + F32(0.5), py[i] + F32(0.5)
                w0 = ((fx[i, 1] - cx) * (fy[i, 2] - cy) - (fx[i, 2] - cx) * (fy[i, 1] - cy)) / area[i]
                w1 = ((fx[i, 2] - cx) * (fy[i, 0] - cy) - (fx[i, 0] - cx) * (fy[i, 2] - cy)) / area[i]
                w2 = 1 - w0 - w1
                k = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                i, w0, w1, w2 = i[k], w0[k], w1[k], w2[k]
                hits.append((py[i] * W + qx[i], w0 * fz[i, 0] + w1 * fz[i, 1] + w2 * fz[i, 2], i, w0, w1))
        if not hits:
            continue
        at, zz, i, w0, w1 = [np.concatenate(c) for c in zip(*hits)]
        k = zz > depth[at]; at, zz, i, w0, w1 = at[k], zz[k], i[k], w0[k], w1[k]
        o = np.argsort(zz, kind='stable'); at, zz, i, w0, w1 = at[o], zz[o], i[o], w0[o], w1[o]
        last = np.zeros(H * W, np.int64) - 1; last[at] = np.arange(len(at))          # the nearest hit of each pixel is written last
        s = last[last >= 0]; g = at[s]
        T = f[i[s]]; N = p['n']
        n = w0[s, None] * N[T[:, 0]] + w1[s, None] * N[T[:, 1]] + (1 - w0[s] - w1[s])[:, None] * N[T[:, 2]]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        depth[g] = zz[s]; part[g] = q; normal[g] = np.stack([n @ r, n @ u, n @ t], axis=1)
    return normal.reshape(H, W, 3), depth.reshape(H, W), part.reshape(H, W)


def _shift(a, dy, dx, fill):
    out = np.full_like(a, fill); H, W = a.shape
    if abs(dy) >= H or abs(dx) >= W:
        return out
    out[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)] = a[max(0, dy):H - max(0, -dy), max(0, dx):W - max(0, -dx)]
    return out


def _even(a, depth, px, radius=0.22, step=0.35):
    """`a` averaged over the neighbouring pixels of the same surface (those not more than `step` mm nearer or farther)."""
    out, weight = a.copy(), np.ones(a.shape, F32); r = max(int(round(radius / px)), 1)
    for k in np.unique(np.round(np.geomspace(1, r, 3)).astype(int)):
        for q in range(8):
            dy, dx = int(round(k * np.sin(q * np.pi / 4))), int(round(k * np.cos(q * np.pi / 4)))
            w = (np.abs(_shift(depth, dy, dx, 1e6) - depth) < step).astype(F32)
            out += w * _shift(a, dy, dx, 0.0); weight += w
    return out / weight


def openness(depth, normal, px, reach=3.0, ways=16):
    """How open the surface is to the light around it, 0-1: horizon angles in the depth image, above the tangent plane."""
    far = -1e6; total = np.zeros(depth.shape, F32)
    steps = np.unique(np.round(np.geomspace(1.5, max(reach / px, 2.0), 14)).astype(int))
    nz = np.maximum(normal[..., 2], 0.15)
    for a in np.arange(ways) * 2 * np.pi / ways:
        c, s = np.cos(a), np.sin(a)
        tan = -(normal[..., 0] * c + normal[..., 1] * s) / nz                          # slope of the tangent plane this way
        base = tan / np.sqrt(1 + tan * tan); top = base.copy()
        for k in steps:
            dx, dy = int(round(k * c)), int(round(-k * s))
            d = np.hypot(dx, dy) * px
            h = (_shift(depth, dy, dx, far) - depth) / d
            v = h / np.sqrt(1 + h * h)
            top = np.maximum(top, base + (v - base) * (1.0 - (d / reach) ** 2 * 0.8))
        total += np.clip(top - base, 0, 1)
    return _even(np.clip(1.0 - total / ways, 0, 1) ** 1.25, depth, px)


def shadow(depth, L, px, reach=5.0, soft=0.16):
    """Soft shadow of a light in direction L (camera frame), marched through the depth image."""
    f = np.hypot(L[0], L[1]); lit = np.ones(depth.shape, F32)
    for d in np.geomspace(2.0 * px, reach, int(np.log(reach / (2.0 * px)) / 0.085)):    # steps finer than the soft edge
        dx, dy = int(round(d * L[0] / f / px)), int(round(-d * L[1] / f / px))
        over = _shift(depth, dy, dx, -1e6) - depth - d * L[2] / f                       # how far the surface there stands above the ray
        lit = np.minimum(lit, np.clip(1.0 - over / (soft * (d + 0.25)), 0, 1))
    return _even(lit, depth, px)


def _unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


KEY, FILL = _unit((-0.52, 0.60, 0.62)), _unit((0.85, 0.05, 0.40))


def light(normal, depth, part, names, px):
    """Linear RGB of a rasterized picture."""
    on = part >= 0
    n = normal.copy(); n[..., 2] = np.maximum(n[..., 2], 1e-3)
    ao = openness(depth, n, px); sh = shadow(depth, KEY, px)
    sky = 0.36 + 0.20 * n[..., 1] + 0.10 * n[..., 2]
    lum = sky * ao + 0.58 * np.clip(n @ KEY, 0, 1) * sh + 0.15 * np.clip(n @ FILL, 0, 1) * ao
    colour = np.zeros((len(names) + 1, 3), F32); gloss = np.zeros(len(names) + 1, F32)
    for i, k in enumerate(names):
        colour[i], gloss[i] = LOOK[k]
    img = lum[..., None] * colour[part]
    R = 2 * n[..., 2:3] * n - np.array([0, 0, 1.0])                                  # mirror direction of the view ray
    fres = 0.04 + 0.96 * (1 - np.clip(n[..., 2], 0, 1)) ** 5
    box = 7.0 * np.exp(-(np.maximum(1 - R @ KEY, 0) / 0.030) ** 1.2) * sh + 0.45 * np.clip(0.35 + 0.65 * R[..., 1], 0, 1) * ao
    img = img * (1 - gloss[part] * fres)[..., None] + (gloss[part] * fres * box)[..., None]
    return np.where(on[..., None], img, 0.0), on


def to_display(img, cover):
    """Linear RGB with coverage to display colours over the background."""
    back = BG ** 2.2
    c = np.clip(img, 0, None) * 1.08 + back * (1 - cover[..., None])
    c = np.where(c > 0.75, 0.75 + 0.25 * (1 - np.exp(-(c - 0.75) / 0.25)), c)
    return np.clip(c, 0, 1) ** (1 / 2.2)


def _halve(a):
    H, W = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    a = a[:H, :W]
    return 0.25 * (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2])


def render(patches, names, w, px=0.03, bounds=None, zmin=None):
    """Shaded picture of the named interfaces (display colours, 0-1)."""
    bounds = bounds or extent(patches, names, w, zmin=zmin)
    img, on = light(*rasterize(patches, names, w, px / 2, bounds), names, px / 2)
    return to_display(_halve(img), _halve(on.astype(F32)))


def glass(patches, w, px=0.03, bounds=None, skin=('enamel_surface', 'root_surface')):
    """The pulp inside the tooth drawn as clear glass."""
    bounds = bounds or extent(patches, skin, w)
    img, on = light(*rasterize(patches, ('pulp_wall',), w, px / 2, bounds), ('pulp_wall',), px / 2)
    img, on = _halve(img), _halve(on.astype(F32))
    veil = 0.0
    for name in skin:
        n, _, part = rasterize(patches, (name,), w, px / 2, bounds)
        edge = 0.055 + 0.85 * (1 - np.clip(n[..., 2], 0, 1)) ** 3
        veil = veil + _halve(np.where(part >= 0, edge * (1.25 if name == 'enamel_surface' else 1.0), 0.0))
    veil = np.clip(veil, 0, 0.92)[..., None]
    back = BG ** 2.2
    scene = img + back * (1 - on[..., None])
    c = scene * (1 - 0.55 * veil) + np.array([0.60, 0.63, 0.68]) * 0.55 * veil
    return np.clip(c, 0, 1) ** (1 / 2.2)


def contours(patches, w, px=0.02, bounds=None, step=0.25):
    """The occlusal table with lines of equal height every `step` mm, every fourth one bold."""
    names = ('enamel_surface',)
    bounds = bounds or extent(patches, names, w)
    n, d, part = rasterize(patches, names, w, px / 2, bounds)
    img, on = light(n, d, part, names, px / 2)
    for s, dark in ((step, 0.55), (4 * step, 0.18)):
        lev = np.floor(d / s); e = np.zeros(on.shape, bool)
        e[:-1] |= lev[:-1] != lev[1:]; e[:, :-1] |= lev[:, :-1] != lev[:, 1:]
        e &= on; e[:-1] &= on[1:]; e[:, :-1] &= on[:, 1:]
        img = np.where(ndi.binary_dilation(e)[..., None] if s > step else e[..., None], img * dark, img)
    return to_display(_halve(img), _halve(on.astype(F32)))


# ------------------------------------------------------------------------------------------------ sections
def _paint(F, g, P, px):
    """Tissue colours at points P (..., 3) read from the fields."""
    at = np.stack([(P[..., i] - g.lo[i]) / g.h for i in range(3)])
    img = np.broadcast_to(BG, P.shape).copy()
    for tissue, f in (('enamel', F['outer']), ('dentin', F['body']), ('pulp', F['pulp'])):
        s = ndi.map_coordinates(f, at, order=1, mode='nearest')
        a = np.clip(0.5 - s / (1.2 * px), 0, 1)[..., None]
        img = img * (1 - a) + TISSUE[tissue] * a
    return img


def _crop(img, pad=10):
    on = np.abs(img - BG).sum(-1) > 0.02
    if not on.any():
        return img
    r, c = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
    H, W = img.shape[:2]
    return img[max(r[0] - pad, 0):min(r[-1] + pad + 1, H), max(c[0] - pad, 0):min(c[-1] + pad + 1, W)]


def section(F, g, axis, at, px=0.02, upper=False):
    """Section on a plane x = at (faciolingual), y = at (mesiodistal) or z = at (level), oriented as the views are; for a
    curved section `at` is a function (place along the section, heights) of one row of the picture."""
    w = view({'x': 'mesial', 'y': 'facial', 'z': 'occlusal'}[axis], upper)
    r, u = np.array(w[0], float), np.array(w[1], float)
    lo, hi = np.array(g.lo, float), np.array([g.xs[-1], g.ys[-1], g.zs[-1]])
    span = lambda a: (min(a @ lo * 1.0, a @ hi), max(a @ lo, a @ hi))
    (x0, x1), (y0, y1) = span(r), span(u)
    X, Y = np.meshgrid(np.arange(x0, x1, px), np.arange(y1, y0, -px))
    k = 'xyz'.index(axis); P = X[..., None] * r + Y[..., None] * u
    if callable(at):
        for row in P:
            row[:, k] = at(row[:, 1 - k], float(row[0, 2]))
    else:
        P[..., k] += at
    return _crop(_paint(F, g, P, px))


# The long sections follow the canals. Each is a sheet through the middle of the canals named, level by level, and above the
# chamber through the horns and the tips of the cusps named: (direction, ((canal, cusp), ...), caption). A canal is its place
# in Pulp.canals; None is a pulp that is one canal from its horns to its end, or a front tooth's edge.
_ONE = lambda *cusps: tuple((None, c) for c in cusps)
_FRONT = (('x', _ONE(None), 'faciolingual section along the canal'), ('y', _ONE(None), 'mesiodistal section along the canal'))
_LOWER = (('x', ((0, 'MB'), (1, 'ML')), 'section along the mesial canals'), ('x', ((2, 'DB'), (2, 'DL')), 'along the distal canal'),
          ('y', ((0, 'MB'), (2, 'DB')), 'section along the mesiobuccal and distal canals'), ('y', ((1, 'ML'), (2, 'DL')), 'along the mesiolingual and distal canals'))
_UPPER = (('x', ((0, 'MB'), (2, 'ML')), 'section along the mesiobuccal and palatal canals'), ('x', ((1, 'DB'), (2, 'DL')), 'along the distobuccal and palatal canals'),
          ('y', ((0, 'MB'), (1, 'DB')), 'section along the buccal canals'), ('y', ((2, 'ML'), (2, 'DL')), 'along the palatal canal'))
SECTIONS = dict(
    max_pm1=(('x', ((0, 'B'), (1, 'L')), 'faciolingual section along both canals'), ('y', ((0, 'B'),), 'mesiodistal section along the buccal canal'), ('y', ((1, 'L'),), 'along the palatal canal')),
    max_pm2=(('x', _ONE('B', 'L'), 'faciolingual section along the canal'), ('y', _ONE('B'), 'mesiodistal section, buccal cusp'), ('y', _ONE('L'), 'palatal cusp')),
    man_pm1=(('x', _ONE('B', 'L'), 'faciolingual section along the canal'), ('y', _ONE('B'), 'mesiodistal section, buccal cusp'), ('y', _ONE('L'), 'lingual cusp')),
    man_pm2=(('x', _ONE('B', 'ML'), 'faciolingual section along the canal'), ('y', _ONE('B'), 'mesiodistal section, buccal cusp'), ('y', _ONE('ML', 'DL'), 'lingual cusps')),
    max_m1=(('x', ((0, 'MB'), (3, None), (2, 'ML')), 'section along both mesiobuccal canals and the palatal'),) + _UPPER[1:], max_m2=_UPPER, max_m3=_UPPER,
    man_m1=_LOWER, man_m2=_LOWER,
    man_m3=(('x', ((0, 'MB'), (0, 'ML')), 'faciolingual section along the mesial canal'), ('x', ((1, 'DB'), (1, 'DL')), 'along the distal canal'), ('y', ((0, 'MB'), (1, 'DB')), 'mesiodistal section along both canals')))


def _course(tooth, F, g, canal, cusp, pointed=False):
    """The middle of a canal from its end up, carried on through the horn under a cusp to the cusp's tip: z -> (x, y), or None
    below the place where a canal has run into another. Front teeth have no cusp to name: they end at the edge above the pulp,
    or at their tip if they are pointed."""
    pulp, zs = tooth.pulp, np.asarray(g.zs, float)
    own = canal is not None
    loft = pulp.canals[canal][0] if own else pulp.chamber
    def height(f):
        solid = f < 0
        return np.where(solid.any(2), zs[len(zs) - 1 - np.argmax(solid[:, :, ::-1], 2)], -1e6)
    H, E = height(F['pulp']), height(F['outer'])
    ending = min((f[2] for f in tooth.foramina), key=lambda z: abs(z - (loft.tip[0] if own and loft.tip else z)), default=-99.0)
    middle = lambda z: np.array([float(c) for c in loft.centre(np.array(z, float))])
    if own and not loft.tip:                                                          # the foramen this canal runs to
        ending = min(tooth.foramina, key=lambda f: np.hypot(*(middle(f[2]) - np.array(f[:2]))))[2]
    first = loft.tip[0] if own and loft.tip else None
    if cusp is not None:
        tips = {c['name']: np.array(c['tip'], float) for c in tooth.top.cusps}; t = tips[cusp]
        D = {n: np.hypot(np.asarray(g.xs)[:, None] - q[0], np.asarray(g.ys)[None] - q[1]) for n, q in tips.items()}
        own_ground = np.all([D[cusp] <= d for d in D.values()], 0) & (D[cusp] < 2.6)
        i = np.unravel_index(np.argmax(np.where(own_ground, H, -1e9)), H.shape); horn = np.array([g.xs[i[0]], g.ys[i[1]], H[i]])
        low = (loft.cap[0] - 0.8) if own and loft.cap else 0.3
    elif own:                                                                         # a canal without a horn of its own
        t = horn = None; low = loft.cap[0] - 0.8
    else:                                                                             # a front tooth: up the pulp's middle, then to the edge above it
        low = float(H.max()) - 0.4; m = middle(low); i = int(np.argmin(np.abs(np.asarray(g.xs) - m[0])))
        if pointed:
            i = int(np.unravel_index(np.argmax(E), E.shape)[0])
        j = int(np.argmax(E[i])); t = np.array([g.xs[i], g.ys[j], E[i, j]]); horn = np.array([m[0], m[1], low + 0.01])

    def at(z):
        if first is not None and z < first:
            return None
        if z <= low:
            return middle(max(z, ending))
        if horn is None:
            return middle(low)
        a, b, c = middle(low), horn, t
        if z <= b[2]:
            return a + (b[:2] - a) * (z - low) / (b[2] - low)
        return b[:2] + (c[:2] - b[:2]) * min((z - b[2]) / max(c[2] - b[2], 1e-6), 1.0)
    at.low = low
    return at


def along(tooth, F, g, axis, stations, pointed=False):
    """The curved section of one entry of SECTIONS, for section(): the place across it of every point along a row."""
    ways = [(_course(tooth, F, g, canal, cusp, pointed), cusp is None and canal is not None) for canal, cusp in stations]
    k = 'xy'.index(axis)

    def at(q, z):
        found = [(w(z), extra, w.low) for w, extra in ways]
        main = sorted((float(p[1 - k]), float(p[k])) for p, extra, _ in found if p is not None and not extra)
        line = lambda s, pts: np.interp(s, [a for a, _ in pts], [b for _, b in pts]) if pts[-1][0] - pts[0][0] > 0.05 else np.full(np.shape(s), np.mean([b for _, b in pts]))
        pts = list(main)
        for p, extra, low in found:
            if extra and p is not None:                                               # it blends into the line between the others above the chamber's floor
                s = min(max((z - low) / 2.0, 0.0), 1.0); a = float(p[1 - k])
                pts.append((a, (1 - s) * float(p[k]) + s * float(line(a, main))))
        return line(q, sorted(pts))
    return at


# ------------------------------------------------------------------------------------------------ sheets
_FONT = [None]


def use_font(path):
    """Letters the pictures with the font file `path` (common.find_font finds the usual one)."""
    _FONT[0] = path


def label(img, text, size=22):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    if text:
        ImageDraw.Draw(im).text((10, 6), text, fill=INK, font=ImageFont.truetype(_FONT[0], size) if _FONT[0] else ImageFont.load_default())
    return np.asarray(im).astype(float) / 255


class Sheet:
    """Rows of pictures on one background; remembers where each named picture lies."""

    def __init__(self, gap=16):
        self.rows, self.gap = [], gap

    def row(self, items, head=34):
        """items: (picture, caption, name or None)."""
        self.rows.append((items, head))
        return self

    def compose(self):
        g = self.gap; places = {}
        W = max(sum(i[0].shape[1] for i in items) + g * (len(items) + 1) for items, _ in self.rows)
        H = sum(max(i[0].shape[0] for i in items) + head + g for items, head in self.rows) + g
        out = np.broadcast_to(BG, (H, W, 3)).copy(); y = g
        for items, head in self.rows:
            tall = max(i[0].shape[0] for i in items); free = W - sum(i[0].shape[1] for i in items)
            x = pad = free // (len(items) + 1)
            for img, caption, name in items:
                h, w = img.shape[:2]; top = y + head + (tall - h) // 2
                out[top:top + h, x:x + w] = img
                strip = out[y:y + head, x:min(x + max(w, 460), W)]
                strip[:] = label(strip, caption)
                if name:
                    places[name] = [int(x), int(top), int(x + w), int(top + h)]
                x += w + pad
            y += tall + head + g
        return out, places

    def save(self, path):
        """Writes the PNG, with the places of the named pictures in its `views` text."""
        import json
        from PIL.PngImagePlugin import PngInfo
        img, places = self.compose()
        info = PngInfo(); info.add_text('views', json.dumps(places))
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, pnginfo=info, optimize=True)


def views_of(path):
    """{name: picture} of a sheet written by Sheet.save."""
    import json
    im = Image.open(path)
    places = json.loads(im.text['views']); im = im.convert('RGB')
    return {k: im.crop(tuple(b)) for k, b in places.items()}


def grid(images, cols, gap=8):
    """Pictures of different sizes in one block of equal cells."""
    h, w = max(i.shape[0] for i in images), max(i.shape[1] for i in images)
    rows = -(-len(images) // cols)
    out = np.broadcast_to(BG, (rows * (h + gap) - gap, cols * (w + gap) - gap, 3)).copy()
    for k, i in enumerate(images):
        y, x = (k // cols) * (h + gap) + (h - i.shape[0]) // 2, (k % cols) * (w + gap) + (w - i.shape[1]) // 2
        out[y:y + i.shape[0], x:x + i.shape[1]] = i
    return out


def plate(res, path, workers=6):
    """The plate of a tooth type: outer surface, close-ups, dentin, pulp in the clear tooth, and sections."""
    from concurrent.futures import ThreadPoolExecutor
    P, F, g, info, tooth = res['patches'], res['fields'], res['grid'], res['info'], res['tooth']
    upper, cusped = info['arch'] == 'upper', info['family'] in ('premolar', 'molar')
    named = {'facial': 'buccal' if cusped else 'labial', 'occlusal': 'occlusal' if cusped else 'incisal'}
    five = ('facial', 'mesial', 'lingual', 'distal', 'occlusal')
    crown, skin, inner = ('enamel_surface',), ('enamel_surface', 'root_surface'), ('dej', 'root_surface')
    V = lambda n, *a, **k: view(n, upper, *a, **k)
    jobs = []
    say = lambda f, *a, **k: jobs.append((f, a, k)) or len(jobs) - 1

    def close(n, turn, lift, text):
        w = V(n, turn, lift, crown_up=True)
        return say(render, P, skin, w, 0.018, extent(P, crown, w)), text, None
    r1 = [(say(render, P, skin, V(n), 0.03), named.get(n, n), n) for n in five]
    top = extent(P, crown, V('occlusal'))
    if cusped:
        r2 = [(say(render, P, crown, V('occlusal'), 0.015, top), 'occlusal table', 'table'), (say(contours, P, V('occlusal'), 0.015, top), 'contour lines every 0.25 mm', None),
              close('facial', 25, 42, 'from the buccal'), close('lingual', 25, 42, 'from the lingual')]
    else:
        r2 = [close('facial', 0, 0, 'labial surface'), close('lingual', 0, 0, 'lingual surface'), close('facial', 38, 20, 'from the labial'), close('lingual', 32, 28, 'from the lingual')]
    r3 = [(say(render, P, inner, V(n), 0.03), 'enamel removed' if i == 0 else '', None) for i, n in enumerate(five)]
    r4 = [(say(glass, P, V(n), 0.03, None, crown if n == 'occlusal' else skin), 'pulp' if i == 0 else '', None) for i, n in enumerate(five)]
    s = tooth.section or {}
    zs = [z for z in s.get('z', (6, 5, 4, 3, 2, 1, 0, -1, -2, -4, -6, -8, -10, -12))]
    r5 = [(say(section, F, g, axis, along(tooth, F, g, axis, stations, info['family'] == 'canine'), 0.022, upper), text, 'section' if i == 0 else None)
          for i, (axis, stations, text) in enumerate(SECTIONS.get(info['key'], _FRONT))]
    lv = [say(section, F, g, 'z', z, 0.03, upper) for z in zs]
    with ThreadPoolExecutor(workers) as ex:
        done = list(ex.map(lambda j: j[0](*j[1], **j[2]), jobs))
    sheet = Sheet()
    for row in (r1, r2, r3, r4, r5):
        sheet.row([(done[i], t, n) for i, t, n in row])
    levels = [label(_pad(done[i], 34), '%+.1f' % z, 18) for i, z in zip(lv, zs)]
    sheet.row([(grid(levels, max(5, -(-len(levels) // 2))), 'levels, millimetres above (+) and below (-) the facial cervical line', None)])
    sheet.save(path)


def _pad(img, top, wide=70):
    H, W = img.shape[:2]; w = max(W, wide)
    out = np.broadcast_to(BG, (H + top, w, 3)).copy()
    out[top:, (w - W) // 2:(w - W) // 2 + W] = img
    return out

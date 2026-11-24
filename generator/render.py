"""Orthographic software renderer and section plates for designed teeth (NumPy only)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

BG = np.array([0.105, 0.115, 0.135])

# View = (image right, image up, toward camera) in the design frame (mesial, facial, occlusal).
# Upper right teeth are drawn root-up, lower right teeth crown-up, as in anatomy atlases.
VIEWS_UPPER = {
    'facial':  ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    'lingual': ((-1, 0, 0), (0, 0, -1), (0, -1, 0)),
    'mesial':  ((0, -1, 0), (0, 0, -1), (1, 0, 0)),
    'distal':  ((0, 1, 0), (0, 0, -1), (-1, 0, 0)),
    'incisal': ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
}
VIEWS_LOWER = {
    'facial':  ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    'lingual': ((-1, 0, 0), (0, 0, 1), (0, -1, 0)),
    'mesial':  ((0, -1, 0), (0, 0, 1), (1, 0, 0)),
    'distal':  ((0, 1, 0), (0, 0, 1), (-1, 0, 0)),
    'incisal': ((1, 0, 0), (0, -1, 0), (0, 0, 1)),
}


def oblique(view, yaw_deg, pitch_deg):
    """Rotate a view's camera about its up axis (yaw) and right axis (pitch)."""
    r, u, t = [np.array(a, float) for a in view]
    y = np.radians(yaw_deg); p = np.radians(pitch_deg)
    r2 = np.cos(y) * r - np.sin(y) * t
    t2 = np.sin(y) * r + np.cos(y) * t
    u2 = np.cos(p) * u - np.sin(p) * t2
    t3 = np.sin(p) * u + np.cos(p) * t2
    return (tuple(r2), tuple(u2), tuple(t3))


def rasterize(V, N, F, view, px=0.03, bounds=None, pad=0.5, ss=2):
    """Returns (normal image in camera frame, depth, valid mask, bounds)."""
    r, u, t = [np.array(a, float) for a in view]
    X = V @ r; Y = V @ u; Z = V @ t
    if bounds is None:
        bounds = (X.min() - pad, X.max() + pad, Y.min() - pad, Y.max() + pad)
    x0, x1, y0, y1 = bounds
    q = px / ss
    W = int(np.ceil((x1 - x0) / q)); H = int(np.ceil((y1 - y0) / q))
    sx = (X - x0) / q; sy = (y1 - Y) / q
    fx = sx[F]; fy = sy[F]; fz = Z[F]
    # cull triangles facing away
    area = (fx[:, 1] - fx[:, 0]) * (fy[:, 2] - fy[:, 0]) - (fx[:, 2] - fx[:, 0]) * (fy[:, 1] - fy[:, 0])
    keep = np.abs(area) > 1e-9
    fx, fy, fz, Fk, area = fx[keep], fy[keep], fz[keep], F[keep], area[keep]
    minx = np.floor(fx.min(1)).astype(int); maxx = np.floor(fx.max(1)).astype(int)
    miny = np.floor(fy.min(1)).astype(int); maxy = np.floor(fy.max(1)).astype(int)
    K = int(max((maxx - minx).max(), (maxy - miny).max())) + 1
    depth = np.full(H * W, -1e9); fid = np.full(H * W, -1, np.int64)
    b0 = np.zeros(H * W, np.float32); b1 = np.zeros(H * W, np.float32)
    cand = []
    for dyi in range(K):
        py = miny + dyi
        oky = (py <= maxy) & (py >= 0) & (py < H)
        for dxi in range(K):
            pxx = minx + dxi
            ok = oky & (pxx <= maxx) & (pxx >= 0) & (pxx < W)
            if not ok.any():
                continue
            i = np.nonzero(ok)[0]
            cx = pxx[i] + 0.5; cy = py[i] + 0.5
            w0 = ((fx[i, 1] - cx) * (fy[i, 2] - cy) - (fx[i, 2] - cx) * (fy[i, 1] - cy)) / area[i]
            w1 = ((fx[i, 2] - cx) * (fy[i, 0] - cy) - (fx[i, 0] - cx) * (fy[i, 2] - cy)) / area[i]
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            i = i[ins]; w0 = w0[ins]; w1 = w1[ins]; w2 = w2[ins]
            zz = w0 * fz[i, 0] + w1 * fz[i, 1] + w2 * fz[i, 2]
            cand.append((py[i] * W + pxx[i], zz, i, w0.astype(np.float32), w1.astype(np.float32)))
    if cand:
        pix = np.concatenate([c[0] for c in cand]); zz = np.concatenate([c[1] for c in cand])
        ii = np.concatenate([c[2] for c in cand]); a0 = np.concatenate([c[3] for c in cand]); a1 = np.concatenate([c[4] for c in cand])
        order = np.argsort(zz, kind='stable')
        pix, zz, ii, a0, a1 = pix[order], zz[order], ii[order], a0[order], a1[order]
        depth[pix] = zz; fid[pix] = ii; b0[pix] = a0; b1[pix] = a1
    valid = fid >= 0
    nimg = np.zeros((H * W, 3))
    tri = Fk[fid[valid]]
    w0 = b0[valid][:, None]; w1 = b1[valid][:, None]
    nn = w0 * N[tri[:, 0]] + w1 * N[tri[:, 1]] + (1 - w0 - w1) * N[tri[:, 2]]
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    nimg[valid] = np.stack([nn @ r, nn @ u, nn @ t], axis=1)
    return nimg.reshape(H, W, 3), depth.reshape(H, W), valid.reshape(H, W), bounds


def shade(nimg, valid, tint=(0.94, 0.915, 0.86), gloss=0.28, power=48):
    n = nimg.copy(); n[..., 2] = np.abs(n[..., 2])
    L1 = np.array([-0.50, 0.55, 0.67]); L1 /= np.linalg.norm(L1)
    L2 = np.array([0.75, -0.15, 0.45]); L2 /= np.linalg.norm(L2)
    L3 = np.array([0.0, -0.8, 0.3]); L3 /= np.linalg.norm(L3)
    d1 = np.clip(n @ L1, 0, 1); d2 = np.clip(n @ L2, 0, 1); d3 = np.clip(n @ L3, 0, 1)
    Hh = L1 + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spec = np.clip(n @ Hh, 0, 1) ** power
    rim = (1 - n[..., 2]) ** 3
    lum = 0.16 + 0.70 * d1 + 0.20 * d2 + 0.10 * d3 - 0.10 * rim
    img = lum[..., None] * np.array(tint)[None, None, :] + gloss * spec[..., None]
    return np.clip(img, 0, 1)


def down(img, ss):
    if ss == 1:
        return img
    H, W = img.shape[:2]; H2, W2 = H // ss, W // ss
    return img[:H2 * ss, :W2 * ss].reshape(H2, ss, W2, ss, -1).mean(axis=(1, 3))


TINTS = {'enamel': (0.95, 0.94, 0.90), 'dentin': (0.93, 0.80, 0.56), 'pulp': (0.80, 0.25, 0.24),
         'surface': (0.94, 0.915, 0.86)}


def render_mesh(m, view, px=0.03, bounds=None, tint=TINTS['surface'], ss=2, gloss=0.28):
    nimg, depth, valid, bounds = rasterize(m['v'], m['n'], m['f'], view, px, bounds, ss=ss)
    img = shade(nimg, valid, tint, gloss)
    img = np.where(valid[..., None], img, BG[None, None, :])
    return down(img, ss), down(valid[..., None].astype(float), ss)[..., 0], bounds


def relief(m, view, px=0.03, bounds=None, step=0.25, ss=2):
    """Shaded view with contour lines of equal height towards the camera every `step` mm (bold every
    fourth): reads an occlusal table's ridges, fossae and grooves the way a contour map reads terrain."""
    nimg, depth, valid, bounds = rasterize(m['v'], m['n'], m['f'], view, px, bounds, ss=ss)
    img = np.where(valid[..., None], shade(nimg, valid), BG[None, None, :])
    for stp, dark in ((step, 0.62), (4 * step, 0.30)):
        lev = np.floor(depth / stp)
        e = np.zeros(valid.shape, bool)
        e[:-1] |= lev[:-1] != lev[1:]; e[:, :-1] |= lev[:, :-1] != lev[:, 1:]
        e &= valid; e[:-1] &= valid[1:]; e[:, :-1] &= valid[:, 1:]
        img = np.where(e[..., None], img * dark, img)
    return down(img, ss)


def render_layers(meshes, view, px=0.03, bounds=None, alphas=(('pulp', 1.0), ('dentin', 0.55), ('enamel', 0.38)), ss=2):
    """Nested translucent layers drawn back to front (pulp inside dentin inside enamel)."""
    if bounds is None:
        r, u, t = [np.array(a, float) for a in view]
        allv = np.concatenate([meshes[k]['v'] for k, _ in alphas])
        X = allv @ r; Y = allv @ u
        bounds = (X.min() - 0.5, X.max() + 0.5, Y.min() - 0.5, Y.max() + 0.5)
    out = None
    for name, alpha in alphas:
        img, cov, _ = render_mesh(meshes[name], view, px, bounds, TINTS[name], ss, gloss=0.18)
        if out is None:
            out = np.broadcast_to(BG, img.shape).copy()
        a = (cov * alpha)[..., None]
        out = out * (1 - a) + img * a
    return out, bounds


def section_image(fields, grid, axis, coord, px=0.02, flip_v=False, flip_h=False):
    """Coloured tissue section. axis: 'x' (labiolingual section, plane x = coord),
    'y' (mesiodistal section) or 'z' (horizontal section)."""
    i = {'x': 0, 'y': 1, 'z': 2}[axis]
    axes = [grid.xs, grid.ys, grid.zs]
    k = (coord - axes[i][0]) / grid.h
    k0 = int(np.clip(np.floor(k), 0, len(axes[i]) - 2)); w = float(k - k0)
    def cut(f):
        a = np.take(f, k0, axis=i); b = np.take(f, k0 + 1, axis=i)
        return a * (1 - w) + b * w
    zoom = grid.h / px
    col = {'enamel': np.array([0.96, 0.96, 0.93]), 'dentin': np.array([0.90, 0.74, 0.48]), 'pulp': np.array([0.78, 0.22, 0.22])}
    img = None
    for name in ('enamel', 'dentin', 'pulp'):
        s = ndi.zoom(cut(fields[name]), zoom, order=1)
        a = np.clip(0.5 - s / (1.5 * px), 0, 1)[..., None]
        if img is None:
            img = np.broadcast_to(BG, s.shape + (3,)).copy()
        img = img * (1 - a) + col[name] * a
    # orient: rows = second axis descending
    img = np.transpose(img, (1, 0, 2))[::-1]
    if flip_v: img = img[::-1]
    if flip_h: img = img[:, ::-1]
    return img


def curved_section(fields, grid, kind, path, px=0.02, flip_v=False, flip_h=False):
    """Coloured tissue section on a surface that follows the canals, so a curved canal shows from
    orifice to apex. kind 'fl': faciolingual section at x = path(z). kind 'md': mesiodistal section
    at y = path(x, z)."""
    zs = np.arange(grid.zs[0], grid.zs[-1], px)
    if kind == 'fl':
        us = np.arange(grid.ys[0], grid.ys[-1], px)
        U, Z = np.meshgrid(us, zs, indexing='xy')
        Y = U
        if getattr(path, '__code__', None) is not None and path.__code__.co_argcount == 2:
            X = np.asarray(path(U, Z), float)          # the plane may step between canals: x = path(y, z)
        else:
            X = np.broadcast_to(np.asarray(path(zs), float)[:, None], U.shape)
    else:
        us = np.arange(grid.xs[0], grid.xs[-1], px)
        U, Z = np.meshgrid(us, zs, indexing='xy')
        X = U; Y = path(U, Z)
    idx = np.stack([(X - grid.lo[0]) / grid.h, (Y - grid.lo[1]) / grid.h, (Z - grid.lo[2]) / grid.h])
    col = {'enamel': np.array([0.96, 0.96, 0.93]), 'dentin': np.array([0.90, 0.74, 0.48]), 'pulp': np.array([0.78, 0.22, 0.22])}
    img = np.broadcast_to(BG, U.shape + (3,)).copy()
    for name in ('enamel', 'dentin', 'pulp'):
        s = ndi.map_coordinates(fields[name], idx, order=1, mode='nearest')
        a = np.clip(0.5 - s / (1.5 * px), 0, 1)[..., None]
        img = img * (1 - a) + col[name] * a
    img = img[::-1]
    if flip_v: img = img[::-1]
    if flip_h: img = img[:, ::-1]
    return img


def _font(size):
    for p in ('/System/Library/Fonts/Helvetica.ttc', '/System/Library/Fonts/SFNS.ttf', '/Library/Fonts/Arial.ttf'):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def label(img, text, size=18):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((8, 6), text, fill=(205, 210, 220), font=_font(size))
    return np.asarray(im).astype(float) / 255


def hstack(images, gap=8):
    h = max(im.shape[0] for im in images)
    out = []
    for im in images:
        p = np.broadcast_to(BG, (h, im.shape[1], 3)).copy()
        o = (h - im.shape[0]) // 2
        p[o:o + im.shape[0]] = im
        out.append(p); out.append(np.broadcast_to(BG, (h, gap, 3)).copy())
    return np.concatenate(out[:-1], axis=1)


def vstack(images, gap=8):
    w = max(im.shape[1] for im in images)
    out = []
    for im in images:
        p = np.broadcast_to(BG, (im.shape[0], w, 3)).copy()
        o = (w - im.shape[1]) // 2
        p[:, o:o + im.shape[1]] = im
        out.append(p); out.append(np.broadcast_to(BG, (gap, w, 3)).copy())
    return np.concatenate(out[:-1], axis=0)


def save(img, path):
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(path)

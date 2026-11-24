"""Writes STL files from the designed teeth's glTF models, in millimetres, in each tooth's own frame.

    python3 -B tools/export_stl.py [--dataset DIR] [--out DIR] [--level display|detail] [--detail-root DIR] [--tissues] [NN ...]

By default it writes one closed whole-tooth surface for every tooth (the enamel surface joined to the root
surface) from the display level (0.10 mm), as <out>/teeth/NN_<name>/tooth_NN_display.stl, the layout of the
dataset, so that the files can be unpacked beside the glTF models. --out defaults to stl/ in the repository.

--tissues writes the enamel, dentin and pulp solids instead: tooth_NN_<level>_enamel.stl, _dentin.stl and
_pulp.stl. Each is closed and they fit together exactly: the dentin solid is hollow where the pulp is, and the
enamel solid sits on the dentin along the enamel-dentin junction.

--level detail reads the 0.05 mm models, tooth_NN_detail.glb, which are not in the repository: they come from
a build or, once there is a release, from the detail release archive. Unpack that into the dataset folder, or
give the folder it was unpacked into with --detail-root.

NN limits the export to those Universal numbers (1-32). Coordinates are those stored in the glTF file:
millimetres, right-handed, +Y facial, +Z occlusal, origin on the root axis at the facial cervical line (the
glTF root node's conversion to metres and Y-up is not applied). Only NumPy is needed.
"""
import os, sys, json, struct, argparse
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'generator'))
import common as C                    # the tooth folder names (standard library only)
INTERFACES = ('enamel_surface', 'root_surface', 'dej', 'pulp_wall')
# solid -> interfaces that bound it; False = the interface's winding faces into the solid and is reversed
# (the glTF stores each interface with its normal pointing from the inner tissue to the outer one)
SOLIDS = {'whole': (('enamel_surface', True), ('root_surface', True)),
          'enamel': (('enamel_surface', True), ('dej', False)),
          'dentin': (('root_surface', True), ('dej', True), ('pulp_wall', False)),
          'pulp': (('pulp_wall', True),)}
FACET = np.dtype([('normal', '<f4', (3,)), ('vertices', '<f4', (3, 3)), ('attribute', '<u2')])


def read_glb(path, normals=False):
    """{interface: (vertices float32 (n, 3) in mm, triangles uint32 (m, 3)[, normals float32 (n, 3)])} and the glTF
    document."""
    with open(path, 'rb') as fh:
        b = fh.read()
    magic, _, total = struct.unpack('<4sII', b[:12])
    if magic != b'glTF' or total != len(b):
        raise ValueError('not a complete glTF binary file: %s' % path)
    jl, _ = struct.unpack('<I4s', b[12:20]); doc = json.loads(b[20:20 + jl]); off = 20 + jl
    bl, _ = struct.unpack('<I4s', b[off:off + 8]); blob = b[off + 8:off + 8 + bl]

    def acc(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
        n = {'VEC3': 3, 'SCALAR': 1}[a['type']]
        arr = np.frombuffer(blob, {5126: '<f4', 5125: '<u4'}[a['componentType']], a['count'] * n, v.get('byteOffset', 0))
        return arr.reshape(-1, 3) if n == 3 else arr
    out = {}
    for m in doc['meshes']:
        p = m['primitives'][0]
        out[m['name']] = (acc(p['attributes']['POSITION']), acc(p['indices']).reshape(-1, 3)) + ((acc(p['attributes']['NORMAL']),) if normals else ())
    return out, doc


def facets(meshes, solid):
    """Triangle corners (m, 3, 3) of one solid, wound so that each triangle faces out of it."""
    parts = []
    for name, outward in SOLIDS[solid]:
        v, f = meshes[name]
        parts.append(v[f if outward else f[:, ::-1]])
    return np.concatenate(parts)


def stl_bytes(tri, header):
    """Binary STL: an 80-byte header, the facet count, then one normal, three corners and a zero attribute per facet."""
    a, b, c = (tri[:, i].astype(np.float64) for i in range(3))
    n = np.cross(b - a, c - a)
    length = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(length > 0, n / np.where(length > 0, length, 1.0), 0.0)
    rec = np.zeros(len(tri), FACET)
    rec['normal'] = n.astype('<f4'); rec['vertices'] = tri.astype('<f4')
    head = header.encode('ascii')[:80].ljust(80, b' ')
    return head + struct.pack('<I', len(tri)) + rec.tobytes()


def read_stl(path):
    """Triangle corners (m, 3, 3) float32 and normals (m, 3) of a binary STL file."""
    with open(path, 'rb') as fh:
        b = fh.read()
    count = struct.unpack('<I', b[80:84])[0]
    if len(b) != 84 + 50 * count:
        raise ValueError('not a binary STL file of %d facets: %s' % (count, path))
    rec = np.frombuffer(b, FACET, count, 84)
    return rec['vertices'].copy(), rec['normal'].copy()


def check(tri):
    """Closed, consistently oriented, positive volume. Corners are welded where their coordinates are identical,
    as an STL reader does. Every edge must be met by as many triangles running one way along it as the other
    (two for an ordinary edge; four where two sheets of the surface touch along an edge)."""
    pts = tri.reshape(-1, 3)
    _, vid = np.unique(pts.view(np.dtype((np.void, pts.dtype.itemsize * 3))).ravel(), return_inverse=True)
    vid = vid.reshape(-1, 3).astype(np.int64)
    e = np.concatenate([vid[:, [0, 1]], vid[:, [1, 2]], vid[:, [2, 0]]])
    lo, hi = e.min(axis=1), e.max(axis=1)
    sign = np.where(e[:, 0] < e[:, 1], 1, -1)
    key = lo * (int(vid.max()) + 1) + hi
    order = np.argsort(key, kind='stable'); key = key[order]; sign = sign[order]
    starts = np.r_[0, np.nonzero(np.diff(key))[0] + 1]
    counts = np.diff(np.r_[starts, len(key)])
    balance = np.add.reduceat(sign, starts)
    t = tri.astype(np.float64)
    volume = float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0)
    return dict(triangles=int(len(tri)), vertices=int(vid.max()) + 1, edges=int(len(starts)),
                boundary_edges=int((counts == 1).sum()), unbalanced_edges=int((balance != 0).sum()),
                edges_met_by_more_than_two=int((counts > 2).sum()),
                closed=bool((counts >= 2).all()), oriented=bool((balance == 0).all()),
                volume_mm3=volume, bounds_mm=[[float(x) for x in pts.min(axis=0)], [float(x) for x in pts.max(axis=0)]])


def tooth_folders(dataset):
    """{Universal number: relative folder 'teeth/NN_<name>'} of the teeth whose folder is in the dataset, named as
    common.tooth_folder names them. Relative paths use forward slashes on every system, as SHA256SUMS and the
    release archives do."""
    return {num: rel for num, rel in C.tooth_folders().items() if os.path.isdir(local(dataset, rel))}


local = C.local


def stl_name(num, level, solid):
    return 'tooth_%02d_%s.stl' % (num, level) if solid == 'whole' else 'tooth_%02d_%s_%s.stl' % (num, level, solid)


def export(dataset, out, level='display', solids=('whole',), numbers=None, detail_root=None, quiet=False):
    """Writes the STL files and returns [(relative path, check result)]."""
    written = []
    folders = tooth_folders(dataset)
    unknown = sorted(set(numbers or ()) - set(folders))
    if unknown:
        raise ValueError('no tooth folder for Universal number(s) %s; the teeth are numbered 1-32' % ', '.join(map(str, unknown)))
    for num, folder in sorted(folders.items()):
        if numbers and num not in numbers:
            continue
        base = detail_root if level == 'detail' and detail_root else dataset
        glb = local(base, folder + '/tooth_%02d_%s.glb' % (num, level))
        if not os.path.exists(glb):
            raise FileNotFoundError(('%s is missing: the detail models are not in the repository; unpack the detail release archive into the '
                                     'dataset folder or give its folder with --detail-root' % glb) if level == 'detail' else '%s is missing' % glb)
        meshes, doc = read_glb(glb)
        os.makedirs(local(out, folder), exist_ok=True)
        for solid in solids:
            tri = facets(meshes, solid)
            what = 'whole tooth' if solid == 'whole' else solid
            header = 'ToothForm Designed Teeth #%d %s, %s, mm. Designed, not a scan.' % (num, what, level)
            if len(header) > 80:
                raise ValueError('STL header longer than 80 characters: %r' % header)
            rel = folder + '/' + stl_name(num, level, solid)
            with open(local(out, rel), 'wb') as fh:
                fh.write(stl_bytes(tri, header))
            result = check(tri)
            written.append((rel, result))
            if not quiet:
                print('%-44s %8d triangles  closed %-5s oriented %-5s volume %8.2f mm3' % (rel, result['triangles'], result['closed'], result['oriented'], result['volume_mm3']), flush=True)
    return written


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Writes binary STL files from the designed teeth\'s glTF models, in millimetres in each '
                                 'tooth\'s own frame: one closed whole-tooth surface per tooth by default, or with --tissues the '
                                 'enamel, dentin and pulp solids, which fit together exactly. Needs only NumPy. Exits 1 if a '
                                 'file is not closed and consistently oriented.')
    ap.add_argument('numbers', nargs='*', type=int, help='Universal numbers (1-32); default all')
    ap.add_argument('--dataset', default=REPO, help='dataset folder (default: this repository)')
    ap.add_argument('--out', default=os.path.join(REPO, 'stl'), help='output folder (default: stl/ in the repository)')
    ap.add_argument('--level', choices=('display', 'detail'), default='display')
    ap.add_argument('--detail-root', help='folder the detail release archive was unpacked into, if not the dataset')
    ap.add_argument('--tissues', action='store_true', help='write the enamel, dentin and pulp solids instead of the whole tooth')
    a = ap.parse_args()
    try:
        res = export(a.dataset, a.out, a.level, ('enamel', 'dentin', 'pulp') if a.tissues else ('whole',), set(a.numbers), a.detail_root)
    except (FileNotFoundError, ValueError) as e:
        sys.exit('export_stl: %s' % e)
    bad = [r for r, c in res if not (c['closed'] and c['oriented'] and c['volume_mm3'] > 0)]
    print('%d STL files written to %s%s' % (len(res), a.out, '' if not bad else '; NOT closed and oriented: %s' % bad))
    sys.exit(1 if bad else 0)

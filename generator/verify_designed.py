"""Verification pass over the designed teeth: a generator build, or the dataset in the repository.

    python3 -B generator/verify_designed.py --src BUILD_DIR [--relief] [--json OUT]
    python3 -B generator/verify_designed.py --dataset REPO_DIR [--detail DIR] [--relief] [--json OUT]

--src reads a build folder as build_designed.py writes it (<key>/<key>_design.json, tooth_NN_<level>.glb).
--dataset reads the dataset's layout instead (designs/<key>/ and teeth/NN_<name>/). It needs every model, display
and detail, and stops before any check if one is missing: the detail models are not in the repository, so unpack
the detail release archive into the tooth folders or give the folder it was unpacked into with --detail.

Checks, for each tooth type (the mesh, thickness, mirror and relief checks read the model files themselves; the
dimension, form and canal checks use the measurements that measure.py recorded in each design record, and the
open-edge count is the builder's closure report):
  dimensions   crown, root and cervix dimensions and the cervical-line curvature lie between Wheeler's
               table and Woelfel's measured averages (0.2 mm tolerance; 0.35 mm for the curvature)
  form         the contact areas and the facial and lingual crests of curvature sit in the thirds of the
               crown where the textbooks place them
  meshes       every tissue is closed (each edge shared by exactly two triangles) and each interface is one
               connected piece, at both levels of detail; the pulp wall being one piece means every canal
               reaches its chamber
  enamel       no thin spot in the occlusal or incisal half of the crown, and nowhere without thickness beside the
               cervical line, where it tapers to a thin edge
  dentin       the pulp is nowhere closer than 0.8 mm to the enamel-dentin junction or 0.25 mm to the root
               surface, except within 1 mm of an apical foramen, where the canal runs out to it
  canals       each canal ends 0.3-1.5 mm short of its root apex, at its foramen, and its diameters, measured
               1 to 5 mm from the apex, do not narrow towards the crown by more than 0.10 mm. Where a canal's
               root has no separate apex (the fused roots of the third molars) the distance is taken to the
               one apex of the root body
  mirror       the left tooth is the right tooth mirrored exactly, with the mesial axis recorded
  materials    the material block is attached to the model file
  occlusal     premolars and molars: the fine relief of the occlusal table (grooves, pits, wrinkling) is
               between 0.75 and 1.6 times that of the mandibular first molar, the approved reference
  checksums    with --dataset only: every model file (display and detail) matches SHA256SUMS
With --relief each type is also built twice at 0.1 mm, with and without its seeded irregularity, and the
difference is measured on each layer. Prints a table and writes verification.json: to --json, or by default to
<src>/comparison/verification.json for a build (make_library.py copies it from there) and nowhere for a
dataset. The dataset's literature/comparison/verification.json is the --src --relief run over the build.
Exits 1 when a check fails. The limits are this script's own working rules, not published standards.
"""
import os, sys, json, re, struct, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import teeth as TEETH
import references as REFS
import common as C
from common import DIMS

INTERFACES = ('enamel_surface', 'root_surface', 'dej', 'pulp_wall')


def load_glb(path):
    with open(path, 'rb') as fh:
        b = fh.read()
    magic, _, total = struct.unpack('<4sII', b[:12])
    if magic != b'glTF' or total != len(b):
        raise SystemExit('%s is not a complete glTF binary file' % path)
    jl, _ = struct.unpack('<I4s', b[12:20]); doc = json.loads(b[20:20 + jl]); off = 20 + jl
    bl, _ = struct.unpack('<I4s', b[off:off + 8]); blob = b[off + 8:off + 8 + bl]

    def acc(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
        n = {'VEC3': 3, 'SCALAR': 1}[a['type']]
        arr = np.frombuffer(blob, {5126: '<f4', 5125: '<u4'}[a['componentType']], a['count'] * n, v['byteOffset'])
        return arr.reshape(-1, 3) if n == 3 else arr
    out = {}
    for m in doc['meshes']:
        p = m['primitives'][0]
        out[m['name']] = dict(v=acc(p['attributes']['POSITION']), n=acc(p['attributes']['NORMAL']), depth=acc(p['attributes']['_DEPTH']),
                              f=acc(p['indices']).reshape(-1, 3))
    return doc, out


def pieces(m):
    """Number of connected pieces of a mesh (triangles joined through shared vertices)."""
    f = m['f'].astype(np.int64); nv = len(m['v'])
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv)), directed=False)
    used = np.unique(lab[f[:, 0]])
    return int(len(used))


def table_range(key, m):
    """{measurement: (lowest, highest)} over Wheeler's and Woelfel's values for a tooth type with the measurements m.
    Wheeler's table for a mandibular molar gives one root length without naming the root, so it stands for each
    root; a tooth built with fused roots is compared with every root length the tables give."""
    out = {}
    def widen(k, v):
        lo, hi = out.get(k, (v, v)); out[k] = (min(lo, v), max(hi, v))
    per_root = 'mesial_root_length' in m
    for k, v, sp, source, note in REFS.R.get(key, []):
        s = source.lower()
        if not ('wheeler' in s or 'woelfel' in s or 'grawish' in s):
            continue
        if key.startswith('man_m') and k in ('root_length_mean', 'mesial_root_length', 'distal_root_length') and not per_root:
            widen('root_length', v)
        elif key.startswith('man_m') and k == 'root_length_mean' and 'wheeler' in s:
            widen('mesial_root_length', v); widen('distal_root_length', v)
        elif k in DIMS:
            widen(k, v)
    return out


# Where the textbooks place the contact areas and the crests of curvature, as thirds of the crown's height
# (the form facts are recorded with their sources in references.MORPHOLOGY; "junction" is the junction of the
# incisal or occlusal third with the middle third). Each band is widened by 3% of the crown's height.
THIRDS = dict(incisal=(0.637, 1.0), junction=(0.567, 0.767), middle=(0.303, 0.697), cervical=(0.0, 0.363))
CONTACTS = {'max_central': ('incisal', 'junction'), 'max_lateral': ('junction', 'middle'), 'max_canine': ('junction', 'middle'),
            'man_central': ('incisal', 'incisal'), 'man_lateral': ('incisal', 'incisal'), 'man_canine': ('incisal', 'junction'),
            'max_pm1': ('middle', 'middle'), 'max_pm2': ('middle', 'middle'), 'man_pm1': ('middle', 'middle'), 'man_pm2': ('middle', 'middle'),
            'max_m1': ('junction', 'middle'), 'max_m2': ('junction', 'middle'), 'max_m3': ('junction', 'middle'),
            'man_m1': ('junction', 'middle'), 'man_m2': ('junction', 'middle'), 'man_m3': ('junction', 'middle')}


def form_check(key, family, m):
    """Contact areas and crests of curvature against the textbook thirds. The contact is taken as the most
    mesial or distal point of the crown, which on a nearly straight outline (the mandibular canine's mesial
    side) can sit a millimetre from where the eye would put it."""
    H = m['crown_length']; out = {}; bad = []
    want = dict(contact_mesial_height=CONTACTS[key][0], contact_distal_height=CONTACTS[key][1], facial_crest_height='cervical',
                lingual_crest_height='cervical' if family in ('incisor', 'canine') else 'middle')
    for k, third in want.items():
        f = m[k] / H; lo, hi = THIRDS[third]
        out[k] = dict(mm=round(m[k], 2), share_of_crown=round(f, 3), expected=third)
        if not lo <= f <= hi:
            bad.append('%s at %.0f%% of the crown, expected the %s' % (k, 100 * f, third + (' third' if third != 'junction' else ' of two thirds')))
    if key == 'man_pm1' and not m['contact_distal_height'] > m['contact_mesial_height']:
        bad.append('the distal contact should be more occlusal than the mesial on the mandibular first premolar')
    if family == 'molar' and not m['contact_mesial_height'] > m['contact_distal_height']:
        bad.append('the mesial contact should be more occlusal than the distal on a molar')
    return out, bad


def occlusal_relief(es, cell=0.15):
    """Fine relief of an occlusal table (mm): the enamel surface seen from above, minus the same height map smoothed
    over about a millimetre, inside the outline drawn in by 1.2 mm. Grooves, pits, supplemental grooves and the
    seeded wrinkling all count; the broad cusp forms do not."""
    from scipy import ndimage as ndi
    v = es['v']; v = v[v[:, 2] > v[:, 2].max() - 3.5]
    ix = ((v[:, 0] - v[:, 0].min()) / cell).astype(int); iy = ((v[:, 1] - v[:, 1].min()) / cell).astype(int)
    H = np.full((ix.max() + 1, iy.max() + 1), -np.inf); np.maximum.at(H, (ix, iy), v[:, 2])
    have = np.isfinite(H)
    solid = ndi.binary_fill_holes(ndi.binary_closing(have, iterations=2))
    near = ndi.distance_transform_edt(~have, return_distances=False, return_indices=True)
    H = H[near[0], near[1]]                                    # empty cells take the nearest height
    table = ndi.binary_erosion(solid, iterations=int(round(1.2 / cell)))
    w = ndi.gaussian_filter(solid.astype(float), 0.5 / cell)
    smooth = ndi.gaussian_filter(np.where(solid, H, 0.0), 0.5 / cell) / np.maximum(w, 1e-6)
    hp = (H - smooth)[table]
    return dict(rms=round(float(np.sqrt((hp ** 2).mean())), 4), p95=round(float(np.percentile(np.abs(hp), 95)), 3),
                deepest=round(float(-hp.min()), 3), table_mm2=round(float(table.sum() * cell * cell), 1))


def edge_taper(es):
    """The least thickness of the enamel for each millimetre from its cervical edge, 0.02 to 0.3 mm from that edge (mm per
    mm). Near nothing, the enamel surface and the junction would lie on one another there."""
    from scipy.spatial import cKDTree
    f = es['f'].astype(np.int64)
    e, n = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
    d = cKDTree(es['v'][np.unique(e[n == 1])]).query(es['v'])[0]
    near = (d > 0.02) & (d < 0.3)
    return float((es['depth'][near] / d[near]).min())


class Build:
    """A build folder as build_designed.py writes it."""
    def __init__(self, src):
        self.src = src

    def file(self, key, name):
        return os.path.join(self.src, key, name)

    def design(self, key):
        return self.file(key, '%s_design.json' % key)

    def glb(self, key, num, lod):
        return self.file(key, 'tooth_%02d_%s.glb' % (num, lod))


class Dataset:
    """The dataset's layout: designs/<key>/<key>_design.json and teeth/NN_<name>/tooth_NN_<level>.glb. The detail
    files may be in another folder with the same teeth/ layout (an unpacked release archive)."""
    def __init__(self, root, detail=None):
        self.root, self.detail = root, detail

    def design(self, key):
        return os.path.join(self.root, 'designs', key, '%s_design.json' % key)

    def rel(self, num, lod):
        return C.tooth_folder(num) + '/tooth_%02d_%s.glb' % (num, lod)

    def glb(self, key, num, lod):
        base = self.detail if lod == 'detail' and self.detail else self.root
        return C.local(base, self.rel(num, lod))


def read_sums(path):
    """{relative path: SHA-256} from a SHA256SUMS file."""
    sums = {}
    with open(path, encoding='utf-8') as fh:
        for line in fh.read().splitlines():
            m = re.match(r'([0-9a-f]{64})  (\S.*)$', line)
            if m:
                sums[m.group(2)] = m.group(1)
    return sums


def checksum_check(key, layout, sums, note):
    """The type's display models, and its detail models where present, against SHA256SUMS."""
    info = TEETH.info(key); ok = True
    for num in (info['universal'], info['universal_left']):
        for lod in ('display', 'detail'):
            rel, path = layout.rel(num, lod), layout.glb(key, num, lod)
            if not os.path.exists(path):
                if lod == 'display':
                    ok = False; note('missing: ' + rel)
                continue
            if sums.get(rel) != C.sha256(path):
                ok = False; note('%s: %s' % (rel, 'not listed in SHA256SUMS' if rel not in sums else 'SHA-256 differs from SHA256SUMS'))
    return ok


def check_type(key, layout, sums=None):
    info = TEETH.info(key)
    rep = C.upgrade(C.read_json(layout.design(key))); m = rep['measurements_mm']
    res = dict(type_key=key, type_name=info['type_name'], notes=[])
    note = res['notes'].append
    # ---- dimensions against the two standard tables
    bad = []
    tables = table_range(key, m)
    for k, (lo, hi) in tables.items():
        if k not in m:
            continue
        tol = 0.35 if k.startswith('cej') else 0.2
        if not (lo - tol <= m[k] <= hi + tol):
            bad.append('%s %.2f (tables %.2f-%.2f)' % (k, m[k], lo, hi))
    res['dimensions'] = not bad
    res['form_heights'], wrong = form_check(key, info['family'], m)
    res['form'] = not wrong
    for w_ in wrong:
        note('form: ' + w_)
    res['dimensions_checked'] = len([k for k in tables if k in m])
    for b in bad:
        note('dimension outside the tables: ' + b)
    # ---- meshes: closure and connectivity at both levels of detail
    ok_mesh = True
    glb = {}
    for lod in ('detail', 'display'):
        for t, c in rep[lod]['tissues'].items():
            if c['open_edges'] or c['overshared_edges']:
                ok_mesh = False; note('%s %s mesh has %d open edges and %d shared by more than two triangles' % (lod, t, c['open_edges'], c['overshared_edges']))
        doc, meshes = load_glb(layout.glb(key, info['universal'], lod))
        glb[lod] = (doc, meshes)
        for name in INTERFACES:
            n = pieces(meshes[name])
            if n != 1:
                ok_mesh = False
                note('%s %s is in %d pieces' % (lod, name, n))
                res.setdefault('pieces', {})['%s_%s' % (lod, name)] = n
    res['meshes'] = ok_mesh
    res['overshared_edges_detail'] = {t: c['overshared_edges'] for t, c in rep['detail']['tissues'].items()}
    doc, M = glb['detail']
    # ---- enamel: thinnest place in the occlusal or incisal half of the crown
    es = M['enamel_surface']
    half = es['v'][:, 2] > 0.5 * m['crown_length']
    i = int(np.argmin(np.where(half, es['depth'], 9.0)))
    res['enamel_min_occlusal_half'] = round(float(es['depth'][i]), 3); res['enamel_min_at'] = [round(float(c), 2) for c in es['v'][i]]
    res['enamel_max'] = round(float(es['depth'].max()), 3)
    if info['family'] in ('premolar', 'molar'):
        res['occlusal_relief_mm'] = occlusal_relief(glb['display'][1]['enamel_surface'])
    res['enamel_edge_taper'] = round(edge_taper(es), 3)
    res['enamel'] = res['enamel_min_occlusal_half'] >= 0.30 and res['enamel_edge_taper'] >= 0.1
    if res['enamel_edge_taper'] < 0.1:
        note('the enamel has no thin edge at the cervical line: %.3f mm per mm' % res['enamel_edge_taper'])
    if res['enamel_min_occlusal_half'] < 0.30:
        note('thin enamel %.2f mm at %s' % (res['enamel_min_occlusal_half'], res['enamel_min_at']))
    # ---- dentin around the pulp
    pw = M['pulp_wall']; away = np.ones(len(pw['v']), bool)
    for f in rep.get('foramina', []):
        away &= np.linalg.norm(pw['v'] - np.array(f, 'f4'), axis=1) > 1.0
    res['dentin_min_pulp_to_root_surface'] = round(float(pw['depth'][away].min()), 3)
    res['dentin_min_junction_to_pulp'] = round(float(M['dej']['depth'].min()), 3)
    res['dentin'] = res['dentin_min_pulp_to_root_surface'] >= 0.25 and res['dentin_min_junction_to_pulp'] >= 0.8
    if not res['dentin']:
        note('thin dentin: pulp to root surface %.2f mm, junction to pulp %.2f mm' % (res['dentin_min_pulp_to_root_surface'], res['dentin_min_junction_to_pulp']))
    # ---- canals reach the apical part of their roots
    ends = {k: v for k, v in m.items() if k.startswith('canal_end_to_apex')}
    if not ends and 'canal_length_mb' in m:          # the mandibular first molar's own measuring code records canal lengths instead
        floor = m['cusp_height_mb'] - m['cusp_to_pulp_floor']
        ends = {'canal_end_to_apex_mb': round(m['mesial_root_length'] + floor - m['canal_length_mb'], 3),
                'canal_end_to_apex_distal': round(m['distal_root_length'] + floor - m['canal_length_distal'], 3)}
    res['canal_end_to_apex'] = ends
    res['canals'] = bool(ends) and all(0.3 <= v <= 1.5 for v in ends.values())
    # ---- and taper steadily: each diameter measured 1, 2, ... 5 mm from the apex is no smaller than the one below it
    series = {}
    for k, v in m.items():
        q = re.match(r'canal_(?:(\w+?)_)?(md|bl|fl)_(\d+)mm$', k)
        if q:
            series.setdefault((q.group(1) or 'canal', q.group(2)), []).append((int(q.group(3)), v))
    widening = []; reversal = 0.0
    for (canal, way), pts in sorted(series.items()):
        pts.sort()
        for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
            reversal = max(reversal, v0 - v1)
            if v1 < v0 - 0.10:
                widening.append('%s canal %s narrows towards the crown: %.2f mm at %d mm from the apex, %.2f at %d' % (canal, way, v0, d0, v1, d1))
    res['canal_series_checked'] = len(series); res['canal_largest_reversal'] = round(reversal, 3)
    for w_ in widening:
        note(w_)
    res['canals'] = res['canals'] and not widening
    for k, v in ends.items():
        if not 0.3 <= v <= 1.5:
            note('%s = %.2f mm' % (k, v))
    # ---- the left tooth is the exact mirror
    ldoc, L = load_glb(layout.glb(key, info['universal_left'], 'detail'))
    mirror = True
    for name in INTERFACES:
        a, b = M[name], L[name]
        mirror &= a['v'].shape == b['v'].shape and bool(np.allclose(a['v'] * np.array([-1, 1, 1], 'f4'), b['v'], atol=1e-6))
        mirror &= bool(np.array_equal(a['f'][:, ::-1], b['f'])) and bool(np.allclose(a['n'] * np.array([-1, 1, 1], 'f4'), b['n'], atol=1e-6))
    ex, lex = doc['extras'], ldoc['extras']
    upper = info['arch'] == 'upper'
    mirror &= ex['side'] == 'right' and lex['side'] == 'left' and ex['mesial_axis'] == ('+X' if upper else '-X') and lex['mesial_axis'] == ('-X' if upper else '+X')
    mirror &= ex['universal'] == info['universal'] and lex['universal'] == info['universal_left']
    res['mirror'] = bool(mirror)
    if not mirror:
        note('left tooth is not an exact mirror, or its side record is wrong')
    res['materials'] = all(t in ex.get('materials', {}) for t in ('enamel', 'dentin', 'cementum', 'pulp', 'whole_tooth')) and 'modelled_relief_mm' in ex
    # ---- the dataset's model files against SHA256SUMS (dataset only)
    if sums is not None:
        res['checksums'] = checksum_check(key, layout, sums, note)
    res['volumes_mm3'] = {t: round(m['%s_volume_mm3' % t], 1) for t in ('enamel', 'dentin', 'pulp')}
    return res


def relief(key, h=0.1):
    """Size of the seeded irregularity on each layer: the built tooth against the same tooth with every ripple set to
    zero, measured where each surface lies (mm). The pulp has none. Not counted: the growth lines, which a 0.1 mm grid
    leaves out, and the cervical line's own unevenness."""
    import geom as G
    tooth = TEETH.design(key); g = G.Grid(tooth.lo, tooth.hi, h)
    Fa = tooth.fields(g)
    saved = G.Ripple.__call__, G.Ripple2D.__call__
    G.Ripple.__call__ = G.Ripple2D.__call__ = lambda self, a, b: np.zeros(np.broadcast(a, b).shape)
    try:
        Fb = TEETH.design(key).fields(g)
    finally:
        G.Ripple.__call__, G.Ripple2D.__call__ = saved
    out = {}
    z = np.broadcast_to(g.z, g.shape)
    top = float(z[Fa['outer'] < 0].max())
    for name, field, where in (('root_surface', 'outer', z < -1.0), ('crown_walls', 'outer', (z > 1.0) & (z < 3.5)), ('occlusal', 'outer', z > top - 2.2),
                               ('junction', 'body', (Fa['outer'] < -0.3) & (z > 1.0))):
        band = (np.abs(Fa[field]) < 0.6 * h) & where
        diff = (Fa[field] - Fb[field])[band]
        out[name] = dict(rms=round(float(np.sqrt((diff ** 2).mean())), 4), largest=round(float(np.abs(diff).max()), 3))
    return out


def main():
    ap = argparse.ArgumentParser(description='Verification pass over the sixteen designed tooth types, read back from a build '
                                 'folder (--src) or from the dataset in the repository (--dataset): dimensions against the two '
                                 'standard tables, textbook thirds, closed and connected meshes, enamel and dentin '
                                 'thickness, canals, mirror pairs, the material block, occlusal relief and, for a dataset, '
                                 'the checksums. Exits 1 when any check fails.')
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument('--src', help='build folder written by build_designed.py')
    where.add_argument('--dataset', help='the dataset (the repository folder)')
    ap.add_argument('--detail', help='with --dataset: folder the detail release archive was unpacked into, if not the dataset (the full check needs the detail models)')
    ap.add_argument('--relief', action='store_true', help='also measure the seeded irregularity of each layer (builds every type twice at 0.1 mm)')
    ap.add_argument('--json', help='write the result here (default: BUILD_DIR/comparison/verification.json with --src; not written with --dataset)')
    a = ap.parse_args()
    if a.detail and not a.dataset:
        ap.error('--detail goes with --dataset only: a build folder (--src) already holds its detail models')
    if a.dataset:
        layout, out_json, cols = Dataset(a.dataset, a.detail), a.json, C.DATASET_CHECKS
        sums_path = os.path.join(a.dataset, 'SHA256SUMS')
        if not os.path.exists(sums_path):
            ap.error('%s has no SHA256SUMS' % a.dataset)
        sums = read_sums(sums_path)
    else:
        layout, out_json, cols, sums = Build(a.src), a.json or os.path.join(a.src, 'comparison', 'verification.json'), C.BUILD_CHECKS, None
    missing = [k for k in TEETH.ORDER if not os.path.exists(layout.design(k))]
    if missing:
        ap.error('design record(s) missing for %s' % ', '.join(missing))
    absent = [layout.glb(k, n, lod) for k in TEETH.ORDER for n in (TEETH.info(k)['universal'], TEETH.info(k)['universal_left'])
              for lod in ('detail', 'display') if not os.path.exists(layout.glb(k, n, lod))]
    if absent:
        ap.error('%d model file(s) missing, for example %s%s' % (len(absent), absent[0], '' if not a.dataset else
                 '; the detail models are not in the repository: unpack the detail release archive into the dataset or give its folder with --detail'))
    records = {k: C.read_json(layout.design(k)) for k in TEETH.ORDER}
    state, text = C.provenance_report(records)
    if state != 'current':
        print('%s: %s' % ('NOTE' if state == 'none' else 'WARNING', text), file=sys.stderr, flush=True)
    results = []
    first = [c for c in cols if c != 'occlusal']
    print('%-12s ' % 'tooth' + ' '.join('%-10s' % c for c in first) + ' enamel min / dentin min (root, junction)')
    for key in TEETH.ORDER:
        r = check_type(key, layout, sums); results.append(r)
        print('%-12s ' % key + ' '.join('%-10s' % ('ok' if r[c] else 'CHECK') for c in first) +
              ' %.2f / %.2f, %.2f' % (r['enamel_min_occlusal_half'], r['dentin_min_pulp_to_root_surface'], r['dentin_min_junction_to_pulp']), flush=True)
        for n in r['notes']:
            print('      - ' + n)
    # ---- occlusal anatomy: every cusped tooth beside the mandibular first molar, the approved reference
    ref = next(r for r in results if r['type_key'] == 'man_m1')['occlusal_relief_mm']
    print('\nfine relief of the occlusal table, mm (rms, 95th percentile, deepest), and rms against the mandibular first molar')
    for r in results:
        o = r.get('occlusal_relief_mm')
        if o:
            o['rms_against_man_m1'] = round(o['rms'] / ref['rms'], 2)
            r['occlusal'] = 0.75 <= o['rms_against_man_m1'] <= 1.6
            print('%-12s %.3f  %.2f  %.2f   x%.2f%s' % (r['type_key'], o['rms'], o['p95'], o['deepest'], o['rms_against_man_m1'], '' if r['occlusal'] else '   CHECK'))
            if not r['occlusal']:
                r['notes'].append('occlusal relief %.2f times the mandibular first molar\'s' % o['rms_against_man_m1'])
        else:
            r['occlusal'] = True
    if a.relief:
        layers = ('root_surface', 'crown_walls', 'occlusal', 'junction')
        print('\nseeded irregularity, mm (rms / largest): root surface, crown walls, occlusal or incisal 2.2 mm, junction')
        for r in results:
            r['relief_mm'] = relief(r['type_key'])
            print('%-12s ' % r['type_key'] + '   '.join('%.3f / %.2f' % (r['relief_mm'][k]['rms'], r['relief_mm'][k]['largest']) for k in layers), flush=True)
    if out_json:
        hashes = sorted({(rec.get('provenance') or {}).get('generator_sha256') or C.NO_PROVENANCE for rec in records.values()})
        out = dict(checks=list(cols), build_date=C.build_dates_text(records.values()),
                   generator_sha256=hashes[0] if len(hashes) == 1 else hashes, teeth=results)
        C.write_bytes(out_json, C.json_bytes(out))
        print('\nwrote ' + out_json)
    failed = [(r['type_key'], c) for r in results for c in cols if not r[c]]
    print('\n%d tooth types, %d checks each: %s' % (len(results), len(cols), 'all pass' if not failed else '%d to look at: %s' % (len(failed), failed)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

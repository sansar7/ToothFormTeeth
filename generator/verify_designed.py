"""Verification pass over the designed teeth: a generator build, or the published dataset.

    python3 -B generator/verify_designed.py [--src BUILD_DIR] [--library DIR] [--relief] [--json OUT]
    python3 -B generator/verify_designed.py --dataset REPO_DIR [--detail DIR] [--relief] [--json OUT]

--src reads a build folder as build_designed.py writes it (<key>/<key>_design.json, tooth_NN_<level>.glb;
default build/ in the repository root). --dataset reads the published layout instead (designs/<key>/ and
teeth/NN_<name>/); the detail files may sit in the tooth folders or, with --detail, in another folder with the
same teeth/ layout, such as an unpacked release archive.

Checks, for each tooth type (the mesh, thickness, mirror and relief checks read the model files themselves; the
dimension, form and canal checks use the measurements that measure.py recorded in each design record, and the
open-edge count is the builder's closure report):
  dimensions   crown, root and cervix dimensions and the cervical-line curvature lie between Wheeler's
               table and Woelfel's measured averages (0.2 mm tolerance; 0.35 mm for the curvature)
  form         the contact areas and the facial and lingual crests of curvature sit in the thirds of the
               crown where the textbooks place them
  meshes       every tissue is closed (no open edges) and each interface is one connected piece, at both
               levels of detail; the pulp wall being one piece means every canal reaches its chamber
  enamel       no thin spot in the occlusal or incisal half of the crown
  dentin       the pulp is nowhere closer than 0.25 mm to the root surface or 0.8 mm to the enamel
  canals       each canal ends 0.3-1.5 mm short of its root apex and its diameters, measured 1 to 5 mm from
               the apex, do not narrow towards the crown by more than 0.10 mm (the seeded unevenness of the
               pulp wall moves a diameter by about 0.05 mm). Where measure.py finds no separate apex for a
               canal's root (the fused roots of the third molars) it places the apex 0.5 mm beyond the canal's
               end, so the first half of this check does not test those teeth
  mirror       the left tooth is the right tooth mirrored exactly, with the mesial axis recorded
  materials    the material block is attached to the model file
  library      with --library and --src: the library holds the same files as the build (SHA-256)
  occlusal     premolars and molars: the fine relief of the occlusal table (grooves, pits, wrinkling) is
               between 0.75 and 1.6 times that of the mandibular first molar, the approved reference
With --relief each type is also built twice at 0.1 mm, with and without its seeded irregularity, and the
difference is measured on each layer. Prints a table and writes verification.json (to --json; by default
<src>/comparison/verification.json for a build, nothing for a dataset).
The limits are this script's own working rules, not published standards.
"""
import os, sys, json, re, struct, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import teeth as TEETH
import references as REFS

SRC = os.path.join(REPO, 'build')
INTERFACES = ('enamel_surface', 'root_surface', 'dej', 'pulp_wall')
DIMS = ('crown_length', 'root_length', 'mesial_root_length', 'distal_root_length', 'mb_root_length', 'db_root_length',
        'palatal_root_length', 'crown_md', 'crown_fl', 'cervix_md', 'cervix_fl', 'cej_curve_mesial', 'cej_curve_distal')


def load_glb(path):
    b = open(path, 'rb').read()
    magic, _, total = struct.unpack('<4sII', b[:12]); assert magic == b'glTF' and total == len(b), path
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
    """Connected pieces of a mesh, and the triangle count of the largest."""
    f = m['f'].astype(np.int64); nv = len(m['v'])
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv)), directed=False)
    used = np.unique(lab[f[:, 0]])
    return int(len(used))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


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


def tooth_folder(key, num):
    """teeth/NN_<name>, as make_library.py names a tooth's folder."""
    info = TEETH.info(key); arch, rest = info['type_name'].split(' ', 1)
    side = 'right' if num == info['universal'] else 'left'
    return os.path.join('teeth', '%02d_%s' % (num, ('%s %s %s' % (arch, side, rest)).lower().replace(' ', '_')))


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
    """The published layout: designs/<key>/<key>_design.json and teeth/NN_<name>/tooth_NN_<level>.glb. The detail
    files may be in another folder with the same teeth/ layout (an unpacked release archive)."""
    def __init__(self, root, detail=None):
        self.root, self.detail = root, detail

    def design(self, key):
        return os.path.join(self.root, 'designs', key, '%s_design.json' % key)

    def glb(self, key, num, lod):
        base = self.detail if lod == 'detail' and self.detail else self.root
        return os.path.join(base, tooth_folder(key, num), 'tooth_%02d_%s.glb' % (num, lod))


def check_type(key, layout, library):
    info = TEETH.info(key)
    rep = json.load(open(layout.design(key))); m = rep['measurements_mm']
    res = dict(key=key, name=info['type_name'], notes=[])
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
            if c['open_edges']:
                ok_mesh = False; note('%s %s mesh has %d open edges' % (lod, t, c['open_edges']))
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
    es = M['enamel_surface']; top = float(es['v'][:, 2].max())
    half = es['v'][:, 2] > 0.5 * m['crown_length']
    i = int(np.argmin(np.where(half, es['depth'], 9.0)))
    res['enamel_min_occlusal_half'] = round(float(es['depth'][i]), 3); res['enamel_min_at'] = [round(float(c), 2) for c in es['v'][i]]
    res['enamel_max'] = round(float(es['depth'].max()), 3)
    if info['family'] in ('premolar', 'molar'):
        res['occlusal_relief_mm'] = occlusal_relief(glb['display'][1]['enamel_surface'])
    res['enamel'] = res['enamel_min_occlusal_half'] >= 0.30
    if not res['enamel']:
        note('thin enamel %.2f mm at %s' % (res['enamel_min_occlusal_half'], res['enamel_min_at']))
    # ---- dentin around the pulp
    res['dentin_min_pulp_to_root_surface'] = round(float(M['pulp_wall']['depth'].min()), 3)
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
            if v1 < v0 - 0.10:        # the seeded unevenness of the pulp wall moves a diameter by about 0.05 mm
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
    # the contact that stands higher on the crown is the mesial one on every tooth type except where both are level
    res['materials'] = all(t in ex.get('materials', {}) for t in ('enamel', 'dentin', 'cementum', 'pulp', 'whole_tooth')) and 'modelled_relief_mm' in ex
    # ---- library copy
    if library:
        ok = True
        for num in (info['universal'], info['universal_left']):
            folder = os.path.join(library, tooth_folder(key, num))
            for lod in ('detail', 'display'):
                a = layout.glb(key, num, lod); b = os.path.join(folder, 'tooth_%02d_%s.glb' % (num, lod))
                if not os.path.exists(b) or sha(a) != sha(b):
                    ok = False; note('library file differs or is missing: ' + os.path.relpath(b, library))
            ok &= os.path.exists(os.path.join(folder, 'tooth_%02d.json' % num))
        for f in ('%s_design.json' % key, '%s_plate.png' % key):
            b = os.path.join(library, 'designs', key, f)
            if not os.path.exists(b) or sha(layout.file(key, f)) != sha(b):
                ok = False; note('library file differs or is missing: designs/%s/%s' % (key, f))
        ok &= os.path.exists(os.path.join(library, 'literature', 'comparison', key + '.md'))
        res['library'] = bool(ok)
    res['volumes_mm3'] = {t: round(m['%s_volume_mm3' % t], 1) for t in ('enamel', 'dentin', 'pulp')}
    return res


def relief(key, h=0.1):
    """Size of the seeded irregularity on each layer: the built tooth against the same tooth with every
    noise term set to zero, measured where each surface lies (mm)."""
    import toothgen
    orig = {}
    zero = {'noise': lambda grid, wavelength, seed: np.zeros(grid.shape, 'f4'),
            'noise2d': lambda grid, wavelength, seed: np.zeros(grid.shape[:2]),
            'noise1d': lambda t, wavelength, seed: np.zeros(np.shape(t), 'f4')}
    a = TEETH.build(key, h); Fa = a['fields']; g = a['grid']
    mods = [mod for name, mod in list(sys.modules.items()) if mod is not None and (name == 'toothgen' or name == 'kit' or name.startswith('design_'))]
    for mod in mods:
        for fn in zero:
            if hasattr(mod, fn):
                orig[(mod, fn)] = getattr(mod, fn); setattr(mod, fn, zero[fn])
    try:
        Fb = TEETH.build(key, h)['fields']
    finally:
        for (mod, fn), f in orig.items():
            setattr(mod, fn, f)
    out = {}
    z = np.broadcast_to(g.z, g.shape)
    top = float(z[Fa['outer'] < 0].max())
    for name, field, where in (('root_surface', 'outer', z < -1.0), ('crown_walls', 'outer', (z > 1.0) & (z < 3.5)), ('occlusal', 'outer', z > top - 2.2),
                               ('junction', 'dej', (Fa['outer'] < -0.3) & (z > 1.0)), ('pulp_wall', 'pulp', Fa['outer'] < -0.2)):
        band = (np.abs(Fa[field]) < 0.6 * h) & where
        skipped = 0
        if field == 'pulp':
            # on the axis of a canal about one voxel wide the comparison field is not a distance (its gradient
            # vanishes there), so those few voxels are left out and counted
            fine = np.abs(Fb[field]) < 0.3
            skipped = int((band & ~fine).sum()); band = band & fine
        diff = (Fa[field] - Fb[field])[band]
        out[name] = dict(rms=round(float(np.sqrt((diff ** 2).mean())), 4), largest=round(float(np.abs(diff).max()), 3))
        if skipped:
            out[name]['voxels_left_out'] = skipped; out[name]['voxels_measured'] = int(band.sum())
    return out


if __name__ == '__main__':
    arg = lambda name: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None
    library, dataset = arg('--library'), arg('--dataset')
    if dataset:
        if library:
            sys.exit('--library compares a library with a build; use it with --src, not --dataset')
        layout, out_json = Dataset(dataset, arg('--detail')), arg('--json')
    else:
        src = arg('--src') or SRC
        layout, out_json = Build(src), arg('--json') or os.path.join(src, 'comparison', 'verification.json')
    results = []
    cols = ('dimensions', 'form', 'meshes', 'enamel', 'dentin', 'canals', 'mirror', 'materials') + (('library',) if library else ())
    print('%-12s ' % 'tooth' + ' '.join('%-10s' % c for c in cols) + ' enamel min / dentin min (root, junction)')
    for key in TEETH.ORDER:
        r = check_type(key, layout, library); results.append(r)
        print('%-12s ' % key + ' '.join('%-10s' % ('ok' if r[c] else 'CHECK') for c in cols) +
              ' %.2f / %.2f, %.2f' % (r['enamel_min_occlusal_half'], r['dentin_min_pulp_to_root_surface'], r['dentin_min_junction_to_pulp']), flush=True)
        for n in r['notes']:
            print('      - ' + n)
    # ---- occlusal anatomy: every cusped tooth beside the mandibular first molar, the approved reference
    ref = next(r for r in results if r['key'] == 'man_m1')['occlusal_relief_mm']
    print('\nfine relief of the occlusal table, mm (rms, 95th percentile, deepest), and rms against the mandibular first molar')
    for r in results:
        o = r.get('occlusal_relief_mm')
        if o:
            o['rms_against_man_m1'] = round(o['rms'] / ref['rms'], 2)
            r['occlusal'] = 0.75 <= o['rms_against_man_m1'] <= 1.6
            print('%-12s %.3f  %.2f  %.2f   x%.2f%s' % (r['key'], o['rms'], o['p95'], o['deepest'], o['rms_against_man_m1'], '' if r['occlusal'] else '   CHECK'))
            if not r['occlusal']:
                r['notes'].append('occlusal relief %.2f times the mandibular first molar\'s' % o['rms_against_man_m1'])
        else:
            r['occlusal'] = True
    cols = cols + ('occlusal',)
    if '--relief' in sys.argv:
        layers = ('root_surface', 'crown_walls', 'occlusal', 'junction', 'pulp_wall')
        print('\nseeded irregularity, mm (rms / largest): root surface, crown walls, occlusal or incisal 2.2 mm, junction, pulp wall')
        for r in results:
            r['relief_mm'] = relief(r['key'])
            print('%-12s ' % r['key'] + '   '.join('%.3f / %.2f' % (r['relief_mm'][k]['rms'], r['relief_mm'][k]['largest']) for k in layers), flush=True)
    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        json.dump(dict(checks=list(cols), teeth=results), open(out_json, 'w'), indent=1)
    failed = [(r['key'], c) for r in results for c in cols if not r[c]]
    print('\n%d tooth types, %d checks each: %s' % (len(results), len(cols), 'all pass' if not failed else '%d to look at: %s' % (len(failed), failed)))
    sys.exit(1 if failed else 0)

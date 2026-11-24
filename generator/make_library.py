"""Assembles the dataset of the thirty-two designed teeth from a finished build.

    python3 -B generator/make_library.py DATASET_DIR --src BUILD_DIR [--with-detail] [--font FILE]

The dataset folder is the repository root. Written there:
  teeth/NN_<name>/        tooth_NN_display.glb (and tooth_NN_detail.glb with --with-detail; otherwise the detail
                          level goes into a release archive, tools/make_release.py) and tooth_NN.json
  teeth/index.csv         all 32 teeth
  designs/<type>/         the design record and plate of each tooth type, as built
  literature/             recorded values set against the designs, sources, form facts; comparison/ holds the
                          build's comparison tables (report_table.py) and verification result (verify_designed.py)
  materials/              the material and optical block and the material literature
  overview_16_types.png   drawn here from the build's plates (overview.py)
  anatomy/dimensions.json its `model` column only, from the design records; the rest of anatomy/ is read, not
                          written (development ages and anatomy notes, which each tooth_NN.json repeats)

The build must be complete: all sixteen design records, plates and model files, each record's recorded values
and material block those that references.py and materials.py give today; comparison tables that report_table.py
would write from those records today; and a verification.json from verify_designed.py whose checks all pass and
whose volumes are those of the design records. Files this script copies that the build no longer produces are
removed by their exact current paths, never through a symbolic link, and a folder only once it is empty; detail
models and STL files unpacked from the release archives are left alone, and anything else it does not write is
left in place and listed. Files are compared by content and written only when they change. Nothing here is a
scan; see the README.
"""
import os, re, sys, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import references as REFS
import materials as MATS
import teeth as TEETH
import forms as FORMS
import common as C
from common import DIMS
import report_table as RT

POSITION = {'central': 1, 'lateral': 2, 'canine': 3, 'pm1': 4, 'pm2': 5, 'm1': 6, 'm2': 7, 'm3': 8}
ROOTS = ('mesial_root_length', 'distal_root_length', 'mb_root_length', 'db_root_length', 'buccal_root_length', 'palatal_root_length')
MATERIALS_NOTE = ('Attached to every model (glTF extras and each design record). Each source is given briefly; materials/material_sources.csv '
                  'gives the full citation of every work and how it was read. The pulp has no measured optical properties and its entries are assumptions.')
COMPARISON_FILES = tuple('%s.md' % k for k in C.TYPES) + ('comparison_all.csv', 'measurements_all.csv', 'summary.json')


def palmer(key, side, arch):
    """Palmer notation as typed: the quadrant's letters and the place from the midline, e.g. UR6."""
    return '%s%s%d' % ('U' if arch == 'upper' else 'L', 'R' if side == 'right' else 'L', POSITION[key.split('_', 1)[1]])


def anatomy(dest):
    """The anatomy notes by tooth type key, from anatomy/tooth_classes.json."""
    path = os.path.join(dest, 'anatomy', 'tooth_classes.json')
    if not os.path.exists(path):
        raise SystemExit('%s is missing: the dataset folder must hold anatomy/ (each tooth_NN.json repeats its notes)' % path)
    return {c['type_key']: c for c in C.read_json(path)['tooth_classes']}


def compared_in(tooth, k, source, m):
    """Where a recorded value is set against the design: its comparison table, the verification pass's
    dimension check (Wheeler's and Woelfel's tables, against a measured key, as verify_designed.table_range uses
    them), or nowhere (kept as context)."""
    if k in m:
        return 'comparison table'
    s = source.lower()
    if not ('wheeler' in s or 'woelfel' in s or 'grawish' in s):
        return ''
    per_root = 'mesial_root_length' in m
    if tooth.startswith('man_m') and k in ('root_length_mean', 'mesial_root_length', 'distal_root_length') and not per_root:
        used = 'root_length' in m
    elif tooth.startswith('man_m') and k == 'root_length_mean' and 'wheeler' in s:
        used = 'mesial_root_length' in m or 'distal_root_length' in m
    else:
        used = k in DIMS and k in m
    return 'verification (dimension check)' if used else ''


SECONDARY = re.compile(r'quoted in another publication|as tabulated|tabulated in|summary of the paper|secondary table|'
                       r'values only where quoted|original not read|primary not opened', re.I)


def read_status(sk, title):
    """yes; secondary (the values were read as another work quotes or tabulates them); or no."""
    how = REFS.HOW.get(sk, '')
    if sk in REFS.UNREAD or 'not read' in title:
        return 'no (seen only in a search-result summary)' if 'search' in how else 'no (quoted from another publication)'
    if SECONDARY.search(how):
        return 'secondary (values read as another work quotes or tabulates them)'
    return 'yes'


def check_sources():
    """Every source has a kind from the controlled list and is used by something."""
    bad = sorted('%s (%r)' % (k, v) for k, v in REFS.KIND.items() if k in REFS.SOURCES and v not in C.KINDS)
    if bad:
        raise SystemExit('sources whose kind is not one of %s: %s' % (', '.join(C.KINDS), ', '.join(bad)))
    orphans = REFS.orphaned_sources()
    if orphans:
        raise SystemExit('sources that no value, fact, material entry or note uses (remove them from generator/research/ '
                         'or cite them): %s' % ', '.join(orphans))


def generate(records, sizes_mb, notes, dims, with_detail=False):
    """The files make_library.py writes from the design records ({type key: record with the current field names}):
    {path relative to the dataset, with forward slashes: bytes}. sizes_mb: {Universal number: {'detail': MB,
    'display': MB}}; notes: the anatomy notes by type key; dims: anatomy/dimensions.json as read."""
    files, index = {}, []
    for num, fdi, side, key, name in C.tooth_rows():
        d = records[key]
        folder = C.tooth_folder(num)
        m = d['measurements_mm']
        upper = d['arch'] == 'upper'; right = side == 'right'
        a = notes.get(key, {})
        chosen = FORMS.CHOSEN.get(key)
        ident = dict(
            name=name, type_name=d['type_name'], type_key=key, universal=num, fdi=fdi, palmer=palmer(key, side, d['arch']),
            arch=d['arch'], side=side,
            designed_as='right tooth' if right else 'mirror image of the right tooth of the same type (#%d)' % d['universal'],
            mirror_of=None if right else d['universal'],
            mesial_axis='+X' if upper == right else '-X',
            frame='millimetres, right-handed; +Y facial, +Z occlusal, origin on the root axis at the facial cervical line; the glTF root node converts to metres and Y-up',
            files={'display': 'tooth_%02d_display.glb' % num, 'detail': 'tooth_%02d_detail.glb' % num,
                   'detail_location': 'tooth folder' if with_detail else 'release archive'},
            voxel_mm={'detail': d['detail']['voxel_mm'], 'display': d['display']['voxel_mm']},
            triangles={lod: {t: d[lod]['tissues'][t]['triangles'] for t in ('enamel', 'dentin', 'pulp', 'surface')} for lod in ('detail', 'display')},
            dimensions_mm={k: m[k] for k in ('crown_length', 'root_length') + ROOTS + ('overall_length', 'crown_md', 'crown_fl', 'cervix_md', 'cervix_fl',
                                                                                    'cej_curve_mesial', 'cej_curve_distal') if k in m},
            volumes_mm3={k[:-11]: m[k] for k in ('enamel_volume_mm3', 'dentin_volume_mm3', 'pulp_volume_mm3', 'tooth_volume_mm3')},
            areas_mm2={'enamel_surface': m['enamel_surface_area_mm2'], 'enamel_dentin_junction': m['dej_area_mm2'],
                       'root_surface': m['root_surface_area_mm2'], 'pulp_surface': m['pulp_surface_area_mm2']},
            form_designed=FORMS.DESIGNED[key],
            form_chosen_where_teeth_vary=dict(form=chosen[0], why=chosen[1]) if chosen else None,
            development_ages=a.get('development_ages'),
            anatomy=a.get('anatomy'),
            root_and_canals=a.get('root_and_canals'),
            design_record='../../designs/%s/%s_design.json' % (key, key), plate='../../designs/%s/%s_plate.png' % (key, key),
            comparison='../../literature/comparison/%s.md' % key,
            anatomy_sources='../../anatomy/sources.json',
            note=C.NOTE)
        files['%s/tooth_%02d.json' % (folder, num)] = C.json_bytes(ident, ensure_ascii=False)
        index.append([num, fdi, ident['palmer'], name, key, side, '' if right else d['universal'],
                      m['crown_length'], m['root_length'], m['crown_md'], m['crown_fl'], m['cervix_md'], m['cervix_fl'],
                      round(m['enamel_volume_mm3'], 1), round(m['dentin_volume_mm3'], 1), round(m['pulp_volume_mm3'], 1),
                      d['detail']['tissues']['surface']['triangles'], sizes_mb[num]['detail'], sizes_mb[num]['display']])
    files['teeth/index.csv'] = C.csv_bytes(['universal', 'fdi', 'palmer', 'name', 'type_key', 'side', 'mirror_of', 'crown_length_mm', 'root_length_mm',
                                            'crown_md_mm', 'crown_fl_mm', 'cervix_md_mm', 'cervix_fl_mm', 'enamel_mm3', 'dentin_mm3', 'pulp_mm3',
                                            'surface_triangles_detail', 'detail_glb_MB', 'display_glb_MB'], index)
    # literature: every recorded value beside the design's own value, the sources, the form facts
    rows = []
    for key in TEETH.ORDER:
        m = records[key]['measurements_mm']
        for k, v, sp, source, note in REFS.R.get(key, []):
            rows.append([key, k, RT.label(k), m.get(k, ''), v, sp, source, compared_in(key, k, source, m), note])
    files['literature/recorded_values.csv'] = C.csv_bytes(['type_key', 'measurement', 'structure', 'designed', 'value', 'published_spread', 'source',
                                                           'compared_in', 'note'], rows)
    files['literature/sources.csv'] = C.csv_bytes(['source', 'citation', 'link', 'how_read', 'read_in_this_work', 'kind'],
                                                  [[sk, title, url, REFS.HOW.get(sk, ''), read_status(sk, title), REFS.KIND.get(sk, '')]
                                                   for sk, (title, url) in sorted(REFS.SOURCES.items())])
    lines = ['# Form facts the designs follow', '', 'Statements about the form of each tooth gathered with the dimensions, in our own words, each with its source key (see `sources.csv`).', '']
    for key in TEETH.ORDER + ['all']:
        facts = REFS.MORPHOLOGY.get(key)
        if facts:
            lines += ['## %s' % (TEETH.info(key)['type_name'] if key != 'all' else 'All teeth'), ''] + ['- %s [%s]' % (f, s) for f, s in facts] + ['']
    files['literature/form_facts.md'] = C.text_bytes('\n'.join(lines))
    # materials and optics
    files['materials/materials.json'] = C.json_bytes(dict(note=MATERIALS_NOTE, materials=MATS.MATERIALS, relief_carried_by_the_mesh_mm=MATS.MODELLED))
    files['materials/material_literature.csv'] = C.csv_bytes(
        ['tissue', 'property', 'type_key', 'value', 'unit', 'published_spread', 'source', 'note'],
        [[e.get('tissue'), e.get('property'), e.get('tooth', ''), e.get('value'), e.get('unit', ''), e.get('spread', ''), e.get('source'), e.get('note', '')]
         for e in REFS.MATERIAL_ENTRIES])
    # anatomy/dimensions.json: the `model` column from the design records; everything else as it is
    for t in dims['teeth']:
        m = records[t['type_key']]['measurements_mm']
        for row in t['rows']:
            if row['id'] not in m:
                raise SystemExit('anatomy/dimensions.json: %s has a row %r that the design record does not measure' % (t['type_key'], row['id']))
            row['model'] = round(m[row['id']], 1)
    files['anatomy/dimensions.json'] = C.json_bytes(dims, ensure_ascii=False)
    return files


# ---- the build ------------------------------------------------------------------------------------------------------


def canonical(obj):
    """obj as it reads back from JSON, for comparing a record's block with the generator's."""
    return json.loads(json.dumps(obj))


def check_build(src, records):
    """Refuses an incomplete or inconsistent build (SystemExit with every problem found)."""
    problems = []
    for key in C.TYPES:
        info = TEETH.info(key)
        for f in ['%s_plate.png' % key] + ['tooth_%02d_%s.glb' % (n, lod) for n in (info['universal'], info['universal_left']) for lod in ('detail', 'display')]:
            if not os.path.exists(os.path.join(src, key, f)):
                problems.append('missing: %s/%s' % (key, f))
    comp = os.path.join(src, 'comparison')
    expected, _ = RT.generate({k: C.upgrade(r) for k, r in records.items()})
    for f in COMPARISON_FILES:
        p = os.path.join(comp, f)
        if not os.path.exists(p):
            problems.append('missing: comparison/%s (run report_table.py)' % f)
        else:
            with open(p, 'rb') as fh:
                if fh.read() != expected[f]:
                    problems.append('comparison/%s is not what report_table.py writes from these design records today (rerun it)' % f)
    vpath = os.path.join(comp, 'verification.json')
    if not os.path.exists(vpath):
        problems.append('missing: comparison/verification.json (run verify_designed.py --src %s --relief)' % src)
    else:
        v = C.read_json(vpath)
        if list(v.get('checks', [])) != list(C.BUILD_CHECKS):
            problems.append('verification.json lists the checks %s, not %s (rerun verify_designed.py)' % (v.get('checks'), list(C.BUILD_CHECKS)))
        got = {C.upgrade(t).get('type_key'): t for t in v.get('teeth', [])}
        if sorted(got) != sorted(C.TYPES):
            problems.append('verification.json covers %s, not the sixteen types' % sorted(got))
        for key, t in got.items():
            if key not in records:
                continue
            m = C.upgrade(records[key])['measurements_mm']
            vols = {x: round(m['%s_volume_mm3' % x], 1) for x in ('enamel', 'dentin', 'pulp')}
            if t.get('volumes_mm3') != vols:
                problems.append('verification.json is not from this build: %s volumes %s, design record %s' % (key, t.get('volumes_mm3'), vols))
            failed = [c for c in C.BUILD_CHECKS if not t.get(c)]
            if failed:
                problems.append('verification.json: %s fails %s' % (key, ', '.join(failed)))
            if 'relief_mm' not in t:
                problems.append('verification.json: %s has no relief_mm (run verify_designed.py with --relief)' % key)
    for key in C.TYPES:
        if key not in records:
            continue
        r = C.upgrade(records[key])
        want = [dict(measurement=k, value=v, published_spread=sp, source=s_, note=nt) for k, v, sp, s_, nt in REFS.R.get(key, [])]
        if canonical(r.get('recorded')) != canonical(want):
            problems.append('%s/%s_design.json: its recorded values are not those references.py gives today (run build_designed.py '
                            '--records-only, then report_table.py and verify_designed.py)' % (key, key))
        if canonical(r.get('materials')) != canonical(MATS.MATERIALS):
            problems.append('%s/%s_design.json: its material block is not materials.py\'s (run build_designed.py --records-only)' % (key, key))
    if problems:
        raise SystemExit('%s is not a complete, consistent build; nothing written:\n  %s' % (src, '\n  '.join(problems)))


def managed_paths():
    """The exact paths (relative, forward slashes) of the copied files this script manages and may remove: the tooth
    record and display model of each tooth folder, the design record and plate of each type, and the comparison files.
    Never the detail models or STL files, and nothing found by a name pattern."""
    out = set()
    for num, folder in C.tooth_folders().items():
        out |= {'%s/tooth_%02d.json' % (folder, num), '%s/tooth_%02d_display.glb' % (folder, num)}
    for key in C.TYPES:
        out |= {'designs/%s/%s_design.json' % (key, key), 'designs/%s/%s_plate.png' % (key, key)}
    return out | {'literature/comparison/' + f for f in COMPARISON_FILES + ('verification.json',)}


def through_link(dest, rel):
    """True if rel, or any folder on the way to it from dest, is a symbolic link."""
    parts = rel.split('/')
    return any(os.path.islink(C.local(dest, '/'.join(parts[:i]))) for i in range(1, len(parts) + 1))


def remove_stale(dest, keep):
    """Removes the managed files (managed_paths) that are not in keep (paths relative to dest with forward slashes),
    and the folders that removal leaves empty. Never removes through a symbolic link or a folder that still holds
    anything; prints every other file found in teeth/, designs/ and literature/comparison/ as left in place (the
    detail models and STL files of the tooth folders excepted)."""
    keep, managed, removed = set(keep), managed_paths(), []
    for rel in sorted(managed - keep):
        path = C.local(dest, rel)
        if through_link(dest, rel):
            print('left in place (a symbolic link is on its path): %s' % rel)
        elif os.path.isfile(path):
            os.remove(path); removed.append(rel)
    for folder in sorted({r.rsplit('/', 1)[0] for r in removed}, reverse=True):
        path = C.local(dest, folder)
        if os.path.isdir(path) and not through_link(dest, folder) and not os.listdir(path):
            os.rmdir(path); removed.append(folder + '/')
    tooth = {f: num for num, f in C.tooth_folders().items()}
    for top in ('teeth', 'designs', 'literature/comparison'):
        base = C.local(dest, top)
        if not os.path.isdir(base) or through_link(dest, top):
            continue
        for root, dirs, files in os.walk(base):
            dirs.sort()
            reldir = top + '/' + os.path.relpath(root, base).replace(os.sep, '/') if root != base else top
            for f in sorted(files) + sorted(d for d in dirs if os.path.islink(os.path.join(root, d))):
                rel = reldir + '/' + f
                if rel in keep or rel in managed:
                    continue
                num = tooth.get(reldir)
                if num is not None and (f == 'tooth_%02d_detail.glb' % num or (f.startswith('tooth_%02d_' % num) and f.endswith('.stl'))):
                    continue                     # unpacked from the release archives
                print('left in place (not written by this script): %s' % rel)
    return removed


def run(dest, src, with_detail=False, font=None, allow_source_mismatch=False):
    if not os.path.isdir(dest) or not os.path.exists(os.path.join(dest, 'generator', 'teeth.py')):
        raise SystemExit('%s does not look like the dataset folder (no generator/teeth.py)' % dest)
    missing = [k for k in C.TYPES if not os.path.exists(os.path.join(src, k, '%s_design.json' % k))]
    if missing:
        raise SystemExit('%s: design record(s) missing for %s; nothing written (a complete build has all %d types)'
                         % (src, ', '.join(missing), C.N_TYPES))
    raw = {k: C.read_json(os.path.join(src, k, '%s_design.json' % k)) for k in C.TYPES}
    state, text = C.provenance_report(raw)
    if state == 'mixed' or (state == 'stale' and not allow_source_mismatch):
        raise SystemExit('refused: %s%s' % (text, '' if state == 'mixed' else ' (or pass --allow-source-mismatch)'))
    print('%s: %s' % ({'none': 'NOTE', 'stale': 'WARNING', 'current': 'provenance'}[state], text), file=sys.stderr if state != 'current' else sys.stdout)
    check_build(src, raw)
    check_sources()
    font_path = C.find_font(font)
    records = {k: C.upgrade(r) for k, r in raw.items()}
    sizes = {}
    copies = {}                                   # relative destination -> source file
    for num, fdi, side, key, name in C.tooth_rows():
        folder = C.tooth_folder(num)
        sizes[num] = {}
        for lod in ('detail', 'display'):
            f = os.path.join(src, key, 'tooth_%02d_%s.glb' % (num, lod))
            sizes[num][lod] = round(os.path.getsize(f) / 1e6, 1)
            if lod == 'display' or with_detail:
                copies['%s/tooth_%02d_%s.glb' % (folder, num, lod)] = f
    for key in C.TYPES:
        for f in ('%s_design.json' % key, '%s_plate.png' % key):
            copies['designs/%s/%s' % (key, f)] = os.path.join(src, key, f)
    for f in COMPARISON_FILES + ('verification.json',):
        copies['literature/comparison/' + f] = os.path.join(src, 'comparison', f)
    files = generate(records, sizes, anatomy(dest), C.read_json(os.path.join(dest, 'anatomy', 'dimensions.json')), with_detail)
    removed = remove_stale(dest, set(files) | set(copies))
    written = [rel for rel, data in sorted(files.items()) if C.write_bytes(C.local(dest, rel), data)]
    written += [rel for rel, s in sorted(copies.items()) if C.put(s, C.local(dest, rel))]
    import overview, tempfile, shutil
    tmp = tempfile.mkdtemp(prefix='toothform-overview-')
    try:
        overview.make(src, os.path.join(tmp, overview.NAME), font_path=font_path)
        if C.put(os.path.join(tmp, overview.NAME), os.path.join(dest, overview.NAME)):
            written.append(overview.NAME)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for rel in removed:
        print('removed', rel)
    for rel in written:
        print('wrote', rel)
    print('%d teeth, %d tooth types in %s: %d files written, %d removed, the rest unchanged'
          % (len(C.tooth_rows()), len(records), dest, len(written), len(removed)))


def main():
    ap = argparse.ArgumentParser(description='Assembles the dataset (teeth/, designs/, literature/, materials/, the '
                                 'overview picture and the model column of anatomy/dimensions.json) from a complete build: all '
                                 'sixteen design records, their comparison tables (report_table.py) and their verification '
                                 '(verify_designed.py). Refuses an incomplete or inconsistent build and writes nothing then.')
    ap.add_argument('dest', metavar='DATASET_DIR', help='the dataset folder (the repository root)')
    ap.add_argument('--src', required=True, help='build folder written by build_designed.py')
    ap.add_argument('--with-detail', action='store_true', help='also copy the detail models into the tooth folders')
    ap.add_argument('--font', help='TrueType font for the overview captions (default: Helvetica on macOS; required elsewhere)')
    ap.add_argument('--allow-source-mismatch', action='store_true',
                    help='assemble a build whose recorded generator sources differ from the ones here (prints a warning)')
    a = ap.parse_args()
    if not os.path.isdir(a.src):
        ap.error('no such build folder: %s' % a.src)
    run(a.dest, a.src, a.with_detail, a.font, a.allow_source_mismatch)


if __name__ == '__main__':
    main()

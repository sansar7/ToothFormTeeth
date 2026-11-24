"""Assembles the published dataset of the thirty-two designed teeth from a finished build.

    python3 -B generator/make_library.py <dataset folder> --src BUILD_DIR [--with-detail]

The dataset folder is the repository root. Written there:
  teeth/NN_<name>/        tooth_NN_display.glb (and tooth_NN_detail.glb with --with-detail; otherwise the detail
                          level is published as a release archive, tools/make_release.py) and tooth_NN.json
  teeth/index.csv         all 32 teeth
  designs/<type>/         the design record and plate of each tooth type
  literature/             recorded values set against the designs, sources, form facts, comparison tables
  materials/              the material and optical block and the material literature
  overview_16_types.png   from the build
Read, not written: anatomy/ (development ages and anatomy notes, which each tooth_NN.json repeats).
Nothing here is a scan; see the README.
"""
import os, re, sys, json, csv, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import references as REFS
import materials as MATS
import teeth as TEETH
import forms as FORMS
from report_table import label
from verify_designed import DIMS

POSITION = {'central': 1, 'lateral': 2, 'canine': 3, 'pm1': 4, 'pm2': 5, 'm1': 6, 'm2': 7, 'm3': 8}
ROOTS = ('mesial_root_length', 'distal_root_length', 'mb_root_length', 'db_root_length', 'buccal_root_length', 'palatal_root_length')
NOTE = ('Idealised tooth designed by a generator from textbook descriptions and published average dimensions. Not a scan, '
        'not a specimen, not measured from any real tooth, not reviewed by a dental anatomist and not validated.')


def put(src, dst):
    """Copies a file unless the destination already holds it unchanged (same size and modification time), so a
    refresh after a small change does not rewrite every model file."""
    if os.path.exists(dst):
        a, b = os.stat(src), os.stat(dst)
        if a.st_size == b.st_size and abs(a.st_mtime - b.st_mtime) < 2:
            return
    shutil.copy2(src, dst)


def slug(text):
    return text.lower().replace(' ', '_')


def palmer(key, side, arch):
    """Palmer notation as typed: the quadrant's letters and the place from the midline, e.g. UR6."""
    return '%s%s%d' % ('U' if arch == 'upper' else 'L', 'R' if side == 'right' else 'L', POSITION[key.split('_', 1)[1]])


def tooth_rows():
    """All thirty-two teeth in Universal order: (number, FDI, side, key, name)."""
    rows = []
    for key in TEETH.ORDER:
        i = TEETH.info(key)
        arch, rest = i['type_name'].split(' ', 1)
        rows.append((i['universal'], i['fdi'], 'right', key, '%s right %s' % (arch, rest)))
        rows.append((i['universal_left'], i['fdi_left'], 'left', key, '%s left %s' % (arch, rest)))
    return sorted(rows)


def anatomy(dest):
    """The anatomy notes by tooth type key, from anatomy/tooth_classes.json (empty if the folder is absent)."""
    path = os.path.join(dest, 'anatomy', 'tooth_classes.json')
    if not os.path.exists(path):
        return {}
    out = {}
    for c in json.load(open(path))['tooth_classes']:
        out[c['type_key']] = c
    return out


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


def run(dest, src, with_detail=False):
    for sub in ('teeth', 'designs', 'literature', 'literature/comparison', 'materials'):
        os.makedirs(os.path.join(dest, sub), exist_ok=True)
    notes = anatomy(dest)
    designs, index = {}, []
    for num, fdi, side, key, name in tooth_rows():
        dj = os.path.join(src, key, '%s_design.json' % key)
        if not os.path.exists(dj):
            print('not built:', key); continue
        d = designs.setdefault(key, json.load(open(dj)))
        folder = os.path.join(dest, 'teeth', '%02d_%s' % (num, slug(name)))
        os.makedirs(folder, exist_ok=True)
        sizes = {}
        for lod in ('detail', 'display'):
            f = os.path.join(src, key, 'tooth_%02d_%s.glb' % (num, lod))
            sizes[lod] = os.path.getsize(f)
            if lod == 'display' or with_detail:
                put(f, os.path.join(folder, os.path.basename(f)))
        m = d['measurements_mm']
        upper = d['arch'] == 'upper'; right = side == 'right'
        a = notes.get(key, {})
        chosen = FORMS.CHOSEN.get(key)
        ident = dict(
            name=name, tooth_type=d['tooth_type'], type_key=key, universal=num, fdi=fdi, palmer=palmer(key, side, d['arch']),
            arch=d['arch'], side=side,
            designed_as='right tooth' if right else 'mirror image of the right tooth of the same type (#%d)' % d['universal'],
            mirror_of=None if right else d['universal'],
            mesial_axis='+X' if upper == right else '-X',
            frame='millimetres, right-handed; +Y facial, +Z occlusal, origin on the root axis at the facial cervical line; the glTF root node converts to metres and Y-up',
            files={'display': 'tooth_%02d_display.glb' % num,
                   'detail': 'tooth_%02d_detail.glb' % num + ('' if with_detail else ' (in the detail release archive)')},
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
            note=NOTE)
        json.dump(ident, open(os.path.join(folder, 'tooth_%02d.json' % num), 'w'), indent=1, ensure_ascii=False)
        index.append([num, fdi, ident['palmer'], name, key, side, '' if right else d['universal'],
                      m['crown_length'], m['root_length'], m['crown_md'], m['crown_fl'], m['cervix_md'], m['cervix_fl'],
                      round(m['enamel_volume_mm3'], 1), round(m['dentin_volume_mm3'], 1), round(m['pulp_volume_mm3'], 1),
                      d['detail']['tissues']['surface']['triangles'], round(sizes['detail'] / 1e6, 1), round(sizes['display'] / 1e6, 1)])
    with open(os.path.join(dest, 'teeth', 'index.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['universal', 'fdi', 'palmer', 'name', 'type_key', 'side', 'mirror_of', 'crown_length_mm', 'root_length_mm', 'crown_md_mm', 'crown_fl_mm',
                    'cervix_md_mm', 'cervix_fl_mm', 'enamel_mm3', 'dentin_mm3', 'pulp_mm3', 'surface_triangles_detail', 'detail_glb_MB', 'display_glb_MB'])
        w.writerows(index)
    # design record and plate of each tooth type
    for key in designs:
        dd = os.path.join(dest, 'designs', key); os.makedirs(dd, exist_ok=True)
        for f in ('%s_design.json' % key, '%s_plate.png' % key):
            put(os.path.join(src, key, f), os.path.join(dd, f))
    # literature: every recorded value beside the design's own value, the sources, the form facts, the comparisons
    with open(os.path.join(dest, 'literature', 'recorded_values.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['tooth_type', 'key', 'structure', 'designed', 'value', 'published_spread', 'source', 'compared_in', 'note'])
        for key in TEETH.ORDER:
            m = designs[key]['measurements_mm'] if key in designs else {}
            for k, v, sp, source, note in REFS.R.get(key, []):
                w.writerow([key, k, label(k), m.get(k, ''), v, sp, source, compared_in(key, k, source, m), note])
    with open(os.path.join(dest, 'literature', 'sources.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['source', 'citation', 'link', 'how_read', 'read_in_this_work', 'kind'])
        for sk, (title, url) in sorted(REFS.SOURCES.items()):
            w.writerow([sk, title, url, REFS.HOW.get(sk, ''), read_status(sk, title), REFS.KIND.get(sk, '')])
    lines = ['# Form facts the designs follow', '', 'Statements about the form of each tooth gathered with the dimensions, in our own words, each with its source key (see `sources.csv`).', '']
    for key in TEETH.ORDER + ['all']:
        facts = REFS.MORPHOLOGY.get(key)
        if facts:
            lines += ['## %s' % (TEETH.info(key)['type_name'] if key != 'all' else 'All teeth'), ''] + ['- %s [%s]' % (f, s) for f, s in facts] + ['']
    open(os.path.join(dest, 'literature', 'form_facts.md'), 'w').write('\n'.join(lines))
    comp = os.path.join(src, 'comparison')
    if os.path.isdir(comp):
        for f in sorted(os.listdir(comp)):
            if f.endswith(('.md', '.csv', '.json')):
                put(os.path.join(comp, f), os.path.join(dest, 'literature', 'comparison', f))
    # materials and optics
    json.dump(dict(note='Attached to every model (glTF extras and each design record). Each source is given briefly; materials/material_sources.csv gives the full citation of every work and how it was read. The pulp has no measured optical properties and its entries are assumptions.',
                   materials=MATS.MATERIALS, relief_carried_by_the_mesh_mm=MATS.MODELLED), open(os.path.join(dest, 'materials', 'materials.json'), 'w'), indent=1)
    with open(os.path.join(dest, 'materials', 'material_literature.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['tissue', 'property', 'tooth', 'value', 'unit', 'published_spread', 'source', 'note'])
        for e in REFS.MATERIAL_ENTRIES:
            w.writerow([e.get('tissue'), e.get('property'), e.get('tooth', ''), e.get('value'), e.get('unit', ''), e.get('spread', ''), e.get('source'), e.get('note', '')])
    ov = os.path.join(src, 'overview_16_types.png')
    if os.path.exists(ov):
        put(ov, os.path.join(dest, 'overview_16_types.png'))
    print('%d teeth, %d tooth types written to %s' % (len(index), len(designs), dest))


if __name__ == '__main__':
    if len(sys.argv) < 2 or '--src' not in sys.argv:
        sys.exit(__doc__)
    run(sys.argv[1], sys.argv[sys.argv.index('--src') + 1], '--with-detail' in sys.argv)

"""Checks of the dataset in this repository.

    python3 -B -m unittest discover -s tests -v        (from the repository folder; needs NumPy)

32 complete teeth and nothing else in their folders; the checksums; the mirror pairs; STL files that are closed,
consistently oriented, the size of their models and mirrored like them; every record agreeing with the design
records and the generator's sources (index, tooth records, display models, recorded values, comparison summary,
verification, dimension table, provenance); a listed source for every value and fact, and no source that nothing
uses; the generated files and the generated blocks of the documents current; every field of the data documented in
docs/DATA.md; and no private paths or removed links anywhere in the dataset's text. Files of the release archives
(detail models, STL files) are checked when they are present in the tooth folders. Only the standard library and
NumPy are needed; the overview picture is redrawn only where Pillow and the font of the pictures here (Helvetica) are available.
"""
import os, re, csv, sys, json, zlib, struct, hashlib, tempfile, shutil, unittest
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'tools'))
sys.path.insert(0, os.path.join(REPO, 'generator'))
import export_stl as STL
import common as C                 # the generator's shared names and helpers: standard library only
import teeth as TEETH
import forms as FORMS
import references as REFS          # the recorded values: standard library only
import report_table as RT
import make_library as ML
import update_docs as UD

TYPES = C.TYPES
INTERFACES = ('enamel_surface', 'root_surface', 'dej', 'pulp_wall')


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def read(path, mode='r'):
    with open(path, mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as fh:
        return fh.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def teeth():
    """{Universal number: (folder, tooth_NN.json)}"""
    out = {}
    for num, folder in STL.tooth_folders(REPO).items():
        out[num] = (folder, load(C.local(REPO, folder + '/tooth_%02d.json' % num)))
    return out


def design(key):
    """The design record of a type with the current field names (common.upgrade)."""
    return C.upgrade(load(os.path.join(REPO, 'designs', key, '%s_design.json' % key)))


def png_text(b):
    """The text chunks of a PNG file (tEXt, zTXt, iTXt), where metadata such as a path would be."""
    out, off = [], 8
    while off + 8 <= len(b):
        n, kind = struct.unpack('>I4s', b[off:off + 8]); data = b[off + 8:off + 8 + n]; off += 12 + n
        if kind == b'tEXt' or kind == b'iTXt':
            out.append(data.decode('latin-1'))
        elif kind == b'zTXt':
            out.append(zlib.decompress(data.split(b'\0', 1)[1][1:]).decode('latin-1'))
    return '\n'.join(out)


def rows(path):
    with open(os.path.join(REPO, path), encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def header(path):
    with open(os.path.join(REPO, path), encoding='utf-8', newline='') as fh:
        return next(csv.reader(fh))


def sums():
    out = {}
    for line in read(os.path.join(REPO, 'SHA256SUMS')).splitlines():
        m = re.match(r'([0-9a-f]{64})  (\S.*)$', line)
        if m:
            out[m.group(2)] = m.group(1)
    return out


class CompleteTeeth(unittest.TestCase):
    def test_thirty_two_teeth(self):
        t = teeth()
        self.assertEqual(sorted(t), list(range(1, 33)))
        index = {int(r['universal']): r for r in rows('teeth/index.csv')}
        self.assertEqual(sorted(index), list(range(1, 33)))
        sides = {'right': 0, 'left': 0}
        for num, (folder, ident) in t.items():
            self.assertTrue(os.path.getsize(C.local(REPO, folder + '/tooth_%02d_display.glb' % num)) > 1e6, num)
            self.assertEqual(ident['universal'], num)
            self.assertIn(ident['type_key'], TYPES)
            self.assertEqual(int(index[num]['fdi']), ident['fdi'])
            self.assertEqual(index[num]['palmer'], ident['palmer'])
            self.assertRegex(ident['palmer'], r'^[UL][RL][1-8]$')
            self.assertEqual(ident['palmer'][0], 'U' if ident['arch'] == 'upper' else 'L')
            self.assertEqual(ident['palmer'][1], 'R' if ident['side'] == 'right' else 'L')
            self.assertEqual(ident['fdi'] // 10, {('upper', 'right'): 1, ('upper', 'left'): 2, ('lower', 'left'): 3, ('lower', 'right'): 4}[ident['arch'], ident['side']])
            self.assertEqual(ident['fdi'] % 10, int(ident['palmer'][2]))
            self.assertEqual(ident['mesial_axis'], '+X' if (ident['arch'] == 'upper') == (ident['side'] == 'right') else '-X')
            for k in ('dimensions_mm', 'volumes_mm3', 'areas_mm2', 'form_designed', 'development_ages', 'anatomy', 'root_and_canals'):
                self.assertTrue(ident.get(k), '%d lacks %s' % (num, k))
            for k in ('crown_length', 'root_length', 'crown_md', 'crown_fl', 'cervix_md', 'cervix_fl'):
                self.assertGreater(ident['dimensions_mm'][k], 0)
            sides[ident['side']] += 1
        self.assertEqual(sides, {'right': 16, 'left': 16})

    def test_left_teeth_name_their_right_tooth(self):
        t = teeth()
        for num, (folder, ident) in t.items():
            if ident['side'] == 'left':
                right = t[ident['mirror_of']][1]
                self.assertEqual(right['side'], 'right')
                self.assertEqual(right['type_key'], ident['type_key'])
                self.assertEqual(right['dimensions_mm'], ident['dimensions_mm'])
            else:
                self.assertIsNone(ident['mirror_of'])


class Inventory(unittest.TestCase):
    """Exactly the expected folders and file names: a refresh that renames or drops something leaves no stale copy."""
    ARCHIVE_FILES = r'tooth_%02d_(detail\.glb|(display|detail)(_(enamel|dentin|pulp))?\.stl)'    # unpacked from a release archive or written by export_stl

    def test_tooth_folders(self):
        expected = {f.split('/', 1)[1] for f in C.tooth_folders().values()}
        found = set(os.listdir(os.path.join(REPO, 'teeth')))
        self.assertEqual(found - {'.DS_Store'}, expected | {'index.csv'})
        for num, folder in C.tooth_folders().items():
            names = set(os.listdir(C.local(REPO, folder))) - {'.DS_Store'}
            required = {'tooth_%02d.json' % num, 'tooth_%02d_display.glb' % num}
            self.assertEqual(required - names, set(), folder)
            extra = [f for f in names - required if not re.match(self.ARCHIVE_FILES % num + '$', f)]
            self.assertEqual(extra, [], folder)

    def test_design_folders(self):
        self.assertEqual(set(os.listdir(os.path.join(REPO, 'designs'))) - {'.DS_Store'}, set(TYPES))
        for key in TYPES:
            self.assertEqual(set(os.listdir(os.path.join(REPO, 'designs', key))) - {'.DS_Store'}, {'%s_design.json' % key, '%s_plate.png' % key})

    def test_literature_and_materials(self):
        self.assertEqual(set(os.listdir(os.path.join(REPO, 'literature', 'comparison'))) - {'.DS_Store'},
                         set(ML.COMPARISON_FILES) | {'verification.json'})
        self.assertEqual(set(os.listdir(os.path.join(REPO, 'literature'))) - {'.DS_Store'},
                         {'comparison', 'recorded_values.csv', 'sources.csv', 'form_facts.md'})
        self.assertEqual(set(os.listdir(os.path.join(REPO, 'materials'))) - {'.DS_Store'},
                         {'materials.json', 'material_sources.csv', 'material_literature.csv'})


class Checksums(unittest.TestCase):
    def test_every_model_file_is_listed_and_matches(self):
        listed = sums()
        self.assertEqual(len(listed), len(read(os.path.join(REPO, 'SHA256SUMS')).splitlines()), 'a line of SHA256SUMS is malformed')
        expected = set()
        for num, folder in C.tooth_folders().items():
            for name in ('tooth_%02d_display.glb', 'tooth_%02d_detail.glb', 'tooth_%02d_display.stl'):
                expected.add(folder + '/' + name % num)
        self.assertEqual(set(listed), expected)
        checked = 0
        for rel, digest in listed.items():
            path = C.local(REPO, rel)
            if rel.endswith('_display.glb'):
                self.assertTrue(os.path.exists(path), rel)
            if os.path.exists(path):
                self.assertEqual(sha256(path), digest, rel)
                checked += 1
        self.assertGreaterEqual(checked, 32)
        found = []
        for num, folder in C.tooth_folders().items():
            for f in os.listdir(C.local(REPO, folder)):
                if re.match(r'tooth_\d\d_(display|detail)\.(glb|stl)$', f):
                    found.append(folder + '/' + f)
        self.assertEqual(sorted(set(found) - set(listed)), [], 'model files not listed in SHA256SUMS')


class MirrorPairs(unittest.TestCase):
    def test_left_display_model_is_the_mirrored_right(self):
        t = teeth()
        for num, (folder, ident) in sorted(t.items()):
            if ident['side'] != 'right':
                continue
            left = next(n for n, (_, i) in t.items() if i['mirror_of'] == num)
            R, rdoc = STL.read_glb(C.local(REPO, folder + '/tooth_%02d_display.glb' % num), normals=True)
            L, ldoc = STL.read_glb(C.local(REPO, t[left][0] + '/tooth_%02d_display.glb' % left), normals=True)
            flip = np.array([-1, 1, 1], 'f4')
            for name in INTERFACES:
                (rv, rf, rn), (lv, lf, ln) = R[name], L[name]
                self.assertEqual(rv.shape, lv.shape, (num, name))
                self.assertTrue(np.array_equal(rv * flip, lv), (num, name))
                self.assertTrue(np.array_equal(rf[:, ::-1], lf), (num, name))
                self.assertTrue(np.array_equal(rn * flip, ln), (num, name))
            self.assertEqual((rdoc['extras']['side'], ldoc['extras']['side']), ('right', 'left'))
            self.assertEqual(rdoc['extras']['universal'], num); self.assertEqual(ldoc['extras']['universal'], left)
            self.assertEqual(ldoc['extras']['mesial_axis'], '-X' if rdoc['extras']['mesial_axis'] == '+X' else '+X')


class StlFiles(unittest.TestCase):
    """Writes the whole-tooth STL files of every tooth into a temporary folder and checks them."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='toothform-stl-')
        cls.written = dict(STL.export(REPO, cls.tmp, 'display', ('whole',), quiet=True))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_closed_oriented_and_sized_like_the_model(self):
        self.assertEqual(len(self.written), 32)
        for rel, c in self.written.items():
            self.assertTrue(c['closed'] and c['oriented'], rel)
            self.assertGreater(c['volume_mm3'], 0, rel)
            num = int(re.search(r'tooth_(\d\d)_', rel).group(1))
            meshes, _ = STL.read_glb(C.local(REPO, rel.rsplit('/', 1)[0] + '/tooth_%02d_display.glb' % num))
            v = np.concatenate([meshes[n][0] for n in INTERFACES])
            self.assertTrue(np.allclose(c['bounds_mm'], [v.min(axis=0), v.max(axis=0)], atol=0.01), rel)
            tri, _ = STL.read_stl(C.local(self.tmp, rel))
            self.assertEqual(len(tri), c['triangles'])

    def test_left_stl_is_the_mirrored_right(self):
        t = teeth()
        for num, (folder, ident) in t.items():
            if ident['side'] != 'left':
                continue
            right = ident['mirror_of']
            lt, _ = STL.read_stl(C.local(self.tmp, folder + '/tooth_%02d_display.stl' % num))
            rt, _ = STL.read_stl(C.local(self.tmp, t[right][0] + '/tooth_%02d_display.stl' % right))
            self.assertTrue(np.array_equal(rt[:, ::-1] * np.array([-1, 1, 1], 'f4'), lt), num)

    def test_stl_files_match_the_checksums(self):
        listed = sums()
        for rel in self.written:
            self.assertEqual(sha256(C.local(self.tmp, rel)), listed[rel], rel)


class RecordsAgree(unittest.TestCase):
    """Every record agrees with the design records, the generator's sources and each other."""

    def test_index_agrees_with_the_tooth_records_and_design_records(self):
        t = teeth()
        for r in rows('teeth/index.csv'):
            num = int(r['universal']); folder, ident = t[num]; d = design(ident['type_key']); m = d['measurements_mm']
            self.assertEqual((int(r['fdi']), r['palmer'], r['name'], r['type_key'], r['side']), (ident['fdi'], ident['palmer'], ident['name'], ident['type_key'], ident['side']))
            self.assertEqual(r['mirror_of'], '' if ident['mirror_of'] is None else str(ident['mirror_of']))
            for k in ('crown_length', 'root_length', 'crown_md', 'crown_fl', 'cervix_md', 'cervix_fl'):
                self.assertEqual(float(r[k + '_mm']), m[k], (num, k))
                self.assertEqual(float(r[k + '_mm']), ident['dimensions_mm'][k], (num, k))
            for k in ('enamel', 'dentin', 'pulp'):
                self.assertEqual(float(r[k + '_mm3']), round(m['%s_volume_mm3' % k], 1), (num, k))
            self.assertEqual(int(r['surface_triangles_detail']), d['detail']['tissues']['surface']['triangles'])
            self.assertEqual(float(r['display_glb_MB']), round(os.path.getsize(C.local(REPO, folder + '/tooth_%02d_display.glb' % num)) / 1e6, 1))

    def test_tooth_records_agree_with_design_records_forms_and_anatomy(self):
        notes = {c['type_key']: c for c in load(os.path.join(REPO, 'anatomy', 'tooth_classes.json'))['tooth_classes']}
        for num, (folder, ident) in teeth().items():
            key = ident['type_key']; d = design(key); m = d['measurements_mm']
            self.assertEqual(folder, C.tooth_folder(num))
            self.assertEqual(ident['name'], C.tooth_name(key, ident['side']))
            self.assertEqual(ident['type_name'], d['type_name'])
            self.assertEqual(ident['type_name'], TEETH.info(key)['type_name'])
            self.assertEqual(ident['universal'], d['universal'] if ident['side'] == 'right' else d['universal_left'])
            self.assertEqual(ident['fdi'], d['fdi'] if ident['side'] == 'right' else d['fdi_left'])
            self.assertEqual(ident['arch'], d['arch'])
            for k, v in ident['dimensions_mm'].items():
                self.assertEqual(v, m[k], (num, k))
            self.assertEqual(ident['volumes_mm3'], {k: m['%s_volume_mm3' % k] for k in ('enamel', 'dentin', 'pulp', 'tooth')})
            self.assertEqual(ident['areas_mm2'], {'enamel_surface': m['enamel_surface_area_mm2'], 'enamel_dentin_junction': m['dej_area_mm2'],
                                                  'root_surface': m['root_surface_area_mm2'], 'pulp_surface': m['pulp_surface_area_mm2']})
            for lod in ('detail', 'display'):
                self.assertEqual(ident['voxel_mm'][lod], d[lod]['voxel_mm'])
                self.assertEqual(ident['triangles'][lod], {t_: d[lod]['tissues'][t_]['triangles'] for t_ in ('enamel', 'dentin', 'pulp', 'surface')})
            self.assertEqual(ident['form_designed'], FORMS.DESIGNED[key])
            chosen = FORMS.CHOSEN.get(key)
            self.assertEqual(ident['form_chosen_where_teeth_vary'], dict(form=chosen[0], why=chosen[1]) if chosen else None)
            for block in ('development_ages', 'anatomy', 'root_and_canals'):
                self.assertEqual(ident[block], notes[key][block], (num, block))
            self.assertEqual(ident['files']['display'], 'tooth_%02d_display.glb' % num)
            self.assertEqual(ident['files']['detail'], 'tooth_%02d_detail.glb' % num)
            self.assertIn(ident['files']['detail_location'], ('release archive', 'tooth folder'))
            self.assertEqual(ident['note'], C.NOTE)
            for link in ('design_record', 'plate', 'comparison', 'anatomy_sources'):
                self.assertTrue(os.path.exists(os.path.normpath(os.path.join(REPO, folder, ident[link]))), (num, link))

    def test_display_models_agree_with_design_records_and_materials(self):
        mats = load(os.path.join(REPO, 'materials', 'materials.json'))
        for num, (folder, ident) in teeth().items():
            key = ident['type_key']; d = design(key)
            meshes, doc = STL.read_glb(C.local(REPO, folder + '/tooth_%02d_display.glb' % num))
            for name in INTERFACES:
                self.assertEqual(len(meshes[name][0]), d['display']['interfaces'][name]['vertices'], (num, name))
                self.assertEqual(len(meshes[name][1]), d['display']['interfaces'][name]['triangles'], (num, name))
            ex = C.upgrade(doc['extras'])
            self.assertEqual((ex['type_key'], ex['type_name'], ex['name']), (key, d['type_name'], ident['name']))
            for k in ('universal', 'fdi', 'arch', 'side', 'mesial_axis'):
                self.assertEqual(ex[k], ident[k], (num, k))
            self.assertEqual((ex['level_of_detail'], ex['voxel_mm'], ex['units'], ex['designed']), ('display', d['display']['voxel_mm'], 'millimetre', True))
            self.assertEqual(ex['materials'], mats['materials'])
            self.assertEqual(ex['materials'], d['materials'])
            self.assertEqual(ex['modelled_relief_mm'], dict(mats['relief_carried_by_the_mesh_mm'][key], **mats['relief_carried_by_the_mesh_mm']['all']))
            self.assertEqual(ex['modelled_relief_mm'], d['modelled_relief_mm'])
            for mat in doc['materials']:
                g = C.GLTF_MATERIALS[mat['name']]
                self.assertEqual(mat['pbrMetallicRoughness']['baseColorFactor'], list(g['color']) + [1.0])
                self.assertEqual(mat['pbrMetallicRoughness']['roughnessFactor'], g['roughness'])
                self.assertEqual(mat['extensions']['KHR_materials_ior']['ior'], g['ior'])

    def test_recorded_values_agree_with_references(self):
        for key in TYPES:
            got = [(r['measurement'], r['value'], r['published_spread'], r['source'], r['note']) for r in design(key)['recorded']]
            self.assertEqual(got, [tuple(e) for e in REFS.R.get(key, [])], key)

    def test_summary_agrees_with_the_comparison_rows(self):
        s = load(os.path.join(REPO, 'literature', 'comparison', 'summary.json'))
        comp = rows('literature/comparison/comparison_all.csv')
        verdicts = {v: c for v, c, _ in RT.VERDICTS}
        self.assertEqual([x['type_key'] for x in s['types']], list(TYPES))
        for x in s['types']:
            mine = [verdicts[r['verdict']] for r in comp if r['type_key'] == x['type_key']]
            self.assertEqual((x['comparisons'], x['inside'], x['outside'], x['matches'], x['differs']),
                             (len(mine), mine.count('inside'), mine.count('outside'), mine.count('match'), mine.count('differ')), x['type_key'])
        allv = [verdicts[r['verdict']] for r in comp]
        t = s['totals']
        self.assertEqual((t['comparisons'], t['inside'], t['outside'], t['matches'], t['differs'], t['with_published_spread']),
                         (len(allv), allv.count('inside'), allv.count('outside'), allv.count('match'), allv.count('differ'),
                          allv.count('inside') + allv.count('outside')))
        out = [(r['type_key'], r['measurement'], float(r['recorded']), r['source']) for r in comp if verdicts[r['verdict']] == 'outside']
        self.assertEqual([(o['type_key'], o['measurement'], o['recorded'], o['source']) for o in s['outside_published_spread']], out)
        self.assertEqual(s['repeated_rows']['rows'], len(RT.repeats([(r['type_key'], r['measurement'], r['recorded'], r['source']) for r in comp])))
        self.assertEqual(s['build_date'], C.build_dates_text([design(k) for k in TYPES]))

    def test_verification_lists_the_documented_checks_all_passing(self):
        v = load(os.path.join(REPO, 'literature', 'comparison', 'verification.json'))
        self.assertEqual(v['checks'], list(C.BUILD_CHECKS))
        got = {C.upgrade(t)['type_key']: t for t in v['teeth']}
        self.assertEqual(sorted(got), sorted(TYPES))
        for key, t in got.items():
            self.assertEqual([c for c in v['checks'] if t.get(c) is not True], [], key)
            m = design(key)['measurements_mm']
            self.assertEqual(t['volumes_mm3'], {x: round(m['%s_volume_mm3' % x], 1) for x in ('enamel', 'dentin', 'pulp')}, key)
            self.assertIn('relief_mm', t, key)

    def test_dimension_table_model_column_is_the_design_measurement(self):
        dims = load(os.path.join(REPO, 'anatomy', 'dimensions.json'))
        self.assertEqual(sorted(t['type_key'] for t in dims['teeth']), sorted(TYPES))
        for t in dims['teeth']:
            m = design(t['type_key'])['measurements_mm']
            for row in t['rows']:
                self.assertEqual(row['model'], round(m[row['id']], 1), (t['type_key'], row['id']))

    def test_design_records_share_one_generator(self):
        # Only the generator hash must agree: a type rebuilt later from the same sources has its own build date and
        # may record another Python or package version.
        records = {k: load(os.path.join(REPO, 'designs', k, '%s_design.json' % k)) for k in TYPES}
        state, text = C.provenance_report(records)
        self.assertNotEqual(state, 'mixed', text)
        if state == 'none':
            self.skipTest(text)
        self.assertEqual(len({r['provenance']['generator_sha256'] for r in records.values()}), 1, text)
        for r in records.values():
            self.assertEqual(r['generator'], 'generator/')
            self.assertEqual(r['build_date'], r['provenance']['build_date'])

    def test_design_record_provenance_matches_the_current_sources(self):
        records = {k: load(os.path.join(REPO, 'designs', k, '%s_design.json' % k)) for k in TYPES}
        state, text = C.provenance_report(records)
        if state == 'none':
            self.skipTest(text)
        self.assertEqual(state, 'current', text)
        for k, r in records.items():
            self.assertEqual(r['provenance']['generator_sha256'], C.source_hash(), k)
            self.assertEqual(r['provenance']['generator_files'], sorted(C.GEOMETRY_SOURCES), k)


class Sources(unittest.TestCase):
    def test_every_recorded_value_has_a_listed_source(self):
        src = {r['source']: r for r in rows('literature/sources.csv')}
        for r in src.values():
            self.assertTrue(r['citation'].strip(), r['source'])
            self.assertTrue(r['link'] or r['how_read'], r['source'])
            self.assertIn(r['kind'], C.KINDS, r['source'])
        for path in ('literature/recorded_values.csv', 'literature/comparison/comparison_all.csv'):
            for r in rows(path):
                self.assertIn(r['source'], src, '%s: %s' % (path, r))
        for r in rows('materials/material_literature.csv'):
            self.assertIn(r['source'], src, r)
        for line in read(os.path.join(REPO, 'literature', 'form_facts.md')).splitlines():
            m = re.match(r'- .* \[([^\]]+)\]$', line.rstrip())
            if m:
                self.assertIn(m.group(1), src, line)
        for key in TYPES:
            for r in design(key)['recorded']:
                self.assertIn(r['source'], src, (key, r))
        for o in load(os.path.join(REPO, 'literature', 'comparison', 'summary.json'))['outside_published_spread']:
            self.assertIn(o['source'], src, o)
        for f in os.listdir(os.path.join(REPO, 'literature', 'comparison')):
            if f.endswith('.md'):
                for sk in re.findall(r'^- \*\*([^*]+):\*\*', read(os.path.join(REPO, 'literature', 'comparison', f)), re.M):
                    self.assertIn(sk, src, (f, sk))

    def test_the_source_list_is_the_generators_and_none_is_orphaned(self):
        self.assertEqual({r['source'] for r in rows('literature/sources.csv')}, set(REFS.SOURCES))
        self.assertEqual(REFS.orphaned_sources(), [])

    def test_read_flags_agree_with_how_each_source_was_read(self):
        for r in rows('literature/sources.csv'):
            how = r['how_read'].lower()
            if re.search(r'(^|[,;]\s*)not read\b|seen only', how):     # the source itself was not read
                self.assertFalse(r['read_in_this_work'].startswith('yes'), r)
            self.assertIn(r['read_in_this_work'].split(' ')[0], ('yes', 'no', 'secondary'), r)

    def test_every_material_source_has_a_full_citation(self):
        given = set()
        def walk(d):
            for k, v in d.items():
                if isinstance(v, dict):
                    walk(v)
                elif k == 'source':
                    given.add(v)
        walk(load(os.path.join(REPO, 'materials', 'materials.json'))['materials'])
        cited = rows('materials/material_sources.csv')
        self.assertEqual(given, {r['source_as_given'] for r in cited})
        for r in cited:
            self.assertTrue(r['citation'] and (r['link'] or r['how_read']), r)

    def test_every_anatomy_fact_has_a_listed_source(self):
        ids = {s['id'] for s in load(os.path.join(REPO, 'anatomy', 'sources.json'))['sources']}
        def check(found, where):
            self.assertTrue(found, where)
            for i in found:
                self.assertIn(i, ids, where)
        for c in load(os.path.join(REPO, 'anatomy', 'tooth_classes.json'))['tooth_classes']:
            check(c['development_ages']['source_ids'], c['type_key'])
            check(c['anatomy']['source_ids'], c['type_key'])
            for note in c['anatomy']['morphology']:
                check(note['source_ids'], (c['type_key'], note['title']))
            check(c['root_and_canals']['source_ids'], c['type_key'])
            for cfg in c['root_and_canals']['configurations']:
                check(cfg['source_ids'], (c['type_key'], cfg['label']))
        for g in load(os.path.join(REPO, 'anatomy', 'glossary.json'))['terms']:
            check(g['source_ids'], g['term'])
        dims = load(os.path.join(REPO, 'anatomy', 'dimensions.json'))
        check(list(dims['source_ids'].values()), 'dimensions')


class GeneratedFilesAreCurrent(unittest.TestCase):
    """Regenerates what make_library.py, report_table.py and update_docs.py write, from designs/ and the code, and
    compares the bytes with the dataset's files."""

    def setUp(self):
        self.records = {k: design(k) for k in TYPES}

    def test_comparison_tables(self):
        files, _ = RT.generate(self.records)
        for name, data in files.items():
            self.assertEqual(read(os.path.join(REPO, 'literature', 'comparison', name), 'rb'), data, name)

    def test_dataset_records(self):
        # The detail models are not in the repository: their sizes are taken from teeth/index.csv as published.
        detail = {int(r['universal']): float(r['detail_glb_MB']) for r in rows('teeth/index.csv')}
        sizes = {num: {'detail': detail[num], 'display': round(os.path.getsize(C.local(REPO, folder + '/tooth_%02d_display.glb' % num)) / 1e6, 1)}
                 for num, folder in C.tooth_folders().items()}
        ident = teeth()[8][1]
        files = ML.generate(self.records, sizes, ML.anatomy(REPO), load(os.path.join(REPO, 'anatomy', 'dimensions.json')),
                            with_detail=ident['files']['detail_location'] == 'tooth folder')
        for rel, data in files.items():
            self.assertEqual(read(C.local(REPO, rel), 'rb'), data, rel)

    def test_document_blocks(self):
        self.assertEqual([os.path.relpath(p, REPO) for p in UD.update_files(UD.documents(REPO), REPO, check=True)], [])

    def test_overview_picture(self):
        try:
            import PIL                          # noqa: F401 (Pillow is a generator requirement, not a test one)
            font = C.find_font()
        except (ImportError, SystemExit) as e:
            self.skipTest('the overview is redrawn only with Pillow and the font of the pictures here: %s' % e)
        import overview
        tmp = tempfile.mkdtemp(prefix='toothform-overview-')
        try:
            overview.make(os.path.join(REPO, 'designs'), os.path.join(tmp, overview.NAME), font_path=font)
            self.assertEqual(read(os.path.join(tmp, overview.NAME), 'rb'), read(os.path.join(REPO, overview.NAME), 'rb'))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Tooling(unittest.TestCase):
    """The scripts start, make_library.py removes only what it writes, and update_docs.py reads its markers strictly."""

    def test_every_script_compiles(self):
        bad = []
        for top in ('generator', 'tools', 'tests'):
            for root, dirs, files in os.walk(os.path.join(REPO, top)):
                dirs[:] = [d for d in dirs if d != '__pycache__']
                for f in sorted(files):
                    if f.endswith('.py'):
                        path = os.path.join(root, f)
                        try:
                            compile(read(path, 'rb'), path, 'exec', dont_inherit=True)      # in memory: no .pyc written
                        except SyntaxError as e:
                            bad.append('%s: %s' % (os.path.relpath(path, REPO), e))
        self.assertEqual(bad, [])

    def dataset_copy(self):
        """A temporary copy of the folders make_library.py manages (the models as empty stand-ins)."""
        tmp = tempfile.mkdtemp(prefix='toothform-stale-')
        self.addCleanup(shutil.rmtree, tmp, True)
        for rel in sorted(ML.managed_paths()):
            dst = C.local(tmp, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel.endswith('.glb'):
                open(dst, 'wb').close()
            else:
                shutil.copyfile(C.local(REPO, rel), dst)
        return tmp

    STRAYS = ('literature/comparison/README.md', 'literature/comparison/notes-2026.csv', 'designs/experiment/my_design.json',
              'designs/max_central/old_plate.png', 'teeth/99_scratch/tooth_99.json')

    def test_files_it_does_not_write_survive(self):
        tmp = self.dataset_copy()
        for rel in self.STRAYS:
            os.makedirs(os.path.dirname(C.local(tmp, rel)), exist_ok=True)
            with open(C.local(tmp, rel), 'w') as fh:
                fh.write('kept\n')
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            removed = ML.remove_stale(tmp, ML.managed_paths())
        self.assertEqual(removed, [])
        for rel in self.STRAYS:
            self.assertTrue(os.path.isfile(C.local(tmp, rel)), rel)
            self.assertIn('left in place (not written by this script): %s' % rel, buf.getvalue())

    def test_a_stale_managed_file_is_still_removed(self):
        tmp = self.dataset_copy()
        stale, linked = 'literature/comparison/max_m1.md', 'designs/man_m1/man_m1_plate.png'
        target = os.path.join(tmp, 'elsewhere.png')
        shutil.move(C.local(tmp, linked), target); os.symlink(target, C.local(tmp, linked))
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            removed = ML.remove_stale(tmp, ML.managed_paths() - {stale, linked})
        self.assertEqual(removed, [stale])
        self.assertFalse(os.path.exists(C.local(tmp, stale)))
        self.assertTrue(os.path.islink(C.local(tmp, linked)) and os.path.isfile(target))      # never through a link
        # a whole tooth folder: removed with its files only once nothing else is in it
        folder, num = C.tooth_folder(5), 5
        mine = {'%s/tooth_%02d.json' % (folder, num), '%s/tooth_%02d_display.glb' % (folder, num)}
        open(C.local(tmp, folder + '/notes.txt'), 'w').close()
        with contextlib.redirect_stdout(io.StringIO()):
            removed = ML.remove_stale(tmp, ML.managed_paths() - mine)
        self.assertEqual(sorted(removed), sorted(mine))
        self.assertTrue(os.path.isfile(C.local(tmp, folder + '/notes.txt')))

    def test_markers_written_any_other_way_stop_the_command(self):
        for text in ('n = <!--generated:type-count-->16<!--/generated:type-count-->',
                     'n = <!-- generated:Type-Count -->16<!-- /generated:Type-Count -->',
                     'n = <!-- generated:type-count -->16<!-- / generated:type-count -->'):
            with self.assertRaises(SystemExit, msg=text):
                UD.update_text(text, None)
        quoted = 'blocks sit between `<!-- generated:NAME -->` and `<!-- /generated:NAME -->`'
        self.assertEqual(UD.update_text(quoted, None), quoted)

    def test_a_crlf_document_keeps_its_block_layout(self):
        text = 'Types:\r\n<!-- generated:type-count -->\r\nold\r\n<!-- /generated:type-count -->\r\nend\r\n'
        want = 'Types:\r\n<!-- generated:type-count -->\r\n%d\r\n<!-- /generated:type-count -->\r\nend\r\n' % C.N_TYPES
        self.assertEqual(UD.update_text(text, None), want)
        lf = 'Types: <!-- generated:type-count -->x<!-- /generated:type-count -->.\n'
        self.assertEqual(UD.update_text(lf, None), 'Types: <!-- generated:type-count -->%d<!-- /generated:type-count -->.\n' % C.N_TYPES)

    def test_every_markdown_document_is_checked(self):
        docs = [os.path.relpath(p, REPO).replace(os.sep, '/') for p in UD.documents(REPO)]
        for rel in ('README.md', 'CONTRIBUTING.md', 'docs/METHODS.md', 'docs/DATA.md', 'generator/README.md', 'literature/form_facts.md'):
            self.assertIn(rel, docs)
        self.assertEqual([d for d in docs if d.startswith('docs/history/') or not d.endswith('.md')], [])

    def test_third_molar_forms_are_merged_word_by_word(self):
        saved = dict(FORMS.CHOSEN)
        self.addCleanup(lambda: (FORMS.CHOSEN.clear(), FORMS.CHOSEN.update(saved)))
        cases = [('Crown, one body, three canals, fused roots', 'Crown, one body, two canals, fused roots',
                  'Crown, one body, three canals (upper) or two (lower), fused roots'),
                 ('Crown, three canals', 'Crown, two canals', 'Crown, three canals (upper) or two (lower)'),
                 ('Crown, three roots', 'Crown, two', 'Crown, three roots (upper) or two (lower)')]
        for upper, lower, want in cases:
            FORMS.CHOSEN.clear()
            FORMS.CHOSEN.update({'max_m3': (upper, 'why'), 'man_m3': (lower, 'why')})
            self.assertEqual(UD.b_forms_chosen(None).splitlines()[2], '| Third molars (all four) | %s | why |' % want)


class FieldsAreDocumented(unittest.TestCase):
    """Every field docs/DATA.md names for a file exists in it, and every field of the file is named there."""

    @classmethod
    def setUpClass(cls):
        cls.doc = read(os.path.join(REPO, 'docs', 'DATA.md'))

    def section(self, title):
        m = re.search(r'^#+ %s\n(.*?)(?=^#+ |\Z)' % re.escape(title), self.doc, re.S | re.M)
        self.assertIsNotNone(m, 'docs/DATA.md has no section %r' % title)
        return m.group(1)

    def table_fields(self, text):
        """The names in code type in the first column of a Markdown table."""
        out = set()
        for line in text.splitlines():
            cells = line.split('|')
            if line.startswith('|') and len(cells) > 2 and not set(cells[1].strip()) <= set('-'):
                out |= set(re.findall(r'`([a-z_][A-Za-z0-9_]*)`', cells[1]))
        return out

    def row(self, text, name):
        for line in text.splitlines():
            if line.startswith('| `%s`' % name):
                return line
        self.fail('docs/DATA.md has no row for %s' % name)

    @staticmethod
    def codes(text):
        return set(re.findall(r'`([a-z_][A-Za-z0-9_]*)`', text))

    def test_tooth_record(self):
        self.assertEqual(self.table_fields(self.section('`teeth/NN_<name>/tooth_NN.json`')), set(teeth()[8][1]))

    def test_index(self):
        self.assertEqual(self.codes(self.section('`teeth/index.csv`')), set(header('teeth/index.csv')))

    def test_design_record(self):
        documented = self.table_fields(self.section('`designs/<type>/<type>_design.json`'))
        keys = set()
        for k in TYPES:
            keys |= set(design(k))
        self.assertEqual(keys - documented, set())
        self.assertEqual(documented - keys - {'build_date', 'provenance'}, set())   # written by builds from 2026-11-23 on

    def test_recorded_value_fields(self):
        documented = self.codes(self.row(self.section('`designs/<type>/<type>_design.json`'), 'recorded'))
        self.assertEqual(documented - {'recorded'}, set(design(TYPES[0])['recorded'][0]))

    def test_literature_csv_files(self):
        lit = self.section('`literature/`')
        for path, name in (('literature/recorded_values.csv', 'recorded_values.csv'), ('literature/sources.csv', 'sources.csv'),
                           ('literature/comparison/comparison_all.csv', 'comparison/comparison_all.csv'),
                           ('literature/comparison/measurements_all.csv', 'comparison/measurements_all.csv')):
            values = {'yes', 'secondary'} if name == 'sources.csv' else set()       # documented values of a column
            documented = self.codes(self.row(lit, name)) - values
            self.assertEqual(documented, set(header(path)), name)

    def test_summary(self):
        s = load(os.path.join(REPO, 'literature', 'comparison', 'summary.json'))
        fields = set(s) | set(s['types'][0]) | set(s['outside_published_spread'][0]) | set(s['totals']) | set(s['repeated_rows'])
        fields |= set(s['repeated_rows']['each_value_counted_once']) | set(s['verdicts'][0])
        self.assertEqual(self.codes(self.row(self.section('`literature/`'), 'comparison/summary.json')), fields)

    def test_verification(self):
        v = load(os.path.join(REPO, 'literature', 'comparison', 'verification.json'))
        fields = set(v) | {k for t in v['teeth'] for k in t} | set(v['checks'])
        self.assertEqual(self.codes(self.row(self.section('`literature/`'), 'comparison/verification.json')), fields)

    def test_material_literature(self):
        line = [x for x in self.section('`materials/`').splitlines() if x.startswith('- `material_literature.csv`')][0]
        self.assertEqual(self.codes(line) - {'material_literature'}, set(header('materials/material_literature.csv')))


class NoPrivateDetails(unittest.TestCase):
    # The searches for private details and removed links. Each word is written in two pieces so that this file
    # does not itself match a search of the repository for it.
    J = ''.join
    PATTERNS = [J(['/Use', 'rs/']), J(['sansar', 'gupta']), J(['Local', 'Builds']), J([r'\bExam', r'ples\b']), J([r'\bTra', r'sh\b']),
                J([r'\bDown', r'loads\b']), J(['(?i)dent ?', '1107']), J(['App ', 'Store']), J(['Test', 'Flight']), J(['46B67', 'PM7QR']),
                J(['pocket', 'dentistry']), J(['(?i)mydental', 'key']), J(['medical', 'sutras']), J([r'thea\.', 'study']), J(['coco', 'note']),
                J(['slide', 'share']), J(['wp-content', '/uploads']), J([r'i0\.wp', r'\.com']), J(['uomusta', 'nsiriyah']), J([r'uomus\.', 'edu']),
                J(['uoba', 'srah']), J([r'manara\.', 'edu']), J(['My ', 'Drive']), J(['Dental', 'Morphology']), J(['Model', 'Sources']),
                r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}', r'(?<![\d.])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?![\d.])']
    TEXT = ('.md', '.json', '.csv', '.py', '.txt', '.cff')
    ROOT_FILES = ('README.md', 'CONTRIBUTING.md', 'CITATION.cff', 'THIRD_PARTY_NOTICES.md', 'LICENSE', 'LICENSE-DATA', 'SHA256SUMS',
                  'requirements.txt', '.gitignore', '.gitattributes')
    FOLDERS = ('anatomy', 'designs', 'docs', 'generator', 'literature', 'materials', 'teeth', 'tests', 'tools')

    def published(self, suffixes):
        """The dataset's files of the given types: the root files and those in the dataset's folders."""
        for f in self.ROOT_FILES:
            if os.path.exists(os.path.join(REPO, f)) and (suffixes == self.TEXT or f.endswith(suffixes)):
                yield os.path.join(REPO, f)
        for top in self.FOLDERS:
            for d, dirs, files in os.walk(os.path.join(REPO, top)):
                dirs[:] = sorted(x for x in dirs if x != '__pycache__' and not x.startswith('.'))
                for f in sorted(files):
                    if f.endswith(suffixes):
                        yield os.path.join(d, f)

    def scan(self, name, text):
        hits = []
        for p in self.PATTERNS:
            for m in re.finditer(p, text):
                hits.append('%s: %r' % (name, text[max(0, m.start() - 30):m.end() + 30]))
        return hits

    def test_text_files(self):
        hits = []
        me = os.path.abspath(__file__)
        for path in self.published(self.TEXT):
            if os.path.abspath(path) != me:
                hits += self.scan(os.path.relpath(path, REPO), read(path))
        self.assertEqual(hits, [])

    def test_model_and_image_files(self):
        hits = []
        for path in list(self.published(('.glb', '.png'))) + [os.path.join(REPO, 'overview_16_types.png')]:
            b = read(path, 'rb')
            if path.endswith('.glb'):
                jl = int.from_bytes(b[12:16], 'little')
                hits += self.scan(os.path.basename(path), b[20:20 + jl].decode('utf-8'))      # the JSON chunk
            else:
                hits += self.scan(os.path.basename(path), png_text(b))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()

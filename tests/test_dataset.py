"""Checks of the published dataset.

    python3 -B -m unittest discover -s tests -v        (from the repository folder; needs NumPy)

32 complete teeth; the checksums; the mirror pairs; STL files that are closed, consistently oriented, the size of
their models and mirrored like them; a listed source for every recorded value and anatomy fact; and no private
paths or removed links anywhere in the text. Files of the release archives (detail models, STL files) are
checked when they are present in the tooth folders.
"""
import os, re, csv, sys, json, zlib, struct, hashlib, tempfile, shutil, unittest
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'tools'))
import export_stl as STL

TYPES = ('max_central', 'max_lateral', 'max_canine', 'max_pm1', 'max_pm2', 'max_m1', 'max_m2', 'max_m3',
         'man_central', 'man_lateral', 'man_canine', 'man_pm1', 'man_pm2', 'man_m1', 'man_m2', 'man_m3')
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
        out[num] = (folder, load(os.path.join(REPO, folder, 'tooth_%02d.json' % num)))
    return out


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
    with open(os.path.join(REPO, path), newline='') as fh:
        return list(csv.DictReader(fh))


class CompleteTeeth(unittest.TestCase):
    def test_thirty_two_teeth(self):
        t = teeth()
        self.assertEqual(sorted(t), list(range(1, 33)))
        index = {int(r['universal']): r for r in rows('teeth/index.csv')}
        self.assertEqual(sorted(index), list(range(1, 33)))
        sides = {'right': 0, 'left': 0}
        for num, (folder, ident) in t.items():
            self.assertTrue(os.path.getsize(os.path.join(REPO, folder, 'tooth_%02d_display.glb' % num)) > 1e6, num)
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
        for key in TYPES:
            for f in ('%s_design.json' % key, '%s_plate.png' % key):
                self.assertTrue(os.path.exists(os.path.join(REPO, 'designs', key, f)), f)
            self.assertTrue(os.path.exists(os.path.join(REPO, 'literature', 'comparison', key + '.md')), key)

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


class Checksums(unittest.TestCase):
    def test_every_model_file_is_listed_and_matches(self):
        sums = {}
        for line in read(os.path.join(REPO, 'SHA256SUMS')).splitlines():
            m = re.match(r'([0-9a-f]{64})  (\S.*)$', line.rstrip('\n'))
            self.assertIsNotNone(m, line)
            sums[m.group(2)] = m.group(1)
        expected = set()
        for num, (folder, _) in teeth().items():
            for name in ('tooth_%02d_display.glb', 'tooth_%02d_detail.glb', 'tooth_%02d_display.stl'):
                expected.add(os.path.join(folder, name % num))
        self.assertEqual(set(sums), expected)
        checked = 0
        for rel, digest in sums.items():
            path = os.path.join(REPO, rel)
            if rel.endswith('_display.glb'):
                self.assertTrue(os.path.exists(path), rel)
            if os.path.exists(path):
                self.assertEqual(sha256(path), digest, rel)
                checked += 1
        self.assertGreaterEqual(checked, 32)
        found = [os.path.relpath(os.path.join(d, f), REPO) for d, _, fs in os.walk(os.path.join(REPO, 'teeth')) for f in fs if f.endswith(('.glb', '.stl'))]
        self.assertEqual(sorted(set(found) - set(sums)), [], 'model files not listed in SHA256SUMS')


class MirrorPairs(unittest.TestCase):
    def test_left_display_model_is_the_mirrored_right(self):
        t = teeth()
        for num, (folder, ident) in sorted(t.items()):
            if ident['side'] != 'right':
                continue
            left = next(n for n, (_, i) in t.items() if i['mirror_of'] == num)
            R, rdoc = STL.read_glb(os.path.join(REPO, folder, 'tooth_%02d_display.glb' % num), normals=True)
            L, ldoc = STL.read_glb(os.path.join(REPO, t[left][0], 'tooth_%02d_display.glb' % left), normals=True)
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
            meshes, _ = STL.read_glb(os.path.join(REPO, os.path.dirname(rel), 'tooth_%02d_display.glb' % num))
            v = np.concatenate([meshes[n][0] for n in INTERFACES])
            self.assertTrue(np.allclose(c['bounds_mm'], [v.min(axis=0), v.max(axis=0)], atol=0.01), rel)
            tri, _ = STL.read_stl(os.path.join(self.tmp, rel))
            self.assertEqual(len(tri), c['triangles'])

    def test_left_stl_is_the_mirrored_right(self):
        t = teeth()
        for num, (folder, ident) in t.items():
            if ident['side'] != 'left':
                continue
            right = ident['mirror_of']
            lt, _ = STL.read_stl(os.path.join(self.tmp, folder, 'tooth_%02d_display.stl' % num))
            rt, _ = STL.read_stl(os.path.join(self.tmp, t[right][0], 'tooth_%02d_display.stl' % right))
            self.assertTrue(np.array_equal(rt[:, ::-1] * np.array([-1, 1, 1], 'f4'), lt), num)

    def test_stl_files_match_the_checksums(self):
        sums = {}
        for line in read(os.path.join(REPO, 'SHA256SUMS')).splitlines():
            digest, rel = line.split('  ', 1)
            sums[rel] = digest
        for rel in self.written:
            self.assertEqual(sha256(os.path.join(self.tmp, rel)), sums[rel], rel)


class Sources(unittest.TestCase):
    def test_every_recorded_value_has_a_listed_source(self):
        src = {r['source']: r for r in rows('literature/sources.csv')}
        for r in src.values():
            self.assertTrue(r['citation'].strip(), r['source'])
            self.assertTrue(r['link'] or r['how_read'], r['source'])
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
            for r in load(os.path.join(REPO, 'designs', key, '%s_design.json' % key))['recorded']:
                self.assertIn(r['source'], src, (key, r))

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


class NoPrivateDetails(unittest.TestCase):
    # The searches for private details and removed links. Each word is written in two pieces so that this file
    # does not itself match a search of the repository for it.
    J = ''.join
    PATTERNS = [J(['/Use', 'rs/']), J(['sansar', 'gupta']), J(['Local', 'Builds']), J([r'\bExam', r'ples\b']), J([r'\bTra', r'sh\b']),
                J([r'\bDown', r'loads\b']), J(['(?i)dent ?', '1107']), J(['App ', 'Store']), J(['Test', 'Flight']), J(['46B67', 'PM7QR']),
                J(['pocket', 'dentistry']), J(['(?i)mydental', 'key']), J(['medical', 'sutras']), J([r'thea\.', 'study']), J(['coco', 'note']),
                J(['slide', 'share']), J(['wp-content', '/uploads']), J([r'i0\.wp', r'\.com']), J(['uomusta', 'nsiriyah']), J([r'uomus\.', 'edu']),
                J(['uoba', 'srah']), J([r'manara\.', 'edu']), J(['My ', 'Drive']),
                r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}', r'(?<![\d.])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?![\d.])']
    TEXT = ('.md', '.json', '.csv', '.py', '.txt', '.cff', '.gitignore')

    def scan(self, name, text):
        hits = []
        for p in self.PATTERNS:
            for m in re.finditer(p, text):
                hits.append('%s: %r' % (name, text[max(0, m.start() - 30):m.end() + 30]))
        return hits

    def test_text_files(self):
        hits = []
        me = os.path.abspath(__file__)
        for d, dirs, files in os.walk(REPO):
            dirs[:] = [x for x in dirs if x not in ('.git', '__pycache__', 'build', 'stl')]
            for f in files:
                path = os.path.join(d, f)
                if os.path.abspath(path) == me or not (f.endswith(self.TEXT) or f in ('LICENSE', 'LICENSE-DATA', 'SHA256SUMS')):
                    continue
                hits += self.scan(os.path.relpath(path, REPO), read(path))
        self.assertEqual(hits, [])

    def test_model_and_image_files(self):
        hits = []
        for d, dirs, files in os.walk(REPO):
            dirs[:] = [x for x in dirs if x not in ('.git', '__pycache__', 'build', 'stl')]
            for f in files:
                if f.endswith(('.glb', '.png')):
                    b = read(os.path.join(d, f), 'rb')
                    if f.endswith('.glb'):
                        jl = int.from_bytes(b[12:16], 'little')
                        hits += self.scan(f, b[20:20 + jl].decode('utf-8'))      # the JSON chunk
                    else:
                        hits += self.scan(f, png_text(b))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()

"""Names, constants and small helpers shared by the generator scripts, the tools and the tests.

Everything here needs only the Python standard library (and teeth.py, materials.py and forms.py, which are plain
data), so that tools/ and tests/ can import it with NumPy alone. Each constant has its single home here or in the
module named beside it; the other scripts import it from there.
"""
import os, re, csv, io, json, hashlib, datetime

GEN = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(GEN)

import teeth as TEETH
import materials as MATS

TYPES = tuple(TEETH.ORDER)                 # the sixteen tooth-type keys, in the order of teeth.py
N_TYPES = len(TYPES)

# ---- what every tooth is (tooth_NN.json `note`; glTF `extras.note` from the next build on) -------------------------
NOTE = ('Idealised tooth designed by this project\'s generator from textbook descriptions and published average '
        'dimensions: not a scan, not a specimen and not measured from any real tooth. Not reviewed by a dental '
        'anatomist, not validated and not a medical device.')

# ---- names of the teeth and of their folders ------------------------------------------------------------------------


def tooth_name(key, side):
    """'Maxillary right central incisor' for the right tooth of max_central."""
    arch, rest = TEETH.info(key)['type_name'].split(' ', 1)
    return '%s %s %s' % (arch, side, rest)


def tooth_rows():
    """All thirty-two teeth in Universal order: (number, FDI, side, type key, name)."""
    rows = []
    for key in TYPES:
        i = TEETH.info(key)
        rows.append((i['universal'], i['fdi'], 'right', key, tooth_name(key, 'right')))
        rows.append((i['universal_left'], i['fdi_left'], 'left', key, tooth_name(key, 'left')))
    return sorted(rows)


def tooth_folder(num):
    """'teeth/NN_<name>' of Universal number num, with forward slashes (as SHA256SUMS and the archives use them)."""
    for n, _fdi, side, key, name in tooth_rows():
        if n == num:
            return 'teeth/%02d_%s' % (n, name.lower().replace(' ', '_'))
    raise ValueError('no tooth with Universal number %r; the teeth are numbered 1-32' % (num,))


def tooth_folders():
    """{Universal number: 'teeth/NN_<name>'} of all thirty-two teeth."""
    return {n: tooth_folder(n) for n, *_ in tooth_rows()}


def local(base, rel):
    """A relative 'a/b/c' path under base, for this system."""
    return os.path.join(base, *rel.split('/'))


# ---- measurements the verification's dimension check (and recorded_values.csv `compared_in`) use ------------------
DIMS = ('crown_length', 'root_length', 'mesial_root_length', 'distal_root_length', 'mb_root_length', 'db_root_length',
        'palatal_root_length', 'crown_md', 'crown_fl', 'cervix_md', 'cervix_fl', 'cej_curve_mesial', 'cej_curve_distal')

# ---- checks of verify_designed.py, in the order of its table -------------------------------------------------------
BUILD_CHECKS = ('dimensions', 'form', 'meshes', 'enamel', 'dentin', 'canals', 'mirror', 'materials', 'occlusal')
DATASET_CHECKS = BUILD_CHECKS + ('checksums',)

# ---- the glTF material of each interface: colour, roughness and index of refraction ---------------------------------
# The index of refraction comes from materials.py (enamel, cementum for the root surface, dentin for the junction, and
# the pulp's assumed value), so the model files and the material block cannot disagree.
_OPT = {t: MATS.MATERIALS[t]['optical'] for t in ('enamel', 'dentin', 'cementum', 'pulp')}
GLTF_MATERIALS = {
    'enamel_surface': dict(color=(0.93, 0.92, 0.88), roughness=0.25, ior=_OPT['enamel']['refractive_index']['value'], tissue='enamel'),
    'root_surface': dict(color=(0.86, 0.78, 0.60), roughness=0.7, ior=_OPT['cementum']['refractive_index']['value'], tissue='cementum'),
    'dej': dict(color=(0.90, 0.76, 0.50), roughness=0.7, ior=_OPT['dentin']['refractive_index']['value'], tissue='dentin'),
    'pulp_wall': dict(color=(0.72, 0.20, 0.20), roughness=0.7, ior=_OPT['pulp']['refractive_index_assumed'], tissue='pulp (assumed)'),
}

# ---- controlled vocabulary of `kind` in literature/sources.csv (and the research records it comes from) -------------
KINDS = ('journal article', 'review article', 'textbook', 'book chapter', 'thesis', 'software', 'patent')

# ---- build date ------------------------------------------------------------------------------------------------------
# The records built before the build date was recorded (all of them up to the next build) were built and measured on
# 18 November 2026, the date the documents give; they are reported with that date.
LEGACY_BUILD_DATE = '2026-11-18'


def resolve_date(text=None):
    """The date to record: `text` (YYYY-MM-DD) if given, else SOURCE_DATE_EPOCH if set, else today (UTC)."""
    if text:
        try:
            return datetime.date.fromisoformat(text).isoformat()
        except ValueError:
            raise SystemExit('not a date in the form YYYY-MM-DD: %r' % text)
    epoch = os.environ.get('SOURCE_DATE_EPOCH')
    if epoch:
        try:
            return datetime.datetime.utcfromtimestamp(int(epoch)).date().isoformat()
        except ValueError:
            raise SystemExit('SOURCE_DATE_EPOCH is not a whole number of seconds: %r' % epoch)
    return datetime.datetime.utcnow().date().isoformat()


def build_date(record):
    """The date a design record was built, or LEGACY_BUILD_DATE for a record from before it was recorded."""
    return record.get('build_date') or LEGACY_BUILD_DATE


def build_dates_text(records):
    """'2026-11-18', or '2026-11-18 to 2026-11-20' when the types were built on different days."""
    dates = sorted({build_date(r) for r in records})
    return dates[0] if len(dates) == 1 else '%s to %s' % (dates[0], dates[-1])


# ---- provenance: which generator built a design record ----------------------------------------------------------------
# The source files that determine the geometry and the measurements. A change to any of them is a new design.
GEOMETRY_SOURCES = ('teeth.py', 'toothgen.py', 'kit.py', 'multimesh.py', 'measure.py', 'specs_molars.py',
                    'design_canine.py', 'design_incisor.py', 'design_incisors.py', 'design_man_canine.py',
                    'design_molar.py', 'design_molars.py', 'design_premolar.py')
PACKAGES = ('numpy', 'scipy', 'scikit-image', 'pillow')
NO_PROVENANCE = 'built before provenance was recorded'


def source_hash(gen_dir=GEN):
    """SHA-256 over the geometry source files (names and contents, line endings read as LF)."""
    h = hashlib.sha256()
    for name in sorted(GEOMETRY_SOURCES):
        with open(os.path.join(gen_dir, name), 'rb') as fh:
            data = fh.read().replace(b'\r\n', b'\n')
        h.update(name.encode() + b'\0' + data + b'\0')
    return h.hexdigest()


def provenance(date):
    """The provenance block a build writes into each design record."""
    import platform
    try:
        from importlib.metadata import version, PackageNotFoundError
    except ImportError:                                   # pragma: no cover (Python < 3.8)
        version = None
    pk = {}
    for p in PACKAGES:
        try:
            pk[p] = version(p) if version else None
        except Exception:
            pk[p] = None
    return dict(generator_sha256=source_hash(), generator_files=sorted(GEOMETRY_SOURCES), build_date=date,
                python='%s %s' % (platform.python_implementation(), platform.python_version()), packages=pk)


def provenance_report(records):
    """(state, text) for {type key: design record}: state is 'none' (built before provenance was recorded),
    'mixed' (types built by different generator sources, or some with and some without provenance), 'stale'
    (one generator, but not the current sources) or 'current'."""
    hashes = {k: (r.get('provenance') or {}).get('generator_sha256') for k, r in records.items()}
    known = {h for h in hashes.values() if h}
    if not known:
        return 'none', 'the design records were %s; the generator that built them cannot be confirmed' % NO_PROVENANCE
    if len(known) > 1 or None in hashes.values():
        groups = {}
        for k, h in sorted(hashes.items()):
            groups.setdefault(h[:12] if h else NO_PROVENANCE, []).append(k)
        return 'mixed', 'the tooth types were built by different generator sources: ' + '; '.join(
            '%s: %s' % (g, ', '.join(ks)) for g, ks in groups.items())
    h = known.pop()
    if h != source_hash():
        return 'stale', ('the design records were built by generator sources %s, but the geometry sources here hash to %s: '
                         'rebuild, or put back the sources that built them' % (h[:12], source_hash()[:12]))
    return 'current', 'built by the current generator sources (%s)' % h[:12]


# ---- COMPATIBILITY: field names of records built before 2026-11-23 ---------------------------------------------------
# REMOVE AFTER THE NEXT FULL BUILD. Builds from 2026-11-23 on write `type_key`, `type_name`, and `measurement` and
# `published_spread` in each recorded value; the design records in designs/ and the glTF files were written before
# that, with `key`, `tooth_type`, and `key` and `spread`. Everything that reads them goes through upgrade(), which
# accepts both. Once every design record and model file has been rebuilt, delete this block and the calls to it.
OLD_NAMES = {'key': 'type_key', 'tooth_type': 'type_name'}
OLD_RECORDED_NAMES = {'key': 'measurement', 'spread': 'published_spread'}


def upgrade(record):
    """A design record or a glTF file's extras with the current field names (a copy; the input is not changed)."""
    out = {OLD_NAMES.get(k, k): v for k, v in record.items()}
    if isinstance(out.get('recorded'), list):
        out['recorded'] = [{OLD_RECORDED_NAMES.get(k, k): v for k, v in r.items()} for r in out['recorded']]
    return out
# ---- end of COMPATIBILITY ------------------------------------------------------------------------------------------


# ---- reading and writing text files the same way on every system -----------------------------------------------------


def read_json(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def json_bytes(obj, ensure_ascii=True):
    return json.dumps(obj, indent=1, ensure_ascii=ensure_ascii).encode('utf-8')


def csv_bytes(header, rows):
    buf = io.StringIO(newline='')
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header); w.writerows(rows)
    return buf.getvalue().encode('utf-8')


def text_bytes(text):
    return text.replace('\r\n', '\n').encode('utf-8')


def sha256(path=None, data=None):
    h = hashlib.sha256()
    if data is not None:
        h.update(data)
        return h.hexdigest()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def write_bytes(path, data):
    """Writes data unless the file already holds exactly it; True if the file was written."""
    if os.path.exists(path):
        with open(path, 'rb') as fh:
            if fh.read() == data:
                return False
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(data)
    return True


def put(src, dst):
    """Copies a file unless the destination already holds the same content (compared by SHA-256); True if copied."""
    if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) and sha256(dst) == sha256(src):
        return False
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    tmp = dst + '.part'
    with open(src, 'rb') as a, open(tmp, 'wb') as b:
        for chunk in iter(lambda: a.read(1 << 20), b''):
            b.write(chunk)
    os.replace(tmp, dst)
    return True


# ---- fonts for the plates and the overview ---------------------------------------------------------------------------
# The pictures in this repository were drawn with Helvetica on macOS. Elsewhere give a TrueType font with --font; the pictures
# will then differ from the ones in this repository in their lettering.
FONT_CANDIDATES = ('/System/Library/Fonts/Helvetica.ttc', '/System/Library/Fonts/SFNS.ttf', '/Library/Fonts/Arial.ttf')


def find_font(path=None):
    """The TrueType font file to draw labels with: `path` if given, else the first of FONT_CANDIDATES that Pillow
    can load. Exits with a message when there is none (Pillow's own bitmap font would change every picture)."""
    from PIL import ImageFont
    for p in ([path] if path else FONT_CANDIDATES):
        try:
            ImageFont.truetype(p, 12)
            return p
        except Exception:
            if path:
                raise SystemExit('cannot load the font %r with Pillow; give a TrueType (.ttf, .ttc or .otf) file' % path)
    raise SystemExit('no label font found (looked for %s). Give a TrueType font with --font; the pictures will then '
                     'differ from the ones in this repository in their lettering.' % ', '.join(FONT_CANDIDATES))


def use_font(render_module, path):
    """Makes render.py draw its labels with the font file `path` (render.py itself is kept as the app has it)."""
    from PIL import ImageFont
    render_module._font = lambda size: ImageFont.truetype(path, size)

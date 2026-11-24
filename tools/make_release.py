"""Builds the two release archives of the designed teeth and checks them against SHA256SUMS.

    python3 -B tools/make_release.py --build BUILD_DIR --out OUT_DIR [--version X.Y.Z]
    python3 -B tools/make_release.py --build BUILD_DIR --write-checksums

BUILD_DIR is a generator build, as generator/build_designed.py writes it (<type>/tooth_NN_detail.glb and
tooth_NN_display.glb). OUT_DIR receives:

  ToothFormTeeth-<version>-detail-glb.zip   the 32 detail-level models (0.05 mm), teeth/NN_<name>/tooth_NN_detail.glb
  ToothFormTeeth-<version>-stl.zip          the 32 whole-tooth STL files at the display level (0.10 mm),
                                            teeth/NN_<name>/tooth_NN_display.stl, written by tools/export_stl.py

Both use the layout of the repository, so unpacking one in the repository's folder puts each file beside the
tooth's display model. Each archive also carries RELEASE-README.txt, LICENSE-DATA and SHA256SUMS.

Checks: the build's display models must be byte for byte the repository's; every model file put into an archive
is checked against SHA256SUMS before it is written and again when read back from the finished archive; every
STL file must be closed and consistently oriented with a positive volume; an archive of 2 GB or more is refused.
--write-checksums only rewrites SHA256SUMS from the build and the repository, and writes no archive (for a
maintainer, after the teeth have been rebuilt on purpose); it needs no --out. Every archive member is dated with
the build date recorded in the design records (2026-11-18 for records built before it was recorded), so that the
same files give the same archive. The version is --version or the one in CITATION.cff; without either the
script stops. Only NumPy is needed. The staging folder is removed at the end.
"""
import os, re, sys, json, shutil, hashlib, zipfile, argparse, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import export_stl as STL
import common as C                         # (export_stl puts generator/ on the path)
VERSION = re.compile(r'^\d+\.\d+\.\d+([-.][0-9A-Za-z.]+)?$')

LIMIT = 2 * 1024 ** 3
README = """ToothForm Designed Teeth {version}: {what}

Thirty-two permanent teeth designed by a generator from textbook descriptions and published average
dimensions. Each left tooth is the mirror image of its right tooth. They are idealised forms: not scans, not
specimens, not measured from any real tooth, not reviewed by a dental anatomist and not validated.

Educational models only. Not a medical device. Not for diagnosis, treatment planning, or making restorations,
guides or appliances for patients. No warranty. Check against authoritative references.

The teeth/ folder here has the layout of the ToothForm Designed Teeth repository. Keep it as a separate folder
(the tools take it with --detail-root or --detail), or unpack it into the repository's folder without replacing
anything: "unzip -n <this archive> -d <repository folder>" (-n keeps the repository's own LICENSE-DATA and
SHA256SUMS, which these copies match). Do not drag the teeth folder onto the repository's in Finder or Explorer:
replacing folders there deletes the files already in them. SHA256SUMS lists every model file of
the dataset; check the files you have with "shasum -a 256 -c --ignore-missing SHA256SUMS" (on Linux,
"sha256sum -c --ignore-missing SHA256SUMS").

{units}

Licence: CC BY-NC 4.0 (LICENSE-DATA). Attribution: "ToothForm Designed Teeth by Sansar Gupta".
Commercial use needs a separate licence; ask through an issue on the repository.
"""
UNITS = {'detail-glb': 'glTF 2.0 binary, one mesh per tissue interface (enamel surface, root surface, enamel-dentin junction, pulp wall);\nmillimetres in the file, +Z occlusal, +Y facial; the root node converts to metres and Y-up. See docs/DATA.md.',
         'stl': 'Binary STL, one closed whole-tooth surface per file; millimetres, in the tooth\'s own frame\n(+Z occlusal, +Y facial, origin on the root axis at the facial cervical line). See docs/DATA.md.'}


def sha256(path=None, data=None, stream=None):
    """SHA-256 of bytes, of a file, or of an open binary stream, read in 1 MB pieces."""
    h = hashlib.sha256()
    if data is not None:
        h.update(data)
    elif stream is not None:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            h.update(chunk)
    else:
        with open(path, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
    return h.hexdigest()


def check_archive(path, sums):
    """Number of model files in the archive, each checked against SHA256SUMS; raises SystemExit on a mismatch."""
    checked = 0
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            sys.exit('%s: a member fails its CRC check' % path)
        for name in z.namelist():
            if name.endswith(('.glb', '.stl')):
                with z.open(name) as fh:
                    if sums.get(name) != sha256(stream=fh):
                        sys.exit('%s: %s does not match SHA256SUMS' % (path, name))
                checked += 1
    return checked


def read_sums(path):
    sums = {}
    with open(path, encoding='utf-8') as fh:
        lines = fh.read().splitlines()
    for line in lines:
        m = re.match(r'([0-9a-f]{64})  (\S.*)$', line.rstrip('\n'))
        if m:
            sums[m.group(2)] = m.group(1)
    return sums


def version_from_citation():
    """The version in CITATION.cff, or None."""
    path = os.path.join(REPO, 'CITATION.cff')
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as fh:
        lines = fh.read().splitlines()
    for line in lines:
        m = re.match(r'version:\s*"?([^"\s]+)', line)
        if m:
            return m.group(1)
    return None


def stamp():
    """The archive members' date: the build date of the design records in designs/ (one date, the latest if the
    types were built on different days)."""
    dates = [C.build_date(C.read_json(os.path.join(REPO, 'designs', k, '%s_design.json' % k))) for k in C.TYPES]
    y, m, d = (int(x) for x in max(dates).split('-'))
    return (y, m, d, 0, 0, 0)


def teeth():
    """[(number, folder, type key)] from the repository's tooth folders and tooth_NN.json."""
    out = []
    for num, folder in sorted(STL.tooth_folders(REPO).items()):
        with open(os.path.join(REPO, folder, 'tooth_%02d.json' % num), encoding='utf-8') as fh:
            ident = json.load(fh)
        out.append((num, folder, ident['type_key']))
    return out


def write_zip(path, members, date):
    """members: [(archive name with forward slashes, bytes or a file path)], written in order with fixed dates;
    files are streamed, not held in memory."""
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in members:
            info = zipfile.ZipInfo(name, date)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            if isinstance(data, bytes):
                z.writestr(info, data, compresslevel=9)
            else:
                with open(data, 'rb') as src, z.open(info, 'w') as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)


def main():
    ap = argparse.ArgumentParser(description='Builds the two release archives of the designed teeth (the detail-level glTF models '
                                 'and the whole-tooth STL files, each in the repository\'s teeth/ layout) and checks every model '
                                 'file against SHA256SUMS; or, with --write-checksums, rewrites SHA256SUMS from the build and the '
                                 'repository without writing any archive. Needs only NumPy.')
    ap.add_argument('--build', required=True, help='generator build folder (<type>/tooth_NN_detail.glb)')
    ap.add_argument('--out', help='folder for the archives (required unless --write-checksums); outside the repository')
    ap.add_argument('--version', default=None, help='release version (default: the version in CITATION.cff)')
    ap.add_argument('--write-checksums', action='store_true', help='rewrite SHA256SUMS and stop, writing no archive')
    a = ap.parse_args()
    if not a.write_checksums and not a.out:
        ap.error('--out is required to write the archives')
    if a.out and (os.path.abspath(a.out) + os.sep).startswith(os.path.join(REPO, '')):
        ap.error('--out must be outside the repository (%s)' % REPO)
    if not os.path.isdir(a.build):
        ap.error('no such build folder: %s' % a.build)
    version = a.version or version_from_citation()
    if not version and not a.write_checksums:
        ap.error('no version: give --version, or a version line in CITATION.cff')
    if version and not VERSION.fullmatch(version):
        ap.error('version %r is not of the form 1.2.3 (optionally -suffix of letters, digits and dots)' % version)
    sums_path = os.path.join(REPO, 'SHA256SUMS')
    sums = {} if a.write_checksums else read_sums(sums_path)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        staging = os.path.join(a.out, 'staging-%s' % version)
        shutil.rmtree(staging, ignore_errors=True)
    else:
        staging = tempfile.mkdtemp(prefix='toothform-release-')
    found, problems = {}, []

    def expect(rel, digest):
        found[rel] = digest
        if not a.write_checksums and sums.get(rel) != digest:
            problems.append('%s: %s' % (rel, 'not listed in SHA256SUMS' if rel not in sums else 'SHA-256 differs from SHA256SUMS'))

    rows = teeth()
    if len(rows) != 32:
        sys.exit('expected 32 tooth folders in %s, found %d' % (os.path.join(REPO, 'teeth'), len(rows)))
    detail = []
    for num, folder, key in rows:
        disp_repo = STL.local(REPO, folder + '/tooth_%02d_display.glb' % num)
        disp_build = os.path.join(a.build, key, 'tooth_%02d_display.glb' % num)
        d_repo = sha256(disp_repo)
        expect(folder + '/tooth_%02d_display.glb' % num, d_repo)
        if sha256(disp_build) != d_repo:
            problems.append('%s differs from the repository\'s display model: not the build these files came from' % disp_build)
        rel = folder + '/tooth_%02d_detail.glb' % num
        src = os.path.join(a.build, key, 'tooth_%02d_detail.glb' % num)
        expect(rel, sha256(src))
        detail.append((rel, src))
    stl = []
    for rel, result in STL.export(REPO, staging, 'display', ('whole',), quiet=True):
        if not (result['closed'] and result['oriented'] and result['volume_mm3'] > 0):
            problems.append('%s is not closed and consistently oriented with a positive volume' % rel)
        path = STL.local(staging, rel)
        expect(rel, sha256(path))
        stl.append((rel, path))
    if problems:
        shutil.rmtree(staging, ignore_errors=True)
        sys.exit('stopped before writing any archive:\n  ' + '\n  '.join(problems))
    if a.write_checksums:
        C.write_bytes(sums_path, ''.join('%s  %s\n' % (found[r], r) for r in sorted(found)).encode('utf-8'))
        shutil.rmtree(staging, ignore_errors=True)
        print('wrote SHA256SUMS: %d model files; no archive written' % len(found))
        return
    date = stamp()
    extras = []
    for name, path in (('LICENSE-DATA', os.path.join(REPO, 'LICENSE-DATA')), ('SHA256SUMS', sums_path)):
        with open(path, 'rb') as fh:
            extras.append((name, fh.read()))
    report = []
    for tag, members, what in (('detail-glb', detail, 'detail-level models (0.05 mm glTF)'), ('stl', stl, 'whole-tooth STL files (display level, 0.10 mm)')):
        path = os.path.join(a.out, 'ToothFormTeeth-%s-%s.zip' % (version, tag))
        readme = README.format(version=version, what=what, units=UNITS[tag]).encode()
        write_zip(path, [('RELEASE-README.txt', readme)] + extras + sorted(members), date)
        size = os.path.getsize(path)
        if size >= LIMIT:
            os.remove(path)
            sys.exit('%s would be %.2f GB, over the 2 GB limit; removed' % (path, size / 1024 ** 3))
        checked = check_archive(path, sums)
        report.append((os.path.basename(path), size, checked, sum(os.path.getsize(d) for _, d in members)))
    shutil.rmtree(staging, ignore_errors=True)
    for name, size, checked, raw in report:
        print('%-40s %8.1f MB (%d model files, %.1f MB before compression), every model file matches SHA256SUMS'
              % (name, size / 1e6, checked, raw / 1e6))


if __name__ == '__main__':
    main()

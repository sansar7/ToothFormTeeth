"""Builds the designed teeth: parts -> fields -> interfaces -> files, measurements and plates.

    python3 -B generator/build_designed.py --out BUILD_DIR [tooth keys ...] [--jobs N] [--detail 0.05] [--display 0.10]
                                           [--date YYYY-MM-DD] [--font FILE]
    python3 -B generator/build_designed.py --out BUILD_DIR --measure-only [tooth keys ...]
    python3 -B generator/build_designed.py --out BUILD_DIR --records-only [tooth keys ...]

Tooth keys are those of teeth.py (max_central ... man_m3); with none given, all sixteen types are built.
Each type is designed as a right tooth and written for both sides (the left tooth is its mirror image).
Outputs go to BUILD_DIR/<key>/. Each design record carries the build date (--date, else SOURCE_DATE_EPOCH, else
today) and the provenance of the build: a hash over the generator sources that determine the geometry and the
measurements, and the Python and package versions.
"""
import sys, os, time, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import multimesh as MM
import export as EX
import render as R
import measure as MEASURE
import references as REFS
import materials as MATS
import teeth as TEETH
import common as C


def checked(res):
    """The interfaces of a built tooth, after making sure that the tooth lies inside its grid."""
    key, inside = res['info']['key'], res['fields']['outer'] < 0
    for a in range(3):
        if np.take(inside, 0, axis=a).any() or np.take(inside, -1, axis=a).any():
            raise SystemExit('%s: the tooth touches the edge of its design grid (axis %d); widen the grid' % (key, a))
    P = res['patches']
    for name, to in (('enamel_surface', 'dej'), ('root_surface', 'pulp_wall'), ('dej', 'pulp_wall'), ('pulp_wall', 'root_surface')):
        P[name]['depth'] = MM.depth_to(P[name], P[to])
    return P


def records(key):
    return [dict(measurement=k, value=v, published_spread=sp, source=src, note=nt) for k, v, sp, src, nt in REFS.R.get(key, [])]


def relief(key):
    return dict(MATS.MODELLED[key], **MATS.MODELLED['all'])


def extras_for(info, side, s, lod, h, key):
    right = side == 'right'
    return dict(name=C.tooth_name(key, side), type_name=info['type_name'], type_key=key,
                universal=info['universal'] if right else info['universal_left'], fdi=info['fdi'] if right else info['fdi_left'],
                arch=info['arch'], side=side, units='millimetre',
                frame='right-handed; +Y facial, +Z occlusal, origin on the root axis at the facial cervical line',
                mesial_axis='+X' if s > 0 else '-X', level_of_detail=lod, voxel_mm=h, designed=True,
                note=C.NOTE, materials=MATS.MATERIALS, modelled_relief_mm=relief(key))


def load_record(jpath):
    if not os.path.exists(jpath):
        raise SystemExit('%s is missing: build the type first' % jpath)
    return C.upgrade(C.read_json(jpath))


def save_record(jpath, rep):
    C.write_bytes(jpath, C.json_bytes(rep))


def build_tooth(key, detail, display, out_root, date):
    out = os.path.join(out_root, key); os.makedirs(out, exist_ok=True)
    report = {}
    for lod, h in (('detail', detail), ('display', display)):
        t0 = time.time()
        res = TEETH.build(key, h); info = res['info']; P = checked(res)
        closed = {t: MM.closed_report(MM.tissue_mesh(P, t)) for t in MM.TISSUES}
        report[lod] = dict(voxel_mm=h, interfaces={n: dict(vertices=int(len(P[n]['v'])), triangles=int(len(P[n]['f']))) for n in MM.NAMES}, tissues=closed)
        if lod == 'detail':
            meas, line = MEASURE.measure(res, P); lm = res['landmarks']
            s = EX.mesial_sign(dict(info, side='right'))
            report.update(measurements_mm=meas, design_targets_mm=info['targets'], recorded=records(key), materials=MATS.MATERIALS, modelled_relief_mm=relief(key),
                          cervical_line=[[round(float(c), 3) for c in p * np.array([s, 1, 1])] for p in line[::max(1, len(line) // 240)]],
                          landmarks={k: _plain(lm[k]) for k in ('cusps', 'fossa', 'pits', 'chamber', 'furcation') if lm.get(k) is not None},
                          foramina=[[round(float(c), 3) for c in np.array(f) * np.array([s, 1, 1])] for f in res['tooth'].foramina])
            R.plate(res, os.path.join(out, '%s_plate.png' % key))
        for side in ('right', 'left'):
            s = EX.mesial_sign(dict(info, side=side)); num = info['universal'] if side == 'right' else info['universal_left']
            EX.write_glb(os.path.join(out, 'tooth_%02d_%s.glb' % (num, lod)), {n: EX.to_native(P[n], s) for n in MM.NAMES}, extras_for(info, side, s, lod, h, key))
        print('%s %s h=%.3f  %.0fs  %s' % (key, lod, h, time.time() - t0, {t: (c['triangles'], c['open_edges'], c['overshared_edges']) for t, c in closed.items()}), flush=True)
        del res, P
    info = TEETH.info(key)
    report.update(type_key=key, name=info['name'], type_name=info['type_name'], family=info['family'], arch=info['arch'],
                  universal=info['universal'], universal_left=info['universal_left'], fdi=info['fdi'], fdi_left=info['fdi_left'],
                  side='right', units='millimetre', mesial_axis='+X' if info['arch'] == 'upper' else '-X',
                  left_tooth='mirror image of the right tooth across the plane x = 0 (tooth_%02d_*.glb)' % info['universal_left'],
                  generator='generator/', build_date=date, provenance=C.provenance(date))
    save_record(os.path.join(out, '%s_design.json' % key), report)
    return report


def _plain(x):
    """Landmarks as plain JSON numbers; a landmark the tooth does not have (None) is left out."""
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_plain(v) for v in x]
    return round(float(x), 3)


def guard_provenance(rep, key, force, what, warn_only=False):
    """--measure-only and --records-only keep the models of an earlier build: refuse (or, for --records-only, which
    touches no geometry, warn) when the current generator sources did not build them."""
    h = (rep.get('provenance') or {}).get('generator_sha256')
    if h == C.source_hash():
        return
    why = ('%s: %s, so the generator that built its models cannot be confirmed' % (key, C.NO_PROVENANCE) if not h else
           '%s: its models were built by generator sources %s, not the current ones (%s)' % (key, h[:12], C.source_hash()[:12]))
    if not force and not warn_only:
        raise SystemExit('%s refused: %s. Rebuild the type, or pass --force if you know the geometry sources are unchanged.' % (what, why))
    print('WARNING (%s%s): %s' % (what, ', --force' if force else '', why), file=sys.stderr, flush=True)


def inside_repo(path):
    """True if path (existing or not) is the repository or lies inside it: compared by real path, and by file identity
    for the folders that exist, so that a symbolic link or a different case on a case-insensitive disk is no way in."""
    out, repo = os.path.realpath(path), os.path.realpath(C.REPO)
    if os.path.commonpath([os.path.normcase(out), os.path.normcase(repo)]) == os.path.normcase(repo):
        return True
    while True:
        if os.path.exists(out) and os.path.samefile(out, repo):
            return True
        parent = os.path.dirname(out)
        if parent == out:
            return False
        out = parent


def in_parallel(keys, jobs, argv):
    """Builds the types in `jobs` processes, the largest first; exits 1 if one fails."""
    size = {'molar': 0, 'premolar': 1, 'canine': 2, 'incisor': 3}
    todo = sorted(keys, key=lambda k: size[TEETH.info(k)['family']]); running = {}; failed = []
    while todo or running:
        while todo and len(running) < jobs:
            k = todo.pop(0)
            running[k] = subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), k] + argv)
        for k, p in list(running.items()):
            if p.poll() is not None:
                del running[k]
                if p.returncode:
                    failed.append(k)
        time.sleep(0.2)
    if failed:
        raise SystemExit('failed: %s' % ', '.join(failed))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0] + ' Every type is designed as a right tooth and '
                                 'mirrored for the left; the design record, plate and both levels of detail are written '
                                 'to BUILD_DIR/<key>/. A full build takes about four minutes with --jobs 3.')
    ap.add_argument('teeth', nargs='*', metavar='KEY', help='tooth-type keys of teeth.py (default: all sixteen)')
    ap.add_argument('--out', required=True, help='build folder; keep it outside the repository and outside cloud-synced folders')
    ap.add_argument('--jobs', type=int, default=1, help='tooth types to build at the same time (a molar needs about 3 GB of memory)')
    ap.add_argument('--detail', type=float, default=0.05, help='voxel size of the detail level, mm (published: 0.05)')
    ap.add_argument('--display', type=float, default=0.10, help='voxel size of the display level, mm (published: 0.10)')
    ap.add_argument('--date', help='build date to record (YYYY-MM-DD; default SOURCE_DATE_EPOCH, else today)')
    ap.add_argument('--font', help='TrueType font for the plate labels (default: Helvetica on macOS; required elsewhere)')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--measure-only', action='store_true',
                      help='rebuild the fields and refresh the measurements and recorded values only, keeping the models, '
                           'plate and mesh counts (refused unless the current generator built them)')
    mode.add_argument('--records-only', action='store_true',
                      help='refresh the recorded values, the material block and the modelled relief in each design record; builds nothing')
    ap.add_argument('--force', action='store_true', help='with --measure-only or --records-only: proceed when the provenance '
                    'cannot be confirmed or differs (prints a warning)')
    a = ap.parse_args()
    unknown = [k for k in a.teeth if k not in TEETH.TYPES]
    if unknown:
        ap.error('unknown tooth key(s): %s (known: %s)' % (', '.join(unknown), ', '.join(TEETH.ORDER)))
    if inside_repo(a.out):
        ap.error('--out must be outside the repository (%s)' % C.REPO)
    keys = a.teeth or list(TEETH.ORDER)
    if a.records_only or a.measure_only:
        for key in keys:
            jpath = os.path.join(a.out, key, '%s_design.json' % key); rep = load_record(jpath)
            guard_provenance(rep, key, a.force, '--records-only' if a.records_only else '--measure-only', warn_only=a.records_only)
            if a.measure_only:
                res = TEETH.build(key, rep['detail']['voxel_mm'])
                rep['measurements_mm'], _ = MEASURE.measure(res, checked(res))
            before = len(rep.get('recorded', []))
            rep['recorded'] = records(key); rep['materials'] = MATS.MATERIALS; rep['modelled_relief_mm'] = relief(key)
            save_record(jpath, rep)
            print('   %s: %d recorded values (was %d), %d measurements' % (key, len(rep['recorded']), before, len(rep['measurements_mm'])), flush=True)
        return
    R.use_font(C.find_font(a.font))
    date = C.resolve_date(a.date)
    if a.jobs > 1 and len(keys) > 1:
        in_parallel(keys, a.jobs, ['--out', a.out, '--detail', str(a.detail), '--display', str(a.display), '--date', date] + (['--font', a.font] if a.font else []))
        return
    alias = {'cej_mesial': 'cej_curve_mesial', 'cej_distal': 'cej_curve_distal'}
    for key in keys:
        t0 = time.time()
        rep = build_tooth(key, a.detail, a.display, a.out, date); meas = rep['measurements_mm']
        print('   %s done in %.0f s: ' % (key, time.time() - t0) + ', '.join('%s %.2f (%.2f)' % (k, meas[alias.get(k, k)], v) for k, v in rep['design_targets_mm'].items() if alias.get(k, k) in meas), flush=True)


if __name__ == '__main__':
    main()

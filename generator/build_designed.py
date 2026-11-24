"""Builds the designed teeth: fields -> shared-boundary meshes -> files, measurements and plates.

    python3 -B generator/build_designed.py --out BUILD_DIR [tooth keys ...] [--detail 0.05] [--display 0.10]
                                           [--date YYYY-MM-DD] [--font FILE]
    python3 -B generator/build_designed.py --out BUILD_DIR --measure-only [tooth keys ...]
    python3 -B generator/build_designed.py --out BUILD_DIR --records-only [tooth keys ...]

Tooth keys are those of teeth.py (max_central ... man_m3); with none given, all sixteen types are built.
Each type is designed as a right tooth and written for both sides (the left tooth is its mirror image).
Outputs go to BUILD_DIR/<key>/. Each design record carries the build date (--date, else SOURCE_DATE_EPOCH, else
today) and the provenance of the build: a hash over the generator sources that determine the geometry and the
measurements, and the Python and package versions.
"""
import sys, os, json, time, argparse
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


def plate(res, meshes, path, px=0.030):
    g, F, info = res['grid'], res['fields'], res['info']
    upper = info['arch'] == 'upper'
    cusped = info['family'] in ('premolar', 'molar')
    views = R.VIEWS_UPPER if upper else R.VIEWS_LOWER
    order = ('facial', 'mesial', 'lingual', 'distal', 'incisal')
    name = lambda v: ('occlusal' if cusped else 'incisal') if v == 'incisal' else (('buccal' if cusped else 'labial') if v == 'facial' else v)
    row1 = [R.label(R.render_mesh(meshes['surface'], views[v], px)[0], name(v), 22) for v in order]
    row2 = [R.label(R.render_layers(meshes, views[v], px)[0], 'enamel, dentin and pulp' if i == 0 else '', 22) for i, v in enumerate(order)]
    row3 = [R.label(R.render_layers(meshes, views[v], px, alphas=(('pulp', 1.0), ('dentin', 1.0)))[0], 'dentin with the enamel removed' if i == 0 else '', 22) for i, v in enumerate(order)]
    sp = res['section_path']
    secs = [R.label(R.curved_section(F, g, 'fl', sp['fl'], px * 0.7, flip_v=upper, flip_h=True), 'faciolingual section along the canal', 22),
            R.label(R.curved_section(F, g, 'md', sp['md'], px * 0.7, flip_v=upper), 'mesiodistal section along the canal', 22)]
    for zc in res.get('section_z', (4.0, 0.5, -5.0)):
        secs.append(R.label(R.section_image(F, g, 'z', zc, px * 0.7, flip_v=not upper), 'level %+.1f mm' % zc, 22))
    rows = [R.hstack(row1), R.hstack(row2), R.hstack(row3), R.hstack(secs)]
    if cusped:
        crown = dict(meshes['surface'], f=meshes['surface']['f'][(meshes['surface']['v'][meshes['surface']['f']][:, :, 2] > 0.8).all(axis=1)])
        cv = crown['v'][np.unique(crown['f'])]
        gb = (cv[:, 0].min() - 0.4, cv[:, 0].max() + 0.4, cv[:, 1].min() - 0.4, cv[:, 1].max() + 0.4)
        ob = gb if upper else (gb[0], gb[1], -gb[3], -gb[2])
        rows.insert(1, R.hstack([R.label(R.render_mesh(meshes['surface'], views['incisal'], px * 0.5, bounds=ob)[0], 'occlusal table', 22),
                                 R.label(R.relief(crown, views['incisal'], px * 0.5, bounds=ob), 'contour lines every 0.25 mm', 22),
                                 R.label(R.render_mesh(meshes['surface'], R.oblique(views['incisal'], 0, -32), px * 0.5)[0], 'from the buccal', 22),
                                 R.label(R.render_mesh(meshes['surface'], R.oblique(views['incisal'], 25, 32), px * 0.5)[0], 'from the distolingual', 22)]))
    else:
        rows.insert(1, R.hstack([R.label(R.render_mesh(meshes['surface'], R.oblique(views[v], yaw, pitch), px * 0.75)[0], nm, 22)
                                 for v, yaw, pitch, nm in (('facial', 35, 10, 'mesiolabial'), ('lingual', -35, 10, 'mesiolingual'), ('lingual', 35, 10, 'distolingual'),
                                                           ('incisal', 0, 40, 'labial surface from the incisal'), ('incisal', 0, -40, 'lingual surface from the incisal'))]))
    R.save(R.vstack(rows, gap=14), path)


def patches(res):
    """The shared-boundary meshes of a built tooth, with the checks multimesh.py leaves to assert statements made
    explicitly, so that they also hold under python -O."""
    g, F = res['grid'], res['fields']
    inside = F['outer'] < 0
    for a in range(3):
        if np.take(inside, 0, axis=a).any() or np.take(inside, -1, axis=a).any():
            raise SystemExit('%s: the tooth touches the edge of its design grid (axis %d); widen the grid' % (res['info'].get('key', '?'), a))
    P = MM.build(g, F['outer'], F['dej'], F['pulp'])
    if P['_stray_faces'] != 0:
        raise SystemExit('%s: %d faces between tissues that should not touch (air and pulp, or enamel and pulp)'
                         % (res['info'].get('key', '?'), P['_stray_faces']))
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
    """A design record from an earlier build, renamed to the current field names (common.upgrade)."""
    if not os.path.exists(jpath):
        raise SystemExit('%s is missing: build the type first' % jpath)
    return C.upgrade(C.read_json(jpath))


def save_record(jpath, rep):
    C.write_bytes(jpath, C.json_bytes(rep))


def build_tooth(key, detail, display, out_root, date):
    out = os.path.join(out_root, key); os.makedirs(out, exist_ok=True)
    jpath = os.path.join(out, '%s_design.json' % key)
    report = {}
    lods = [('detail', detail), ('display', display)]
    for lod, h in lods:
        t0 = time.time()
        res = TEETH.build(key, h)
        g, F, info = res['grid'], res['fields'], res['info']
        P = patches(res)
        P['enamel_surface']['depth'] = MM.depth_to(P['enamel_surface'], P['dej'])
        P['root_surface']['depth'] = MM.depth_to(P['root_surface'], P['pulp_wall'])
        P['dej']['depth'] = MM.depth_to(P['dej'], P['pulp_wall'])
        P['pulp_wall']['depth'] = MM.depth_to(P['pulp_wall'], P['root_surface'])
        closed = {t: MM.closed_report(MM.tissue_mesh(P, t)) for t in MM.TISSUES}
        report[lod] = dict(voxel_mm=h, interfaces={n: dict(vertices=int(len(P[n]['v'])), triangles=int(len(P[n]['f']))) for n in MM.PATCHES.values()}, tissues=closed)
        print('%s %s h=%.3f  %.0fs  %s' % (key, lod, h, time.time() - t0, {t: (c['triangles'], c['open_edges'], c['overshared_edges']) for t, c in closed.items()}), flush=True)
        sides = {}
        for side in ('right', 'left'):
            s = EX.mesial_sign(dict(info, side=side))
            sides[side] = (s, {n: EX.to_native(P[n], s) for n in MM.PATCHES.values()})
        if lod == 'detail':
            meas, line = MEASURE.measure(res, P)
            s = sides['right'][0]
            report['measurements_mm'] = meas
            report['design_targets_mm'] = info['targets']
            report['recorded'] = records(key)
            report['materials'] = MATS.MATERIALS
            report['modelled_relief_mm'] = relief(key)
            report['cervical_line'] = [[round(float(c), 3) for c in p * np.array([s, 1, 1])] for p in line[::max(1, len(line) // 240)]]
            if 'landmarks' in res:
                report['landmarks'] = {k: v for k, v in res['landmarks'].items() if k in ('cusps', 'fossa', 'pits', 'chamber', 'furcation')}
            meshes = {t: MM.tissue_mesh(P, t) for t in MM.TISSUES}
            plate(res, meshes, os.path.join(out, '%s_plate.png' % key))
            del meshes
        for side, (s, native) in sides.items():
            num = info['universal'] if side == 'right' else info['universal_left']
            EX.write_glb(os.path.join(out, 'tooth_%02d_%s.glb' % (num, lod)), native, extras_for(info, side, s, lod, h, key))
        del res, F, P, sides
    info = TEETH.info(key)
    report.update(type_key=key, name=info['name'], type_name=info['type_name'], family=info['family'], arch=info['arch'],
                  universal=info['universal'], universal_left=info['universal_left'], fdi=info['fdi'], fdi_left=info['fdi_left'],
                  side='right', units='millimetre', mesial_axis='+X' if info['arch'] == 'upper' else '-X',
                  left_tooth='mirror image of the right tooth across the plane x = 0 (tooth_%02d_*.glb)' % info['universal_left'],
                  generator='generator/', build_date=date, provenance=C.provenance(date))
    save_record(jpath, report)
    return report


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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0] + ' Every type is designed as a right tooth and '
                                 'mirrored for the left; the design record, plate and both levels of detail are written '
                                 'to BUILD_DIR/<key>/. A full build of all sixteen types takes about an hour and a half.')
    ap.add_argument('teeth', nargs='*', metavar='KEY', help='tooth-type keys of teeth.py (default: all sixteen)')
    ap.add_argument('--out', required=True, help='build folder; keep it outside the repository and outside cloud-synced folders')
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
    if a.records_only:
        for key in keys:
            jpath = os.path.join(a.out, key, '%s_design.json' % key)
            rep = load_record(jpath); before = len(rep.get('recorded', []))
            guard_provenance(rep, key, a.force, '--records-only', warn_only=True)
            rep['recorded'] = records(key); rep['materials'] = MATS.MATERIALS; rep['modelled_relief_mm'] = relief(key)
            save_record(jpath, rep)
            print('   %s: %d recorded values (was %d)' % (key, len(rep['recorded']), before))
        return
    if a.measure_only:
        for key in keys:
            jpath = os.path.join(a.out, key, '%s_design.json' % key)
            rep = load_record(jpath)
            guard_provenance(rep, key, a.force, '--measure-only')
            res = TEETH.build(key, rep['detail']['voxel_mm'])
            P = patches(res)
            P['enamel_surface']['depth'] = MM.depth_to(P['enamel_surface'], P['dej'])
            rep['measurements_mm'], _ = MEASURE.measure(res, P)
            rep['recorded'] = records(key); rep['materials'] = MATS.MATERIALS; rep['modelled_relief_mm'] = relief(key)
            save_record(jpath, rep)
            print('   %s: %d measurements refreshed' % (key, len(rep['measurements_mm'])), flush=True)
        return
    C.use_font(R, C.find_font(a.font))
    date = C.resolve_date(a.date)
    for key in keys:
        t0 = time.time()
        rep = build_tooth(key, a.detail, a.display, a.out, date)
        tg = rep.get('design_targets_mm', {}); meas = rep['measurements_mm']
        alias = {'cej_mesial': 'cej_curve_mesial', 'cej_distal': 'cej_curve_distal'}
        print('   %s done in %.0f s: ' % (key, time.time() - t0) + ', '.join('%s %.2f (%.2f)' % (k, meas[alias.get(k, k)], v) for k, v in tg.items() if alias.get(k, k) in meas), flush=True)


if __name__ == '__main__':
    main()

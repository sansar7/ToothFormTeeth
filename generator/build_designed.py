"""Builds the designed teeth: fields -> shared-boundary meshes -> files, measurements and plates.

    python3 -B generator/build_designed.py [tooth keys ...] [--detail 0.05] [--display 0.10] [--out DIR]

Tooth keys are those of teeth.py (max_central ... man_m3); with none given, all sixteen types are built.
Each type is designed as a right tooth and written for both sides (the left tooth is its mirror image).
Outputs go to DIR/<key>/ (default: build/ in the repository root).
"""
import sys, os, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
import multimesh as MM
import export as EX
import render as R
import measure as MEASURE
import references as REFS
import materials as MATS
import teeth as TEETH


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


def records(key):
    return [dict(key=k, value=v, spread=sp, source=src, note=nt) for k, v, sp, src, nt in REFS.R.get(key, [])]


def relief(key):
    return dict(MATS.MODELLED[key], **MATS.MODELLED['all'])


def extras_for(info, side, s, lod, h, key):
    right = side == 'right'
    return dict(name=info['type_name'].replace(' ', ' %s ' % side, 1), tooth_type=info['type_name'], key=key,
                universal=info['universal'] if right else info['universal_left'], fdi=info['fdi'] if right else info['fdi_left'],
                arch=info['arch'], side=side, units='millimetre',
                frame='right-handed; +Y facial, +Z occlusal, origin on the root axis at the facial cervical line',
                mesial_axis='+X' if s > 0 else '-X', level_of_detail=lod, voxel_mm=h, designed=True,
                note='Idealised tooth generated from textbook form and average dimensions; not measured from any specimen.',
                materials=MATS.MATERIALS, modelled_relief_mm=relief(key))


def build_tooth(key, detail, display, out_root, measure_only=False):
    out = os.path.join(out_root, key); os.makedirs(out, exist_ok=True)
    jpath = os.path.join(out, '%s_design.json' % key)
    if measure_only:
        res = TEETH.build(key, detail)
        F = res['fields']
        P = MM.build(res['grid'], F['outer'], F['dej'], F['pulp'])
        P['enamel_surface']['depth'] = MM.depth_to(P['enamel_surface'], P['dej'])
        meas, _ = MEASURE.measure(res, P)
        rep = json.load(open(jpath)); rep['measurements_mm'] = meas
        rep['recorded'] = records(key); rep['materials'] = MATS.MATERIALS; rep['modelled_relief_mm'] = relief(key)
        with open(jpath, 'w') as fh:
            json.dump(rep, fh, indent=1)
        return rep
    report = {}
    lods = [('detail', detail), ('display', display)]
    for lod, h in lods:
        t0 = time.time()
        res = TEETH.build(key, h)
        g, F, info = res['grid'], res['fields'], res['info']
        P = MM.build(g, F['outer'], F['dej'], F['pulp'])
        assert P['_stray_faces'] == 0, 'unexpected tissue contact'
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
    report.update(key=key, name=info['name'], tooth_type=info['type_name'], family=info['family'], arch=info['arch'],
                  universal=info['universal'], universal_left=info['universal_left'], fdi=info['fdi'], fdi_left=info['fdi_left'],
                  side='right', units='millimetre', mesial_axis='+X' if info['arch'] == 'upper' else '-X',
                  left_tooth='mirror image of the right tooth across the plane x = 0 (tooth_%02d_*.glb)' % info['universal_left'],
                  generator='generator/')
    with open(jpath, 'w') as fh:
        json.dump(report, fh, indent=1)
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('teeth', nargs='*')
    ap.add_argument('--detail', type=float, default=0.05)
    ap.add_argument('--display', type=float, default=0.10)
    ap.add_argument('--out', default=os.path.join(REPO, 'build'), help='build folder (default: build/ in the repository root)')
    ap.add_argument('--measure-only', action='store_true', help='rebuild the fields and refresh the measurements only')
    ap.add_argument('--records-only', action='store_true', help='refresh the recorded values and material block in each design record; builds nothing')
    a = ap.parse_args()
    if a.records_only:
        for key in a.teeth or TEETH.ORDER:
            jpath = os.path.join(a.out, key, '%s_design.json' % key)
            rep = json.load(open(jpath)); before = len(rep.get('recorded', []))
            rep['recorded'] = records(key); rep['materials'] = MATS.MATERIALS
            with open(jpath, 'w') as fh:
                json.dump(rep, fh, indent=1)
            print('   %s: %d recorded values (was %d)' % (key, len(rep['recorded']), before))
        sys.exit(0)
    for key in a.teeth or TEETH.ORDER:
        t0 = time.time()
        rep = build_tooth(key, a.detail, a.display, a.out, a.measure_only)
        tg = rep.get('design_targets_mm', {}); meas = rep['measurements_mm']
        alias = {'cej_mesial': 'cej_curve_mesial', 'cej_distal': 'cej_curve_distal'}
        print('   %s done in %.0f s: ' % (key, time.time() - t0) + ', '.join('%s %.2f (%.2f)' % (k, meas[alias.get(k, k)], v) for k, v in tg.items() if alias.get(k, k) in meas), flush=True)

"""Quick look at a design: five views of the surface, layered views and sections.

    python3 -B generator/preview.py KEY VOXEL_MM OUT.png [crown] [--font FILE]
"""
import sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import multimesh as MM
import render as R
import teeth as TEETH
import common as C


def sheet(result, out, px=0.035, title=None):
    g, F, info = result['grid'], result['fields'], result['info']
    views = R.VIEWS_UPPER if info['arch'] == 'upper' else R.VIEWS_LOWER
    patches = checked_patches(result)
    meshes = {k: MM.tissue_mesh(patches, k) for k in ('enamel', 'dentin', 'pulp', 'surface')}
    meshes['outer'] = meshes['surface']
    order = ('facial', 'mesial', 'lingual', 'distal', 'incisal')
    row1 = [R.label(R.render_mesh(meshes['outer'], views[v], px)[0], v if v != 'incisal' or info['family'] not in ('molar', 'premolar') else 'occlusal') for v in order]
    row2 = [R.render_layers(meshes, views[v], px)[0] for v in order]
    obl = [R.label(R.render_mesh(meshes['outer'], R.oblique(views[v], yaw, pitch), px)[0], name)
           for v, yaw, pitch, name in (('facial', 35, 12, 'mesiofacial'), ('lingual', -35, 12, 'mesiolingual'),
                                       ('lingual', 35, 12, 'distolingual'), ('incisal', 0, -38, 'occlusal oblique (facial)'),
                                       ('incisal', 0, 38, 'occlusal oblique (lingual)'))]
    upper = info['arch'] == 'upper'
    sp = result['section_path']
    secs = [R.label(R.curved_section(F, g, 'fl', sp['fl'], px * 0.8, flip_v=upper, flip_h=True), 'faciolingual section along the canal'),
            R.label(R.curved_section(F, g, 'md', sp['md'], px * 0.8, flip_v=upper), 'mesiodistal section along the canal')]
    for zc in result.get('section_z', (4.0, 0.5, -5.0)):
        s = R.section_image(F, g, 'z', zc, px * 0.8, flip_v=not upper)
        secs.append(R.label(s, 'z = %+.1f' % zc))
    rows = [R.hstack(row1), R.hstack(obl), R.hstack(row2), R.hstack(secs)]
    if info['family'] in ('molar', 'premolar'):
        gb = (float(g.xs[0]) + 0.2, float(g.xs[-1]) - 0.2, float(g.ys[0]) + 0.2, float(g.ys[-1]) - 0.2)
        ob = gb if upper else (gb[0], gb[1], -gb[3], -gb[2])
        rows.insert(1, R.hstack([R.label(R.relief(meshes['outer'], views['incisal'], px * 0.42, bounds=ob), 'occlusal, contours every 0.25 mm'),
                                 R.label(R.render_mesh(meshes['outer'], R.oblique(views['incisal'], 0, -30), px * 0.42)[0], 'occlusal from the buccal'),
                                 R.label(R.render_mesh(meshes['outer'], R.oblique(views['incisal'], 25, 30), px * 0.42)[0], 'occlusal from the distolingual')]))
    img = R.vstack(rows)
    R.save(img, out)
    return meshes


def occlusal_sheet(result, out, px=0.011):
    """Close look at an occlusal surface: a contour map (lines every 0.25 mm) and two oblique views."""
    g, F, info = result['grid'], result['fields'], result['info']
    upper = info['arch'] == 'upper'
    views = R.VIEWS_UPPER if upper else R.VIEWS_LOWER
    patches = checked_patches(result)
    m = MM.tissue_mesh(patches, 'surface')
    keep = (m['v'][m['f']][:, :, 2] > 1.0).all(axis=1)                 # the crown only
    m = dict(m, f=m['f'][keep])
    cv = m['v'][np.unique(m['f'])]
    gb = (cv[:, 0].min() - 0.3, cv[:, 0].max() + 0.3, cv[:, 1].min() - 0.3, cv[:, 1].max() + 0.3)
    ob = gb if upper else (gb[0], gb[1], -gb[3], -gb[2])
    row = [R.label(R.relief(m, views['incisal'], px, bounds=ob), 'occlusal: mesial right, buccal %s' % ('up' if upper else 'down')),
           R.label(R.render_mesh(m, views['incisal'], px, bounds=ob)[0], 'occlusal'),
           R.label(R.render_mesh(m, R.oblique(views['incisal'], 0, -40), px)[0], 'from the buccal'),
           R.label(R.render_mesh(m, R.oblique(views['incisal'], 0, 40), px)[0], 'from the lingual')]
    R.save(R.hstack(row), out)


def measure(result, meshes):
    g, F, info = result['grid'], result['fields'], result['info']
    v = meshes['outer']['v']
    out = {}
    out['length'] = float(v[:, 2].max() - v[:, 2].min())
    out['crown_length'] = float(v[v[:, 1] > 0.5][:, 2].max()) if info['family'] == 'molar' else float(v[:, 2].max())
    out['root_length'] = float(-v[:, 2].min())
    crown = v[v[:, 2] > 0.5]
    out['crown_md'] = float(crown[:, 0].max() - crown[:, 0].min())
    out['crown_fl'] = float(crown[:, 1].max() - crown[:, 1].min())
    cerv = v[np.abs(v[:, 2]) < 0.15]
    out['cervix_md'] = float(cerv[:, 0].max() - cerv[:, 0].min())
    out['cervix_fl'] = float(cerv[:, 1].max() - cerv[:, 1].min())
    e = meshes['enamel']['v']
    def cej_at(sel):
        return float(e[sel][:, 2].min()) if sel.any() else float('nan')
    out['cej_facial'] = cej_at((np.abs(e[:, 0]) < 0.4) & (e[:, 1] > 0))
    out['cej_lingual'] = cej_at((np.abs(e[:, 0]) < 0.4) & (e[:, 1] < 0))
    out['cej_mesial'] = cej_at((np.abs(e[:, 1] - e[:, 1].mean()) < 0.5) & (e[:, 0] > 0))
    out['cej_distal'] = cej_at((np.abs(e[:, 1] - e[:, 1].mean()) < 0.5) & (e[:, 0] < 0))
    p = meshes['pulp']['v']
    out['pulp_top'] = float(p[:, 2].max()); out['pulp_bottom'] = float(p[:, 2].min())
    dv = meshes['dentin']['v']
    out['dentin_top'] = float(dv[:, 2].max())
    for k in ('surface', 'enamel', 'dentin', 'pulp'):
        out[k] = str(MM.closed_report(meshes[k]))
    return out


def checked_patches(result):
    from build_designed import patches
    return patches(result)


def main():
    ap = argparse.ArgumentParser(description='Quick look at a design while editing it: builds one tooth type at a coarse voxel '
                                 'size and draws five views of the surface, oblique views, layered views and sections into one '
                                 'picture (or, with "crown", an occlusal close-up with contour lines), then prints its main '
                                 'dimensions against the design targets.')
    ap.add_argument('key', help='tooth-type key of teeth.py, for example man_pm1')
    ap.add_argument('voxel', type=float, help='voxel size in mm (0.1 takes a few seconds; the dataset's detail level is 0.05)')
    ap.add_argument('out', help='PNG file to write')
    ap.add_argument('mode', nargs='?', choices=('crown',), help='crown: the occlusal close-up instead of the full sheet')
    ap.add_argument('--font', help='TrueType font for the labels (default: Helvetica on macOS; required elsewhere)')
    a = ap.parse_args()
    if a.key not in TEETH.TYPES:
        ap.error('unknown tooth key %r (known: %s)' % (a.key, ', '.join(TEETH.ORDER)))
    C.use_font(R, C.find_font(a.font))
    t0 = time.time()
    res = TEETH.build(a.key, a.voxel)
    t1 = time.time()
    if a.mode == 'crown':
        occlusal_sheet(res, a.out)
        return
    meshes = sheet(res, a.out)
    for k, v in measure(res, meshes).items():
        print('%-14s %s' % (k, ('%.2f' % v) if isinstance(v, float) else v))
    print('targets', res['info']['targets'])
    print('build %.1fs, render %.1fs' % (t1 - t0, time.time() - t1))


if __name__ == '__main__':
    main()

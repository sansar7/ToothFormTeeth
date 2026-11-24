"""Sets every recorded value beside the value measured on the built tooth, for all sixteen tooth types.

    python3 -B generator/report_table.py [--src BUILD_DIR] [--doc docs/METHODS.md]

Reads the built <key>_design.json files and writes, next to them in <src>/comparison/:
  <key>.md                one table per tooth: designed, recorded, published spread, source, verdict
  comparison_all.csv      the same rows for every tooth
  measurements_all.csv    every measurement of every tooth
  summary.json            counts per tooth and the rows that fall outside a published spread
With --doc it also replaces the block between <!-- RESULTS --> and <!-- /RESULTS --> in that document.
"""
import os, sys, json, re, csv, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import references as REFS
import materials as MATS
import teeth as TEETH

SRC = os.path.join(REPO, 'build')

WORDS = {'md': 'mesiodistal', 'fl': 'faciolingual', 'bl': 'buccolingual', 'cej': 'at the cervical line', 'mb': 'mesiobuccal', 'ml': 'mesiolingual',
         'db': 'distobuccal', 'dl': 'distolingual', 'd': 'distal', 'mm3': '(mm³)', 'mm2': '(mm²)', 'deg': '(degrees)'}
LABELS = {
    'crown_length': 'Crown length', 'root_length': 'Root length', 'mesial_root_length': 'Mesial root length', 'distal_root_length': 'Distal root length',
    'overall_length': 'Overall length', 'crown_md': 'Crown, mesiodistal', 'crown_fl': 'Crown, faciolingual', 'cervix_md': 'Cervix, mesiodistal', 'cervix_fl': 'Cervix, faciolingual',
    'cej_curve_mesial': 'Cervical line curvature, mesial', 'cej_curve_distal': 'Cervical line curvature, distal', 'crown_to_root_ratio': 'Root-to-crown length ratio',
    'incisal_thickness_1mm_below': 'Incisal ridge thickness, 1 mm below the edge', 'labial_surface_angle_deg': 'Labial surface angle (degrees)',
    'cusp_tip_labial_of_axis': 'Cusp tip labial of the root axis', 'cusp_angle_deg': 'Cusp angle (degrees)',
    'enamel_labial_1mm': 'Labial enamel 1 mm above the cervical line', 'enamel_labial_3mm': 'Labial enamel 3 mm above', 'enamel_labial_5mm': 'Labial enamel 5 mm above',
    'enamel_lingual_5mm': 'Lingual enamel 5 mm above the cervical line', 'enamel_over_dentin_tip': 'Enamel over the dentin tip',
    'enamel_proximal_mesial': 'Proximal enamel at the mesial contact', 'enamel_proximal_distal': 'Proximal enamel at the distal contact',
    'enamel_average_thickness': 'Average enamel thickness (volume ÷ junction area)', 'enamel_volume_mm3': 'Enamel volume (mm³)', 'dej_area_mm2': 'Enamel–dentin junction area (mm²)',
    'enamel_surface_area_mm2': 'Outer enamel surface area (mm²)', 'crown_dentin_pulp_volume_mm3': 'Crown dentin and pulp volume (mm³)',
    'edge_to_pulp_roof': 'Incisal edge or cusp tip to pulp roof', 'pulp_volume_mm3': 'Pulp volume (mm³)', 'pulp_surface_area_mm2': 'Pulp surface area (mm²)',
    'pulp_md_cej': 'Pulp width at the cervical line, mesiodistal', 'canal_end_to_apex': 'Canal end short of the apex',
    'root_surface_area_mm2': 'Root surface area (mm²)',
    'central_fossa_below_ml_cusp': 'Central fossa below the highest cusp', 'lingual_cusp_above_buccal': 'Lingual cusp above the buccal cusp',
    'enamel_cusp_tip_mb': 'Enamel at the mesiobuccal cusp tip', 'enamel_cusp_tip_ml': 'Enamel at the mesiolingual cusp tip',
    'enamel_lateral_buccal_mesial_cusps': 'Lateral enamel, buccal', 'enamel_lateral_lingual_mesial_cusps': 'Lateral enamel, lingual', 'enamel_central_fossa': 'Enamel at the central pit', 'enamel_occlusal_basin_mean': 'Enamel over the occlusal basin, mean',
    'cusp_to_pulp_roof': 'Buccal cusp to pulp roof', 'cusp_to_pulp_floor': 'Buccal cusp to pulp floor', 'chamber_height': 'Pulp chamber height',
    'pulp_floor_to_furcation': 'Pulp floor to furcation', 'pulp_roof_to_furcation': 'Pulp roof to furcation', 'cusp_to_furcation': 'Buccal cusp to furcation',
    'chamber_md_roof': 'Chamber mesiodistal width at the roof', 'chamber_md_floor': 'Chamber mesiodistal width at the floor',
    'floor_to_mesial_horn': 'Chamber floor to the mesial pulp horn', 'floor_to_distal_horn': 'Chamber floor to the distal pulp horn', 'pulp_chamber_volume_mm3': 'Pulp chamber volume (mm³)',
    'orifice_mb_ml': 'Mesiobuccal to mesiolingual orifice', 'canal_length_mb': 'Mesiobuccal canal length', 'root_trunk_buccal': 'Root trunk, buccal', 'root_trunk_lingual': 'Root trunk, lingual',
    'furcation_below_facial_cej': 'Furcation below the buccal cervical line',
    'mesial_root_md_greatest_2mm_below_furcation': 'Mesial root mesiodistal, 2 mm below the furcation', 'mesial_root_bl_2mm_below_furcation': 'Mesial root buccolingual, 2 mm below the furcation',
    'mesial_root_md_3mm_above_apex': 'Mesial root mesiodistal, 3 mm above its apex', 'mesial_root_bl_3mm_above_apex': 'Mesial root buccolingual, 3 mm above its apex',
    'distal_root_md_3mm_above_apex': 'Distal root mesiodistal, 3 mm above its apex', 'distal_root_bl_3mm_above_apex': 'Distal root buccolingual, 3 mm above its apex',
    'mesial_root_distal_concavity': 'Hollow on the furcation side of the mesial root', 'danger_zone_min_mb': 'Thinnest furcal dentin beside the mesiobuccal canal',
}


def label(key):
    if key in LABELS:
        return LABELS[key]
    m = re.match(r'canal_(mb|ml|distal)?_?(md|fl|bl)_(\d)mm', key)
    if m:
        who = {'mb': 'Mesiobuccal canal', 'ml': 'Mesiolingual canal', 'distal': 'Distal canal', None: 'Canal'}[m.group(1)]
        return '%s %s, %s mm from the apex' % (who, WORDS[m.group(2)], m.group(3))
    m = re.match(r'wall_(mesial|distal|facial|lingual)_(cej|mid_root)', key)
    if m:
        return 'Dentin wall, %s, %s' % (m.group(1), 'at the cervical line' if m.group(2) == 'cej' else 'at mid-root')
    m = re.match(r'root_(md|fl)_(\d+)mm_from_apex', key)
    if m:
        return 'Root %s, %s mm from the apex' % (WORDS[m.group(1)], m.group(2))
    m = re.match(r'root_(md|fl)_(\d+)mm$', key)
    if m:
        return 'Root %s, %s mm below the cervical line' % (WORDS[m.group(1)], m.group(2))
    m = re.match(r'(intercusp|orifice|interapical)_([a-z0-9]+)_([a-z0-9]+)$', key)
    if m:
        names = dict(WORDS, b='buccal', l='lingual', p='palatal', mb2='second mesiobuccal', buccal='buccal', palatal='palatal', mesial='mesial', distal='distal')
        what = {'intercusp': 'Cusp tips', 'orifice': 'Canal orifices', 'interapical': 'Root apices'}[m.group(1)]
        return '%s, %s to %s' % (what, names.get(m.group(2), m.group(2)), names.get(m.group(3), m.group(3)))
    m = re.match(r'dentin_(mb|ml|distal)_(furcal|outer)_wall_(\d)mm_below_furcation', key)
    if m:
        return 'Dentin %s, %s canal, %s mm below the furcation' % ('towards the furcation' if m.group(2) == 'furcal' else 'on the outer side', WORDS.get(m.group(1), m.group(1)), m.group(3))
    for a, b in (('cuspmid', 'midpoint between the cusp tips'), ('_mm3', ' (mm³)'), ('_mm2', ' (mm²)'), ('_deg', ' (degrees)'), ('_pct', ' (%)')):
        key = key.replace(a, b)
    return key.replace('_', ' ').capitalize()


def verdict(designed, value, spread):
    """How the designed value sits against the recorded one."""
    diff = designed - value
    m = re.match(r'(?:SD|IQR) ([\d.]+)(?:-([\d.]+))?$', spread)
    if m:
        sd = float(m.group(2) or m.group(1))
        if spread.startswith('IQR'):
            return 'inside the interquartile range' if abs(diff) <= sd / 2 else ('within one interquartile range' if abs(diff) <= sd else 'outside'), 'in' if abs(diff) <= sd else 'out'
        z = abs(diff) / sd
        return ('within 1 SD' if z <= 1 else 'within 2 SD' if z <= 2 else 'outside 2 SD'), 'in' if z <= 2 else 'out'
    m = re.match(r'([\d.]+)-([\d.]+)$', spread)
    if m:
        lo, hi = float(m.group(1)), float(m.group(2))
        return ('inside the range' if lo <= designed <= hi else 'outside the range'), 'in' if lo <= designed <= hi else 'out'
    tol = max(0.15, 0.05 * abs(value))
    return ('matches' if abs(diff) <= tol else 'differs'), 'point' if abs(diff) <= tol else 'pointdiff'


def flatten(d, prefix=''):
    rows = []
    for k, v in d.items():
        if isinstance(v, dict) and not ('value' in v or 'source' in v and len(v) <= 4 and all(not isinstance(x, dict) for x in v.values())):
            rows += flatten(v, prefix + k.replace('_', ' ') + ': ')
        elif isinstance(v, dict):
            src = v.get('source', ''); note = v.get('note', '')
            vals = '; '.join('%s %s' % (kk.replace('_', ' '), vv) for kk, vv in v.items() if kk not in ('source', 'note', 'value', 'sd'))
            val = ('%s' % v['value'] if 'value' in v else '') + (' ± %s' % v['sd'] if 'sd' in v else '')
            rows.append((prefix + k.replace('_', ' '), '; '.join(x for x in (val, vals) if x), note, src))
        else:
            rows.append((prefix + k.replace('_', ' '), str(v), '', ''))
    return rows



def run(src=SRC, doc=None):
    out_dir = os.path.join(src, 'comparison'); os.makedirs(out_dir, exist_ok=True)
    today = datetime.date.today().isoformat()
    rows_all, meas_all, summary, outside = [], [], [], []
    for key in TEETH.ORDER:
        p = os.path.join(src, key, '%s_design.json' % key)
        if not os.path.exists(p):
            continue
        d = json.load(open(p)); m = d['measurements_mm']
        name = '%s (#%d right, #%d left)' % (d['tooth_type'], d['universal'], d['universal_left'])
        out = ['# %s: designed against recorded dimensions' % name, '',
               'Built %s at %.2f mm and measured by `measure.py` on the result. Millimetres unless a unit is given. "Recorded" is one published value per row, so a structure with several sources has several rows. The last column says where the designed value falls in that source\'s own spread; rows with no published spread are marked "matches" within 0.15 mm or 5%%, otherwise "differs".' % (today, d['detail']['voxel_mm']), '',
               '| Structure | Designed | Recorded | Published spread | Source | Designed value is |', '|---|---|---|---|---|---|']
        counts = {'in': 0, 'out': 0, 'point': 0, 'pointdiff': 0}
        seen, unmeasured, used = set(), [], []
        for k, value, spread, source, note in REFS.R.get(key, []):
            if k not in m:
                unmeasured.append((k, value, spread, source, note)); continue
            seen.add(k)
            text, kind = verdict(m[k], value, spread); counts[kind] += 1
            if source not in used:
                used.append(source)
            out.append('| %s | %.2f | %.2f | %s | %s%s | %s (%+.2f) |' % (label(k), m[k], value, spread or '–', source, (' — ' + note.replace('|', '/')) if note else '', text, m[k] - value))
            rows_all.append([key, d['universal'], k, label(k), m[k], value, spread, source, text, round(m[k] - value, 3), note])
            if kind == 'out':
                outside.append(dict(tooth=key, key=k, structure=label(k), designed=m[k], recorded=value, spread=spread, source=source, note=note))
        total = sum(counts.values())
        summary.append(dict(tooth=key, name=d['tooth_type'], comparisons=total, structures=len(seen), inside=counts['in'], outside=counts['out'],
                            matches=counts['point'], differs=counts['pointdiff'], measurements=len(m)))
        extra = [k for k in m if k not in seen]
        out += ['', '## Other measurements of this build', '', '%d values with no recorded counterpart used.' % len(extra), '', '| Measurement | Value |', '|---|---|']
        out += ['| %s | %.2f |' % (label(k), m[k]) for k in extra]
        if unmeasured:
            out += ['', '## Recorded values with nothing measured against them', '',
                    'Prevalences, values for other forms of the tooth and measurements the model has no counterpart for. They are kept as context.', '',
                    '| Recorded | Value | Published spread | Source |', '|---|---|---|---|']
            out += ['| %s | %s | %s | %s%s |' % (label(k), ('%.2f' % v).rstrip('0').rstrip('.'), sp or '–', src_, (' — ' + nt.replace('|', '/')) if nt else '') for k, v, sp, src_, nt in unmeasured]
        t = d['detail']['tissues']
        out += ['', '## Meshes', '', 'At %.2f mm: ' % d['detail']['voxel_mm'] + '; '.join('%s %s triangles' % (n, format(t[n]['triangles'], ',')) for n in ('enamel', 'dentin', 'pulp', 'surface')) +
                '. Open edges: ' + ', '.join('%s %d' % (n, t[n]['open_edges']) for n in ('enamel', 'dentin', 'pulp', 'surface')) +
                '. Edges shared by more than two triangles: ' + ', '.join('%s %d' % (n, t[n]['overshared_edges']) for n in ('enamel', 'dentin', 'pulp', 'surface')) + '.',
                '', '## Sources', '']
        for sk in used + [u[3] for u in unmeasured if u[3] not in used]:
            if sk in REFS.SOURCES and ('- **%s:**' % sk) not in '\n'.join(out[-400:]):
                title, url = REFS.SOURCES[sk]
                how = REFS.HOW.get(sk, '')
                out.append('- **%s:** %s%s' % (sk, title, (' — ' + url) if url else ((' — ' + how) if how else '')))
        open(os.path.join(out_dir, key + '.md'), 'w').write('\n'.join(out) + '\n')
        for k, val in m.items():
            meas_all.append([key, d['universal'], k, label(k), val])
    with open(os.path.join(out_dir, 'comparison_all.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['tooth', 'universal_right', 'key', 'structure', 'designed', 'recorded', 'published_spread', 'source', 'verdict', 'difference', 'note'])
        w.writerows(rows_all)
    with open(os.path.join(out_dir, 'measurements_all.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['tooth', 'universal_right', 'key', 'measurement', 'value']); w.writerows(meas_all)
    json.dump(dict(date=today, teeth=summary, outside_published_spread=outside), open(os.path.join(out_dir, 'summary.json'), 'w'), indent=1)

    tot = {k: sum(s_[k] for s_ in summary) for k in ('comparisons', 'inside', 'outside', 'matches', 'differs')}
    block = ['## Designed against recorded dimensions', '',
             'Built and measured %s. Each tooth\'s full table (designed value, recorded value, published spread, source, verdict) is in `literature/comparison/<tooth>.md`; every row is also in `literature/comparison/comparison_all.csv`.' % today, '',
             '| Tooth | Comparisons | Inside the published spread | Outside it | No spread: match | No spread: differ |', '|---|---|---|---|---|---|']
    block += ['| %s | %d | %d | %d | %d | %d |' % (s_['name'], s_['comparisons'], s_['inside'], s_['outside'], s_['matches'], s_['differs']) for s_ in summary]
    block += ['| **All %d teeth** | **%d** | **%d** | **%d** | **%d** | **%d** |' % (len(summary), tot['comparisons'], tot['inside'], tot['outside'], tot['matches'], tot['differs']), '',
              '"Inside" means within two standard deviations, one interquartile range or the published range of that source. "Match" means within 0.15 mm or 5% of a value published without a spread.', '',
              '### Rows outside a published spread', '', '| Tooth | Structure | Designed | Recorded | Published spread | Source |', '|---|---|---|---|---|---|']
    names = {s_['tooth']: s_['name'] for s_ in summary}
    block += ['| %s | %s | %.2f | %.2f | %s | %s |' % (names[o['tooth']], o['structure'], o['designed'], o['recorded'], o['spread'], o['source']) for o in outside]
    if doc and os.path.exists(doc):
        text = open(doc).read()
        new = '<!-- RESULTS -->\n' + '\n'.join(block) + '\n<!-- /RESULTS -->'
        if '<!-- /RESULTS -->' in text:
            text = re.sub(r'<!-- RESULTS -->.*?<!-- /RESULTS -->', lambda _: new, text, flags=re.S)
            open(doc, 'w').write(text)
    for s_ in summary:
        print('%-12s %3d comparisons: %3d inside, %2d outside | %3d match, %2d differ' % (s_['tooth'], s_['comparisons'], s_['inside'], s_['outside'], s_['matches'], s_['differs']))
    print('total', tot)
    return summary, outside


if __name__ == '__main__':
    src = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else SRC
    doc = sys.argv[sys.argv.index('--doc') + 1] if '--doc' in sys.argv else None
    run(src, doc)

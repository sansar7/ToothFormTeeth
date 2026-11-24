"""Sets every recorded value beside the value measured on the built tooth, for all sixteen tooth types.

    python3 -B generator/report_table.py --src BUILD_DIR [--types KEY ...] [--date YYYY-MM-DD] [--doc docs/METHODS.md]

Reads the built <key>_design.json files and writes, next to them in BUILD_DIR/comparison/:
  <key>.md                one table per tooth type: designed, recorded, published spread, source, verdict
  comparison_all.csv      the same rows for every type
  measurements_all.csv    every measurement of every type
  summary.json            the build date, counts per type and in total, the rows that repeat a value the same
                          published work already supplies, and the rows that fall outside a published spread
All sixteen design records must be present; --types writes the tables of the named types only (for a look while
designing), and the result is then refused by make_library.py and --doc. The date printed in the tables is the
build date recorded in the design records (2026-11-18 for records built before it was recorded); --date overrides
it. --doc rewrites the generated `results` block of that document (generator/update_docs.py rewrites them all).
"""
import os, sys, re, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import references as REFS
import teeth as TEETH
import common as C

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



# The verdicts, by the kind of published spread: (verdict, counted as, what was tested). "Inside" a spread counts
# within two standard deviations, one interquartile range or the published range; without a spread the designed
# value is compared with the recorded one within 0.15 mm or 5% of it, whichever is larger.
VERDICTS = (
    ('within 1 SD', 'inside', 'the designed value is within one standard deviation of the recorded mean'),
    ('within 2 SD', 'inside', 'within two standard deviations, but not one'),
    ('outside 2 SD', 'outside', 'more than two standard deviations from the recorded mean'),
    ('within half an interquartile range', 'inside', 'within half the interquartile range of the recorded value (usually a median)'),
    ('within one interquartile range', 'inside', 'within one interquartile range of it, but not half of one'),
    ('outside one interquartile range', 'outside', 'more than one interquartile range from it'),
    ('inside the range', 'inside', 'inside the published range (lowest to highest)'),
    ('outside the range', 'outside', 'outside the published range'),
    ('within 0.15 mm or 5%', 'match', 'no published spread: within 0.15 mm or 5% of the recorded value, whichever is larger'),
    ('beyond 0.15 mm and 5%', 'differ', 'no published spread: further from the recorded value than that'),
)
COUNT = {v: c for v, c, _ in VERDICTS}


def verdict(designed, value, spread):
    """How the designed value sits against the recorded one: (verdict, 'inside' | 'outside' | 'match' | 'differ')."""
    diff = designed - value
    m = re.match(r'(?:SD|IQR) ([\d.]+)(?:-([\d.]+))?$', spread)
    if m:
        sd = float(m.group(2) or m.group(1))
        if spread.startswith('IQR'):
            text = 'within half an interquartile range' if abs(diff) <= sd / 2 else ('within one interquartile range' if abs(diff) <= sd else 'outside one interquartile range')
        else:
            z = abs(diff) / sd
            text = 'within 1 SD' if z <= 1 else 'within 2 SD' if z <= 2 else 'outside 2 SD'
        return text, COUNT[text]
    m = re.match(r'([\d.]+)-([\d.]+)$', spread)
    if m:
        lo, hi = float(m.group(1)), float(m.group(2))
        text = 'inside the range' if lo <= designed <= hi else 'outside the range'
        return text, COUNT[text]
    tol = max(0.15, 0.05 * abs(value))
    text = 'within 0.15 mm or 5%' if abs(diff) <= tol else 'beyond 0.15 mm and 5%'
    return text, COUNT[text]


# ---- rows that repeat a value the same published work already supplies -----------------------------------------------
# Some works were recorded by more than one literature search, under two source keys or twice under one. A row
# repeats an earlier one when both are for the same tooth type and measurement, give the same value and come from the
# same published work. The work is identified by its link (DOI or PubMed) when the source has one, otherwise by its
# citation up to the end of the publication statement (the first full stop after the year, or after "year not
# recorded)"), so that one textbook cited chapter by chapter counts as one work. Every row is kept in the tables;
# summary.json counts the repeats and what the totals would be with each value counted once.


def work_of(source):
    title, url = REFS.SOURCES[source]
    if url:
        return re.sub(r'^https?://(dx\.)?', '', url.strip().lower()).rstrip('/')
    title = re.sub(r'\s*\(not read; quoted\)', '', title)
    m = re.match(r'(.*?(?:\b(?:19|20)\d\d\b[^.]*|year not recorded\)))\.', title)
    return (m.group(1) if m else title).strip().lower()


def repeats(rows):
    """Indexes of the comparison rows (type key, measurement, recorded value, source, ...) that repeat an earlier
    row's value from the same work: {index: 'another source key' | 'the same source key'}."""
    seen, out = {}, {}
    for i, (key, k, value, source) in enumerate(rows):
        w = (key, k, round(float(value), 9), work_of(source))
        if w in seen:
            out[i] = 'the same source key' if source in seen[w] else 'another source key'
            seen[w].add(source)
        else:
            seen[w] = {source}
    return out


def load_records(src, types=None):
    """{type key: design record with the current field names} from a build folder; exits unless every requested type
    (default all sixteen) has its record."""
    keys = list(types or TEETH.ORDER)
    missing = [k for k in keys if not os.path.exists(os.path.join(src, k, '%s_design.json' % k))]
    if missing:
        raise SystemExit('%s: design record(s) missing for %s; nothing written (a complete build has all %d types)'
                         % (src, ', '.join(missing), C.N_TYPES))
    return {k: C.upgrade(C.read_json(os.path.join(src, k, '%s_design.json' % k))) for k in keys}


def generate(records, date=None):
    """The comparison files of the design records {type key: record}: ({file name: bytes}, summary dict)."""
    files = {}
    rows_all, meas_all, per_type, outside = [], [], [], []
    for key in [k for k in TEETH.ORDER if k in records]:
        d = records[key]; m = d['measurements_mm']
        built = date or C.build_date(d)
        name = '%s (#%d right, #%d left)' % (d['type_name'], d['universal'], d['universal_left'])
        out = ['# %s: designed against recorded dimensions' % name, '',
               'Built %s at %.2f mm and measured by `measure.py` on the result. Millimetres unless a unit is given. "Recorded" is one published value per row, so a structure with several sources has several rows. The last column says where the designed value falls in that source\'s own spread (within 1 or 2 SD; within half an or one interquartile range; inside the range); rows with no published spread say whether it is within 0.15 mm or 5%% of the recorded value, whichever is larger.' % (built, d['detail']['voxel_mm']), '',
               '| Structure | Designed | Recorded | Published spread | Source | Designed value is |', '|---|---|---|---|---|---|']
        counts = {'inside': 0, 'outside': 0, 'match': 0, 'differ': 0}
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
            if kind == 'outside':
                outside.append(dict(type_key=key, measurement=k, structure=label(k), designed=m[k], recorded=value, published_spread=spread, source=source, note=note))
        total = sum(counts.values())
        per_type.append(dict(type_key=key, type_name=d['type_name'], build_date=built, comparisons=total, structures=len(seen),
                             inside=counts['inside'], outside=counts['outside'], matches=counts['match'], differs=counts['differ'], measurements=len(m)))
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
        files[key + '.md'] = C.text_bytes('\n'.join(out) + '\n')
        for k, val in m.items():
            meas_all.append([key, d['universal'], k, label(k), val])
    files['comparison_all.csv'] = C.csv_bytes(['type_key', 'universal_right', 'measurement', 'structure', 'designed', 'recorded', 'published_spread',
                                               'source', 'verdict', 'difference', 'note'], rows_all)
    files['measurements_all.csv'] = C.csv_bytes(['type_key', 'universal_right', 'measurement', 'structure', 'value'], meas_all)
    tot = {k: sum(s_[k] for s_ in per_type) for k in ('comparisons', 'inside', 'outside', 'matches', 'differs')}
    tot['with_published_spread'] = tot['inside'] + tot['outside']
    rep = repeats([(r[0], r[2], r[5], r[7]) for r in rows_all])
    kept = [r for i, r in enumerate(rows_all) if i not in rep]
    kinds = [COUNT[r[8]] for r in kept]
    once = dict(comparisons=len(kept), with_published_spread=sum(k in ('inside', 'outside') for k in kinds),
                inside=kinds.count('inside'), outside=kinds.count('outside'), matches=kinds.count('match'), differs=kinds.count('differ'))
    hashes = sorted({(r.get('provenance') or {}).get('generator_sha256') or C.NO_PROVENANCE for r in records.values()})
    summary = dict(build_date=date or C.build_dates_text(records.values()), generator_sha256=hashes[0] if len(hashes) == 1 else hashes,
                   types_compared=len(per_type), totals=tot,
                   repeated_rows=dict(rule='a row repeats an earlier one of the same tooth type and measurement with the same value from the same '
                                           'published work (same link, or the same citation up to its publication statement when there is no link)',
                                      rows=len(rep), under_another_source_key=sum(v == 'another source key' for v in rep.values()),
                                      under_the_same_source_key=sum(v == 'the same source key' for v in rep.values()),
                                      each_value_counted_once=once),
                   verdicts=[dict(verdict=v, counted_as=c, meaning=t) for v, c, t in VERDICTS],
                   types=per_type, outside_published_spread=outside)
    files['summary.json'] = C.json_bytes(summary)
    return files, summary


def run(src, types=None, date=None, doc=None):
    if types and doc:
        raise SystemExit('--doc needs the tables of all %d types; leave out --types' % C.N_TYPES)
    records = load_records(src, types)
    files, summary = generate(records, date)
    out_dir = os.path.join(src, 'comparison')
    if not types:                       # a complete set: drop tables of types that no longer exist
        for f in os.listdir(out_dir) if os.path.isdir(out_dir) else ():
            if f.endswith('.md') and f not in files:
                os.remove(os.path.join(out_dir, f)); print('removed', os.path.join(out_dir, f))
    for name, data in files.items():
        C.write_bytes(os.path.join(out_dir, name), data)
    for s_ in summary['types']:
        print('%-12s %3d comparisons: %3d inside, %2d outside | %3d match, %2d differ' % (s_['type_key'], s_['comparisons'], s_['inside'], s_['outside'], s_['matches'], s_['differs']))
    print('total', summary['totals'])
    print('repeated rows: %d (%d under another source key, %d under the same key)' % (
        summary['repeated_rows']['rows'], summary['repeated_rows']['under_another_source_key'], summary['repeated_rows']['under_the_same_source_key']))
    if doc:
        import update_docs
        update_docs.update_files([doc], comparison_dir=out_dir, only=('results',))
    return summary


def main():
    ap = argparse.ArgumentParser(description='Sets every recorded value (references.py) beside the value measured on the built tooth, '
                                 'for all sixteen tooth types, and writes the comparison tables, the CSV files and summary.json into '
                                 'BUILD_DIR/comparison/. Nothing is written unless every design record is present.')
    ap.add_argument('--src', required=True, help='build folder written by build_designed.py')
    ap.add_argument('--types', nargs='+', metavar='KEY', help='only these types (a partial set, for a look while designing)')
    ap.add_argument('--date', help='build date to print instead of the one recorded in the design records (YYYY-MM-DD)')
    ap.add_argument('--doc', help='also rewrite the generated results block of this document')
    a = ap.parse_args()
    if a.types:
        unknown = [k for k in a.types if k not in TEETH.TYPES]
        if unknown:
            ap.error('unknown tooth key(s): %s' % ', '.join(unknown))
    if not os.path.isdir(a.src):
        ap.error('no such build folder: %s' % a.src)
    run(a.src, a.types, C.resolve_date(a.date) if a.date else None, a.doc)


if __name__ == '__main__':
    main()

"""Rewrites the generated blocks of the documents from the dataset's own data, so that no number in the prose can go
stale.

    python3 -B generator/update_docs.py --dataset DATASET_DIR [--check] [--list] [FILE ...]

A generated block sits between two markers that name it:

    <!-- generated:NAME -->...<!-- /generated:NAME -->

When the opening marker ends its line the block is written as lines of its own (a table, a heading); otherwise it
is written inline, as a fragment of a sentence. Everything outside the markers is left exactly as it is. A marker
that names an unknown block, an opening marker without its closing one, or a closing marker without an opening one
stops the command before anything is written, and so does anything that looks like a marker but is not written
exactly so (other spacing or capitals, such as <!--generated:type-count-->); a marker quoted in inline code, between
backticks, is prose and is skipped. A block keeps the line endings of its file (LF or CRLF). With no FILE, the
documents are every Markdown file of the dataset that Git tracks (every one found, outside a Git checkout), except
those in docs/history/. --check writes nothing and exits 1 if any block is out of date; --list prints the block
names with what each holds.

The blocks are drawn from the dataset as make_library.py writes it: literature/comparison/summary.json and
verification.json, teeth/index.csv, and the generator's teeth.py, forms.py and common.py. Only the standard
library is needed.
"""
import os, re, sys, csv, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import teeth as TEETH
import forms as FORMS
import common as C

MARK = re.compile(r'<!-- (/?)generated:([a-z0-9-]+) -->')
LOOSE = re.compile(r'<!--\s*/?\s*generated\b[^>]*?-->', re.I)     # anything that looks like a marker
HISTORY = 'docs/history/'


def documents(dataset):
    """The Markdown files whose blocks are kept current: every .md file Git tracks in the dataset (every one found
    when it is not a Git checkout), except the dated snapshots in docs/history/; absolute paths, sorted."""
    try:
        out = subprocess.run(['git', '-C', dataset, 'ls-files', '-z', '--', '*.md'], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, check=True).stdout.decode('utf-8')
        rels = [r for r in out.split('\0') if r]
    except (OSError, subprocess.CalledProcessError):
        rels = []
        for root, dirs, files in os.walk(dataset):
            dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
            rels += [os.path.relpath(os.path.join(root, f), dataset).replace(os.sep, '/') for f in files if f.endswith('.md')]
    return sorted(C.local(dataset, r) for r in rels if not r.startswith(HISTORY))


def n(x):
    """A count with a thousands separator, as the documents write numbers."""
    return format(x, ',')


def span(values, fmt):
    lo, hi = min(values), max(values)
    return (fmt % lo) if fmt % lo == fmt % hi else '%s–%s' % (fmt % lo, fmt % hi)


class Data:
    """The dataset's data the blocks are drawn from (read when first needed)."""
    def __init__(self, dataset, comparison_dir=None):
        self.dataset = dataset
        self.comparison_dir = comparison_dir or os.path.join(dataset, 'literature', 'comparison')
        self._cache = {}

    def _get(self, name, load):
        if name not in self._cache:
            self._cache[name] = load()
        return self._cache[name]

    @property
    def summary(self):
        return self._get('summary', lambda: C.read_json(os.path.join(self.comparison_dir, 'summary.json')))

    @property
    def verification(self):
        def load():
            v = C.read_json(os.path.join(self.comparison_dir, 'verification.json'))
            v['teeth'] = [C.upgrade(t) for t in v['teeth']]
            return v
        return self._get('verification', load)

    @property
    def index(self):
        def load():
            with open(os.path.join(self.dataset, 'teeth', 'index.csv'), encoding='utf-8', newline='') as fh:
                return list(csv.DictReader(fh))
        return self._get('index', load)


# ---- the blocks ---------------------------------------------------------------------------------------------------


def b_results(d):
    s = d.summary; t = s['totals']
    names = {x['type_key']: x['type_name'] for x in s['types']}
    out = ['## Designed against recorded dimensions', '',
           'Built and measured %s. Each tooth type\'s full table (designed value, recorded value, published spread, source, verdict) is in '
           '`literature/comparison/<type>.md`; every row is also in `literature/comparison/comparison_all.csv`.' % s['build_date'], '',
           '| Tooth type | Comparisons | Inside the published spread | Outside it | No spread: match | No spread: differ |', '|---|---|---|---|---|---|']
    out += ['| %s | %d | %d | %d | %d | %d |' % (x['type_name'], x['comparisons'], x['inside'], x['outside'], x['matches'], x['differs']) for x in s['types']]
    out += ['| **All %d types** | **%d** | **%d** | **%d** | **%d** | **%d** |' % (len(s['types']), t['comparisons'], t['inside'], t['outside'], t['matches'], t['differs']), '',
            '"Inside" means within two standard deviations, one interquartile range or the published range of that source. "Match" means within '
            '0.15 mm or 5% (whichever is larger) of a value published without a spread.', '',
            '### Rows outside a published spread', '', '| Tooth type | Structure | Designed | Recorded | Published spread | Source |', '|---|---|---|---|---|---|']
    out += ['| %s | %s | %.2f | %.2f | %s | %s |' % (names[o['type_key']], o['structure'], o['designed'], o['recorded'], o['published_spread'], o['source'])
            for o in s['outside_published_spread']]
    return '\n'.join(out)


def b_tooth_types(d):
    out = ['| Type (right / left Universal number; FDI) | Built in | Form designed |', '|---|---|---|']
    for key in TEETH.ORDER:
        i = TEETH.info(key)
        out.append('| %s (#%d / #%d; %d / %d) | `%s.py` | %s |' % (i['type_name'], i['universal'], i['universal_left'], i['fdi'], i['fdi_left'],
                                                                 TEETH.TYPES[key][0], FORMS.DESIGNED[key]))
    return '\n'.join(out)


def merge_forms(wa, wb, i, j):
    """The words of two forms that share i leading and j trailing words, written once: the shared start, the upper
    form's own words, (upper) or the lower form's own words (lower), then the shared end. The shared end's words up to
    the first that ends a clause (comma or semicolon) name what differs ("three canals (upper) or two (lower)") and
    stay with the upper form; the rest follow both, after that punctuation."""
    suffix = wa[len(wa) - j:] if j else []
    k = next((n + 1 for n, w in enumerate(suffix) if w[-1:] in (',', ';')), len(suffix))
    head, tail, punct = suffix[:k], suffix[k:], ''
    if head and head[-1][-1:] in (',', ';'):
        punct, head = head[-1][-1], head[:-1] + [head[-1][:-1]]
    return wa[:i] + wa[i:len(wa) - j] + head + ['(upper)', 'or'] + wb[i:len(wb) - j] + ['(lower)' + punct] + tail


def b_forms_chosen(d):
    out = ['| Tooth | Form designed | Why |', '|---|---|---|']
    keys = list(FORMS.CHOSEN)
    upper3, lower3 = 'max_m3', 'man_m3'
    for key in keys:
        if key == lower3 and upper3 in FORMS.CHOSEN and FORMS.CHOSEN[upper3][1] == FORMS.CHOSEN[lower3][1]:
            continue                                     # written with the upper third molar
        form, why = FORMS.CHOSEN[key]
        name = TEETH.info(key)['type_name']
        if key == upper3 and lower3 in FORMS.CHOSEN and FORMS.CHOSEN[lower3][1] == why:
            # one row for all four: the words the two forms share, then where they differ
            wa, wb = form.split(' '), FORMS.CHOSEN[lower3][0].split(' ')
            i = 0
            while i < min(len(wa), len(wb)) and wa[i] == wb[i]:
                i += 1
            j = 0
            while j < min(len(wa), len(wb)) - i and wa[-1 - j] == wb[-1 - j]:
                j += 1
            form = ' '.join(merge_forms(wa, wb, i, j))
            name = 'Third molars (all four)'
        out.append('| %s | %s | %s |' % (name, form, why))
    return '\n'.join(out)


def b_comparison_counts(d):
    t = d.summary['totals']
    return '%s comparisons, %s of the %s with a published spread inside it' % (n(t['comparisons']), n(t['inside']), n(t['with_published_spread']))


def b_comparison_counts_full(d):
    t = d.summary['totals']
    return ('%s comparisons: %s with a published spread (%s inside it, %s outside) and %s without one (%s within 0.15 mm or 5%% of the '
            'recorded value, %s further from it)' % (n(t['comparisons']), n(t['with_published_spread']), n(t['inside']), n(t['outside']),
                                                     n(t['matches'] + t['differs']), n(t['matches']), n(t['differs'])))


def b_comparison_counts_once(d):
    o = d.summary['repeated_rows']['each_value_counted_once']
    return '%s comparisons, %s of the %s with a published spread inside it' % (n(o['comparisons']), n(o['inside']), n(o['with_published_spread']))


def b_repeated_rows(d):
    r = d.summary['repeated_rows']
    return '%s comparison rows repeat a value that the same published work already supplies for the same structure (%s under another source key, %s under the same key)' % (
        n(r['rows']), n(r['under_another_source_key']), n(r['under_the_same_source_key']))


def b_verification_result(d):
    v = d.verification
    failed = [(t['type_key'], c) for t in v['teeth'] for c in v['checks'] if not t.get(c)]
    return '%d tooth types, %d checks each: %s' % (len(v['teeth']), len(v['checks']), 'all pass' if not failed else '%d fail' % len(failed))


def b_verification_checks(d):
    return ', '.join('`%s`' % c for c in d.verification['checks'])


def b_verification_thickness(d):
    T = d.verification['teeth']
    return 'Enamel %s mm; pulp to root surface %s mm; junction to pulp %s mm' % (
        span([t['enamel_min_occlusal_half'] for t in T], '%.2f'), span([t['dentin_min_pulp_to_root_surface'] for t in T], '%.2f'),
        span([t['dentin_min_junction_to_pulp'] for t in T], '%.2f'))


def b_verification_canals(d):
    return '%.2f mm' % max(t['canal_largest_reversal'] for t in d.verification['teeth'])


def b_verification_occlusal(d):
    T = [t for t in d.verification['teeth'] if 'occlusal_relief_mm' in t]
    ref = next(t for t in T if t['type_key'] == 'man_m1')['occlusal_relief_mm']['rms']
    return 'Premolars and molars %s mm rms, %s times the mandibular first molar\'s %.3f mm' % (
        span([t['occlusal_relief_mm']['rms'] for t in T], '%.3f'), span([t['occlusal_relief_mm']['rms_against_man_m1'] for t in T], '%.2f'), ref)


def b_verification_relief(d):
    T = [t for t in d.verification['teeth'] if 'relief_mm' in t]
    if len(T) != len(d.verification['teeth']):
        raise SystemExit('verification.json has no relief_mm for every type: run verify_designed.py with --relief')
    cusped = [t for t in T if TEETH.info(t['type_key'])['family'] in ('premolar', 'molar')]
    front = [t for t in T if t not in cusped]
    ref = next(t for t in T if t['type_key'] == 'man_m1')['relief_mm']['occlusal']
    num = TEETH.info('man_m1')['universal']

    def layer(group, name, unit='', largest=''):
        return '%s%s (%s%s' % (span([t['relief_mm'][name]['rms'] for t in group], '%.3f'), unit, largest, span([t['relief_mm'][name]['largest'] for t in group], '%.2f'))
    return ('Root surface %s); crown walls %s); occlusal tables %s; #%d %.3f and %.2f); incisal parts of the anterior teeth %s); junction %s); pulp wall %s)'
            % (layer(T, 'root_surface', ' mm', 'largest '), layer(T, 'crown_walls'), layer(cusped, 'occlusal'), num, ref['rms'], ref['largest'],
               layer(front, 'occlusal'), layer(T, 'junction'), layer(T, 'pulp_wall')))


def b_gltf_roughness(d):
    r = {k: v['roughness'] for k, v in C.GLTF_MATERIALS.items()}
    others = sorted({v for k, v in r.items() if k != 'enamel_surface'})
    return '%g on the enamel surface, %s elsewhere' % (r['enamel_surface'], ' or '.join('%g' % x for x in others))


def b_gltf_ior(d):
    names = {'enamel_surface': 'enamel surface', 'root_surface': 'root surface', 'dej': 'junction', 'pulp_wall': 'pulp wall'}
    # given to the precision of the measured value's spread (three decimals); the pulp's value is an assumption
    return ', '.join('%s %s' % (('%.3f' % v['ior']) if 'assumed' not in v['tissue'] else '%g' % v['ior'], names[k]) for k, v in C.GLTF_MATERIALS.items())


def b_display_size(d):
    total = 0
    for num, folder in C.tooth_folders().items():
        p = C.local(d.dataset, folder + '/tooth_%02d_display.glb' % num)
        if not os.path.exists(p):
            raise SystemExit('display-size: %s is missing' % p)
        total += os.path.getsize(p)
    return '%d MB' % round(total / 1e6)


def b_detail_size(d):
    return '%d MB' % round(sum(float(r['detail_glb_MB']) for r in d.index))


def b_type_count(d):
    return str(C.N_TYPES)


BLOCKS = {
    'results': (b_results, 'the results table: comparisons per type and in total, and the rows outside a published spread, with the build date (lines)'),
    'tooth-types': (b_tooth_types, 'the table of the sixteen types: Universal and FDI numbers, module, form designed (lines; teeth.py, forms.py)'),
    'forms-chosen': (b_forms_chosen, 'the table of forms chosen where teeth vary, and why (lines; forms.py)'),
    'comparison-counts': (b_comparison_counts, '"1,152 comparisons, 730 of the 767 with a published spread inside it"'),
    'comparison-counts-full': (b_comparison_counts_full, 'all the totals: with and without a spread, inside, outside, match, differ'),
    'comparison-counts-once': (b_comparison_counts_once, 'the same as comparison-counts with each repeated value counted once'),
    'repeated-rows': (b_repeated_rows, 'how many rows repeat a value the same published work already supplies, and under which key'),
    'verification-result': (b_verification_result, '"16 tooth types, 9 checks each: all pass"'),
    'verification-checks': (b_verification_checks, 'the names of the checks in verification.json, in code type'),
    'verification-thickness': (b_verification_thickness, 'the ranges of the thinnest enamel and dentin over all types'),
    'verification-canals': (b_verification_canals, 'the largest narrowing of a canal towards the crown'),
    'verification-occlusal': (b_verification_occlusal, 'the range of the occlusal fine relief and its ratio to the mandibular first molar'),
    'verification-relief': (b_verification_relief, 'the ranges of the seeded irregularity on each layer'),
    'gltf-roughness': (b_gltf_roughness, 'the roughness of the glTF materials'),
    'gltf-ior': (b_gltf_ior, 'the index of refraction of each glTF material'),
    'display-size': (b_display_size, 'the total size of the 32 display models in the tooth folders, in MB of 10^6 bytes'),
    'detail-size': (b_detail_size, 'the total size of the 32 detail models, in MB of 10^6 bytes (the sum of teeth/index.csv, sizes rounded to 0.1 MB)'),
    'type-count': (b_type_count, 'the number of tooth types'),
}


def update_text(text, data, only=None, where='text'):
    """The text with every generated block rewritten (only those named in `only`, if given)."""
    out, pos, stack = [], 0, None
    for loose in LOOSE.finditer(text):
        line = text.count('\n', 0, loose.start()) + 1
        if text[loose.start() - 1:loose.start()] == '`' and text[loose.end():loose.end() + 1] == '`':
            continue                                     # quoted in inline code: prose about the markers
        m = MARK.fullmatch(loose.group(0))
        if not m:
            raise SystemExit('%s:%d: %r looks like a generated-block marker but is not written as <!-- generated:NAME --> '
                             'or <!-- /generated:NAME --> (lower case, one space each side)' % (where, line, loose.group(0)))
        m_start, m_end = loose.start(), loose.end()
        closing, name = m.group(1) == '/', m.group(2)
        if name not in BLOCKS:
            raise SystemExit('%s:%d: unknown generated block %r (known: %s)' % (where, line, name, ', '.join(sorted(BLOCKS))))
        if not closing:
            if stack:
                raise SystemExit('%s:%d: block %r opens inside block %r' % (where, line, name, stack[0]))
            stack = (name, m_end, line)
            out.append(text[pos:m_end])
        else:
            if not stack or stack[0] != name:
                raise SystemExit('%s:%d: closing marker of %r without its opening marker' % (where, line, name))
            old = text[stack[1]:m_start]
            if only is not None and name not in only:
                out.append(old)
            else:
                body = BLOCKS[name][0](data)
                nl = '\r\n' if old.startswith('\r\n') else '\n' if old.startswith('\n') else None
                out.append('%s%s%s' % (nl, body.replace('\n', nl), nl) if nl else body)
            pos = m_start; stack = None
    if stack:
        raise SystemExit('%s:%d: block %r is not closed' % (where, stack[2], stack[0]))
    out.append(text[pos:])
    return ''.join(out)


def update_files(paths, dataset=C.REPO, comparison_dir=None, only=None, check=False):
    """Rewrites (or with check=True, compares) the generated blocks of the files; returns the files out of date."""
    data = Data(dataset, comparison_dir)
    new = {}
    for p in paths:
        with open(p, encoding='utf-8', newline='') as fh:
            text = fh.read()
        new[p] = (text, update_text(text, data, only, os.path.relpath(p, dataset)))
    stale = [p for p, (a, b) in new.items() if a != b]
    if not check:
        for p in stale:
            C.write_bytes(p, new[p][1].encode('utf-8'))
            print('updated', os.path.relpath(p, dataset))
    return stale


def main():
    ap = argparse.ArgumentParser(description='Rewrites every generated block (<!-- generated:NAME --> ... <!-- /generated:NAME -->) '
                                 'of the documents from the dataset\'s data: the results table, the tables of types and forms, '
                                 'the comparison counts, the verification ranges, the glTF material constants and the model sizes. '
                                 'Fails on an unknown or unbalanced marker; --check exits 1 if a block is out of date.')
    ap.add_argument('files', nargs='*', metavar='FILE', help='documents to update (default: every Markdown file of the dataset '
                    'that Git tracks, except docs/history/)')
    ap.add_argument('--dataset', required=True, help='the dataset folder (the repository root) whose data the blocks show')
    ap.add_argument('--check', action='store_true', help='write nothing; exit 1 if any block is out of date')
    ap.add_argument('--list', action='store_true', help='print the block names and what each holds, and stop')
    a = ap.parse_args()
    if a.list:
        for name, (_, what) in BLOCKS.items():
            print('%-24s %s' % (name, what))
        return
    paths = a.files or documents(a.dataset)
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        ap.error('no such file: %s' % ', '.join(missing))
    stale = update_files(paths, a.dataset, check=a.check)
    if a.check:
        if stale:
            print('out of date: ' + ', '.join(os.path.relpath(p, a.dataset) for p in stale))
            sys.exit(1)
        print('all generated blocks are current')
    elif not stale:
        print('all generated blocks were already current')


if __name__ == '__main__':
    main()

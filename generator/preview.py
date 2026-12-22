"""Quick look at a design: its plate from a coarse build, and its measurements beside the recorded ones.

    python3 -B generator/preview.py KEY OUT.png [--voxel 0.1] [--all] [--font FILE]

Prints every compared measurement that lies outside a published spread (--all: every compared measurement). Nothing
else is written; build_designed.py makes the models.
"""
import sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teeth as TEETH
import multimesh as MM
import measure as ME
import render as R
import references as REFS
import report_table as RT
import common as C


def compare(key, m, everything=False):
    """Lines 'measurement, designed, recorded (spread) source, verdict' for the measurements that a source records."""
    out = []
    for k, v, spread, source, _note in REFS.R.get(key, []):
        if k in m:
            text, kind = RT.verdict(m[k], v, spread)
            if everything or kind in ('outside', 'differ'):
                out.append('%-44s %8.2f   %8.2f %-14s %-22s %s' % (k, m[k], v, '(%s)' % spread if spread else '', source, text))
    return out


def main():
    ap = argparse.ArgumentParser(description='Draws the plate of one tooth type from a coarse build and compares its measurements with the recorded ones.')
    ap.add_argument('key', choices=C.TYPES)
    ap.add_argument('out', help='the PNG file to write')
    ap.add_argument('--voxel', type=float, default=0.1, help='grid spacing in mm (default 0.1; the models use 0.05)')
    ap.add_argument('--all', action='store_true', help='print every compared measurement, not only those outside a published spread')
    ap.add_argument('--font', help='TrueType font for the captions (default: Helvetica on macOS; required elsewhere)')
    a = ap.parse_args()
    R.use_font(C.find_font(a.font))
    t = time.time()
    res = TEETH.build(a.key, a.voxel); P = res['patches']
    P['enamel_surface']['depth'] = MM.depth_to(P['enamel_surface'], P['dej'])
    m = ME.measure(res, P)[0]
    R.plate(res, a.out)
    print('\n'.join(compare(a.key, m, a.all)))
    print('%s at %.2f mm, %.0f s: %s' % (a.key, a.voxel, time.time() - t, a.out))


if __name__ == '__main__':
    main()

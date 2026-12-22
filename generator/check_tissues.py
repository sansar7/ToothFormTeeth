"""Checks that each designed tooth's enamel, dentin and pulp are each one connected piece
(a canal that does not reach its chamber would show up as a second piece of pulp).

    python3 -B generator/check_tissues.py [VOXEL_MM] [KEY ...]

Exits 1 if any tissue of any type is in more than one piece.
"""
import sys, os, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from scipy import ndimage as ndi
import teeth as TEETH


def main():
    ap = argparse.ArgumentParser(description='Builds each tooth type at a voxel size and checks that its enamel, dentin and pulp '
                                 'are each one connected piece of voxels (a canal that does not reach its chamber shows up as a '
                                 'second piece of pulp). Writes nothing; exits 1 if any tissue is in more than one piece.')
    ap.add_argument('voxel', nargs='?', type=float, default=0.1, help='voxel size in mm (default 0.1)')
    ap.add_argument('teeth', nargs='*', metavar='KEY', help='tooth-type keys of teeth.py (default: all sixteen)')
    a = ap.parse_args()
    unknown = [k for k in a.teeth if k not in TEETH.TYPES]
    if unknown:
        ap.error('unknown tooth key(s): %s' % ', '.join(unknown))
    import geom as G
    bad = 0
    for key in a.teeth or TEETH.ORDER:
        tooth = TEETH.design(key)
        F = tooth.fields(G.Grid(tooth.lo, tooth.hi, a.voxel))
        solid = dict(tooth=F['outer'] < 0, dentin=(F['body'] < 0) & (F['pulp'] >= 0), pulp=F['pulp'] < 0)
        n = {t: ndi.label(s, structure=np.ones((3, 3, 3)))[1] for t, s in solid.items()}
        bad += any(v != 1 for v in n.values())
        print('%-12s %s' % (key, ', '.join('%s %d' % (t, v) for t, v in n.items())) + ' piece(s)', flush=True)
    print('all tissues connected' if not bad else '%d teeth have a tissue in more than one piece' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

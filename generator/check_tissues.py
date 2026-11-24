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
    bad = 0
    for key in a.teeth or TEETH.ORDER:
        F = TEETH.build(key, a.voxel)['fields']
        n = {t: ndi.label(F[t] < 0, structure=np.ones((3, 3, 3)))[1] for t in ('enamel', 'dentin', 'pulp')}
        bad += any(v != 1 for v in n.values())
        print('%-12s enamel %d, dentin %d, pulp %d piece(s)' % (key, n['enamel'], n['dentin'], n['pulp']), flush=True)
    print('all tissues connected' if not bad else '%d teeth have a tissue in more than one piece' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

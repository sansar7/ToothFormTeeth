"""Checks that each designed tooth's enamel, dentin and pulp are each one connected piece
(a canal that does not reach its chamber would show up as a second piece of pulp).

    python3 -B generator/check_tissues.py [voxel mm] [tooth keys ...]
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from scipy import ndimage as ndi
import teeth as TEETH

if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1
    bad = 0
    for key in sys.argv[2:] or TEETH.ORDER:
        F = TEETH.build(key, h)['fields']
        n = {t: ndi.label(F[t] < 0, structure=np.ones((3, 3, 3)))[1] for t in ('enamel', 'dentin', 'pulp')}
        bad += any(v != 1 for v in n.values())
        print('%-12s enamel %d, dentin %d, pulp %d piece(s)' % (key, n['enamel'], n['dentin'], n['pulp']), flush=True)
    print('all tissues connected' if not bad else '%d teeth have a tissue in more than one piece' % bad)

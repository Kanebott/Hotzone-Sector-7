"""Will the game know the floor for the footsteps (client Floors.luau)? blender -b --factory-startup --python check_floors.py -- <module> ...
Same rule as tests/sound.test.luau, but it also counts meshes that are not uploaded yet: the flat picture under every crate, spawn and piece of furniture. 80 % must be known."""
import importlib
import math
import os
import sys
import traceback
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import furniture

KNOWN = set('Parquet Wood Sheet Ground Leaf Rust Water Puddle Tiles Concrete Asphalt Walk Stone Felt'.split())


def run(mod):
    M = importlib.import_module(mod)
    B = M.build()
    flat = {n: [(P.min(0), P.max(0)) for k, F in p.faces.items() if k.split(':')[0] in KNOWN for P in [np.concatenate([f[0] for f in F])] if np.ptp(P[:, 2]) <= 1.6 and np.ptp(P[:, :2], 0).min() >= 1.5] for n, p in B['P'].items()}
    L = [(math.cos(math.radians(q[4])), math.sin(math.radians(q[4])), *q[1:4], *a, *b) for q in B['puts'] for a, b in flat[q[0]]]
    A = np.array(L, float)
    feet = [(q[0], *q[1:4]) for q in B['puts'] if q[5] == 'Containers'] + [(t[0], t[1], t[2], t[3] - t[6] / 2) for t in furniture.spots(B)] + [(m[0], *m[2:4], m[4] - m[7] / 2) for m in B['marks'] if m[0] in ('PlayerSpawns', 'MutantSpawns')]
    bad = []
    for n, x, y, z in feet:
        dx, dy, h = x - A[:, 2], y - A[:, 3], z - A[:, 4]
        u, v = A[:, 0] * dx + A[:, 1] * dy, A[:, 0] * dy - A[:, 1] * dx
        if not ((u >= A[:, 5]) & (u <= A[:, 8]) & (v >= A[:, 6]) & (v <= A[:, 9]) & (h >= A[:, 7] - .7) & (h <= A[:, 10] + .7)).any():
            bad.append((round(z, 1), int(x // 60 * 60), int(y // 60 * 60)))
    share = 1 - len(bad) / len(feet)
    print(mod, 'known floors %.2f' % share, 'ok' if share >= .8 else 'TOO FEW', '(open ground comes on top)')
    for k, n in Counter(bad).most_common(14):
        print('  %d at height %s near x %s y %s' % (n, *k))


try:
    for m in sys.argv[sys.argv.index('--') + 1:]:
        run(m)
except Exception:
    traceback.print_exc()
    os._exit(1)

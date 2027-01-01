"""Ties down what would hang in the air. fixes.json comes from fix_loose.py + `python fixes.py <folder>`; make it again after changing a building or prop that is in it."""
import json
import os
import sys

import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixes.json')


def apply(site):
    if os.environ.get('HZ_NOFIX') or not os.path.exists(HERE):
        return
    J = json.load(open(HERE))
    for n in {*J['bars'], *J['shifts']} & {*site.P}:
        p = site.P[n]
        if J['size'][n] != {k: len(L) for k, L in p.faces.items()}:
            print('FIXES ARE OLD for', n, '- run fix_loose.py again')
            continue
        for v, F in J['shifts'].get(n, ()):
            for m, I in F.items():
                for i in I:
                    q = p.faces[m][i]
                    p.faces[m][i] = (np.asarray(q[0]) + v, *q[1:])
        for m, a, b, r in J['bars'].get(n, ()):
            p.tube(m, [a, b], r, 4 if r < .15 else 6, True)
    for i, q in enumerate(site.puts):
        v = J['moves'].get(site.pre + '%s|%.1f|%.1f|%.1f' % tuple(q[:4]))
        if v:
            site.puts[i] = (q[0], q[1] + v[0], q[2] + v[1], q[3] + v[2], *q[4:])


def join(folder):
    """a prop that stands on several maps takes the longest list of fixes"""
    R, pre = dict(bars={}, shifts={}, moves={}, size={}), json.load(open(os.path.join(os.path.dirname(HERE), 'fixes_pre.json')))
    best = {}
    for f in sorted(os.listdir(folder)):
        if not f.startswith('block_'):
            continue
        J = json.load(open(os.path.join(folder, f)))
        R['moves'].update({pre[f[:-5]] + k: v for k, v in J['moves'].items()})
        for n in J['size']:
            c = len(J['bars'].get(n, ())) + 4 * len(J['shifts'].get(n, ()))
            if c > best.get(n, 0):
                best[n] = c
                R['size'][n] = J['size'][n]
                for k in ('bars', 'shifts'):
                    R[k].pop(n, None)
                    if n in J[k]:
                        R[k][n] = J[k][n]
    json.dump(R, open(HERE, 'w'), separators=(',', ':'), sort_keys=True)
    print(len(best), 'pieces', len(R['moves']), 'moves')


if __name__ == '__main__':
    join(sys.argv[1])

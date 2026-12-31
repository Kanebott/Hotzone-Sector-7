"""Can a player walk through a single building? blender -b --factory-startup --python walk_place.py -- <module> <function,function or all> [heights of plans to print, comma separated]
Every piece of loot must be reached from the street. Plans: . reached, o free but cut off, # wall or furniture; 2 studs each, north up."""
import importlib
import inspect
import math
import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import arch
import blockkit
import walk
from mb import Piece

R = 100
walk.N, walk.O = 2 * R, R


def blocked(s):
    """doors with something in the way, 2 studs before and behind, as in tests/doors.test.luau"""
    C, D = [], []
    for n, x, y, z, r, t, *_ in s.puts:
        a = math.radians(r)
        c, q = round(math.cos(a), 6), round(math.sin(a), 6)
        C += [(c, q, x, y, z, *b[:6]) for b in s.P[n].col]
        D += [(x + c * d[0] - q * d[1], y + q * d[0] + c * d[1], z + d[2], r + d[3], d[4]) for d in s.P[n].doors]
    C, out = np.array(C), []
    for x, y, z, r, w in D:
        a = math.radians(r)
        P = np.array([(x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v, z + h) for u in (w / 2 - 1, w / 2, w / 2 + 1) for v in np.arange(-2, 2.01, .2) for h in (1.4, 1.6, 2.9, 3.1, 4.8)])
        dx, dy = P[:, None, 0] - C[:, 2], P[:, None, 1] - C[:, 3]
        u, v, h = C[:, 0] * dx + C[:, 1] * dy, C[:, 0] * dy - C[:, 1] * dx, P[:, None, 2] - C[:, 4]
        if ((u > C[:, 5]) & (u < C[:, 8]) & (v > C[:, 6]) & (v < C[:, 9]) & (h > C[:, 7]) & (h < C[:, 10])).any():
            out.append((round(x, 1), round(y, 1), round(z, 1)))
    return out


def main(mod, names='all', cuts='', col=''):
    M, bad = importlib.import_module(mod), 0
    for f in [n for n, v in vars(M).items() if inspect.isfunction(v) and n[0].isupper() and v.__module__ == mod] if names == 'all' else names.split(','):
        b, s = getattr(M, f)(), blockkit.Site('X', 1)
        arch.place(s, b, 0, 0)
        g = Piece('Street')
        g.solid(-R, -R, -2, R, R, 0)
        s.add(g), s.put('Street', 0, 0)
        S, z0 = walk.standable(dict(P=s.P, puts=s.puts), 'X')
        k = np.nonzero(S[1, 1])[0][:1]
        W = walk.flood(S, np.array([[1, 1, k[0]]], np.int32))
        cut = [(n, round(x, 1), round(y, 1), round(z - b.g, 1)) for n, x, y, z, r, t in s.puts if t == 'Containers' and not W[walk.near((x, y, z), z0, 6, 6)].any()]
        bad += len(cut)
        print(f, 'loot', sum(q[5] == 'Containers' for q in s.puts), 'biggest mesh', max(max(sum(len(q[0]) - 2 for q in F) for F in p.faces.values()) for p in b.parts if p.faces), 'CUT OFF' if cut else 'ok', *cut)
        shut = blocked(s)
        bad += len(shut)
        for d in shut:
            print('   DOOR BLOCKED at', d)
        F = S & ~W.astype(bool)
        H = [(int(h + z0 - b.g + .5), int(S[..., h].sum()), int(F[..., h].sum())) for h in range(S.shape[2]) if F[..., h].sum() > 60]
        print('   free but cut off, by height (all, cut off):', *H)
        if col:                                              # x0,x1,y0,y1,z0,z1: standing heights cell by cell, reached ones with a star
            x0, x1, y0, y1, a, c = map(int, col.split(','))
            print('   ', *('%9d' % x for x in range(x0, x1)))
            for y in range(y1, y0 - 1, -1):
                print('%4d' % y, *('%9s' % '/'.join('%d%s' % (h + z0 - b.g + .5, '*' if W[x + R, y + R, h] else '') for h in np.nonzero(S[x + R, y + R])[0] if a <= h + z0 - b.g <= c) for x in range(x0, x1)))
        for z in filter(None, cuts.split(',')):
            c = slice(int(float(z) + b.g - z0 - 1), int(float(z) + b.g - z0 + 3))
            a, o = W[..., c].any(2), S[..., c].any(2)
            x0, y0, x1, y1 = (int(h(q[i] for q in b.foot) + R) for i, h in enumerate((min, min, max, max)))
            print(' plan at', z, 'x from', x0 - R)
            for y in range(y1 + 2, y0 - 8, -2):
                print('%5d ' % (y - R) + ''.join('.' if a[x:x + 2, y - 1:y + 1].any() else 'o' if o[x:x + 2, y - 1:y + 1].any() else '#' for x in range(x0, x1, 2)))
    print('cut off', bad)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

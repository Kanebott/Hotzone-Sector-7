"""Ties loose parts down: blender -b --factory-startup --python fix_loose.py -- <out folder> <module>
Writes <out>/<module>.json: bars = {piece: [[material, p, q, radius], ...]} in the piece's own coordinates, moves = {"piece|x|y|z": [dx, dy, dz]}.
join_fixes.py puts the eight files together into fixes.json, which blockkit.Site.done() reads. Look at what it draws; what needs more than a bar is drawn by hand in braces.py."""
import json
import os
os.environ['HZ_NOFIX'] = '1'
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector
import props
from check_loose import World


def ray(w, j, W, d, reach):
    """like nearest(), but straight along d"""
    D, Q = np.full(len(W), np.inf), np.zeros((len(W), 3))
    a, b = np.minimum(W.min(0), W.min(0) + np.array(d) * reach), np.maximum(W.max(0), W.max(0) + np.array(d) * reach)
    for i2 in {w.N[o][0] for o in np.nonzero(w.held & ((w.lo <= b + .1) & (w.hi >= a - .1)).all(1))[0]}:
        m2, (R, t) = w.M[w.use[i2][0]], w.T[i2]
        for c, v in enumerate((W - t) @ R):
            p, _, f, e = m2.tree.ray_cast(Vector(v), Vector(R.T @ np.array(d)), min(reach, D[c]))
            if p is not None and e < D[c] and w.held[w.at[i2, m2.cl[m2.of[f]]]]:
                D[c], Q[c] = e, R @ np.array(p) + t
    return D, Q


def spread_out(P, n):
    """n places of P far from each other"""
    c = P.mean(0)
    k = [int(np.argmax(((P - c) ** 2).sum(1)))]
    while len(k) < min(n, len(P)):
        d = np.min([((P - P[i]) ** 2).sum(1) for i in k], 0)
        if d.max() < .25:
            break
        k.append(int(np.argmax(d)))
    return k


def main(out, mod):
    w = World(mod)
    bars, shifts, moves, left = {}, {}, {}, []
    name = lambda j: w.use[w.N[j][0]][0]
    thing = lambda j: name(j) in props.ALL
    mates = {}
    for j, (i, k) in enumerate(w.N):
        mates.setdefault((w.use[i][0], k), []).append(j)
    # 1. furniture and boxes that float as a whole: let them down, or against the wall
    own = {}
    for j, (i, k) in enumerate(w.N):
        own.setdefault(i, []).append(j)
    for turn in range(3):
        for i, J in own.items():
            n = w.use[i][0]
            if n not in props.ALL or n == 'RowBoat' or any(w.held[j] for j in J):
                continue
            W = np.concatenate([w.points(j) for j in J])
            low = W[W[:, 2] < W[:, 2].min() + .12]
            low = low[::max(1, len(low) // 60)]
            E, _ = ray(w, J[0], low + (0, 0, .4), (0, 0, -1), 5.)
            down = np.isfinite(E).sum() >= .3 * len(E)
            W = W[::max(1, len(W) // 300)]
            D, Q = w.nearest(J[0], W, 4.)
            if down and (n not in ('MedCabinet', 'Basin', 'Blackboard') or D.min() > 1.7):
                v = np.array((0, 0, -(E[np.isfinite(E)].min() - .4) + .02))
            else:
                if not np.isfinite(D).any():
                    continue
                c = int(np.argmin(D))
                v = (Q[c] - W[c]) * (1 - .03 / max(D[c], .03))
            q = w.use[i]
            key = '%s|%.1f|%.1f|%.1f' % q[:4]
            moves[key] = [round(float(a), 3) for a in np.array(moves.get(key, (0, 0, 0))) + v]
            w.T[i] = (w.T[i][0], w.T[i][1] + v)
            for j in J:
                w.lo[j] += v
                w.hi[j] += v
                w.held[j] = True
        w.known.clear()
        w.spread()
    # 2. bars for the rest, the narrowest gaps first
    for reach in (.3, .6, 1., 1.6, 2.6, 4., 40.):
        while True:
            done = False
            for j in w.loose():
                if w.held[j]:
                    continue
                i, k = w.N[j]
                n, m = name(j), w.M[name(j)]
                W = w.points(j)
                size = W.max(0) - W.min(0)
                S = size.max()
                mats = m.cm[k]
                lamp = size[2] <= .7 and any(a in mats for a in ('Glow', 'Glass', 'Stucco:white')) and 'Rust:white' in mats
                P = W[::max(1, len(W) // 500)]
                if lamp:
                    c, u = W.mean(0), int(np.argmax(size[:2]))
                    P = np.array([[*(c[:2] + np.eye(2)[u] * size[u] * .36 * a), W[:, 2].max()] for a in (-1, 1)])
                    D, Q = ray(w, j, P + (0, 0, .03), (0, 0, 1), reach)
                elif reach > 4:
                    D, Q = ray(w, j, P[P[:, 2] > W[:, 2].max() - .1], (0, 0, 1), reach)
                    P = P[P[:, 2] > W[:, 2].max() - .1]
                else:
                    D, Q = w.nearest(j, P, reach, same=thing(j))
                    if thing(j) and not np.isfinite(D).any():
                        D, Q = w.nearest(j, P, reach)
                if not np.isfinite(D).any():
                    continue
                good = np.nonzero(D <= D.min() + max(.25, .5 * D.min()))[0] if not lamp else np.nonzero(np.isfinite(D))[0]
                number = 1 if S < 2 else 2 if S < 7 else 4 if S < 14 else 6 if S < 30 else 10
                r = .06 if lamp or S < 3 else .1 if S < 8 else .18 if S < 16 else .3
                mat = next((a for a, _ in mats.most_common() if a.split(':')[0] in ('Rust', 'Wood')), 'Rust:steel')
                R, t = w.T[i]
                g = float(D.min())
                kept = n in ('SphereTank', 'SignalBox', 'RowBoat', 'StoreRack') or thing(j) and g > .35 and S < 20
                left.append(('SHIFT' if not lamp and not kept and g <= (1.3 if S >= 5 else .7) else 'BAR', n, [round(float(v), 1) for v in size], round(g, 2), len(good), list(mats)[:2], w.use[i][5], [round(float(v)) for v in W.mean(0)]))
                if left[-1][0] == 'SHIFT':
                    c = int(np.argmin(D))
                    v = ((Q[c] - P[c]) * (1 + .03 / g)) @ R
                    u = int(np.argmax(np.abs(v)))             # straight along one axis when that works too
                    if abs(v[u]) < .98 * np.linalg.norm(v):
                        e = np.eye(3)[u] * np.sign(v[u])
                        E = ray(w, j, P, R @ e, 1.6 * g)[0]
                        if np.isfinite(E).any():
                            v = e * (E.min() + .03)
                    if min(size[:2]) >= 7:                   # a roof or floor comes straight down on everything that carries it
                        E = ray(w, j, P, (0, 0, -1), 1.6)[0]
                        E = E[E < E.min() + .35] if np.isfinite(E).any() else E[:0]
                        if len(E) >= 4:
                            v = np.array((0, 0, -np.median(E) - .03))
                    F = {}
                    for f, (mt, q) in enumerate(m.src):
                        if m.cl[m.of[f]] == k:
                            F.setdefault(mt, []).append(q)
                    shifts.setdefault(n, []).append([[round(float(a), 3) for a in v], F])
                    m.cp[k] = m.cp[k] + v
                    for o in mates[n, k]:
                        d = w.T[w.N[o][0]][0] @ v
                        w.lo[o] += d
                        w.hi[o] += d
                        w.held[o] = done = True
                    w.rebuild(n, k, v)
                    w.spread()
                    continue
                L = bars.setdefault(n, [])
                for c in good[spread_out(P[good], number)]:
                    d = (Q[c] - P[c]) / max(D[c], 1e-6)
                    a, b = ((q - t) @ R for q in (P[c] - d * .08, Q[c] + d * .08))
                    if lamp:                                 # the lamp is open on top: a bracket across it
                        e = np.eye(3)[1 - u] * (size[1 - u] / 2 + .02)
                        h = np.array((0, 0, -.04))
                        L.append([mat, *([round(float(v), 2) for v in (P[c] + h + g * e - t) @ R] for g in (-1, 1)), .09])
                    L.append([mat, [round(float(v), 2) for v in a], [round(float(v), 2) for v in b], r])
                for o in mates[n, k]:
                    w.held[o] = done = True
                w.spread()
            if not done:
                break
    size = {n: {k: len(L) for k, L in w.B['P'][n].faces.items()} for n in {*bars, *shifts}}
    json.dump([q for q in left], open(os.path.join(out, 'seen_' + mod + '.json'), 'w'), default=float)
    json.dump(dict(bars=bars, shifts=shifts, moves=moves, size=size), open(os.path.join(out, mod + '.json'), 'w'))
    print(mod, 'moved', len(moves), 'tied', len(left), 'STILL LOOSE', len(w.loose()), [(name(j), [round(float(v)) for v in w.lo[j]]) for j in w.loose()][:20])
    for q in left:
        print(' ', *q)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

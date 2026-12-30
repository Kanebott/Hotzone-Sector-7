"""Looks for holes: python check_holes.py <module> <Id> [eyes=7000] [add]
Stands wherever a player can walk and looks in all directions. A ray that meets the back of a face first, or nothing at all below the horizon, looks through a hole.
"add" puts the thin sheets it found into double.json (those meshes are drawn from both sides, no new upload needed). Wall ends belong into export.CLOSED instead.
Needs embreex and numba from pip."""
import importlib
import json
import os
import sys
from collections import Counter
import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import export
import walk

RAYS, SKIP = 220, ('Leaf', 'Decal', 'Puddle', 'Glass')


def run(mod, bid, eyes=7000, add=False, seed=1):
    rng, two = np.random.default_rng(seed), set(export.load('double.json'))
    M = importlib.import_module(mod)
    B = M.build()
    for p in M.ground(B['foot']):
        B['P'][p.name] = p
        B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
    export.finish(B)
    T, own, keys, A = [], [], [], {}
    for q in B['puts']:
        if q[5] == 'Doors':
            continue
        A[q[0]] = A.get(q[0]) or B['P'][q[0]].arrays()
        for k, a in A[q[0]].items():
            if k.split(':')[0] not in SKIP:
                T.append((a['pos'].astype(float) @ walk.turn(q[4]).T + q[1:4])[a['idx']])
                own.append(np.full(len(T[-1]), len(keys))), keys.append((q[0], k))
    for a, b, c, d, _, t in B['base']:
        T.append(np.array([[(a, b, t), (c, b, t), (c, d, t)], [(a, b, t), (c, d, t), (a, d, t)]], float))
        own.append(np.full(2, len(keys))), keys.append(('Base', ''))
    T, own = np.concatenate(T), np.concatenate(own)
    seen, z0 = walk.reached(B, bid)
    c = np.argwhere(seen)
    _, f = np.unique((c[:, 0] // 5) * 1000003 + (c[:, 1] // 5) * 1009 + c[:, 2] // 4, return_index=True)
    c = c[f]
    w = np.where(abs(c[:, 2] + z0) <= 0, .12, 1.)             # fewer on the open ground, more in rooms
    c = c[rng.choice(len(c), min(eyes, len(c)), False, w / w.sum())]
    E = np.column_stack([c[:, 0] - walk.O + .5, c[:, 1] - walk.O + .5, c[:, 2] + z0 + rng.uniform(2.6, 5, len(c))])
    sc = rtcore_scene.EmbreeScene()
    TriangleMesh(sc, T.astype('f4'))
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    u, a = rng.uniform(-1, .7, len(E) * RAYS), rng.uniform(0, 2 * np.pi, len(E) * RAYS)
    r = np.sqrt(1 - u * u)
    W, G = np.column_stack([r * np.cos(a), r * np.sin(a), u]).astype('f4'), np.repeat(E, RAYS, 0).astype('f4')
    t = sc.run(G, W, output=True)['primID']
    hit, back = t >= 0, np.zeros(len(t), bool)
    back[hit] = (N[t[hit]] * W[hit]).sum(1) > 1e-6
    void = ~hit & (W[:, 2] < 0) & (np.abs(G + W * (G[:, 2:] / np.maximum(-W[:, 2:], 1e-6)))[:, :2].max(1) < 550)
    e = np.arange(len(t)) // RAYS
    inside = np.bincount(e, back, len(E)) / RAYS > .45        # the eye itself is inside something
    drawn = np.array([k[1] == '' or export.mesh_name(*k) in two for k in keys])
    back &= ~inside[e]
    back[hit] &= ~drawn[own[t[hit]]]
    void &= ~inside[e]
    C = Counter(keys[i] for i in own[t[back]])
    print(bid, 'eyes', len(E), 'rays', len(t), 'back faces', int(back.sum()), 'nothing', int(void.sum()), C.most_common(12), [tuple(p.round().astype(int).tolist()) for p in G[void][:5]])
    if add:
        json.dump(sorted(two | {export.mesh_name(*k) for k in C}), open(os.path.join(export.HERE, 'double.json'), 'w'), indent=0)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], *[int(a) for a in sys.argv[3:] if a.isdigit()], add='add' in sys.argv)

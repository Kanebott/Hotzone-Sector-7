"""The two traders, their goods and the guns of the trading post, written into the lobby model (called by map/depot.py while it is exported).
Works from meshes.json, ids.json and the weapons' lists alone, so it does not need Blender. Until the models are uploaded the traders are plain figures."""
import json
import math
import os
import re
import numpy as np
import layout
import post

H = os.path.dirname(os.path.abspath(__file__))
GUN = np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]])       # like weapons/export.py: millimetres (muzzle X, left Y, up Z) to the gun's own axes in the game
FLIP = np.diag([-1., -1., 1.])                               # muzzle to the left
GLOW = (1., .52, .14)


def load(*p):
    f = os.path.join(H, *p)
    return json.load(open(f)) if os.path.exists(f) else {}


def write(X):
    import export as mx                                      # the map's exporter, which is running
    turn = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float)
    reg, ids, wreg, wids = load('meshes.json'), load('ids.json'), load('..', 'weapons', 'meshes.json'), load('..', 'weapons', 'ids.json')
    B, O = layout.turn('Z', post.AT[2]), np.array([post.AT[0], post.AT[1], .24])

    def mesh(name, number, look, q, pos, R, size, centre, k=1.):
        """R turns the axes of the mesh in the game, pos = where its origin is (Blender axes), k = scale on top of the uploaded size"""
        s = np.maximum(np.array(size), .01)
        X.open('MeshPart', name, mx.CF(mx.MAP @ pos + R @ (np.array(centre) * k), R @ turn) + mx.V3('size', s * k) + mx.V3('InitialSize', s) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % number
               + ''.join(mx.Bo(b, False) for b in ('CanCollide', 'CanQuery', 'CanTouch')) + mx.Bo('Anchored', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272 if look else 288) + mx.C8((1, 1, 1) if look else GLOW) + mx.Bo('CastShadow', bool(look)))
        if look:
            X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (a, q['HZ_%s_%s' % (look, c)]) for a, c in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
        X.close()

    def gun(n, pos, W):
        for k, r in sorted(wreg.items()):
            if k.split('_')[1] == n and k in wids and all('HZ_%s_%s' % (n, c) in wids for c in 'CNRM'):
                mesh(n + k.split('_')[2], wids[k], n, wids, pos, mx.MAP @ W @ GUN.T, r['s'], r['c'])
    ready = {s: all('HZ_Post%s_%s' % (s, c) in ids for c in 'CNRM') and all(n in ids for n, r in reg.items() if r['set'] == s) for s in ('Magpie', 'Anvil', 'Goods', 'Wares')}
    of = {}
    for n, r in sorted(reg.items()):
        of.setdefault(r['of'], []).append((n, r))
    at = lambda x, y, z: O + B @ np.array([x, y, z])
    X.open('Model', 'PostTraders')
    for n, x, y, z, r, _, R in layout.TRADERS:
        W = B @ layout.turn('Z', r) @ R
        done = n in of and ready[n]
        for q, m in of.get(n, ()) if done else ():
            mesh(q[8:], ids[q], None if q.endswith('Glow') else 'Post' + n, ids, at(x, y, z), mx.MAP @ W @ mx.MAP.T, m['s'], m['c'])
        # solid, so nobody walks through them; before the upload also what one sees
        big = 1. if n == 'Magpie' else 1.15
        for part, half, h0, h1, col in (('Body', 1. * big, 0., 4.7 * big, (.34, .29, .20) if n == 'Magpie' else (.27, .29, .19)), ('Head', .5, 4.7 * big, 5.8 * big, (.55, .20, .10) if n == 'Magpie' else (.12, .34, .35))):
            X.item('Part', part + 'Solid', mx.part(mx.MAP @ at(x, y, z + (h0 + h1) / 2), mx.ry(post.AT[2]), (half * 2, h1 - h0, 1.2 * half), 1312, col, 1. if done else 0.))
        if n == 'Anvil' and done:
            g, M, t = layout.SHOULDER
            gun(g, at(*(np.array([x, y, z]) + t * layout.S)), W @ M)
    X.close()
    X.open('Model', 'PostGoods')
    for rows, s in ((layout.KITS, 'Goods'), (layout.ITEMS, 'Wares')):
        for n, x, y, z, r, k, R in rows if ready[s] else ():
            for q, m in of[n]:
                mesh(n, ids[q], 'Post' + s, ids, at(x, y, z), mx.MAP @ B @ layout.turn('Z', r) @ R @ mx.MAP.T, m['s'], m['c'], k / m['k'])
    for n, x, y, z, r, k, R in layout.GUNS:
        gun(n, at(x, y, z), B @ layout.turn('Z', r) @ R @ FLIP)
    X.close()

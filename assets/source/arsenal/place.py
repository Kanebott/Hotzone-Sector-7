"""The bench, the gun stand, what lies on the table in the middle, the tools and the guns on the wall, written into the lobby model (called by map/depot.py while it is exported).
Works from meshes.json and ids.json alone, so it does not need Blender. Until the models are uploaded a plain bench stands there."""
import json
import math
import os
import re
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
S = 3.57 / 1000
TO = np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]])        # like weapons/export.py: millimetres (muzzle X, left Y, up Z) to the gun's own axes in the game
GUN = (-20, 390, 257, 180)                                   # the gun in the stand, in the bench frame (mm, degrees)
SHOWN = 'BoltRifle'                                          # it is only for show: guns are customised on the table
TABLE = (0, (-12.6 + 3.75) / S, (3.26 - 3.39) / S)           # the table top of bay.island() in the bench frame
ON_TABLE = dict(Case=(3.62 / S, .15 / S, 0, -90), Lamp=(-4.0 / S, 1.15 / S, 0, -30))
MAT = (-3.3, 2.5, -1.55, 1.6)                                # studs round the middle of the table


def load(*p):
    f = os.path.join(H, *p)
    return json.load(open(f)) if os.path.exists(f) else {}


def listed():
    """RACK and TOOLS of bench.py without loading Blender"""
    t = open(os.path.join(H, 'bench.py')).read()
    return eval(re.search(r'^RACK = (\[.*?\])$', t, re.S | re.M)[1]), eval(re.search(r'^TOOLS = (\(.*?\))$', t, re.M)[1])


def turn_z(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def write(X, at, rot):
    import export as mx                                      # the map's exporter, which is running
    turn = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float)
    reg, ids, wreg, wids = load('meshes.json'), load('ids.json'), load('..', 'weapons', 'meshes.json'), load('..', 'weapons', 'ids.json')
    B = turn_z(rot)
    O = np.array(at) + B @ np.array([0, -3.75, 3.39])        # bench frame: top at 950 mm, back edge at the wall

    def mesh(name, r, look, number, q, x=0, y=0, z=0, deg=0):
        """one uploaded mesh at a place in the bench frame"""
        W = B @ turn_z(deg)
        R = mx.MAP @ W @ TO.T
        s = np.maximum(r['s'], .01)
        pos = mx.MAP @ (O + B @ (np.array([x, y, z]) * S)) + R @ np.array(r['c'])
        X.open('MeshPart', name, mx.CF(pos, R @ turn) + mx.V3('size', s) + mx.V3('InitialSize', s) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % number + ''.join(mx.Bo(k, False) for k in ('CanCollide', 'CanQuery', 'CanTouch'))
               + mx.Bo('Anchored', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272) + mx.C8((1, 1, 1)))
        X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (k, q['HZ_%s_%s' % (look, c)]) for k, c in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
        X.close()
    RACK, TOOLS = listed()
    X.open('Model', 'ArsenalBench')
    done = set()
    for n, r in sorted(reg.items()):
        t = n.split('_')[2]
        if r['set'] == 'Attachments' or n not in ids or any('HZ_%s_%s' % (r['set'], c) not in ids for c in 'CNRM'):
            continue
        done.add(t)
        mesh(t, r, r['set'], ids[n], ids, *dict(Stand=GUN, Case=(720, 400, 7, -9), Lamp=(-960, 900, 0, -25), Tools=TOOLS).get(t, ()))
    for t, (x, y, z, deg) in ON_TABLE.items():
        for n, r in sorted(reg.items()):
            if n.split('_')[2] == t and t in done:
                mesh('Table' + t, r, r['set'], ids[n], ids, TABLE[0] + x, TABLE[1] + y, TABLE[2] + z, deg)
    for k, r in sorted(wreg.items()):
        if k.split('_')[1] == SHOWN and k in wids and all('HZ_%s_%s' % (SHOWN, c) in wids for c in 'CNRM'):
            mesh('Shown' + k.split('_')[2], r, SHOWN, wids[k], wids, *GUN)
    box = lambda x0, x1, y0, y1, z0, z1: (O + B @ (np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]) * S), np.array([x1 - x0, z1 - z0, y1 - y0]) * S)
    for name, own, b, col in (('Bench', 'Bench', (-1856, 1856, -16, 1050, -950, 0), (.30, .31, .32)), ('Stand', 'Stand', (-300, 560, 300, 480, 0, 70), (.50, .12, .09))):
        c, size = box(*b) if name == 'Bench' else box(-560, 300, 320, 460, 7, 70)
        if name == 'Bench' or own not in done:
            X.item('Part', name + 'Solid', mx.part(mx.MAP @ c, mx.ry(rot), size, 1088, col, 1. if own in done else 0.))
    x0, x1, y0, y1 = MAT
    for name, e, z, col in (('TableMatEdge', .05, .035, (.42, .33, .10)), ('TableMat', 0, .06, (.075, .085, .09))):
        c, size = box((x0 - e) / S, (x1 + e) / S, TABLE[1] + (y0 - e) / S, TABLE[1] + (y1 + e) / S, TABLE[2], TABLE[2] + z / S)
        X.item('Part', name, mx.part(mx.MAP @ c, mx.ry(rot), size, 272, col, 0.))
    for x, z, n in RACK:
        for k, r in sorted(wreg.items()):
            if k.split('_')[1] == n and k in wids and all('HZ_%s_%s' % (n, c) in wids for c in 'CNRM'):
                mesh(n + k.split('_')[2], r, n, wids[k], wids, x, 1010, z, 180)
    X.close()

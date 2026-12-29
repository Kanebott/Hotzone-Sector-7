"""Checks place.py before anything is uploaded: runs it with made-up numbers and builds what it writes from the baked meshes. look.py uses it when HZ_GAME=1."""
import importlib.util
import json
import os
import re
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
import bpy
from mathutils import Matrix
import baked_look
import close
import export as _e                                           # post/export.py
import place
import traders

mx = _e.mx
MAP = mx.MAP


def fake():
    reg, w = place.load('meshes.json'), place.load('..', 'weapons', 'ids.json')
    ids = {n: i + 1 for i, n in enumerate(reg)}
    ids.update({'HZ_Post%s_%s' % (s, c): 1 for s in _e.SETS for c in 'CNRM'})
    return ids, {v: k for k, v in ids.items() if k in reg}, {v: k for k, v in w.items()}


def build():
    ids, names, guns = fake()
    raw, old = place.load, sys.modules.get('export')
    place.load, sys.modules['export'] = (lambda *p: ids if p == ('ids.json',) else raw(*p)), mx
    X = mx.Xml()
    try:
        place.write(X)
    finally:
        place.load, sys.modules['export'] = raw, old
    objs = {}
    for s in _e.SETS:
        for o in baked_look.load(s):
            m = _e.arrays(o)
            me = bpy.data.meshes.new(o.name)
            me.from_pydata(m['pos'].tolist(), [], m['idx'].tolist())
            u = me.uv_layers.new(name='UV')
            u.data.foreach_set('uv', m['uv'][m['idx'].reshape(-1)].reshape(-1))
            me.normals_split_custom_set(m['nrm'][m['idx'].reshape(-1)].tolist())
            me.materials.append(o.data.materials[0])
            objs['HZ_Post_' + o.name] = me
            bpy.data.objects.remove(o)
    traders.guns()
    wreg = place.load('..', 'weapons', 'meshes.json')
    n = 0
    turn = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float)
    for q in re.findall(r'<Item class="MeshPart".*?</Properties>', ''.join(X.out)):
        num = int(re.search(r'rbxassetid://(\d+)</url></Content><bool', q)[1])
        v = lambda t: float(re.search('<%s>([^<]+)<' % t, q)[1])
        vec = lambda t: np.array([float(a) for a in re.search(r'<Vector3 name="%s"><X>([^<]+)</X><Y>([^<]+)</Y><Z>([^<]+)</Z>' % t, q).groups()])
        p, R = np.array([v('X'), v('Y'), v('Z')]), np.array([[v('R%d%d' % (i, j)) for j in range(3)] for i in range(3)]) @ turn
        k = vec('size') / vec('InitialSize')
        if num in names:
            me, own = objs[names[num]], np.eye(4)
        else:                                                 # a gun: its mesh is in millimetres, along the barrel
            g = guns[num]
            o = next(o for o in close.STOCK[g.split('_')[1]] if o.name.split('.')[0].split('_')[1] == g.split('_')[2])
            me, own = o.data, np.eye(4)
            own[:3, :3] = place.GUN * place.layout.S
            own[:3, 3] = -np.array(wreg[g]['c'])
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = R @ np.diag(k), p
        B = np.eye(4)
        B[:3, :3] = MAP.T
        o = bpy.data.objects.new('G', me)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix((B @ M @ own).tolist())
        n += 1
    print('meshes placed', n, 'solid parts', ''.join(X.out).count('class="Part"'), flush=True)

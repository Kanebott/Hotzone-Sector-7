"""Shows the finished game file as Studio will see it: blender -b --factory-startup --python preview.py -- BlindOne out px view[,view] [poses.json]
poses.json: {name: {"bones": {bone: [16 numbers, row by row, Roblox axes, model space]}}}, one picture per pose and view."""
import importlib
import json
import os
import sys
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Matrix
import stage


def fit(view, lens=60, ratio=1.):
    """the same direction as `view`, but with the whole posed body in the picture"""
    d = bpy.context.evaluated_depsgraph_get()
    P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.evaluated_get(d).data.vertices]) for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()])
    z = np.array(view[0], float) - view[1]
    z /= np.linalg.norm(z)
    x = np.cross((0, 0, 1.), z)
    x /= np.linalg.norm(x)
    y, half = np.cross(z, x), 18 / lens * .92                # Blender's sensor is 36 mm wide
    u, v, w = P @ x, P @ y, P @ z
    cu, cv = (u.min() + u.max()) / 2, (v.min() + v.max()) / 2
    far = max((w + np.abs(u - cu) / half).max(), (w + np.abs(v - cv) / half / ratio).max())
    to = x * cu + y * cv
    return tuple(to + z * far), tuple(to), lens, ratio


def main(kind, out, px, views, poses=None, samples='64'):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=os.path.join(out, 'HZM_%s.glb' % kind))
    M = importlib.import_module(kind.lower())
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for o in bpy.data.objects:
        if o.type == 'EMPTY':
            o.hide_render = True
    # the importer stands Roblox's (x, y, z) up as (x, -z, y), which is the way it was sculpted
    X = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    rig = {b['name']: b['at'] for b in json.load(open(os.path.join(out, 'HZM_%s.json' % kind)))['bones']}
    P = json.load(open(poses)) if poses else {'rest': None}
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
    for name, pose in P.items():
        if pose:
            for b in arm.data.bones:                         # parents come first
                m = pose['bones'].get(b.name)
                if m:
                    W = X @ Matrix([m[i:i + 4] for i in (0, 4, 8, 12)]) @ Matrix.Translation([-v for v in rig[b.name]]) @ X.inverted()
                    arm.pose.bones[b.name].matrix = W @ rest[b.name]
                    bpy.context.view_layer.update()
        for v in views.split(','):
            stage.shot(os.path.join(out, 'game_%s_%s_%s.jpg' % (kind, name, v)), fit(M.VIEWS[v]) if pose else M.VIEWS[v], int(px), int(samples))


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)

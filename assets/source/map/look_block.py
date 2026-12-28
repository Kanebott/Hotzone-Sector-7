"""Show a whole block in Blender and take pictures. load(module) once, then shots()."""
import bpy
import numpy as np
import scene


def load(mod):
    bpy.data.batch_remove(list(bpy.data.objects))
    bpy.data.batch_remove(list(bpy.data.collections))
    bpy.data.batch_remove(list(bpy.data.meshes))              # otherwise every reload keeps the old block in memory
    B = mod.build()
    for p in mod.ground(B['foot']):
        B['P'][p.name] = p
        B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
    used = {q[0] for q in B['puts']}
    for n in used:
        scene.show(B['P'][n])
    for q in B['puts']:
        scene.put(q[0], *q[1:5])
    scene.light()
    return B


def stats(B):
    t = {n: p.tris() for n, p in B['P'].items()}
    g = {}
    for q in B['puts']:
        g[q[5]] = g.get(q[5], 0) + t[q[0]]
    return dict(sorted(g.items(), key=lambda k: -k[1])), sum(g.values()), len(B['puts'])

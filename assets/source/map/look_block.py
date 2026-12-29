"""Show a whole block in Blender and take pictures. load(module) once, then shots()."""
import bpy
import numpy as np
import export
import scene


def load(mod):
    bpy.data.batch_remove(list(bpy.data.objects))
    bpy.data.batch_remove(list(bpy.data.collections))
    bpy.data.batch_remove(list(bpy.data.meshes))              # otherwise every reload keeps the old block in memory
    B = mod.build()
    for p in mod.ground(B['foot']):
        B['P'][p.name] = p
        B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
    export.finish(B)
    used = {q[0] for q in B['puts']}
    for n in used:
        scene.show(B['P'][n])
    for q in B['puts']:
        scene.put(q[0], *q[1:5])
    scene.light()
    if B.get('reach'):                                       # dark block: the lamps have to give light
        T, C = {}, bpy.context.scene.collection
        for n, x, y, z, r, *_ in B['puts']:
            if n not in T:
                k = B['reach'].get(n, 22)
                L = bpy.data.lights.new('Lamp_' + n, 'POINT')
                L.energy, L.color, L.shadow_soft_size, L.use_shadow = 14. * k * k, (1., .78, .5), .5, k > 22
                T[n] = L, [export.MAP.T @ g for g in export.lights(B['P'][n])]
            a = np.radians(r)
            for g in T[n][1]:
                o = bpy.data.objects.new('Lamp', T[n][0])
                o.location = (x + np.cos(a) * g[0] - np.sin(a) * g[1], y + np.sin(a) * g[0] + np.cos(a) * g[1], z + g[2] - .4)
                C.objects.link(o)
    return B


def stats(B):
    t = {n: p.tris() for n, p in B['P'].items()}
    g = {}
    for q in B['puts']:
        g[q[5]] = g.get(q[5], 0) + t[q[0]]
    return dict(sorted(g.items(), key=lambda k: -k[1])), sum(g.values()), len(B['puts'])

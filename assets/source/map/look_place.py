"""Pictures of single buildings: blender -b --factory-startup --python look_place.py -- <module> <function,function> <folder> [floor heights of the cut views, comma separated]
For each building two views from outside and one from straight above for every cut height."""
import importlib
import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arch
import blockkit
import scene


def main(mod, names, folder, cuts=''):
    M = importlib.import_module(mod)
    for f in names.split(','):
        bpy.data.batch_remove(list(bpy.data.objects))
        bpy.data.batch_remove(list(bpy.data.collections))
        b, s = getattr(M, f)(), blockkit.Site('X', 1)
        arch.place(s, b, 0, 0)
        for n in {q[0] for q in s.puts}:
            scene.show(s.P[n])
        for q in s.puts:
            scene.put(q[0], *q[1:5])
        print(f, 'triangles', b.tris(), 'biggest mesh', max((sum(len(q[0]) - 2 for q in F), p.name, k) for p in b.parts for k, F in p.faces.items()), 'meshes', sum(len(p.faces) for p in b.parts), 'things', len(b.things), 'doors', sum(len(p.doors) for p in b.parts))
        x0, y0, x1, y1 = (g(q[i] for q in b.foot) for i, g in enumerate((min, min, max, max)))
        top = max(q[5] for p in b.parts for q in p.col)
        w, S = max(x1 - x0, y1 - y0, top), bpy.context.scene
        me = bpy.data.meshes.new('G')
        me.from_pydata([(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name='UV')
        for l, v in zip(me.uv_layers[0].data, ((0, 0), (75, 0), (75, 75), (0, 75))):
            l.uv = v
        me.materials.append(scene.material('Walk'))
        g = bpy.data.objects.new('G', me)
        S.collection.objects.link(g)
        scene.light(sun=(52, 0, -38), haze=0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for k, a, e, h in (('front', -.62 * w, y0 - 1.15 * w, .42), ('back', .75 * w, y1 + 1.1 * w, .75)):
            scene.shot(os.path.join(folder, '%s_%s.jpg' % (f, k)), (mx + a, e, h * w + 6), (mx, my, top * .36), 30, (1200, 800))
        o = bpy.data.objects['Shot']
        c = o.data
        c.type, c.ortho_scale, o.location, o.rotation_euler = 'ORTHO', max((x1 - x0) * 1.08, (y1 - y0) * 1.62), (mx, my, 400), (0, 0, 0)
        bpy.data.objects['Sun'].data.energy, S.world.node_tree.nodes['Background'].inputs[1].default_value = 0, 2.4
        for z in filter(None, cuts.split(',')):
            c.clip_start = 400 - float(z) - getattr(b, 'g', .55)
            S.render.filepath = os.path.join(folder, '%s_cut%s.jpg' % (f, z))
            bpy.ops.render.render(write_still=True)
        c.type = 'PERSP'


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

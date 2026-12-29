"""python film.py <dump.json> <out dir> <first:last:step or a,b,c> [w] [h] [samples]: pictures of the table exactly as the game moves it.
The dump comes from the game's own code: BENCH_DUMP=dump.json tools/check.sh bench"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
import numpy as np
from mathutils import Matrix
import bay, close, depot, hall, kit, parts, place

# game (x, y up, z) to map (x, y, z up), like MAP of ../map/export.py
MAP = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])



def cf(q):
    m = np.eye(4)
    m[:3, 3], m[:3, :3] = q[:3], np.array(q[3:]).reshape(3, 3)
    return m


def four(r, t=(0, 0, 0)):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, t
    return m


def main(dump, out, which, w=836, h=470, n=16):
    D = json.load(open(dump))
    F = D['frames']
    q = [int(v) for v in which.replace(':', ',').split(',')]
    I = range(q[0], min(q[1], len(F)), q[2]) if ':' in which else q
    hall.stage(None, whole=False)
    home = four(np.linalg.inv(MAP), depot._bay(0, -12.6, bay.TOP)) @ np.linalg.inv(cf(D['marker']))
    made, first = {}, {}

    def thing(p, i):
        key = (p['unit'], p['name'], i)
        if key not in made:
            if p['name'] in parts.ALL:
                o = close.made(parts.ALL[p['name']][0]())
            else:
                o = close.gun(D['gun'], skip=[t for t in ('Body', 'Bolt', 'Magazine') if t != p['name']])
            for m in {s.material for c in o.children for s in c.material_slots}:
                if m.name.split('^')[0] in kit.KINDS and not m.get('small'):
                    m['small'] = 1
                    for t in m.node_tree.nodes:
                        if t.type in ('BEVEL', 'AMBIENT_OCCLUSION'):
                            t.samples = 2
                            t.inputs['Radius' if t.type == 'BEVEL' else 'Distance'].default_value *= hall.S
            made[key] = o
        return made[key]
    s = bpy.context.scene
    c = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    s.collection.objects.link(c)
    s.camera = c
    c.data.sensor_fit, c.data.angle, c.data.clip_start = 'VERTICAL', math.radians(36), .05
    close.cpu(int(n))
    for m in bpy.data.materials:
        for t in m.node_tree.nodes if m.node_tree else ():
            if t.type in ('BEVEL', 'AMBIENT_OCCLUSION'):
                t.samples = 2
    s.render.resolution_x, s.render.resolution_y, s.view_settings.exposure = int(w), int(h), .55
    s.render.image_settings.file_format, s.render.use_persistent_data = 'PNG', True
    for i in I:
        for o in made.values():
            for m in o.children:
                m.hide_render = True
        count = {}
        for p in F[i]['parts']:
            k = (p['unit'], p['name'])
            count[k] = count.get(k, 0) + 1
            o = thing(p, count[k])
            M = D['models'][p['name']]
            size = p['size'][0] / M['size'][0]
            o.matrix_world = Matrix(home @ cf(p['at']) @ np.diag([size, size, size, 1]) @ np.linalg.inv(cf(M['at'])) @ four(place.TO * place.S))
            for m in o.children:
                m.hide_render = False
                m.visible_shadow = p['clear'] < .1
        c.matrix_world = Matrix(home @ cf(F[i]['camera']))
        s.render.filepath = os.path.abspath(os.path.join(out, '%04d.png' % i))
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main(*sys.argv[1:])

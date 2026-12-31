"""python look.py <folder> [Map,Map] [lo|hi]: every scene from the game's own cameras (0-2 leaving, 3-4 coming home), with the outfit waiting at its spots"""
import json
import math
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
from mathutils import Matrix, Vector
import look_rides
import rides
import scene
import stage

ROOT = os.path.join(H, '..', '..', '..')
E = json.load(open(os.path.join(H, 'out', 'shots.json')))    # from shots.luau
MAP = lambda v: Vector((v[0], -v[2], v[1]))
FIG = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 10.75), (0, 0, 0, 1)))        # the figure looks to -y; now to +y with the soles on the ground


def dolls(m):
    f = os.path.join(H, '..', 'character', 'baked', 'Outfit.blend')
    with bpy.data.libraries.load(f) as (a, b):
        b.objects = [n for n in a.objects if n != 'FaceT1' and n != 'FaceT2' and n != 'FaceT3']
    for d in E[m]['dolls']:
        at = MAP(d[0:3])
        for o in b.objects:
            if o and o.type == 'MESH':
                q = o.copy()
                q.hide_render = False
                q.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(d[3]), 4, 'Z') @ Matrix.Scale(5 / 11.45, 4) @ FIG
                bpy.context.scene.collection.objects.link(q)


def main(folder, names, quality='lo', shots='0,2'):
    for m in names.split(','):
        bpy.data.batch_remove([*bpy.data.objects, *bpy.data.collections])
        s = stage.STAGES[m]()
        for n in {q[0] for q in s.puts}:
            scene.show(s.P[n])
        for q in s.puts:
            scene.put(*q)
        print(m, 'pieces', len(s.puts), 'meshes', sum(len(s.P[q[0]].faces) for q in s.puts), 'triangles', sum(s.P[q[0]].tris() for q in s.puts), flush=True)
        scene.light(sun=(58, 0, 70), haze=0)
        dolls(m)
        look_rides.gpu(24 if quality == 'lo' else 64)
        for i in map(int, shots.split(',')):
            q = E[m]['shots'][i]
            for o in [o for o in bpy.data.objects if o.name.startswith('RideLamp') or (o.type == 'EMPTY' and o.name.startswith('Trv') and not o.name.startswith(('TrvGround', 'TrvCanal')))]:
                bpy.data.objects.remove(o)
            r = q['ride']
            at = Matrix.Translation(MAP(r[0:3])) @ Matrix.Rotation(math.radians(r[3]), 4, 'Z') @ Matrix.Rotation(math.radians(r[4]), 4, 'X')
            look_rides.place(rides.RIDES[m](), at, q['open'])
            for x, y, z, on, R, G, B, reach, bright in E[m]['lamps']:
                L = bpy.data.lights.new('RideLamp', 'POINT')
                L.energy, L.color, L.shadow_soft_size = bright * reach * 28, (R, G, B), .4
                o = bpy.data.objects.new('RideLamp', L)
                o.location = at @ MAP((x, y, z)) if on else MAP((x, y, z))
                bpy.context.scene.collection.objects.link(o)
            if m == 'Sewers':
                bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .15
            size = (960, 540) if quality == 'lo' else (1600, 900)
            scene.shot(os.path.join(folder, '%s_%d.jpg' % (m, i)), MAP(q['eye']), MAP(q['look']), 18 * 9 / 16 / math.tan(math.radians(q['fov']) / 2), size, .5)


if __name__ == '__main__':
    main(*sys.argv[1:])

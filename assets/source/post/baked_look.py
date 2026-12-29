"""python baked_look.py <out.jpg> <set> [w] [h] [samples] [close]: what the game gets, straight from baked/ and the pictures in HZ_OUT."""
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H]
import bpy
import traders
import kit
from mathutils import Matrix

OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))


def load(name):
    """objects of a set, wearing their pictures"""
    with bpy.data.libraries.load(os.path.join(H, 'baked', name + '.blend')) as (s, d):
        d.objects = s.objects
    m = kit.baked('Post' + name, OUT)
    for o in d.objects:
        o.data.materials.clear()
        o.data.materials.append(traders.glow('EyeGlow', (1., .34, .02), .55) if o.name.endswith('Glow') else m)
        bpy.context.scene.collection.objects.link(o)
    return d.objects


def main(out, name, w=700, h=800, n=10, close_up=''):
    import close
    kit.gpu = lambda: None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L = load(name)
    if name in ('Goods', 'Wares'):
        for i, o in enumerate(sorted(L, key=lambda o: o.name)):
            k = o['size'] / .00357 if name == 'Wares' else o['size'] / .00357 * .8
            o.matrix_world = Matrix.Translation(((i % 7 - 3) * 560, (i // 7) * 700, 0)) @ Matrix.Scale(k, 4)
    for at, e, c in (((-2500, -3500, 3500), 6e7, (1, .8, .6)), ((3000, -2500, 2500), 3.5e7, (.7, .85, 1)), ((0, 3000, 3500), 4e7, (1, 1, 1))):
        q = bpy.data.lights.new('L', 'POINT')
        q.energy, q.color, q.shadow_soft_size = e * 12, c, 400
        o = bpy.data.objects.new('L', q)
        o.location = at
        bpy.context.scene.collection.objects.link(o)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .08, 1)
    close.cpu(int(n))
    eye, to, lens = ((0, -4200, 1500), (0, 0, 920), 70) if name not in ('Goods', 'Wares') else ((0, -3600, 3600), (0, 900, 100), 40)
    if close_up:
        eye, to, lens = (120, -1900, 1480), (0, 0, 1330), 50
    kit.shot(os.path.abspath(out), eye, to, lens, (int(w), int(h)), int(n), clip=10.)


if __name__ == '__main__':
    main(*sys.argv[1:])

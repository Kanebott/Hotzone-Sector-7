"""python masks.py [size] [Name ...]: the pictures of the masks (png/MaskT*.png), worn by the survivor every player is in the game
(../character/survivor.py), so the head sits on the body as it does there."""
import math
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, '..', 'character'), H]
import bpy
import numpy as np
import survivor as sv

MASKS = dict(MaskT1='mask1', MaskT2='mask2', MaskT3='mask3')
TURN, LOW = 20, -2.75                                          # degrees to the side; what lies wholly below this height is left away


def calm_eyes(k):
    """a full iris and heavier lids: small pupils in round eyes stare"""
    iris = sv.mat('iris', '1c1510', '3a2a1c', .15, scale=9)
    for s in (-1, 1):
        c = sv.head(sv.D(s * .25, .07), -.062)                 # the eyeball of face.mask1
        sv.lathe(iris, [(.050, .076), (.040, .084), (.004, .087)], c, (0, -1, 0), 32)
        sv.lathe(k.rubber, [(.026, .087), (.004, .090)], c, (0, -1, 0), 24)
        for lo, hi in ((14, 90), (-90, -26)):                  # degrees of the ball above and below that the lids cover
            n, m = 32, 12
            vs = [c + sv.V((.093 * math.cos(b) * math.sin(a), -.093 * math.cos(b) * math.cos(a), .093 * math.sin(b)))
                  for b in (math.radians(lo + (hi - lo) * j / m) for j in range(m + 1)) for a in (2 * math.pi * i / n for i in range(n))]
            sv.obj('lid', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], k.skin)


def main(size, *names):
    out = os.environ.get('HZ_OUT', os.path.join(H, 'png'))
    for name in names or MASKS:
        bpy.data.batch_remove(list(bpy.data.objects))
        k = sv.kit()
        sv.survivor(k, MASKS[name])
        if name == 'MaskT1':
            calm_eyes(k)
        bpy.context.view_layer.update()
        for o in list(bpy.data.objects):                       # arms, legs and belt are out of the picture
            if max((o.matrix_world @ sv.V(c)).z for c in o.bound_box) < LOW:
                bpy.data.objects.remove(o)
        sv.studio((size, size), 64)
        s = bpy.context.scene
        s.render.film_transparent, s.render.image_settings.color_mode = True, 'RGBA'
        s.world.node_tree.nodes['Background'].inputs[1].default_value = 2.2
        bpy.data.objects.remove(next(o for o in bpy.data.objects if o.name.startswith('Plane')))
        file = os.path.join(out, name + '.png')
        sv.shoot(file, TURN, (.10, 0, -.29), 16, 153, .5)
        img = bpy.data.images.load(file)
        a = np.array(img.pixels[:], np.float32).reshape(size, size, 4)
        x, y = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size)     # chest and shoulders fade out instead of ending in a cut
        a[..., 3] *= np.clip(y / .12, 0, 1) * np.clip(np.minimum(x, 1 - x) / .14, 0, 1)
        img.pixels.foreach_set(a.ravel())
        img.save()
        print(name, 'done', flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 768, *sys.argv[2:])

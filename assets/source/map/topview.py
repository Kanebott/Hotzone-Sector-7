"""Pictures for the minimap: one block straight from above, north (-Z in the game) up.
blender -b --factory-startup --python topview.py -- <module> <Id> <folder> [cut]
Without a cut the camera sees the roofs. A cut is a height: everything above it is left out, for the levels below ground.
SIDE is the width of the picture in studs, the middle is the middle of the block (config: src/shared/Config/MapPictures.luau)."""
import importlib
import math
import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import look_block
import scene

SIDE, PIXELS = 1550, 1024                                    # the fence is at 560, the minimap sees 214 studs further


def gray(path):
    """the same picture in grey, <name>_Gray.png"""
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], np.float32).reshape(-1, 4)
    a[:, :3] = (a[:, :3] @ np.array([.299, .587, .114], np.float32) * .75 + 4 / 255)[:, None]
    im.pixels[:] = a.ravel()
    im.filepath_raw = path[:-4] + '_Gray.png'
    im.save()


def main(mod, bid, folder, *cuts):
    look_block.load(importlib.import_module(mod))
    s = bpy.context.scene
    scene.light(sun=(40, 0, -52), haze=0)
    for o in [o for o in s.collection.objects if o.name.startswith('Haze')]:
        bpy.data.objects.remove(o)
    c = bpy.data.cameras.new('Top')
    o = bpy.data.objects.new('Top', c)
    s.collection.objects.link(o)
    c.type, c.ortho_scale, c.clip_end, o.location = 'ORTHO', SIDE, 1000, (0, 0, 400)
    s.camera = o
    s.render.resolution_x = s.render.resolution_y = PIXELS
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    sky = s.world.node_tree.nodes['Background'].inputs[1]
    sun = bpy.data.objects['Sun'].data
    sun.color = (1., .90, .78)
    for cut in (None, *map(float, cuts)):
        c.clip_start = .2 if cut is None else 400 - cut
        sky.default_value, sun.energy = (1.2, 4.2) if cut is None else (2.2, 0.)
        s.render.film_transparent = cut is not None         # only the tunnels, the game shows the streets dimmed behind them
        s.render.image_settings.color_mode = 'RGB' if cut is None else 'RGBA'
        s.view_settings.exposure = .5
        s.render.filepath = os.path.join(folder, 'HZ_Map_%s%s.png' % (bid, '' if cut is None else '_Under'))
        bpy.ops.render.render(write_still=True)
        gray(s.render.filepath)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

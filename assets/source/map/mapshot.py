"""Pictures for the full map: a block seen at an angle from the south, grey, as in the menu design.
blender -b --factory-startup --python mapshot.py -- <module> <Id> <folder>
Writes HZ_Full_<Id>.jpg, 1024 x 576. The camera must match Camera in src/shared/Config/MapPictures.luau: the game puts
its markers on the picture with those numbers. Render a block again when its buildings or streets move."""
import importlib
import math
import os
import random
import sys
import tempfile
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import look_block
import scene

TILT, DISTANCE, TARGET, LENS = 34, 2380, (0, -60, 0), 58     # TARGET in Blender's axes: (x, -z, y) of the game
SIZE, OUT = (1672, 941), (1024, 576)                         # rendered size, size of the upload


def grey(path, to):
    """greyscale with more contrast and darker corners, then made smaller"""
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, 'f4')
    im.pixels.foreach_get(a)
    g = a.reshape(h, w, 4)[..., :3] @ np.array([.299, .587, .114], 'f4')
    lo, hi = np.percentile(g, (1, 99.3))
    g = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.15
    yy, xx = np.mgrid[0:h, 0:w]
    g *= 1 - .5 * np.clip(((xx - w / 2) / (w * .6)) ** 2 + ((yy - h / 2) / (h * .66)) ** 2 - .25, 0, 1)
    g = (g * 190 + 8) / 255
    done = bpy.data.images.new('grey', w, h)
    done.pixels.foreach_set(np.dstack([g, g, g, np.ones_like(g)]).astype('f4').ravel())
    done.scale(*OUT)
    done.filepath_raw, done.file_format = to, 'JPEG'
    done.save(quality=90)


def main(mod, bid, folder):
    B = look_block.load(importlib.import_module(mod))
    s = bpy.context.scene
    scene.light(sun=(48, 0, -52), haze=0)
    trees = sorted({q[0] for q in B['puts'] if any(k in q[0] for k in ('Tree', 'Pine', 'Birch', 'Spruce'))})
    rn = random.Random(7)
    for _ in range(3200 if trees else 0):                    # thicker woods outside the fence, for the picture only
        x, y = rn.uniform(-1300, 1300), rn.uniform(-1000, 1300)
        if max(abs(x), abs(y)) > 600:
            scene.put(rn.choice(trees), x, y, 0, rn.uniform(0, 360), rn.uniform(.8, 1.3))
    c = bpy.data.cameras.new('Map')
    o = bpy.data.objects.new('Map', c)
    s.collection.objects.link(o)
    t = math.radians(TILT)
    o.location = Vector(TARGET) + Vector((0, -math.sin(t), math.cos(t))) * DISTANCE
    o.rotation_euler = (t, 0, 0)
    c.lens, c.sensor_width, c.clip_end = LENS, 36, 8000
    s.camera = o
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *SIZE, 100
    s.render.engine = 'CYCLES'
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 24, True, 3
    s.view_settings.exposure = .5
    s.render.image_settings.file_format = 'PNG'
    with tempfile.TemporaryDirectory() as tmp:
        s.render.filepath = os.path.join(tmp, 'raw.png')
        bpy.ops.render.render(write_still=True)
        grey(s.render.filepath, os.path.join(os.path.abspath(folder), 'HZ_Full_%s.jpg' % bid))


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

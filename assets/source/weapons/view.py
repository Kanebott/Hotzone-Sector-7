"""blender -b --factory-startup --python view.py -- out/dir Gun:hip Gun:aim Gun:sprint : what the player sees.
Uses the numbers of src/client/Controllers/Viewmodel.luau, so the renders show the view the game sets up."""
import math
import os
import re
import sys
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Matrix, Vector
import guns
import kit
from make import MAKE, OUT

K = 3.57 / 1000
GAME = Matrix(((0, -1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(K, 4)   # weapon millimetres to studs
SRC = open(os.path.join(HERE, '..', '..', '..', 'src', 'client', 'Controllers', 'Viewmodel.luau'), encoding='utf8').read()


def pose(x, y, z, pitch, yaw, roll):
    a, b, c = (math.radians(v) for v in (pitch, yaw, roll))
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(b, 4, 'Y') @ Matrix.Rotation(c, 4, 'Z')


def table(name):
    t = SRC[SRC.index('local %s:' % name):]
    t = t[:t.index('\n}')] if t[:t.index('\n')].endswith('{') else t[:t.index('\n')]
    return {k: pose(*map(float, v.split(','))) for k, v in re.findall(r'(\w+) = pose\(([^)]*)\)', t)}


HIP, SPRINT = table('HIP'), table('SPRINT')
EYE = {k: float(v) for k, v in re.findall(r'(\w+) = ([\d.]+)', re.search(r'EYE_TO_GRIP.*?\} = \{(.*?)\}', open(os.path.join(HERE, '..', '..', '..', 'src', 'shared', 'Logic', 'Aim.luau'), encoding='utf8').read()).group(1))}


def look_at(a, b):
    z = (a - b).normalized()
    x = Vector((0, 1, 0)).cross(z).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = a
    return m


def main(out, *shots):
    for shot in shots:
        gun, what = shot.split(':')
        bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (OUT, gun))
        for o in list(bpy.data.objects):
            if o.type != 'MESH':
                bpy.data.objects.remove(o)
        a = points(gun)
        kind = 'Fist' if a['grip'] == 'fist' else 'Long' if a['left'] and a['left'][3] == 'Support' else 'Short'
        need = {'pistol': 'Pistol', 'stock': 'Stock', 'fist': 'Fist'}[a['grip']], a['left'] and a['left'][3]
        with bpy.data.libraries.load(OUT + '/Hands.blend') as (src, dst):
            dst.objects = [n for n in src.objects if n.split('_')[1] in need]
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
            if a['left'] and o.name.split('_')[1] == a['left'][3]:
                o.location = a['left'][:3]
        G, fov = HIP[kind], 70
        if what == 'aim':
            G = Matrix.Translation((0, 0, (GAME @ Vector(a['sight'])).z - EYE[kind])) @ look_at(GAME @ Vector(a['sight']), GAME @ Vector(a['front'])).inverted()
            fov = 52 if kind == 'Long' else 58
        elif what == 'sprint':
            G, fov = G @ SPRINT[kind], 77
        elif what in ('raise', 'strike'):                    # the two ends of swing()
            blow = pose(*map(float, re.search(r'local RAISED, STRUCK = pose\(([^)]*)\), pose\(([^)]*)\)', SRC).group(1 if what == 'raise' else 2).split(',')))
            G = Matrix.Translation(G.translation + blow.translation) @ blow.to_3x3().to_4x4() @ G.to_3x3().to_4x4()
        kit.studio(power=.55)
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
        bpy.context.scene.collection.objects.link(cam)
        view = GAME.inverted() @ G.inverted()
        rot = view.to_quaternion().to_matrix().to_4x4()
        s = bpy.context.scene
        cam.matrix_world = Matrix.Translation(view.translation) @ rot
        cam.data.sensor_fit, cam.data.angle, cam.data.clip_start, cam.data.clip_end = 'VERTICAL', math.radians(fov), 5, 1e6
        s.camera = cam
        kit.gpu()
        s.render.resolution_x, s.render.resolution_y = 1280, 720
        s.cycles.samples, s.cycles.use_denoising = 48, True
        s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
        s.render.film_transparent = True
        s.render.image_settings.file_format = 'PNG'
        s.render.image_settings.color_mode = 'RGBA'
        s.render.filepath = '%s/V_%s_%s.png' % (out, gun, what)
        bpy.ops.render.render(write_still=True)


def points(gun):
    """The points of a gun; building it leaves its raw parts behind, which are removed again."""
    before = set(bpy.data.objects)
    a = getattr(guns, MAKE[gun])().at
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o)
    return a


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)

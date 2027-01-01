"""python thumbs.py <folder> guns|parts [name,name] : small pictures on a clear background for the menus"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import close, parts, bench

argv = sys.argv[sys.argv.index('--'):] if '--' in sys.argv else sys.argv
out, what = os.path.abspath(argv[1]), argv[2]
GUNS = 'AssaultRifle Carbine BoltRifle LightMachineGun Shotgun DoubleBarrel MachinePistol ServicePistol Revolver MarksmanRifle SniperRifle HeavySniper'.split()
for n in (argv[3].split(',') if len(argv) > 3 else GUNS if what == 'guns' else list(parts.ALL)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    close.STOCK.clear()
    s = bpy.context.scene
    s.world = bpy.data.worlds.new('w')
    s.world.color = (.05, .05, .05)
    e = close.gun(n, close.FLIP) if what == 'guns' else close.made(parts.ALL[n][0](), close.FLIP)
    bpy.context.view_layer.update()
    P = [o.matrix_world @ v.co for o in e.children for v in o.data.vertices]
    lo, hi = Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))
    c, L = (lo + hi) / 2, (hi - lo).length
    d = Vector((0, -1, .12)) if what == 'guns' else Vector((-.55, -1, .42))
    for at, z, pw, col in (((-1, -2, 2), 1.2, 60, (1, .93, .82)), ((2, -1.2, .4), .8, 22, (.7, .84, 1)), ((.6, 2, 1.6), 1., 45, (1, .8, .6))):
        close.area(c + Vector(at) * L, c, z * L, pw * L * L, col)
    close.cpu(20)
    s.render.film_transparent = True
    w, h = (1024, 340) if what == 'guns' else (256, 256)
    close.cam(c + d.normalized() * L * 4, c, 50, (w, h), .5)
    cam = s.camera
    cam.data.type = 'ORTHO'
    q = cam.rotation_euler.to_matrix()
    u, v = q.col[0], q.col[1]
    W_, H_ = [max(p.dot(a) for p in P) - min(p.dot(a) for p in P) for a in (u, v)]
    for a in (u, v):
        m = (max(p.dot(a) for p in P) + min(p.dot(a) for p in P)) / 2
        cam.location += a * (m - Vector(cam.location).dot(a))
    cam.data.ortho_scale = 1.08 * max(W_, H_ * w / h)
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    s.render.filepath = '%s/%s.png' % (out, n)
    bpy.ops.render.render(write_still=True)

"""python close.py <out.jpg> <gun> [part,part] [w] [h] [samples]: the workbench as the player sees it. Scene in millimetres, the bay's pieces scaled up."""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
from mathutils import Matrix, Vector
import bench, parts, kit

K = 1000 / 3.57                      # studs to millimetres
WB = os.path.join(H, '..', 'weapons', 'baked')
PIC = os.path.join(H, '..', '..', '..', 'UPLOAD TO ROBLOX', 'Weapon pictures')


STOCK = {}


def cpu(s=48):
    c = bpy.context.scene
    c.render.engine, c.cycles.device, c.cycles.samples, c.cycles.use_denoising, c.cycles.use_adaptive_sampling = 'CYCLES', 'CPU', s, True, True
    c.cycles.max_bounces, c.cycles.sample_clamp_indirect = 5, 6
    c.view_settings.view_transform, c.view_settings.look = 'AgX', 'AgX - Medium High Contrast'


def group(name, objs, M=Matrix()):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.matrix_world = M
    return e


def gun(name, M=Matrix(), skip=()):
    L = STOCK.get(name)
    if not L or any(o.name not in bpy.data.objects for o in L):
        with bpy.data.libraries.load(os.path.join(WB, name + '.blend')) as (s, d):
            d.objects = [o for o in s.objects if o.startswith(name + '_')]
        for i in bpy.data.images:
            f = os.path.join(PIC, os.path.basename(i.filepath))
            if i.filepath and os.path.isfile(f):
                i.filepath = f
        L = STOCK[name] = [o for o in d.objects if o and o.type == 'MESH']
    out = [o.copy() for o in L if o.name.split('.')[0].split('_')[1] not in skip]
    for o in out:
        bpy.context.scene.collection.objects.link(o)
    return group(name, out, M)


def made(k, M=Matrix()):
    return group(k.name, list(k.finish().values()), M)


def mount(name, m):
    q = parts.MOUNT[name].get(m) or parts.MOUNT[name][parts.ALL[m][1]]
    x, y, z, k, roll = (*q, *(1, 0)[len(q) - 3:])
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Scale(k, 4)


def fitted(name, mods, M):
    """a gun with its attachments"""
    longer = [m for m in mods if parts.ALL[m][1] == 'Magazine']
    own = longer and isinstance(parts.MOUNT[name]['Magazine'], list)
    gun(name, M, ('Magazine',) if longer and not own else ())
    if own:
        gun(name, M @ Matrix.Translation(parts.MOUNT[name]['Magazine']), ('Body', 'Bolt'))
    for m in mods:
        if m not in longer or not own:
            made(parts.ALL[m][0](), M @ mount(name, m))


def rack(M):
    """the guns and tools on the punched wall; M = the bench frame"""
    G = [(100, 545, 'Carbine'), (-790, 600, 'MachinePistol'), (130, 960, 'Shotgun'), (-1000, 1000, 'LightMachineGun'), (100, 1270, 'BoltRifle'), (-1000, 1330, 'AssaultRifle'), (100, 1560, 'DoubleBarrel'), (-1000, 1600, 'Carbine'),
         (-1750, 640, 'Revolver'), (-2250, 640, 'ServicePistol'), (1250, 1330, 'BoltRifle'), (1250, 1600, 'AssaultRifle')]
    for s, L in ((-2250, ('Shotgun', 'BoltRifle', 'DoubleBarrel')), (2450, ('AssaultRifle', 'Carbine', 'LightMachineGun', 'Shotgun')), (-3400, ('BoltRifle', 'Shotgun', 'Carbine'))):
        G += [(s, 1000 + 290 * i, n) for i, n in enumerate(L)]
    for x, z, n in G:
        W = M @ Matrix.Translation((x, 1010, z)) @ FLIP
        gun(n, W)
    k = kit.Kit('Hooks')
    for x, z, n in G:
        for q in ((-120, 60) if n in ('Revolver', 'ServicePistol') else (-330, 110)):
            k.wire([(x + q, 1048, z + 2), (x + q, 985, z + 2), (x + q, 978, z + 14)], 4, 'red', n=8)
    made(k, M)
    made(bench.tools(), M @ Matrix.Translation((760, 1040, 1000)))


def area(at, to, size, power, col):
    L = bpy.data.lights.new('A', 'AREA')
    L.size, L.energy, L.color = size, power, col
    o = bpy.data.objects.new('A', L)
    o.location, o.rotation_euler = at, (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


FLIP = Matrix.Rotation(math.pi, 4, 'Z')
GUN = Matrix.Translation((-20, 390, 257)) @ FLIP          # the gun in the stand; muzzle to the left


def scene_(name, mods, dress=True):
    import scene, bay
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .17, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .18
    p = bay.wall()
    scene.show(p)
    e = scene.put(p.name, 0, 1050, -950, 0, K)
    made(bench.bench()), made(bench.stand(), GUN)
    if name != 'none':
        fitted(name, mods, GUN)
    made(bench.case(), Matrix.Translation((720, 400, 7)) @ Matrix.Rotation(math.radians(-9), 4, 'Z'))
    made(bench.clutter()), made(bench.lamp(), Matrix.Translation((-960, 900, 0)) @ Matrix.Rotation(math.radians(-25), 4, 'Z'))
    rack(Matrix())
    area((900, -500, 1500), (0, 400, 150), 200, 5.5e7, (1., .68, .38))          # warm lamp from the right
    area((-1300, -300, 1100), (-100, 500, 200), 700, 1.1e7, (.45, .68, 1.))     # cold hall light from the left
    area((-300, 500, 1700), (0, 900, 500), 400, 1.5e7, (.62, .80, 1.))          # wash over the board
    area((-880, 640, 560), (-700, 420, 0), 90, 5e6, (1., .60, .28))             # the desk lamp


def cam(eye, to, lens, size, ex=0., shift=0.):
    s = bpy.context.scene
    c = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    s.collection.objects.link(c)
    c.location, c.rotation_euler = eye, (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    c.data.shift_x = shift
    c.data.lens, c.data.clip_start, c.data.clip_end = lens, 5, 1e6
    s.camera, s.render.resolution_x, s.render.resolution_y, s.view_settings.exposure = c, *size, ex
    s.render.image_settings.file_format, s.render.image_settings.quality = 'JPEG', 93


if __name__ == '__main__':
    a = sys.argv[1:] + [''] * 6
    scene_(a[1], [m for m in a[2].split(',') if m])
    cpu(int(a[5] or 24))
    cam((-60, -960, 660), (-60, 420, 262), 32, (int(a[3] or 836), int(a[4] or 470)), ex=.3, shift=-.20)
    bpy.context.scene.render.filepath = os.path.abspath(a[0])
    bpy.ops.render.render(write_still=True)

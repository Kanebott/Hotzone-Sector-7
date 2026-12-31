"""python cosmetics.py <folder> <StarterCharacter.rbxm> [Outfit,Outfit]: the shop outfits of src/shared/Models/Cosmetics.luau on the baked figure, front and back"""
import json, math, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(H, '..', '..', '..'))
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
tmp = os.path.join(tempfile.mkdtemp(), 'outfits.json')
subprocess.run(['lune', 'run', os.path.join(H, 'cosmetics.luau'), os.path.join(ROOT, 'src/shared/Models/Cosmetics.luau'), '-', sys.argv[2], tmp], check=True)
sets = json.load(open(tmp))
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'Outfit.blend'))
K, SOLE = 5.0 / 11.45, -10.75                                 # as in export.py
A = Matrix(((-K, 0, 0, 0), (0, 0, K, -SOLE * K), (0, K, 0, 0), (0, 0, 0, 1)))      # figure to character
UP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))             # the game's y is up
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
mid, C = {}, bpy.context.scene.collection
for n, o in O.items():
    co = np.array([A @ w.co for w in o.data.vertices])
    mid[n] = (co.min(0) + co.max(0)) / 2
    o.matrix_world = UP @ A
    o.hide_render = n.startswith('Face') and n != 'FaceRag'


def shape(kind):
    if kind == 'Ball':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, segments=20, ring_count=12)
    elif kind == 'Cylinder':
        bpy.ops.mesh.primitive_cylinder_add(radius=.5, depth=1, vertices=28, rotation=(0, math.pi / 2, 0))
        bpy.ops.object.transform_apply(rotation=True)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1)
    m = bpy.context.object.data
    bpy.data.objects.remove(bpy.context.object)
    return m


SHAPE = {k: shape(k) for k in ('Block', 'Ball', 'Cylinder')}


def colour(p):
    key = str((p['color'], p['material']))
    m = bpy.data.materials.get(key)
    if not m:
        m = bpy.data.materials.new(key)
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        c = (*(v ** 2.2 for v in p['color']), 1)
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = c, .35 if p['material'] == 'Metal' else .8
        if p['material'] == 'Neon':
            b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = c, 2
    return m


s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 24, True, 3
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 420, 640, 100
s.view_settings.view_transform = 'AgX'
w = s.world or bpy.data.worlds.new('W')
s.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .37, .40, 1)
for at, e in (((-5, -7, 7), 600), ((6, 6, 7), 500), ((6, -5, 3), 200)):
    d = bpy.data.lights.new('L', 'AREA')
    d.energy, d.size = e, 3
    o = bpy.data.objects.new('L', d)
    o.location, o.rotation_euler = at, (V((0, 0, 2.5)) - V(at)).to_track_quat('-Z', 'Y').to_euler()
    C.objects.link(o)
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C'))
C.objects.link(cam)
cam.data.lens, s.camera = 60, cam
s.render.image_settings.file_format = 'JPEG'
for key in sys.argv[3].split(',') if len(sys.argv) > 3 else sorted(sets):
    made = []
    for p in sets[key]:
        o = bpy.data.objects.new('P', SHAPE[p['shape']].copy())
        o.data.materials.append(colour(p))
        a = p['at']
        m = Matrix(((*a[3:6], a[0]), (*a[6:9], a[1]), (*a[9:12], a[2]), (0, 0, 0, 1)))
        o.matrix_world = UP @ Matrix.Translation(V(mid[p['limb']])) @ m @ Matrix.Diagonal((*p['size'], 1))
        C.objects.link(o), made.append(o)
    for i, a in enumerate((-28, 150)):
        a = math.radians(a)
        cam.location = (11 * math.sin(a), 0 + 11 * math.cos(a), 3.6)        # the character looks to the game's -Z, which is +y here
        cam.rotation_euler = (V((0, 0, 2.55)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        s.render.filepath = os.path.join(sys.argv[1], '%s_%d.jpg' % (key, i))
        bpy.ops.render.render(write_still=True)
    for o in made:
        bpy.data.objects.remove(o)

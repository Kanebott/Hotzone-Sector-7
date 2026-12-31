"""python dead.py <out.png> [samples] [width]: the dead poses of src/shared/Models/DeadBody.luau on the baked outfit. Needs lune 0.11 on the PATH; older ones do not know a part again when they meet it twice, and the joints stay straight."""
import json, math, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(H, '..', '..', '..'))
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
out, samples, width = sys.argv[1], int((sys.argv + [48])[2]) if len(sys.argv) > 2 else 48, int(sys.argv[3]) if len(sys.argv) > 3 else 1920
tmp = os.path.join(tempfile.mkdtemp(), 'poses.json')
subprocess.run(['lune', 'run', os.path.join(ROOT, 'tools/dead_poses.luau'), os.path.join(ROOT, 'src/shared/Models/DeadBody.luau'), os.path.join(ROOT, 'assets/character/StarterCharacter.rbxm'), tmp], check=True)
poses = json.load(open(tmp))
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'Outfit.blend'))
for i in bpy.data.images:
    f = os.path.join(ROOT, 'UPLOAD TO ROBLOX', 'Operator pictures', i.name)
    if os.path.exists(f):
        i.filepath = f
        i.reload()
K, SOLE = 5.0 / 11.45, -10.75                                 # as in export.py
A = Matrix(((-K, 0, 0, 0), (0, 0, K, -SOLE * K), (0, K, 0, 0), (0, 0, 0, 1)))      # figure to character
UP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))             # the game's y is up
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    o.hide_render = True
SPOTS = ((-5.3, .6, 25), (-.3, -.2, -20), (5.3, .3, 15))
for pose, (x, y, turn) in zip(poses, SPOTS):
    for name, m in pose.items():
        src = bpy.data.objects[name]
        co = np.array([A @ w.co for w in src.data.vertices])
        c = (co.min(0) + co.max(0)) / 2
        o = src.copy()
        o.hide_render = False
        bpy.context.scene.collection.objects.link(o)
        at = Matrix(((*m[3:6], m[0]), (*m[6:9], m[1]), (*m[9:12], m[2]), (0, 0, 0, 1)))
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ UP @ at @ Matrix.Translation(-V(c)) @ A
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = samples, True, 4
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = width, width // 2, 100
s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('W')
s.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .17, .18, 1)
m = bpy.data.materials.new('street')
m.use_nodes = True
n, l = m.node_tree.nodes, m.node_tree.links
b = n['Principled BSDF']
noise = n.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = .9, 12
ramp = n.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.05, .05, .045, 1), (.15, .145, .13, 1)
l.new(noise.outputs['Fac'], ramp.inputs[0]), l.new(ramp.outputs[0], b.inputs['Base Color'])
bump = n.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = .4
l.new(noise.outputs['Fac'], bump.inputs['Height']), l.new(bump.outputs[0], b.inputs['Normal'])
b.inputs['Roughness'].default_value = .85
bpy.ops.mesh.primitive_plane_add(size=200)
bpy.context.object.data.materials.append(m)
for at, e, col, size in (((-7, -6, 7), 900, (1, .82, .62), 3), ((8, 5, 8), 700, (.6, .78, 1), 5), ((0, 9, 4), 350, (1, .5, .25), 4)):
    d = bpy.data.lights.new('L', 'AREA')
    d.energy, d.color, d.size = e, col, size
    o = bpy.data.objects.new('L', d)
    o.location = at
    o.rotation_euler = (-V(at)).to_track_quat('-Z', 'Y').to_euler()
    s.collection.objects.link(o)
c = bpy.data.objects.new('C', bpy.data.cameras.new('C'))
s.collection.objects.link(c)
c.data.lens, c.location = 38, (0, -11.5, 11)
c.rotation_euler = (V((0, .1, .3)) - c.location).to_track_quat('-Z', 'Y').to_euler()
s.camera, s.render.filepath = c, os.path.abspath(out)
s.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)

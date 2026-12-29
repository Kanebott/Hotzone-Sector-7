"""A dim studio for looking at creatures: cold rim light, warm key, wet floor, haze."""
import bpy
import numpy as np
from mathutils import Vector


def build():
    sc = bpy.context.scene
    if bpy.data.objects.get('Key'):
        return sc
    sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.022, .026, .032, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    def lamp(n, at, to, size, power, col):
        l = bpy.data.lights.new(n, 'AREA')
        l.size, l.energy, l.color = size, power, col
        o = bpy.data.objects.new(n, l)
        o.location = at
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    lamp('Key', (-6, 8, 9), (0, 0, 2.5), 2.5, 1150, (1, .86, .68))
    lamp('Rim', (7, -7, 8), (0, 0, 3), 3, 2200, (.55, .72, 1))
    lamp('Rim2', (-8, -6, 4), (0, 0, 2.5), 2, 700, (.6, .8, .75))
    lamp('Fill', (6, 9, 2), (0, 0, 2), 5, 90, (.7, .75, .8))
    me = bpy.data.meshes.new('Floor')
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    f = bpy.data.objects.new('Floor', me)
    sc.collection.objects.link(f)
    m = bpy.data.materials.new('Floor')
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    n, r = t.new('ShaderNodeTexNoise'), t.new('ShaderNodeValToRGB')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 1.2, 8
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.012, .012, .012, 1), (.06, .055, .05, 1)
    c = t.new('ShaderNodeTexCoord')
    L.new(c.outputs['Object'], n.inputs['Vector'])
    L.new(n.outputs['Fac'], r.inputs['Fac'])
    L.new(r.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .45
    me.materials.append(m)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc


def shot(path, view, px=900, samples=96):
    eye, to, lens = view[:3]
    sc = build()
    sc.cycles.samples = samples
    cam = sc.camera
    cam.location = eye
    cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = px, int(px * (view[3] if len(view) > 3 else 1.15))
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

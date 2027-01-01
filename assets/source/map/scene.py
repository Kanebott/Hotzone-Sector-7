"""Blender side: pictures to materials, pieces to collections, cameras and light. Only for building and looking; the game gets the data from export.py."""
import math
import os
import bpy
import numpy as np
from mb import TINT
from tex import OUT

ALPHA = {'Leaf': 'clip', 'Decal': 'blend', 'Puddle': 'blend', 'Glass': 'blend', 'Paint': 'blend'}


def material(key):
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    pic, _, tint = key.partition(':')
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')

    def img(kind, data):
        f = os.path.join(OUT, 'HZ_%s_%s.png' % (pic, kind))
        if not os.path.exists(f):
            return None
        n = t.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(f, check_existing=True)
        n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        n.image.alpha_mode = 'CHANNEL_PACKED'
        return n
    if pic == 'Glow':                                        # lit lamp, Neon in the game
        b.inputs['Emission Color'].default_value = (1, .62, .26, 1)
        b.inputs['Emission Strength'].default_value = 9
        return m
    c = img('C', False)
    if not c:                                                # the picture is not on this computer
        b.inputs['Base Color'].default_value = (.05, .05, .05, 1)
        return m
    if tint:
        x = t.new('ShaderNodeMix')
        x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'
        x.inputs[0].default_value = 1
        x.inputs[7].default_value = tuple(v ** 2.2 for v in TINT[tint]) + (1,)
        L.new(c.outputs['Color'], x.inputs[6])
        L.new(x.outputs[2], b.inputs['Base Color'])
    else:
        L.new(c.outputs['Color'], b.inputs['Base Color'])
    n, r = img('N', True), img('R', True)
    if n:
        k = t.new('ShaderNodeNormalMap')
        L.new(n.outputs['Color'], k.inputs['Color'])
        L.new(k.outputs['Normal'], b.inputs['Normal'])
    if r:
        L.new(r.outputs['Color'], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = .85
    if pic in ALPHA:
        L.new(c.outputs['Alpha'], b.inputs['Alpha'])
        m.surface_render_method = 'DITHERED'
    m.use_backface_culling = True
    return m


def clear(*names):
    for n in names:
        c = bpy.data.collections.get(n)
        if c:
            for o in list(c.objects):
                bpy.data.objects.remove(o)
            bpy.data.collections.remove(c)


def show(piece):
    """piece -> collection (kept out of the view layer, used through instances)"""
    lib = bpy.data.collections.get('Library') or bpy.data.collections.new('Library')
    clear(piece.name)
    col = bpy.data.collections.new(piece.name)
    lib.children.link(col)
    for key, a in piece.arrays().items():
        q = a['idx']                                         # a triangle that uses a point twice makes normals_split_custom_set crash Blender
        assert np.isfinite(a['pos']).all() and np.isfinite(a['nrm']).all() and not ((q[:, 0] == q[:, 1]) | (q[:, 1] == q[:, 2]) | (q[:, 0] == q[:, 2])).any(), (piece.name, key)
        me = bpy.data.meshes.new(piece.name + '|' + key)
        me.from_pydata(a['pos'].tolist(), [], a['idx'].tolist())
        me.uv_layers.new(name='UV')
        li = np.empty(len(me.loops), 'i4')
        me.loops.foreach_get('vertex_index', li)
        me.uv_layers[0].data.foreach_set('uv', a['uv'][li].ravel())
        me.normals_split_custom_set(a['nrm'][li].tolist())
        me.materials.append(material(key))
        col.objects.link(bpy.data.objects.new(me.name, me))
    return col


def put(name, x=0, y=0, z=0, rot=0, k=1., into=None):
    o = bpy.data.objects.new(name, None)
    o.instance_type, o.instance_collection = 'COLLECTION', bpy.data.collections[name]
    o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, math.radians(rot)), (k, k, k)
    o.empty_display_size = .1
    (into or bpy.context.scene.collection).objects.link(o)
    return o


def light(sun=(62, 0, -52), haze=.0011):
    """golden hour: low warm sun, cool sky, haze"""
    s = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA') or o.name in ('Cube', 'Haze')]:
        bpy.data.objects.remove(o)
    L = bpy.data.lights.new('Sun', 'SUN')
    L.energy, L.color, L.angle = 5.2, (1., .72, .44), .012
    o = bpy.data.objects.new('Sun', L)
    o.rotation_euler = [math.radians(v) for v in sun]
    s.collection.objects.link(o)
    w = s.world or bpy.data.worlds.new('World')
    s.world = w
    w.use_nodes = True
    t, K = w.node_tree.nodes, w.node_tree.links
    t.clear()
    out, bg = t.new('ShaderNodeOutputWorld'), t.new('ShaderNodeBackground')
    co, sep, ramp = t.new('ShaderNodeTexCoord'), t.new('ShaderNodeSeparateXYZ'), t.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .0, (.42, .30, .22, 1)
    e[1].position, e[1].color = 1., (.16, .27, .42, 1)
    for p, c in ((.05, (1., .60, .30, 1)), (.22, (.72, .58, .50, 1)), (.45, (.34, .43, .53, 1))):
        n = e.new(p)
        n.color = c
    K.new(co.outputs['Generated'], sep.inputs[0]), K.new(sep.outputs['Z'], ramp.inputs[0]), K.new(ramp.outputs[0], bg.inputs[0]), K.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = .85
    if haze:
        v = t.new('ShaderNodeVolumeScatter')
        v.inputs['Color'].default_value = (1, .86, .70, 1)
        v.inputs['Density'].default_value = haze
        v.inputs['Anisotropy'].default_value = .55
        me = bpy.data.meshes.new('Haze')
        q = 900
        me.from_pydata([(x, y, z) for x in (-q, q) for y in (-q, q) for z in (-30, 160)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        m = bpy.data.materials.get('Haze') or bpy.data.materials.new('Haze')
        m.use_nodes = True
        m.node_tree.nodes.clear()
        mo = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        ms = m.node_tree.nodes.new('ShaderNodeVolumeScatter')
        for k in ('Color', 'Density', 'Anisotropy'):
            ms.inputs[k].default_value = v.inputs[k].default_value
        m.node_tree.links.new(ms.outputs[0], mo.inputs['Volume'])
        t.remove(v)
        me.materials.append(m)
        s.collection.objects.link(bpy.data.objects.new('Haze', me))
    s.render.engine = 'BLENDER_EEVEE'
    ee = s.eevee
    for k, val in dict(taa_render_samples=48, use_raytracing=True, use_shadows=True, volumetric_end=1800, volumetric_tile_size='8', shadow_ray_count=1).items():
        if hasattr(ee, k):
            try:
                setattr(ee, k, val)
            except Exception:
                pass
    s.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try:
            s.view_settings.look = look
            break
        except TypeError:
            pass


def shot(path, eye, to, lens=28, size=(1280, 720), exposure=0.):
    from mathutils import Vector
    s = bpy.context.scene
    c = bpy.data.cameras.get('Shot') or bpy.data.cameras.new('Shot')
    o = bpy.data.objects.get('Shot') or bpy.data.objects.new('Shot', c)
    if o.name not in s.collection.objects:
        s.collection.objects.link(o)
    c.lens, c.clip_end, c.clip_start = lens, 6000, .2
    o.location = eye
    o.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    s.camera = o
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *size, 100
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG' if path.endswith('png') else 'JPEG'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path

"""blender -b --factory-startup --python more.py : menu pictures of the second set of guns and attachments, in an atlas of their own
(UPLOAD TO ROBLOX/Menu pictures/HZ_Menu_More.png), so the three older atlases need no new upload. Writes their lines in Config/IconRects.luau."""
import json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.setdefault('HZ_OUT', tempfile.mkdtemp())
import bpy
import numpy as np
from mathutils import Matrix
import render as R
GUNS = 'Submachine Whisper MarksmanRifle DrumShotgun HeavySniper'.split()
PARTS = 'HoloSight Choke Bipod DrumMagazine CheekRest'.split()
VIEW = dict(HoloSight=(-120, 18), Choke=(-55, 14), Bipod=(-50, 12), DrumMagazine=(-60, 12), CheekRest=(-60, 24))


def load(glb, prefix, pictures, meshes):
    bpy.ops.import_scene.gltf(filepath=f'{R.REPO}/Models/{glb}.glb')
    keep = [o for o in bpy.data.objects if o.name.startswith(prefix)]
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o)
    assert keep, prefix
    m = bpy.data.materials.new('w')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for ch, to in (('C', 'Base Color'), ('R', 'Roughness'), ('M', 'Metallic'), ('N', None)):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(f'{R.REPO}/{pictures}_{ch}.jpg')
        if ch != 'C':
            t.image.colorspace_settings.name = 'Non-Color'
        if to:
            nt.links.new(t.outputs[0], b.inputs[to])
        else:
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(t.outputs[0], nm.inputs['Color'])
            nt.links.new(nm.outputs[0], b.inputs['Normal'])
    at = json.load(open(os.path.join(R.ROOT, 'assets', 'source', meshes, 'meshes.json')))
    for o in keep:
        o.data.materials.clear()
        o.data.materials.append(m)
        c = at[o.name]['c']
        o.matrix_world = Matrix.Translation((c[0], -c[2], c[1]))
    bpy.context.view_layer.update()


def pixels(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a[::-1]


atlas, rects = np.zeros((1024, 1024, 4), np.float32), {}
JOBS = [(n, 508, 166, i % 2 * 512 + 2, i // 2 * 170 + 2) for i, n in enumerate(GUNS)] + [(n, 124, 124, i * 128 + 2, 514) for i, n in enumerate(PARTS)]
for name, w, h, x, y in JOBS:
    R.reset()
    if name in GUNS:
        load('HZ_Weapons2', f'HZ_{name}_', f'Weapon pictures/HZ_{name}', 'weapons')
        az, el = -90, 0
    else:
        load('HZ_Arsenal2', f'HZ_Arsenal_{name}', 'Arsenal pictures/HZ_Attachments2', 'arsenal')
        az, el = VIEW[name]
    R.shoot(name, w * 2, h * 2, az=az, el=el, margin=.03, samples=32)
    a = pixels(f'{OUT}/{name}.png')
    c = a.copy()
    c[..., :3] *= c[..., 3:]                                 # mix with their cover, or the rim goes dark
    c = c.reshape(h, 2, w, 2, 4).mean((1, 3))
    c[..., :3] /= np.maximum(c[..., 3:], 1e-4)
    atlas[y:y + h, x:x + w] = c
    ys, xs = np.nonzero(c[..., 3] > .02)
    rects[name] = (x + int(xs.min()), y + int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
im = bpy.data.images.new('atlas', 1024, 1024, alpha=True)
im.colorspace_settings.name = 'Non-Color'
im.pixels.foreach_set(np.clip(atlas[::-1], 0, 1).ravel())
im.filepath_raw, im.file_format = f'{R.REPO}/Menu pictures/HZ_Menu_More.png', 'PNG'
im.save()
f = os.path.join(R.ROOT, 'src', 'shared', 'Config', 'IconRects.luau')
s = open(f, encoding='utf8').read()
L = [q for q in re.findall(r'^\t\w+ = \{.*\},$', s, re.M) if '"more"' not in q] + ['\t%s = { "more", %d, %d, %d, %d },' % (n, *r) for n, r in rects.items()]
head = s[:s.index('= {\n') + 4]
open(f, 'w', encoding='utf8', newline='\n').write(head + '\n'.join(sorted(L)) + '\n}\nreturn rects\n')
print('@@ packed', len(rects))

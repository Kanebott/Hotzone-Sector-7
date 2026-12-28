"""Contact picture of all props: run inside Blender after scene.py"""
import bpy
import mb, homes, props, scene


def zoo(path, names=None, gap=16, cols=9, eye=None):
    names = names or list(props.ALL)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.users_collection or o.users_collection[0].name == 'Scene Collection' or o.instance_type == 'COLLECTION':
            bpy.data.objects.remove(o)
    scene.light((50, 0, -30), haze=0)
    t = {}
    for i, n in enumerate(names):
        p = props.ALL[n]()
        t[n] = p.tris()
        scene.show(p)
        scene.put(n, (i % cols) * gap, (i // cols) * gap * 1.5, 0, -25)
    bpy.ops.mesh.primitive_plane_add(size=900)
    bpy.context.object.data.materials.append(scene.material('Stucco:grey'))
    W, D = (min(len(names), cols) - 1) * gap, ((len(names) - 1) // cols) * gap * 1.5
    scene.shot(path, eye or (W / 2, -W * .62, W * .42 + 6), (W / 2, D * .42, 2), 30, (1600, 900))
    return t


def houses(S=None, pre='', shots=('brick', 'panel', 'both', 'yard')):
    """the two house types side by side for close-ups"""
    for o in list(bpy.data.objects):
        if o.instance_type == 'COLLECTION' or o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and bpy.context.scene.collection in o.users_collection):
            bpy.data.objects.remove(o)
    scene.light(haze=0)
    P = []
    for st, nm, n, x in (('panel', 'Panel', 5, 0), ('brick', 'Brick', 4, 90)):
        P += [homes.storey(nm + 'G', st, 0, True)] + [homes.storey(nm + str(i), st, i) for i in (1, 2, 3)]
        P += [homes.roof(nm + 'Roof', st, (True, True)), homes.gable(nm + 'EndR', st, n, 1, st == 'panel'), homes.gable(nm + 'EndL', st, n, -1)]
    for p in P:
        scene.show(p)
    for nm, n, x in (('Panel', 5, 0), ('Brick', 4, 90)):
        for k in range(n):
            scene.put(nm + ('G' if not k else str((k - 1) % 3 + 1)), x, 0, 5 + 12 * k)
        for t, z in (('Roof', 5 + 12 * n), ('EndL', 5), ('EndR', 5)):
            scene.put(nm + t, x, 0, z)
    q = 400
    me = bpy.data.meshes.new('floor')
    me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (20, 0), (20, 20), (0, 20))):
        uv.data[i].uv = c
    me.materials.append(scene.material('Asphalt'))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('floor', me))
    V = dict(brick=((72, -62, 7), (88, -22, 22), 26), panel=((26, -62, 7), (4, -22, 22), 26), both=((45, -125, 14), (45, 0, 33), 24), yard=((45, 100, 12), (48, 0, 30), 22),
             bay=((104, -50, 26), (112, -22, 29), 40), door=((84, -47, 6), (90, -22, 6.5), 30), joint=((14, -40, 24), (22, -22, 26), 40), top=((60, -80, 74), (92, -10, 56), 32), balcony=((-26, 52, 26), (-8, 22, 24), 32), entry=((-8, -52, 6), (0, -22, 6), 26),
             room=((74.5, 2.0, 22.4), (66, -22, 20.5), 18), stairs=((95, -4.5, 22.4), (86, -20, 23), 17), living=((76, 20, 22.4), (88, 7, 20.5), 18))
    if S:
        for k in shots:
            scene.shot(S + '\\' + pre + k + '.jpg', *V[k], exposure=1.8 if k in ('room', 'stairs', 'living') else 0)
    return {p.name: p.tris() for p in P}

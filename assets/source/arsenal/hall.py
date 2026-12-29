"""python hall.py <out.jpg> <view> [w] [h] [samples]: the bay standing in Depot 7. Scene in studs."""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
from mathutils import Matrix, Vector
import bay, bench, close, depot, kit, parts, scene

S = 3.57 / 1000
VIEWS = dict(front=((34, -27, 8.5), (82, -32.4, 5.8), 23, .5), inside=((60.5, -42.6, 8.0), (82, -26.5, 4.4), 20, .6), hub=((30, 14, 8.5), (80, -26, 6), 20, .5), top=((52, -32.2, 25), (74, -32.2, 1), 23, .4), parts=((62.6, -32.2, 7.4), (70.0, -32.2, 3.0), 30, .4))
MOVE = dict(DepotBoard=('DepotBoard', 82.4, -7.5, 0, -90), DepotSignBoard=('DepotSignBoard', 82, -7.5, 9.6, -90), DepotGenerator=('DepotGenerator', 44, -42, 0, 0), Drums=('Drums', 54, -44, 0, 0))
MOVED = {('WorkBench', 78, -8), ('Toolbox', 72, -13)}         # the old bench makes room


def main(out, view, w=960, h=540, n=12):
    bpy.data.batch_remove(list(bpy.data.objects))
    B = depot.build()
    for q in {q[0] for q in B['puts']}:
        scene.show(B['P'][q])
    for q in B['puts']:
        if tuple(q[:3]) in MOVED:
            continue
        q = MOVE.get(q[0], q)
        scene.put(q[0], *q[1:5])
    A = Matrix.Translation((bay.AT[0], bay.AT[1], .24)) @ Matrix.Rotation(math.radians(bay.AT[2]), 4, 'Z')
    for f in bay.PIECES:
        scene.show(f())
    for name, x, y, r in bay.PUTS:
        scene.put(name).matrix_world = A @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    mm = lambda x, y, z=0., r=0.: A @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z') @ Matrix.Scale(S, 4)
    O = mm(0, -3.75, 3.39)                                    # bench frame: top at 950 mm, back edge at the wall
    T = lambda x, y, z=0., r=0.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    close.made(bench.bench(), O), close.made(bench.stand(), O @ close.GUN)
    close.fitted('AssaultRifle', ['Suppressor', 'RedDot', 'VerticalGrip', 'LongMagazine', 'Flashlight', 'StockPad'], O @ close.GUN)
    close.made(bench.case(), O @ T(720, 400, 7, -9)), close.made(bench.clutter(), O), close.made(bench.lamp(), O @ T(-960, 900, 0, -25))
    close.rack(O)
    I = mm(0, -12.6, 3.27)                                    # attachments laid out on the island
    for i, m in enumerate(parts.ALL):
        x, y = -1020 + (i % 6) * 400, 210 - (i // 6) * 440
        R_ = dict(VerticalGrip=(90, 'X'), AngledGrip=(90, 'X'), LongMagazine=(90, 'X'), StockPad=(90, 'Y')).get(m)
        R_ = Matrix.Rotation(math.radians(R_[0]), 4, R_[1]) if R_ else Matrix()
        e = close.made(parts.ALL[m][0]())
        P = [R_ @ v.co for o in e.children for v in o.data.vertices]
        c = [(min(q[k] for q in P) + max(q[k] for q in P)) / 2 for k in (0, 1)]
        e.matrix_world = I @ T(x - c[0], y - c[1], -min(q.z for q in P)) @ R_
    for m in bpy.data.materials:                              # the kit's edge wear is measured in scene units
        if m.name.split('^')[0] in kit.KINDS:
            for t in m.node_tree.nodes:
                if t.type == 'BEVEL':
                    t.inputs['Radius'].default_value *= S
                if t.type == 'AMBIENT_OCCLUSION':
                    t.inputs['Distance'].default_value *= S
    scene.light(sun=(62, 0, 150), haze=0)

    def light(at, e, c, r=.6, M=None):
        L = bpy.data.lights.new('L', 'POINT')
        L.energy, L.color, L.shadow_soft_size = e, c, r
        o = bpy.data.objects.new('L', L)
        o.location = M @ Vector(at) if M else at
        bpy.context.scene.collection.objects.link(o)
    for q, x, y, z, *_ in B['puts']:
        if q == 'DepotLamp' and x > 0:
            light((x, y, z - 2.6), 9000, (1, .62, .30))
    for x in (-9, 0, 9):
        for y in (-5.2, -13.5):
            light((x, y, 11.1), 1100, (1, .80, .55), .5, A)
    for x in (-10.5, -6, 0, 6, 10.5):                          # small lamps that wash the gun wall
        light((x, -2.4, 11.4), 420, (1, .86, .66), .2, A)
    light((-3.0, -1.6, 5.4), 90, (1, .6, .28), .2, A)
    close.cpu(int(n))
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
    e, to, lens, ex = VIEWS[view]
    scene.shot(os.path.abspath(out), e, to, lens, (int(w), int(h)), ex)


if __name__ == '__main__':
    main(*sys.argv[1:])

"""python export.py [files] [test] : the stages and rides of travel, for the game.
files: UPLOAD TO ROBLOX/Models/HZ_Travel.glb with every mesh the maps do not have yet, listed in meshes.json.
Always: assets/travel/Travel.rbxm (Config/Travel says what it holds), as soon as ids.json (ids.py) has every number.
test: the same with made-up numbers into out/, to check it."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import numpy as np
spec = importlib.util.spec_from_file_location('mapexport', os.path.join(H, '..', 'map', 'export.py'))      # both files are called export
mx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mx)
import rides
import stage

UPRIGHT = dict(z=np.eye(3), x=np.array([[0., 1, 0], [-1, 0, 0], [0, 0, 1]]), y=np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]))       # its second column, the UpVector, lies along the axis
FILE = 'HZ_Travel.glb'


def read(name):
    f = os.path.join(H, name)
    return json.load(open(f)) if os.path.exists(f) else {}


def main(*args):
    old, had, ids, reg, geo, prep = mx.load('meshes.json'), mx.load('ids.json'), read('ids.json'), read('meshes.json'), {}, {}
    two = set(mx.load('double.json') or ())
    number, need = {}, set()

    def ready(p):
        """[(key, name, middle, size)] of a piece, by name: the same piece looks the same on every stage"""
        if p.name not in prep:
            prep[p.name] = V = []
            for key, a in p.arrays().items():
                m = mx.mesh(a)
                h = hashlib.md5(np.round(m['pos'], 2).tobytes() + m['idx'].tobytes() + np.round(m['uv'], 3).tobytes()).hexdigest()[:10]
                name = mx.live(old, mx.mesh_name(p.name, key))
                if old.get(name, {}).get('h') == h and name in had:
                    number[name] = had[name]
                else:
                    name = mx.mesh_name(p.name if p.name.startswith('Trv') else 'Trv' + p.name, key)
                    geo[name] = m, h
                V.append((key, name, m['c'], m['s']))
        return prep[p.name]

    stages = {}
    for m in stage.STAGES:
        s = stage.STAGES[m]()
        R = rides.RIDES[m]()
        L, axes = rides.placed(R)
        stages[m] = s, L, axes
        for p in [s.P[q[0]] for q in s.puts] + [q[1] for q in L]:
            ready(p)
    # the upload file. A mesh keeps its place in it; once there are numbers, a changed one would need a new file
    names = sorted(geo)
    if set(reg) == set(names) and all(reg[n]['h'] == geo[n][1] for n in names):
        print('meshes as before')
    else:
        assert not ids or 'files' in args, 'meshes changed after the upload: ' + str([n for n in names if reg.get(n, {}).get('h') != geo[n][1]][:9])
    if 'files' in args:
        reg = {n: dict(h=geo[n][1], s=np.round(geo[n][0]['s'], 4).tolist(), i=i) for i, n in enumerate(names)}
        json.dump(reg, open(os.path.join(H, 'meshes.json'), 'w'), indent=0, sort_keys=True)
        mx.write_glb(os.path.join(mx.UP, 'Models', FILE), [(n, geo[n][0]) for n in names])
    print('new meshes', len(names), 'triangles', sum(len(geo[n][0]['idx']) for n in names), 'most', max(len(geo[n][0]['idx']) for n in names), 'taken from the maps', len(number), flush=True)
    print('new but not Trv', [n for n in names if n.startswith('HZ_Trv') and mx.live(old, n.replace('HZ_Trv', 'HZ_')) in old][:20])
    test = 'test' in args
    for i, n in enumerate(names):
        if n in ids or test:
            number[n] = ids.get(n, 1000000 + i)
        else:
            need.add(n)
    pics = {'HZ_%s_%s' % (k.partition(':')[0], c) for V in prep.values() for k, *_ in V for c in 'CNR'} - set(had)
    print('pictures the maps do not have', sorted(p for p in pics if not p.startswith('HZ_Glow')))
    if need:
        print('Travel.rbxm waits for', len(need), 'mesh numbers')
        return
    turn = np.diag(had.get('_turn', [1, 1, 1])).astype(float)
    X = mx.Xml()
    count = [0, 0]

    def body(p, x, y, z, rot, lit):
        R, o = mx.ry(rot), np.array([x, z, -y], float)
        for key, name, c, s in ready(p):
            pic, _, tint = key.partition(':')
            glow = pic == 'Glow'
            X.open('MeshPart', key.replace(':', ' '), mx.CF(o + R @ c, R @ turn) + mx.V3('size', np.maximum(s, .05)) + mx.V3('InitialSize', np.maximum(s, .05)) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % number[name]
                   + ''.join(mx.Bo(b, b in ('Anchored',)) for b in ('Anchored', 'CanCollide', 'CanQuery', 'CanTouch')) + (mx.Bo('DoubleSided', True) if name in two or name.startswith('HZ_Trv') else '')
                   + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 288 if glow else 272) + mx.C8(mx.LOOK['Glow'][1] if glow else (1, 1, 1)) + mx.Bo('CastShadow', pic not in ('Decal', 'Puddle', 'Glass', 'Glow')))
            if not glow:
                X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 1 if pic in mx.CLEAR else 0) + mx.C3('Color', mx.TINT[tint] if tint else (1, 1, 1))
                       + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (k, had['HZ_%s_%s' % (pic, v)]) for k, v in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R')) if 'HZ_%s_%s' % (pic, v) in had))
            X.close()
            count[0] += 1
        for c in mx.lights(p) if lit else ():
            X.open('Part', 'Lamp', mx.part(o + R @ c, R, (.4, .4, .4), 288, mx.LOOK['Glow'][1], 1., False, False))
            X.item('PointLight', 'Light', mx.C3('Color', (1., .74, .44)) + mx.Fl('Brightness', 1.5) + mx.Fl('Range', 22) + mx.Bo('Shadows', False))
            X.close()
            count[1] += 1
    mark = lambda name, at, R=np.eye(3): X.item('Part', name, mx.part((at[0], at[2], -at[1]), R, (.2, .2, .2), 272, (1, 1, 1), 1., False, False))
    X.open('Folder', 'Travel')
    for m, (s, L, axes) in stages.items():
        X.open('Model', m), X.open('Model', 'Set')
        for n, x, y, z, r in s.puts:
            X.open('Model', n), body(s.P[n], x, y, z, r, True), X.close()
        X.close(), X.open('Model', 'Ride')
        mark('Pivot', (0, 0, 0))
        for g, p, x, y, z, r in L:
            if g:
                X.open('Model', g), mark('Axis', axes[g][0], UPRIGHT[axes[g][1]])
            body(p, x, y, z, r, False)
            if g:
                X.close()
        X.close(), X.close()
    X.close(), X.out.append('</roblox>')
    out = os.path.join(H, 'out')
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'Travel.rbxmx'), 'w', encoding='utf8').write(''.join(X.out))
    prj, dst = os.path.join(out, 'Travel.project.json'), os.path.join(out, 'Travel.rbxm') if test else os.path.join(mx.ROOT, 'assets', 'travel', 'Travel.rbxm')
    json.dump({'name': 'Travel', 'tree': {'$path': 'Travel.rbxmx'}}, open(prj, 'w'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    r = subprocess.run([mx.rojo(), 'build', prj, '-o', dst], capture_output=True, text=True)
    print(r.stdout + r.stderr, 'mesh parts', count[0], 'lamps', count[1], 'MB', os.path.getsize(dst) / 1e6)


if __name__ == '__main__':
    main(*sys.argv[1:])

"""python ids.py saved.rbxm [more ...] : the imported mutants from "Saved back" become assets/mutants/<Kind>.rbxmx, which the game uses at once.
Needs numpy (Blender's python has it) and out/HZM_<Kind>.json from build.sh. `python ids.py` alone checks itself with a made-up import."""
import os
import re
import sys
import json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'map'))
import rbxm
from export import Xml, T, Bo, V3, C3, C8, CF

KINDS = ('BlindOne', 'Burrower', 'PackHunter', 'Ripper', 'StillOne', 'Moth', 'Snatcher', 'Crier', 'Brute')
HALF = np.diag([-1., 1, -1])


def number(q, *names):
    for n in names:
        m = re.search(r'\d{6,}', q.get(n) or '')
        if m:
            return int(m.group())


def below(q):
    for c in q['children']:
        yield c
        yield from below(c)


def convert(nodes, rig):
    """-> kind, xml"""
    m = next(q for q in nodes if q['class'] == 'MeshPart' and any(c['class'] == 'Bone' for c in below(q)))
    kind = next(k for k in KINDS if any(k in q['Name'] for q in (m, *nodes)))
    rig = rig(kind)
    bones = {}

    def walk(q, p, R):
        for c in q['children']:
            if c['class'] == 'Bone':
                a, A = c['CFrame']
                bones[c['Name']] = (p + R @ a, R @ A)
                walk(c, *bones[c['Name']])
    walk(m, np.zeros(3), np.eye(3))
    want = {b['name']: np.array(b['at']) - rig['middle'] for b in rig['bones']}
    miss = set(want) - set(bones)
    assert miss <= {'Root'}, ('bones missing', miss)
    names = [n for n in want if n in bones]
    A, B = np.array([want[n] for n in names]), np.array([bones[n][0] for n in names])
    err = {t: np.abs(B @ W.T - A).max() for t, W in ((0, np.eye(3)), (180, HALF))}      # did the importer turn it half round?
    turn = min(err, key=err.get)
    size = m.get('InitialSize', m.get('size'))
    assert err[turn] < .06 and np.allclose(size, rig['size'], atol=.06), ('scale or place is off', err, size, rig['size'])
    mesh, look = number(m, 'MeshContent', 'MeshId'), next((q for q in below(m) if q['class'] == 'SurfaceAppearance'), {})
    maps = {k: number(look, k + 'Content', k) for k in ('ColorMap', 'NormalMap', 'RoughnessMap', 'MetalnessMap')}
    maps['ColorMap'] = maps['ColorMap'] or number(m, 'TextureContent', 'TextureID')
    assert mesh and maps['ColorMap'], ('no asset number: was "Upload to Roblox" on?', mesh, maps)
    X = Xml()
    link = lambda n, i: '<Content name="%s"><url>rbxassetid://%d</url></Content>' % (n, i)
    X.open('MeshPart', kind, CF(np.zeros(3), np.eye(3)) + V3('size', size) + V3('InitialSize', size) + link('MeshId', mesh) + Bo('HasSkinnedMesh', True) + Bo('Anchored', True) + Bo('CanCollide', False)
           + Bo('CanQuery', False) + Bo('CanTouch', False) + T('CollisionFidelity', 2) + T('RenderFidelity', 0) + T('Material', 272) + C8((1, 1, 1)), Middle=list(rig['middle']), Turn=float(turn))
    X.item('SurfaceAppearance', 'Look', T('AlphaMode', 0) + C3('Color', (1, 1, 1)) + ''.join(link(k, i) for k, i in maps.items() if i))

    def write(q):
        for c in q['children']:
            if c['class'] == 'Bone':
                X.open('Bone', c['Name'], CF(*c['CFrame']))
                write(c)
                X.close()
    write(m)
    X.close()
    return kind, '\n'.join(X.out + ['</roblox>']), dict(mesh=mesh, bones=len(bones), turn=turn, error=round(float(err[turn]), 4), **maps)


def fake(rig):
    """what an importer would save that turns everything half round and gives every joint a rotation of its own"""
    c, s = np.cos(.7), np.sin(.7)
    A = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    node = lambda cls, name, **k: dict({'class': cls, 'Name': name, 'parent': None, 'children': []}, **k)
    mesh = node('MeshPart', 'Ripper', InitialSize=np.array(rig['size']), MeshContent='rbxassetid://123456789')
    mesh['children'].append(node('SurfaceAppearance', 'Look', ColorMapContent='rbxassetid://223456789', NormalMapContent='rbxassetid://323456789'))
    place, made = {None: (np.zeros(3), np.eye(3))}, {None: mesh}
    for b in rig['bones']:
        p, R = place[b['parent']]
        w = HALF @ (np.array(b['at']) - rig['middle']), A
        place[b['name']] = w
        made[b['name']] = node('Bone', b['name'], CFrame=(R.T @ (w[0] - p), R.T @ w[1]))
        made[b['parent']]['children'].append(made[b['name']])
    return [node('Model', 'HZM_Ripper'), mesh]


rig = lambda kind: json.load(open(os.path.join(HERE, 'out', 'HZM_%s.json' % kind)))
if __name__ == '__main__':
    if len(sys.argv) < 2:
        kind, xml, info = convert(fake(rig('Ripper')), rig)
        assert kind == 'Ripper' and info['turn'] == 180 and info['error'] < 1e-3 and xml.count('"Bone"') == len(rig('Ripper')['bones'])
        out = os.path.join(HERE, 'out', 'Ripper_selftest.rbxmx')
        open(out, 'w', encoding='utf8').write(xml)
        print('self test ok', info)
    to = os.path.normpath(os.path.join(HERE, '..', '..', 'mutants'))
    for f in sys.argv[1:]:
        kind, xml, info = convert(rbxm.tree(f), rig)
        os.makedirs(to, exist_ok=True)
        open(os.path.join(to, kind + '.rbxmx'), 'w', encoding='utf8', newline='\n').write(xml)
        print(kind, info)

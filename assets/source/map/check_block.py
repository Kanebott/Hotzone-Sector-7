"""python check_block.py <id> : reads out/<id>.rbxmx like the game would and checks it.
1. the rules of src/shared/BlockValidator.luau; 2. can a player walk from the spawns to every container, exit, anomaly and mutant spawn?
Walks on a 1 stud grid: 1.5 studs of room to each side, 5 high, steps up to 2, drops up to 9. Needs numpy (Blender's python has it)."""
import base64
import os
import struct
import sys
import xml.etree.ElementTree as ET
from collections import deque
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MIN = dict(PlayerSpawns=6, Containers=10, RadZones=4, Anomalies=4, Extractions=2)
TYPES = {'Wardrobe', 'Crate', 'Corpse', 'Safe', 'Toolbox', 'MedCabinet', 'AmmoBox'}
FURNITURE = {'Locker', 'Toilet', 'Desk', 'LabTable', 'Files', 'Bookcase', 'Cabinet', 'Fridge', 'Stove', 'Cupboard', 'Sofa', 'MedShelf', 'Shelf', 'Workbench', 'Counter', 'Suitcase', 'Pram', 'Trash', 'Car', 'Ambulance', 'ArmyTruck', 'Cargo'}  # invisible parts, see furniture.py
Z0, H = -24, 150


def props(it):
    return {e.get('name'): e for e in it.find('Properties')}


def attributes(p):
    e = p.get('AttributesSerialize')
    b = base64.b64decode(e.text or '') if e is not None else b''
    out, i = {}, 4
    for _ in range(struct.unpack('<I', b[:4])[0] if b else 0):
        n = struct.unpack('<I', b[i:i + 4])[0]
        k, t, i = b[i + 4:i + 4 + n].decode(), b[i + 4 + n], i + 5 + n
        if t == 2:
            n = struct.unpack('<I', b[i:i + 4])[0]
            out[k], i = b[i + 4:i + 4 + n].decode(), i + 4 + n
        else:
            n = {6: 8, 15: 12}[t]
            out[k], i = struct.unpack('<d' if t == 6 else '<fff', b[i:i + n]), i + n
    return out


def geo(p):
    c, s = p['CFrame'], p.get('size')
    f = lambda k: float(c.find(k).text)
    return np.array([f('X'), f('Y'), f('Z')]), np.array([[f('R%d%d' % (i, j)) for j in range(3)] for i in range(3)]), np.array([float(s.find(k).text) for k in 'XYZ'])


def check_doors(L):
    bad = []
    for m in L:
        p, a = props(m), attributes(props(m))
        leaf = [props(k) for k in m.findall('Item') if k.get('referent') == (p['PrimaryPart'].text or '')]
        if not leaf or leaf[0]['Name'].text != 'Leaf' or a.get('Kind') not in ('Wood', 'Metal') or not 45 <= abs(a.get('Swing', (0,))[0]) <= 180:
            bad.append('door %s %s' % (p['Name'].text, a))
    print('doors', len(L))
    return bad


def run(bid):
    global Z0
    Z0 = -50 if bid == 'Sewers' else -24
    root = ET.parse(os.path.join(HERE, 'out', bid + '.rbxmx')).getroot().find('Item')
    kids = {props(k)['Name'].text: k for k in root.findall('Item')}
    bad, marks = [], {}
    for f in kids['Markers'].findall('Item'):
        name, L = props(f)['Name'].text, f.findall('Item')
        marks[name] = []
        if name == 'Doors':                                  # players and mutants open them: way through
            bad += check_doors(L)
            kids['Markers'].remove(f)
            continue
        for m in L:
            p, a = props(m), attributes(props(m))
            t = a.get('Type')
            if name == 'Containers' and m.get('class') == 'Part':
                if t not in FURNITURE:
                    bad.append('container %s' % p['Name'].text)
                    continue
            elif name == 'Containers':
                parts = [k for k in m.findall('Item') if k.get('referent') == (p['PrimaryPart'].text or '')]
                if not parts or t not in TYPES:
                    bad.append('container %s' % p['Name'].text)
                    continue
                p = props(parts[0])
            if name == 'Extractions' and a.get('Kind') not in ('Truck', 'Sewer', 'Helipad', 'Metro'):
                bad.append('exit kind %s' % a)
            if name == 'RadZones' and a.get('Bias') not in (None, 'Hot', 'Cold'):
                bad.append('bias %s' % a)
            marks[name].append((props(m)['Name'].text, *geo(p)))
    bad += ['%s: %d of %d' % (k, len(marks.get(k, ())), v) for k, v in MIN.items() if len(marks.get(k, ())) < v]
    # voxels of everything solid
    N = 1440
    V = np.zeros((N, N, H), bool)                            # x, z, height
    o = N // 2
    for it in root.iter('Item'):
        if it.get('class') not in ('Part', 'WedgePart', 'MeshPart'):
            continue
        p = props(it)
        if p['CanCollide'].text != 'true':
            continue
        c, R, s = geo(p)
        e = np.abs(R) @ (s / 2)
        lo, hi = np.floor(c - e).astype(int), np.ceil(c + e).astype(int)
        xs, ys, zs = (np.arange(a, b) + .5 for a, b in zip(lo, hi))
        xs, zs, ys = xs[abs(xs) < o], zs[abs(zs) < o], ys[(ys > Z0) & (ys < Z0 + H)]
        if not (len(xs) and len(ys) and len(zs)):
            continue
        G = np.stack(np.meshgrid(xs, zs, ys, indexing='ij'), -1)[..., [0, 2, 1]] - c
        q = G @ R
        inside = (abs(q) <= s / 2 + 1e-4).all(-1)
        if it.get('class') == 'WedgePart':
            inside &= q[..., 1] / s[1] <= q[..., 2] / s[2] + .001
        V[int(xs[0] + o - .5):int(xs[-1] + o + .5), int(zs[0] + o - .5):int(zs[-1] + o + .5), int(ys[0] - Z0 - .5):int(ys[-1] - Z0 + .5)] |= inside
    W = V.copy()                                             # room to the sides
    W[1:] |= V[:-1]
    W[:-1] |= V[1:]
    W[:, 1:] |= V[:, :-1]
    W[:, :-1] |= V[:, 1:]
    # the ground under the feet may rise beside them, so legs only need the cell itself
    free = ~W[:, :, 2:H]
    room = ~V[:, :, :H - 6] & ~V[:, :, 1:H - 5]
    for k in range(2, 5):
        room &= free[:, :, k - 2:k - 2 + H - 6]
    stand = np.zeros((N, N, H), bool)
    stand[:, :, 1:H - 6] = room[:, :, 1:] & V[:, :, :H - 7]
    # no invisible steps on flat ground that lies a little below a whole number
    seen = np.zeros_like(stand)
    S, near = stand, lambda p, r=2.5, up=5: ((slice(max(0, int(p[0] + o - r)), int(p[0] + o + r) + 1), slice(max(0, int(p[2] + o - r)), int(p[2] + o + r) + 1), slice(max(0, int(p[1] - Z0 - up)), int(p[1] - Z0 + up) + 1)))
    Q, spawns = deque(), []
    for n, c, R, s in marks['PlayerSpawns']:
        w = near(c, 1, 2)
        z = np.argwhere(S[w])
        if not len(z):
            bad.append('spawn %s is blocked' % n)
            continue
        t = tuple(int(a + b.start) for a, b in zip(z[0], w))
        spawns.append((n, t))
    first = spawns[0][1]
    seen[first] = True
    Q.append(first)
    while Q:
        x, y, z = Q.popleft()
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= a < N and 0 <= b < N):
                continue
            col = S[a, b]
            for k in range(min(z + 2, H - 1), max(0, z - 9) - 1, -1):
                if col[k]:
                    if not seen[a, b, k]:
                        seen[a, b, k] = True
                        Q.append((a, b, k))
                    break
    for n, t in spawns:
        if not seen[t]:
            bad.append('spawn %s is cut off' % n)
    for f, r, up in (('Containers', 6, 6), ('Extractions', 4, 9), ('Anomalies', 5, 5), ('MutantSpawns', 3, 4)):
        for n, c, R, s in marks.get(f, ()):
            if not seen[near(c, max(r, max(s) / 2 + 4) if f == 'Containers' else r, up)].any():
                bad.append('%s %s cannot be reached %s' % (f, n, np.round(c).tolist()))
    print(bid, {k: len(v) for k, v in marks.items()}, 'walkable cells', int(seen.sum()), 'highest', int(np.argwhere(seen.any((0, 1))).max() + Z0))
    print('\n'.join(bad) if bad else 'no problems')
    np.save(os.path.join(HERE, 'out', bid + '_walk.npy'), np.packbits(seen))
    return not bad


if __name__ == '__main__':
    sys.exit(0 if all([run(b) for b in sys.argv[1:]]) else 1)

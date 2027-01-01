"""Block to Roblox. Runs inside Blender (needs its numpy): export.block(module, id) after look_block.load, or block(B, id) with the result of build().

Two outputs:
1. models(): grey meshes for the one-time upload in Studio (UPLOAD TO ROBLOX/Models/*.glb), listed in meshes.json. A mesh that is listed never
   moves to another file, so later blocks only add files.
2. block(): assets/blocks/<id>.rbxmx, turned into .rbxm by rojo. A mesh with a number in ids.json becomes a MeshPart with SurfaceAppearance.
   As long as numbers are missing the collision boxes are shown with built-in materials, so the block can be played before the upload."""
import base64
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import numpy as np
from mb import TINT, merge

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
UP = os.path.join(ROOT, 'UPLOAD TO ROBLOX')
MAP = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])          # Blender (x, y, z) to Roblox (x, z, -y)
PER_FILE = 240

# picture -> built-in material and mean colour while the pictures are not uploaded
LOOK = dict(Panel=(816, (.92, .90, .86)), Concrete=(816, (.60, .58, .54)), Brick=(848, (.52, .25, .18)), Stone=(816, (.78, .73, .65)), Stucco=(816, (.95, .95, .95)), Asphalt=(1376, (.30, .30, .29)), Walk=(836, (.56, .55, .50)),
            Ground=(1360, (.36, .31, .18)), Rust=(1088, (.95, .93, .90)), Wood=(528, (.62, .47, .34)), Parquet=(528, (.42, .29, .19)), Paper=(816, (.9, .9, .85)), Tiles=(816, (.85, .85, .85)), Felt=(800, (.22, .22, .21)), Glass=(1568, (.5, .6, .6)),
            Leaf=(1280, (.7, .6, .3)), Water=(1568, (.12, .13, .09)), Sheet=(1312, (.5, .4, .35)), Mural=(816, (.6, .4, .3)), Decal=(816, (.4, .4, .4)), Puddle=(1568, (.15, .15, .14)), Glow=(288, (1., .78, .48)))
LOOK.update(Floor=(816, (.55, .53, .49)), Plaster=(816, (.86, .85, .82)), Steel=(1088, (.84, .83, .82)), Beton=(816, (.60, .58, .55)), Fabric=(1312, (.72, .71, .68)), Oak=(528, (.70, .58, .45)), Paint=(816, (.86, .85, .83)))      # the hub, hubtex.py
CLEAR = {'Leaf', 'Decal', 'Glass', 'Puddle', 'Paint'}


def load(name):
    f = os.path.join(HERE, name)
    return json.load(open(f)) if os.path.exists(f) else {}


def colour(key):
    pic, _, t = key.partition(':')
    return LOOK[pic][0], tuple(min(1, a * b) for a, b in zip(LOOK[pic][1], TINT[t] if t else (1, 1, 1)))


def mesh_name(piece, key):
    return re.sub(r'\W', '_', 'HZ_%s__%s' % (piece, key))


def mesh(a):
    """arrays of one key -> centred Roblox mesh"""
    p, n = a['pos'].astype(float) @ MAP.T, a['nrm'].astype(float) @ MAP.T
    lo, hi = p.min(0), p.max(0)
    return dict(pos=p - (lo + hi) / 2, nrm=n, uv=a['uv'], idx=a['idx'], c=(lo + hi) / 2, s=hi - lo)


# ---------- the files for the 3D importer ----------
def place(i):
    """the grid looks different from every side, so ids.py can tell how the importer turned things"""
    return (float(i % 16) * 80 + (i // 16) * 6, 0., float(i // 16) * 95)


def write_glb(path, M):
    blob, views, acc, meshes, nodes = bytearray(), [], [], [], []

    def push(a, target, kind, comp, **kw):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target))
        blob.extend(a.tobytes())
        acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **kw))
        return len(acc) - 1
    for i, (name, m) in enumerate(M):
        p, n, uv = m['pos'].astype('<f4'), m['nrm'].astype(float), m['uv'].astype('<f4').copy()
        n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype('<f4')
        uv[:, 1] = 1 - uv[:, 1]                              # glTF pictures start at the top
        a = dict(POSITION=push(p, 34962, 'VEC3', 5126, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=push(n, 34962, 'VEC3', 5126), TEXCOORD_0=push(uv, 34962, 'VEC2', 5126))
        meshes.append(dict(name=name, primitives=[dict(attributes=a, indices=push(m['idx'].astype('<u4').reshape(-1), 34963, 'SCALAR', 5125), material=0)]))
        nodes.append(dict(name=name, mesh=i, translation=place(i)))
    while len(blob) % 4:
        blob.append(0)
    g = dict(asset=dict(version='2.0', generator='Hotzone'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
             materials=[dict(name='Plain', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.7))], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    j = json.dumps(g, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def live(reg, name):
    """an uploaded mesh never changes: when a piece does, its mesh gets a new name and the old one points to it"""
    while 'next' in reg.get(name, ()):
        name = reg[name]['next']
    return name


# buildings that stand on their own, whose walls end in the open
CLOSED = ('Garage', 'Substation', 'Shop', 'Magazine', 'MessHall', 'Gym', 'GuardHouse', 'SwimmingPool', 'MarketEnd', 'BoilerHouse', 'HallEndLG', 'HallEndRG', 'Church', 'SewerStairs')
DEEP = {'SwimmingPool'}                                      # pieces with a floor below the street: no base under them


def finish(B):
    """last steps for every block: closed wall ends, doors, a dark base under the buildings"""
    for n in CLOSED:
        if n in B['P'] and not getattr(B['P'][n], 'closed', False):
            B['P'][n].closed = bool(B['P'][n].close())
    doors(B)
    # The ground is left out below buildings, and cracks between floor and wall would show the sky. So there is a dark base just under the floors,
    # a little wider than the building (away from stairs that lead down), and one far below everything that is under the street
    down = [q for q in B['puts'] if q[0] in DEEP or q[0] in ('SewerStairs', 'MetroHall')]
    near = lambda f, m: any(f[0] - m < q[1] < f[2] + m and f[1] - m < q[2] < f[3] + m for q in down)
    B['base'] = [(a - w, b - w, c + w, d + w, -.5, -.1) for a, b, c, d in B['foot'] for w in (0 if near((a, b, c, d), 40) else 4,) if not near((a, b, c, d), 1)]
    z = -54 if any(q[3] < -30 for q in B['puts']) else -24
    B['base'].append((-719, -719, 719, 719, z, z + .4))


def doors(B):
    """the leaves that players can open: from the placed pieces to things of their own, standing closed. Extra fields: swing, kind, width, height"""
    from facade import leaf
    from mb import Piece
    for q in list(B['puts']):
        a = math.radians(q[4])
        for x, y, z, rot, w, h, mat, swing in B['P'][q[0]].doors:
            n = 'Leaf_%s_%d_%d' % (mat.replace(':', ''), round(w * 10), round(h * 10))
            if abs(swing) < 60:
                swing = math.copysign(95, swing)
            if n not in B['P']:
                B['P'][n] = Piece(n)
                leaf(B['P'][n], w, h, mat)
            B['puts'].append((n, q[1] + math.cos(a) * x - math.sin(a) * y, q[2] + math.sin(a) * x + math.cos(a) * y, q[3] + z, (q[4] + rot) % 360, 'Doors', swing, 'Wood' if mat.startswith('Wood') else 'Metal', w, h))


def models(B, first=0):
    """`first`: lowest number for a new file, when another branch already took the next one. Add the meshes of a block to the upload files; returns {file: count}. Before the first upload everything may still be renumbered"""
    reg, ids = load('meshes.json'), load('ids.json')
    new, geo = [], {}
    for n in sorted({q[0] for q in B['puts']}):
        for key, a in B['P'][n].arrays().items():
            m, name = mesh(a), live(reg, mesh_name(n, key))
            h = hashlib.md5(np.round(m['pos'], 2).tobytes() + m['idx'].tobytes() + np.round(m['uv'], 3).tobytes()).hexdigest()[:10]
            old = reg.get(name)
            if old and old['h'] != h and name in ids:
                k = re.fullmatch(r'(.*)_v(\d+)', name)
                old['next'] = name = '%s_v%d' % (k[1], int(k[2]) + 1) if k else name + '_v2'
                old = reg.get(name)
            geo[name] = m
            if not old or old['h'] != h:
                new.append(name)
                reg[name] = dict(h=h, s=np.round(m['s'], 4).tolist(), key=key, file=old['file'] if old else None, i=old['i'] if old else None)
    files = {}
    for n, r in reg.items():
        if r['file']:
            files.setdefault(r['file'], {})[r['i']] = n
    fresh = [n for n in new if not reg[n]['file']]
    k = max([len(files) + 1, first])
    for s in range(0, len(fresh), PER_FILE):
        f = 'HZ_%02d.glb' % (k + s // PER_FILE)
        for i, n in enumerate(fresh[s:s + PER_FILE]):
            reg[n].update(file=f, i=i)
            files.setdefault(f, {})[i] = n
    touched = {reg[n]['file'] for n in new}
    for f in sorted(touched):
        names = [files[f][i] for i in sorted(files[f])]
        assert all(n in geo for n in names), 'load the block that owns the other meshes of ' + f
        write_glb(os.path.join(UP, 'Models', f), [(n, geo[n]) for n in names])
    json.dump(reg, open(os.path.join(HERE, 'meshes.json'), 'w'), indent=0, sort_keys=True)
    return {f: len(files[f]) for f in sorted(files)}, sorted(touched)


# ---------- the model file ----------
def attrs(d):
    out = struct.pack('<I', len(d))
    for k, v in sorted(d.items()):
        out += struct.pack('<I', len(k)) + k.encode()
        if isinstance(v, str):
            out += b'\x02' + struct.pack('<I', len(v)) + v.encode()
        elif isinstance(v, tuple):
            out += b'\x0f' + struct.pack('<fff', *v)
        elif isinstance(v, list):                            # a Vector3; a tuple is a Color3
            out += b'\x11' + struct.pack('<fff', *v)
        else:
            out += b'\x06' + struct.pack('<d', v)
    return '<BinaryString name="AttributesSerialize">%s</BinaryString>' % base64.b64encode(out).decode()


class Xml:
    def __init__(s):
        s.out, s.n = ['<roblox version="4">'], 0

    def open(s, cls, name, props='', **at):
        s.n += 1
        s.out.append('<Item class="%s" referent="R%d"><Properties><string name="Name">%s</string>%s%s</Properties>' % (cls, s.n, name, props, attrs(at) if at else ''))
        return 'R%d' % s.n

    def close(s):
        s.out.append('</Item>')

    def item(s, *a, **k):
        r = s.open(*a, **k)
        s.close()
        return r


T = lambda n, v: '<token name="%s">%d</token>' % (n, v)
Bo = lambda n, v: '<bool name="%s">%s</bool>' % (n, 'true' if v else 'false')
Fl = lambda n, v: '<float name="%s">%.5g</float>' % (n, v)
V3 = lambda n, v: '<Vector3 name="%s"><X>%.6g</X><Y>%.6g</Y><Z>%.6g</Z></Vector3>' % (n, *v)
C3 = lambda n, v: '<Color3 name="%s"><R>%.4g</R><G>%.4g</G><B>%.4g</B></Color3>' % (n, *v)
C8 = lambda v: '<Color3uint8 name="Color3uint8">%d</Color3uint8>' % (0xFF000000 | sum(int(round(255 * c)) << s for c, s in zip(v, (16, 8, 0))))


def ry(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    c, s = (round(v, 7) + 0. for v in (c, s))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def CF(p, R):
    return '<CoordinateFrame name="CFrame"><X>%.6g</X><Y>%.6g</Y><Z>%.6g</Z>%s</CoordinateFrame>' % (*p, ''.join('<R%d%d>%.7g</R%d%d>' % (i, j, R[i, j], i, j) for i in range(3) for j in range(3)))


def part(pos, R, size, mat, rgb, clear=0., solid=True, shadow=True):
    return CF(pos, R) + V3('size', np.maximum(size, .05)) + Bo('Anchored', True) + Bo('CanCollide', solid) + Bo('CanQuery', solid) + Bo('CanTouch', False) + T('Material', mat) + C8(rgb) + Fl('Transparency', clear) + T('TopSurface', 0) + T('BottomSurface', 0) + Bo('CastShadow', shadow and clear < 1)


def lights(piece):
    """one middle per lamp of a piece"""
    out = []
    for m, F in piece.faces.items():
        if m.split(':')[0] == 'Glow':
            for P, _, _ in F:
                c = P.mean(0)
                for g in out:
                    if np.linalg.norm(g[0] / g[1] - c) < 3.2:
                        g[0] += c
                        g[1] += 1
                        break
                else:
                    out.append([c.copy(), 1])
    return [MAP @ (g / k) for g, k in out]


REACH = dict(Crate=9)                                        # how far the lamps of a piece shine, where it is not 22
DARK = {'CrateLid'}                                          # its lamp glows but lights nothing
LIDS = dict(Crate='CrateLid')                               # containers whose lid opens: a model "Lid" of its own inside the container
LIGHTING = dict(ClockTime=17.35, GeographicLatitude=48., Brightness=2.6, Ambient=(.30, .27, .27), OutdoorAmbient=(.46, .42, .42), ColorShift_Top=(1., .80, .56), EnvironmentDiffuseScale=.7, EnvironmentSpecularScale=1., ExposureCompensation=.1, ShadowSoftness=.15)


def rojo():
    import shutil
    return shutil.which('rojo') or os.path.expanduser('~/.aftman/bin/rojo.exe')


def block(B, bid, ids=None, folder='blocks'):
    ids = load('ids.json') if ids is None else ids
    reg, two = load('meshes.json'), set(load('double.json') or ())
    turn = np.diag(ids.get('_turn', [1, 1, 1])).astype(float)
    P, X = B['P'], Xml()
    M = {}                                                   # prepared pieces
    count = dict(mesh=0, box=0, missing=set())

    def prep(n):
        if n in M:
            return M[n]
        p, V = P[n], []
        for key, a in p.arrays().items():
            m, name = mesh(a), live(reg, mesh_name(n, key))
            if name in ids:
                V.append((key, name, m['c'], m['s']))
            else:
                count['missing'].add(name)
        done = len(V) == len(p.faces)
        by = {}
        for c in p.col:
            by.setdefault('' if done else c[6], []).append(c[:6])
        box = [(k, b) for k, g in by.items() for b in merge(g)]
        M[n] = dict(V=V, done=done, box=box, ramps=p.ramps, lights=[] if n in B.get('dark', ()) or n in DARK else [c for c in lights(p) if n not in B.get('unlit', {}) or not B['unlit'][n](c)])
        return M[n]

    def body(n, x, y, z, rot, whole=False):
        """everything of one placed piece; whole = one box round all collision (containers), returns its referent"""
        q, R, o, ref = prep(n), ry(rot), np.array([x, z, -y]), None
        for key, name, c, s in q['V']:
            pic, _, tint = key.partition(':')
            X.open('MeshPart', key.replace(':', ' '), CF(o + R @ c, R @ turn) + V3('size', np.maximum(s, .05)) + V3('InitialSize', np.maximum(s, .05)) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[name] + Bo('Anchored', True) + Bo('CanCollide', False)
                   + Bo('CanQuery', False) + Bo('CanTouch', False) + (Bo('DoubleSided', True) if mesh_name(n, key) in two else '') + T('CollisionFidelity', 2) + T('RenderFidelity', 0) + T('Material', 288 if pic == 'Glow' else 272) + C8(LOOK['Glow'][1] if pic == 'Glow' else (1, 1, 1)) + Bo('CastShadow', pic not in ('Decal', 'Puddle', 'Glass', 'Glow')))
            if pic != 'Glow':
                maps = ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (k, ids['HZ_%s_%s' % (pic, v)]) for k, v in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R')) if 'HZ_%s_%s' % (pic, v) in ids)
                X.item('SurfaceAppearance', 'Look', T('AlphaMode', 1 if pic in CLEAR else 0) + C3('Color', TINT[tint] if tint else (1, 1, 1)) + maps)
            X.close()
            count['mesh'] += 1
        boxes = q['box']
        if whole and boxes:
            b = np.array([v[1] for v in boxes])
            boxes = [(boxes[0][0], (*b[:, :3].min(0), *b[:, 3:].max(0)))]
        soft = whole and not boxes                           # nothing to bump into (a body): the box is only there to be opened
        if soft:
            b = np.concatenate([a['pos'] for a in P[n].arrays().values()])
            boxes = [('Sheet', (*b.min(0), *b.max(0)))]
        for key, b in boxes:
            lo, hi = np.array(b[:3]), np.array(b[3:])
            mat, rgb = colour(key or 'Concrete')
            ref = X.item('Part', 'Hit' if whole else 'Solid', part(o + R @ (MAP @ ((lo + hi) / 2)), R, (hi - lo)[[0, 2, 1]], mat, rgb, 1. if q['done'] else 0., not soft))
            count['box'] += 1
        for b, up in q['ramps']:
            lo, hi = np.array(b[:3]), np.array(b[3:])
            along_y = abs(math.sin(math.radians(up))) > .7
            size = (hi - lo)[[0, 2, 1]] if along_y else (hi - lo)[[1, 2, 0]]
            X.item('WedgePart', 'Ramp', part(o + R @ (MAP @ ((lo + hi) / 2)), R @ ry(up + 90), size, *colour('Concrete'), 1. if q['done'] else 0.))
            count['box'] += 1
        for c in q['lights']:
            X.open('Part', 'Lamp', part(o + R @ c, R, (.4, .4, .4), 288, LOOK['Glow'][1], 1. if q['done'] else 0., False, False))
            X.item('PointLight', 'Light', C3('Color', B.get('tint', {}).get(n, (1., .74, .44))) + Fl('Brightness', 1.5) + Fl('Range', B.get('reach', {}).get(n, REACH.get(n, 22))) + Bo('Shadows', False))
            X.close()
        return ref
    X.open('Model', bid)
    X.open('Folder', 'Geometry')
    # sections of houses and squares of ground become models, small enough to stream and to be simplified far away
    core = [(q[1], q[2], q[5]) for q in B['puts'] if q[5].startswith('House') and re.fullmatch(r'\w+G|Passage', q[0])]
    G = {}
    for q in B['puts']:
        if q[5] in ('Containers', 'Doors'):
            continue
        own = [c for c in core if c[2] == q[5]]
        if own:
            c = min(own, key=lambda c: (c[0] - q[1]) ** 2 + (c[1] - q[2]) ** 2)
            k = '%s_%d' % (q[5], own.index(c) + 1)
        elif q[5] in ('Ground', 'Far', 'Canal', 'Shop', 'Garages') or q[5] in B.get('whole', ()):
            k = q[5]
        else:
            k = '%s_%d_%d' % (q[5], (q[1] + 720) // 180, (q[2] + 720) // 180)
        G.setdefault(k, []).append(q)
    for k in sorted(G):
        X.open('Model', k, T('LevelOfDetail', 4 if k not in ('Ground', 'Canal') and folder == 'blocks' else 0))
        for q in G[k]:
            body(*q[:5])
        X.close()
    if B.get('lamps'):                                       # light without a visible lamp: x, y, z, colour, brightness, range
        X.open('Model', 'Light')
        for x, y, z, c, b, r in B['lamps']:
            X.open('Part', 'Lamp', part((x, z, -y), ry(0), (.4, .4, .4), 288, c, 1., False, False))
            X.item('PointLight', 'Light', C3('Color', c) + Fl('Brightness', b) + Fl('Range', r) + Bo('Shadows', False))
            X.close()
        X.close()
    if B.get('extra'):                                       # things that come from other exporters
        B['extra'](X)
    if B.get('base'):
        X.open('Model', 'Base')
        for a, b, c, d, z, t in B['base']:
            X.item('Part', 'Base', part(((a + c) / 2, (z + t) / 2, -(b + d) / 2), ry(0), (c - a, t - z, d - b), 1360, (.16, .14, .11), 0., False, False))
        X.close()
    X.close()
    # markers
    X.open('Folder', 'Markers')
    F = {}
    for m in B['marks']:
        F.setdefault(m[0], []).append(m)
    for f, L in F.items():
        X.open('Folder', f)
        for _, n, x, y, z, sx, sy, sz, rot, kw in L:
            X.item('Part', n, part((x, z, -y), ry(rot), (sx, sz, sy), 272, dict(RadZones=(.4, 1, .3), Extractions=(.2, .6, 1), Anomalies=(.8, .3, 1)).get(f, (1, 1, 1)), 1., False, False), **kw)
        X.close()
    X.open('Folder', 'Containers')
    for i, q in enumerate(v for v in B['puts'] if v[5] == 'Containers'):
        X.n += 1
        ref, at = 'R%d' % X.n, len(X.out)
        X.out.append(None)
        hit = body(*q[:5], whole=True)
        if q[0] in LIDS:
            if LIDS[q[0]] not in P:
                import props
                P[LIDS[q[0]]] = props.ALL[LIDS[q[0]]]()
            X.open('Model', 'Lid')
            body(LIDS[q[0]], *q[1:5])
            X.close()
        X.out[at] = '<Item class="Model" referent="%s"><Properties><string name="Name">%s%d</string><Ref name="PrimaryPart">%s</Ref>%s%s</Properties>' % (ref, q[0], i + 1, hit, T('ModelStreamingMode', 1), attrs(dict(Type=q[0])))
        X.close()
    for t, x, y, z, sx, sy, sz, rot in B.get('furniture', ()):
        X.item('Part', t, part((x, z, -y), ry(rot), (sx, sz, sy), 272, (1, .8, .3), 1., False, False), Type=t)
    X.close()
    X.open('Folder', 'Doors')
    for i, (n, x, y, z, rot, _, swing, kind, w, h) in enumerate(q for q in B['puts'] if q[5] == 'Doors'):
        X.n += 1
        ref, at, R = 'R%d' % X.n, len(X.out), ry(rot)
        X.out.append(None)
        done = prep(n)['done']
        mat, rgb = colour(P[n].name.split('_')[1][:4] + ':')
        hit = X.item('Part', 'Leaf', part(np.array([x, z, -y]) + R @ (w / 2, h / 2 + .025, 0), R, (w - .1, h - .15, .24), mat, rgb, 1. if done else 0., True, not done))
        body(n, x, y, z, rot)
        X.out[at] = '<Item class="Model" referent="%s"><Properties><string name="Name">Door%d</string><Ref name="PrimaryPart">%s</Ref>%s%s</Properties>' % (ref, i + 1, hit, T('ModelStreamingMode', 1), attrs(dict(Swing=round(swing, 1), Kind=kind)))
        X.close()
    X.close(), X.close()
    # light and air
    X.open('Folder', 'Lighting', **B.get('lighting', LIGHTING))
    X.item('Atmosphere', 'Atmosphere', C3('Color', (.80, .69, .58)) + C3('Decay', (.55, .42, .33)) + Fl('Density', .36) + Fl('Offset', .1) + Fl('Glare', .35) + Fl('Haze', 1.9))
    X.item('BloomEffect', 'Bloom', Fl('Intensity', .35) + Fl('Size', 26) + Fl('Threshold', 1.7) + Bo('Enabled', True))
    X.item('ColorCorrectionEffect', 'Grade', Fl('Brightness', 0) + Fl('Contrast', .1) + Fl('Saturation', -.12) + C3('TintColor', (1, .965, .91)) + Bo('Enabled', True))
    X.item('SunRaysEffect', 'Rays', Fl('Intensity', .06) + Fl('Spread', .7) + Bo('Enabled', True))
    X.close(), X.close()
    X.out.append('</roblox>')
    out = os.path.join(HERE, 'out')
    os.makedirs(out, exist_ok=True)
    src, dst = os.path.join(out, bid + '.rbxmx'), os.path.join(ROOT, 'assets', folder, bid + '.rbxm')
    with open(src, 'w', encoding='utf8') as f:
        f.write(''.join(X.out))
    prj = os.path.join(out, bid + '.project.json')
    json.dump({'name': bid, 'tree': {'$path': bid + '.rbxmx'}}, open(prj, 'w'))
    r = subprocess.run([rojo(), 'build', prj, '-o', dst], cwd=ROOT, capture_output=True, text=True, timeout=300)
    count['missing'] = len(count['missing'])
    return dict(count, items=X.n, rojo=(r.stdout + r.stderr)[-400:], mb=os.path.getsize(dst) / 1e6 if os.path.exists(dst) else None)


def pictures():
    """copy of the pictures for the upload"""
    import shutil
    d = os.path.join(UP, 'Pictures')
    os.makedirs(d, exist_ok=True)
    src = os.path.join(HERE, 'out', 'tex')
    for f in os.listdir(src):
        if re.fullmatch(r'HZ_\w+_[CNR]\.png', f):
            shutil.copy2(os.path.join(src, f), d)
    return len(os.listdir(d))

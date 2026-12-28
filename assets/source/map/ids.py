"""python ids.py saved.rbxmx [more ...] [--csv pictures.csv ...] : reads the asset numbers of the imported meshes and pictures into ids.json.
Saved models: Kane's .rbxm files from "Saved back", turned into .rbxmx with rojo. Pictures: any table with a name (HZ_Brick_C) and a number per line.
Needs numpy (Blender's python has it)."""
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, 'ids.json')


def place(i):                                                # same grid as export.py
    return (float(i % 16) * 80 + (i // 16) * 6, 0., float(i // 16) * 95)


def main(args):
    ids = json.load(open(F)) if os.path.exists(F) else {}
    pics = args[args.index('--csv') + 1:] if '--csv' in args else []
    files = args[:args.index('--csv')] if '--csv' in args else args
    reg = json.load(open(os.path.join(HERE, 'meshes.json')))
    vec = lambda e, k: np.array([float(e.find(t).text) for t in k])
    for f in files:
        found = {}
        for it in ET.parse(f).iter('Item'):
            if it.get('class') != 'MeshPart':
                continue
            p = {e.get('name'): e for e in it.find('Properties')}
            name = re.sub(r'\.\d+$', '', p['Name'].text)
            link = next((p[k] for k in ('MeshId', 'MeshContent') if k in p), None)
            num = re.search(r'\d{6,}', ''.join(link.itertext()) if link is not None else '')
            if name not in reg or not num:
                print('skipped', p['Name'].text)
                continue
            cf = p['CFrame']
            found[name] = (int(num.group()), vec(cf, 'XYZ'), vec(cf, ['R%d%d' % (a, b) for a in range(3) for b in range(3)]).reshape(3, 3), vec(p.get('InitialSize', p.get('size')), 'XYZ'))
        assert found, f
        file = reg[next(iter(found))]['file']
        miss = [n for n in reg if reg[n]['file'] == file and n not in found]
        A = np.array([place(reg[n]['i']) for n in found])
        B = np.array([found[n][1] for n in found])
        A, B = A - A.mean(0), B - B.mean(0)
        k = np.linalg.norm(B) / np.linalg.norm(A)
        err = {d: np.abs(A * d * k - B).max() for d in ((1, 1, 1), (-1, 1, -1))}     # did the importer turn everything half round?
        W = min(err, key=err.get)
        turn = np.diag(W) @ next(iter(found.values()))[2]
        assert err[W] < 2 * k and np.allclose(turn, np.diag(np.diag(turn)), atol=.01), (err, turn)
        turn = [int(round(v)) for v in np.diag(turn)]
        assert ids.get('_turn', turn) == turn
        ids['_turn'] = turn
        for n, q in found.items():
            s = np.array(reg[n]['s'])
            big = s > .05
            r = q[3][big] / s[big]
            if np.ptp(r) > .03 * r.mean():
                print('odd size', n, q[3], s)
            ids[n] = q[0]
        print(os.path.basename(f), file, len(found), 'meshes, scale', round(float(k), 4), 'turn', turn, 'missing', miss)
    want = {f[:-4] for f in os.listdir(os.path.join(HERE, 'out', 'tex')) if f.endswith('.png')}
    for f in pics:
        for row in csv.reader(open(f, encoding='utf-8-sig')):
            t = ' '.join(row)
            n, i = re.search(r'HZ_\w+?_[CNR](?![A-Za-z0-9])', t), re.search(r'(?<!\d)\d{9,}(?!\d)', t)
            if n and i and n.group() in want:
                ids[n.group()] = int(i.group())
    print('pictures', len(want & set(ids)), 'of', len(want), 'missing', sorted(want - set(ids)))
    json.dump(ids, open(F, 'w'), indent=0, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1:])

"""python ids.py saved.rbxm [more ...] [--csv pictures.csv ...] : reads the asset numbers of the imported meshes and pictures into ids.json.
Saved models: the .rbxm files from "Saved back". Pictures: any table with a name (HZ_Brick_C) and a number per line.
Needs numpy (Blender's python has it)."""
import csv
import json
import os
import re
import sys
import numpy as np
import rbxm

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, 'ids.json')
MAPS = os.path.join(HERE, '..', '..', '..', 'src', 'shared', 'Config', 'MapPictures.luau')


def place(i):                                                # same grid as export.py
    return (float(i % 16) * 80 + (i // 16) * 6, 0., float(i // 16) * 95)


def main(args):
    ids = json.load(open(F)) if os.path.exists(F) else {}
    pics = args[args.index('--csv') + 1:] if '--csv' in args else []
    files = args[:args.index('--csv')] if '--csv' in args else args
    reg = json.load(open(os.path.join(HERE, 'meshes.json')))
    for f in files:
        found = {}
        for q in rbxm.meshparts(f):
            name, num = re.sub(r'\.\d+$', '', q['Name']), re.search(r'\d{6,}', q.get('MeshId', ''))
            if name not in reg or not num:
                print('skipped', q['Name'], q.get('MeshId'))
                continue
            found[name] = (int(num.group()), *q['CFrame'], q.get('InitialSize', q.get('size')))
        assert found, f
        file = reg[next(iter(found))]['file']
        miss = [n for n in reg if reg[n]['file'] == file and n not in found]
        A = np.array([place(reg[n]['i']) for n in found])
        B = np.array([found[n][1] for n in found])
        A, B = A - A.mean(0), B - B.mean(0)
        if len(found) == 1:                                  # a single mesh cannot show which way the importer turned it: same as the other files
            assert '_way' in ids, 'read a file with several meshes first'
            n, q = next(iter(found.items()))
            k, err = float(np.mean(q[3] / np.array(reg[n]['s']))), {tuple(ids['_way']): 0.}
        else:
            k = np.linalg.norm(B) / np.linalg.norm(A)
            err = {d: np.abs(A * d * k - B).max() for d in ((1, 1, 1), (-1, 1, -1))}     # did the importer turn everything half round?
        W = min(err, key=err.get)
        assert ids.setdefault('_way', list(W)) == list(W)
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
    icons = None
    want = {f[:-4] for f in os.listdir(os.path.join(HERE, 'out', 'tex')) if f.endswith('.png')}
    maps = {}
    for f in pics:
        for row in csv.reader(open(f, encoding='utf-8-sig')):
            t = ' '.join(row)
            n, i = re.search(r'HZ_\w+?_[CNR](?![A-Za-z0-9])', t), re.search(r'(?<!\d)\d{9,}(?!\d)', t)
            if n and i and n.group() in want:
                ids[n.group()] = int(i.group())
            m = re.search(r'HZ_Map_([A-Za-z]+?)(_Under)?(_Gray)?(?![A-Za-z0-9_])', t)
            if m and i:
                kind = 'under' if m[2] else 'top'
                maps[m[1], ('underGray' if m[2] else 'gray') if m[3] else kind] = i.group()
            m = re.search(r'HZ_Full_([A-Za-z]+)', t)
            if m and i:
                maps[m[1], 'full'] = i.group()
            if i and re.search(r'HZ_MapIcons', t):
                icons = i.group()
    if icons:
        c = open(MAPS, encoding='utf8').read()
        open(MAPS, 'w', encoding='utf8', newline='\n').write(re.sub(r'(\tIcons = )\d+', r'\g<1>' + icons, c))
    if maps:                                                 # minimap pictures go straight into the game's config
        c = open(MAPS, encoding='utf8').read()
        for (b, k), i in maps.items():
            c, n = re.subn(r'(\t%s = \{.*?\b%s = )\d+' % (b, k), r'\g<1>' + i, c)
            assert n == 1, (b, k)
        open(MAPS, 'w', encoding='utf8', newline='\n').write(c)
        print('minimap pictures', len(maps), 'still missing', len(re.findall(r'(?:top|under|gray|underGray|full) = 0\b', c)))
    print('pictures', len(want & set(ids)), 'of', len(want), 'missing', sorted(want - set(ids)))
    json.dump(ids, open(F, 'w'), indent=0, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1:])

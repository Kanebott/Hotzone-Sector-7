"""python ids.py HZ_TradingPost.rbxm uploads.csv : reads the asset numbers of the imported meshes and pictures into ids.json. Run with Blender's python (numpy)."""
import csv
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, '..', 'map'))
import rbxm


def main(model, *tables):
    F = os.path.join(HERE, 'ids.json')
    ids = json.load(open(F)) if os.path.exists(F) else {}
    reg = json.load(open(os.path.join(HERE, 'meshes.json')))
    for q in rbxm.meshparts(model):
        name, num = re.sub(r'\.\d+$', '', q['Name']), re.search(r'\d{6,}', q.get('MeshId', ''))
        if name not in reg or not num:
            print('skipped', q['Name'], q.get('MeshId'))
            continue
        size = q.get('InitialSize', q.get('size'))
        k = [a / b for a, b in zip(size, reg[name]['s'])]
        if max(k) - min(k) > .04 * max(k):
            print('odd size', name, size, reg[name]['s'])
        ids[name] = int(num.group())
    for f in tables:
        for row in csv.reader(open(f, encoding='utf-8-sig')):
            t = ' '.join(row)
            n, i = re.search(r'HZ_[A-Za-z]+_[CNRM](?![A-Za-z0-9])', t), re.search(r'(?<!\d)\d{9,}(?!\d)', t)
            if n and i:
                ids[n.group()] = int(i.group())
    json.dump(ids, open(F, 'w'), indent=0, sort_keys=True)
    want = set(reg) | {'HZ_Post%s_%s' % (r['set'], c) for r in reg.values() for c in 'CNRM'}
    print(len(want & set(ids)), 'of', len(want), 'missing', sorted(want - set(ids)))


if __name__ == '__main__':
    main(*sys.argv[1:])

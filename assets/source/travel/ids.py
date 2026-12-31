"""python ids.py HZ_Travel.rbxm : reads the asset numbers of the imported meshes into ids.json. Run with Blender's python (numpy). Then export.py"""
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, '..', 'map'))
import rbxm


def main(model):
    F = os.path.join(HERE, 'ids.json')
    ids, reg = json.load(open(F)) if os.path.exists(F) else {}, json.load(open(os.path.join(HERE, 'meshes.json')))
    for q in rbxm.meshparts(model):
        name, num = re.sub(r'\.\d+$', '', q['Name']), re.search(r'\d{6,}', q.get('MeshId', ''))
        if name not in reg or not num:
            print('skipped', q['Name'], q.get('MeshId'))
            continue
        k = [a / b for a, b in zip(q.get('InitialSize', q.get('size')), reg[name]['s']) if b > .05]
        if max(k) - min(k) > .04 * max(k):
            print('odd size', name, q.get('InitialSize'), reg[name]['s'])
        ids[name] = int(num.group())
    json.dump(ids, open(F, 'w'), indent=0, sort_keys=True)
    print(len(set(reg) & set(ids)), 'of', len(reg), 'missing', sorted(set(reg) - set(ids)))


if __name__ == '__main__':
    main(sys.argv[1])

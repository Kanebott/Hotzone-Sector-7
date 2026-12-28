"""blender -b --factory-startup --python check_names.py -- block_a block_b ...: a model name must mean the same shape in every block, or one block overwrites the other's upload"""
import hashlib, importlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export import mesh, mesh_name


reg, seen, bad = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'meshes.json'))), {}, 0
for b in sys.argv[sys.argv.index('--') + 1:]:
    B = importlib.import_module(b).build()
    for n in sorted({q[0] for q in B['puts']}):
        for key, a in B['P'][n].arrays().items():
            m, name = mesh(a), mesh_name(n, key)
            h = hashlib.md5(np.round(m['pos'], 2).tobytes() + m['idx'].tobytes() + np.round(m['uv'], 3).tobytes()).hexdigest()[:10]
            if seen.setdefault(name, (h, b))[0] != h:
                bad += 1
                print('CLASH', name, b, seen[name][1])
            if name in reg and reg[name]['h'] != h:
                print('  differs from the upload list:', name, b, reg[name]['file'])
print('clashes:', bad)

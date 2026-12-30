"""The upload files for all blocks in one go, so that new meshes of all blocks share a file: blender -b --factory-startup --python models_all.py [-- look]
With "look" it only says what would be new. Uploaded meshes stay as they are, changed ones get a new name (export.live)."""
import importlib
import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export

BLOCKS = dict(north='ResidentialNorth', hospital='Hospital', factory='Factory', school='School', station='Station', market='Market', military='Military', sewers='Sewers')
try:
    P, puts = {}, set()
    for m, b in BLOCKS.items():
        M = importlib.import_module('block_' + m)
        B = M.build()
        for p in M.ground(B['foot']):
            B['P'][p.name] = p
            B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
        export.finish(B)
        n = [q for q in B['puts'] if q[5] == 'Doors']
        print(b, 'doors', len(n), 'wood', sum(q[7] == 'Wood' for q in n))
        P.update(B['P'])
        puts |= {q[0] for q in B['puts']}
    reg = export.load('meshes.json')
    if 'look' in sys.argv:
        import hashlib
        import numpy as np
        L = []
        for n in sorted(puts):
            for key, a in P[n].arrays().items():
                g, name = export.mesh(a), export.live(reg, export.mesh_name(n, key))
                h = hashlib.md5(np.round(g['pos'], 2).tobytes() + g['idx'].tobytes() + np.round(g['uv'], 3).tobytes()).hexdigest()[:10]
                if name not in reg or reg[name]['h'] != h:
                    L.append(name)
        print('new or changed', len(L), L)
    else:
        print(export.models(dict(P=P, puts=[(n,) for n in puts])))
except Exception:
    traceback.print_exc()
    os._exit(1)

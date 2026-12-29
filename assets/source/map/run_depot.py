"""python run_depot.py [models]: writes assets/lobby/Depot7.rbxm, and with "models" also the upload files."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depot
import export

B = depot.build()
if 'models' in sys.argv:
    print(export.models(B, first=32)[1])               # 30 belongs to the floors of the maps, 31 to the arsenal
print(export.block(B, 'Depot7', folder='lobby'))
t = {n: p.tris() for n, p in B['P'].items()}
print('triangles', sum(t[q[0]] for q in B['puts']), 'pieces', len(B['puts']))

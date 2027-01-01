"""python run_depot.py [models]: writes assets/lobby/Depot7.rbxm, and with "models" also the upload files."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depot
import export
import props

B = depot.build()
if 'models' in sys.argv:
    P = dict(B['P'], Crate=props.ALL['Crate'](), CrateLid=props.ALL['CrateLid']())      # the loot crate of the maps comes along
    print(export.models(dict(P=P, puts=B['puts'] + [('Crate',), ('CrateLid',)]), first=90)[1])
print(export.block(B, 'Depot7', folder='lobby'))
t = {n: p.tris() for n, p in B['P'].items()}
print('triangles', sum(t[q[0]] for q in B['puts']), 'pieces', len(B['puts']))

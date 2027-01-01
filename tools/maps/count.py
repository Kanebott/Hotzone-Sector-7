import sys,collections; sys.path.insert(0,'.')
import importlib, export
m=sys.argv[-1]; B=importlib.import_module('block_'+m).build()
c=collections.Counter(q[0] for q in B['puts'] if q[5]=='Containers')
print('##',m,sum(c.values()),dict(c))

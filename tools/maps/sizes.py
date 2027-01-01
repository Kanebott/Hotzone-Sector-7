import sys;sys.path.insert(0,sys.argv[sys.argv.index('--')+1])
import numpy as np,props,interior,market,works,rail,mil,town,under,exits,civic
for n in sorted(props.ALL):
    p=props.ALL[n]()
    a=np.concatenate([f[0] for F in p.faces.values() for f in F]);lo,hi=a.min(0),a.max(0)
    print('%s[%.1f..%.1f|%.1f..%.1f|%.1f..%.1f]%s%d'%(n,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],'' if p.col else 'nocol ',p.tris()),end='; ')

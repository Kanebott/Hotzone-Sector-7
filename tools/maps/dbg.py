import sys;sys.path.insert(0,'.')
import places_homes as h
b=h.Bathhouse()
for p in b.parts:
    for c in p.col:
        if c[3]>38.6 and c[0]<43 and c[4]>0 and c[1]<9: print(getattr(p,'name',''),[round(float(v),1) for v in c[:6]],c[6:])

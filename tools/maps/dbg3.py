import sys;sys.path.insert(0,sys.argv[-1])
import places_town as t, inspect
b=t.Bank()
print(len(b.parts),[p.name if hasattr(p,'name') else type(p) for p in b.parts])
for i,p in enumerate(b.parts):
    p=p if hasattr(p,'col') else p[0]
    for c in list(p.col)+[('R',)+tuple(r[0])+(r[1],) for r in p.ramps]:
        q=c[1:7] if c[0]=='R' else c
        if q[0]<-27.5 and q[3]>-31 and q[1]<2 and q[4]>-6 and q[5]>5.5: print(i,c)

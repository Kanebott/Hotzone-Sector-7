import sys;sys.path.insert(0,sys.argv[-1])
import places_town as t
b=t.Bank()
for r in b.parts[0].ramps: print('ramp',r)
for c in b.parts[0].col+b.parts[1].col:
    if c[0]<-27.5 and c[3]>-31 and c[1]<3 and c[4]>-3 and c[2]<17 and c[5]>5.5: print(c)

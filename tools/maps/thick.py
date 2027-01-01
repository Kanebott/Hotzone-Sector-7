import sys;sys.path.insert(0,sys.argv[-2])
import importlib,inspect,numpy as np
M=importlib.import_module(sys.argv[-1])
for n,v in vars(M).items():
    if inspect.isfunction(v) and n[0].isupper() and v.__module__==M.__name__:
        for p in v().parts:
            for k,F in p.faces.items():
                if k.split(':')[0] not in('Parquet','Wood','Sheet','Ground','Tiles','Concrete','Asphalt','Walk','Stone','Felt'):continue
                A={};L=[]
                for f in F:
                    P=np.array(f[0]);L.append(P)
                    if np.ptp(P[:,2])<.01:
                        a=abs(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))/2
                        z=round(float(P[0,2]),1);A[z]=A.get(z,0)+a
                Q=np.concatenate(L);h=np.ptp(Q[:,2])
                b={z:int(a) for z,a in A.items() if a>150}
                if b and h>1.6: print('T',p.name,k,'height',round(float(h),1),b)

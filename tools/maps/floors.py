import sys;sys.path.insert(0,'.')
from check_block import *
import collections,re
S=set('Parquet Wood Sheet Ground Leaf Rust Water Puddle Tiles Concrete Asphalt Walk Stone Felt'.split())
root=ET.parse('out/%s.rbxmx'%sys.argv[1]).getroot().find('Item')
kids={props(k)['Name'].text:k for k in root.findall('Item')}
F=[];names=collections.Counter()
for it in kids['Geometry'].iter('Item'):
    if it.get('class')!='MeshPart':continue
    p=props(it);n=p['Name'].text;names[n]+=1
    if re.match('[A-Za-z]*',n).group() not in S:continue
    c,R,s=geo(p)
    if s[1]>1.6 or s[0]<1.5 or s[2]<1.5 or abs(R[1,1])<.98:continue
    F.append((c,R,s,n))
C=np.array([f[0] for f in F]);RR=np.array([f[1] for f in F]);SS=np.array([f[2] for f in F])
print(len(F),names.most_common(4))
bad=[];t=0
for f in kids['Markers'].findall('Item'):
    if props(f)['Name'].text not in('PlayerSpawns','MutantSpawns','Containers'):continue
    for m in f.findall('Item'):
        p=props(m)
        if m.get('class')=='Model': p=props([k for k in m.findall('Item') if k.get('referent')==p['PrimaryPart'].text][0])
        c,R,s=geo(p);t+=1
        q=np.einsum('nji,nj->ni',RR,c-(0,s[1]/2,0)-C)
        if not ((abs(q)<=SS/2+(0,.7,0)).all(1)).any(): bad.append((props(m)['Name'].text,c[0],c[1]-s[1]/2,-c[2]))
print('unknown',len(bad),'of',t)
H=collections.Counter((round(float(b[2]),1),int(b[1]//60*60),int(b[3]//60*60)) for b in bad)
for k,n in H.most_common(40): print(n,'z',k[0],'x',k[1],'y',k[2])

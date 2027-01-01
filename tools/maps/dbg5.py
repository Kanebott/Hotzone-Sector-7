import sys;sys.path.insert(0,'.')
from check_block import *
root=ET.parse('out/Market.rbxmx').getroot().find('Item')
for it in root.iter('Item'):
    if it.get('class') not in('Part','WedgePart','MeshPart'):continue
    p=props(it)
    if p['CanCollide'].text!='true':continue
    c,R,s=geo(p)
    if abs(c[0]-86)<6 and abs(c[2]+260)<9 and it.get('class')=='WedgePart':
        print(c,s);print(R)
        lo=np.floor(c-np.abs(R)@(s/2)).astype(int);hi=np.ceil(c+np.abs(R)@(s/2)).astype(int)
        for z in range(lo[2],hi[2]):
            print(z,[ (y) for y in range(lo[1],hi[1]) if (lambda q:(abs(q)<=s/2+1e-4).all() and q[1]/s[1]<=q[2]/s[2]+.001)((np.array([c[0],y+.5,z+.5])-c)@R)])

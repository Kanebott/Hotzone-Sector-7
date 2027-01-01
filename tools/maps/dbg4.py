import sys;sys.path.insert(0,'.')
from check_block import *
root=ET.parse('out/Market.rbxmx').getroot().find('Item')
X,Z=115-29,-(262-0)
for it in root.iter('Item'):
    if it.get('class') not in('Part','WedgePart','MeshPart'):continue
    p=props(it)
    if p['CanCollide'].text!='true':continue
    c,R,s=geo(p)
    e=np.abs(R)@(s/2)
    if abs(c[0]-X)<e[0]+1.5 and abs(c[2]-Z)<e[2]+4 and c[1]+e[1]>4.5: print(it.get('class'),p['Name'].text,np.round(c,1),np.round(s,1),np.round(R[:,2],1))

import sys;sys.path.insert(0,'.')
from check_block import *
root=ET.parse('out/%s.rbxmx'%sys.argv[1]).getroot().find('Item')
P=np.array(list(map(float,sys.argv[2:5])))
def rec(it,path):
    for k in it.findall('Item'):
        p=props(k);n=path+'/'+p['Name'].text
        if k.get('class') in('Part','WedgePart','MeshPart') and p['CanCollide'].text=='true':
            c,R,s=geo(p);q=abs((P-c)@R)
            if (q<s/2+(2,1.8,2)).all(): print(n,np.round(c,1),np.round(s,1),R[0].round(1))
        rec(k,n)
rec(root,'')

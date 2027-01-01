import bpy,numpy as np
U="C:/Users/joese/OTD/hotzone-maps/UPLOAD TO ROBLOX/Minimap/"
def L(n):
    i=bpy.data.images.load(U+n);i.colorspace_settings.name='Non-Color';return np.array(i.pixels[:],np.float32).reshape(-1,4)
a,b=L('HZ_Map_Market.png'),L('HZ_Map_Market_Gray.png')
l=np.round(a[:,:3]@[.299,.587,.114]*255).astype(int);g=np.round(b[:,0]*255)
for v in range(0,256,12):
    k=l==v
    if k.any(): print('FIT',v,g[k].min(),np.round(g[k].mean(),2),g[k].max())

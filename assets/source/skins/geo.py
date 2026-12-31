"""blender -b --factory-startup --python geo.py -- weaponsdir outdir : maps of each weapon that the skins are painted with"""
import sys,os,bpy,numpy as np,time
W,OUT=sys.argv[-2:]
sys.path.insert(0,W)
import kit,guns
from make import MAKE
R=2048
ORDER=['blue','park','steel','dark','poly','bake','wood','walnut','ash','red','olive','leather','white','brass','strap','sand']
def nodes(m,idx,part):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=lambda k,**kw:_n(t,k,kw);L=t.links.new
    g=N('Geometry') if False else t.nodes.new('ShaderNodeNewGeometry')
    out=t.nodes.new('ShaderNodeOutputMaterial')
    def em(name,sock=None,val=None):
        e=t.nodes.new('ShaderNodeEmission');e.name=name
        if sock is not None:L(sock,e.inputs[0])
        else:e.inputs[0].default_value=val
    def vm(op,*a):
        n=t.nodes.new('ShaderNodeVectorMath');n.operation=op
        for i,x in enumerate(a):
            if hasattr(x,'is_output'):L(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        return n
    em('P',g.outputs['Position'])
    b=t.nodes.new('ShaderNodeBevel');b.samples=16;b.inputs[0].default_value=2.2
    em('S',b.outputs[0])            # softened normal
    em('T',g.outputs['Normal'])
    dot=vm('DOT_PRODUCT',g.outputs['Normal'],b.outputs[0])
    ao=t.nodes.new('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=9.
    a2=t.nodes.new('ShaderNodeAmbientOcclusion');a2.samples=16;a2.inputs['Distance'].default_value=45.
    c=t.nodes.new('ShaderNodeCombineColor');L(dot.outputs['Value'],c.inputs[0]);L(ao.outputs['AO'],c.inputs[1]);L(a2.outputs['AO'],c.inputs[2])
    em('E',c.outputs[0])
    em('I',None,((idx+1)/32.,(part+1)/8.,1,1))
ONLY=[n for n in os.environ.get("HZ_ONLY","").split(",") if n]   # e.g. HZ_ONLY=Whisper,Submachine
def main():
    for name,fn in MAKE.items():
        if ONLY and name not in ONLY:continue
        t0=time.time()
        bpy.ops.wm.open_mainfile(filepath=W+'/baked/'+name+'.blend')
        base={o.name:o for o in bpy.data.objects if o.type=='MESH'}
        for o in [o for o in bpy.data.objects if o.type!='MESH']:bpy.data.objects.remove(o)
        for o in base.values():o.name='U_'+o.name
        k=getattr(guns,fn)();P=k.finish();parts=['Body','Bolt','Magazine'];objs=[]
        for p,o in P.items():
            u=bpy.data.objects['U_%s_%s'%(name,p)]
            mi=np.empty(len(o.data.polygons),int);o.data.polygons.foreach_get('material_index',mi)
            mats=[m.name.rstrip('^') for m in o.data.materials]
            u.data.materials.clear()
            for x in mats:
                m=bpy.data.materials.new('%s_%s'%(p,x));nodes(m,ORDER.index(x),parts.index(p));u.data.materials.append(m)
            u.data.polygons.foreach_set('material_index',mi);u.data.update();objs.append(u);bpy.data.objects.remove(o)
        kit.gpu();s=bpy.context.scene;s.cycles.use_denoising=False
        s.render.bake.margin=10;s.render.bake.margin_type='EXTEND';s.render.bake.use_clear=False
        res={}
        for ch,smp in (('P',4),('T',4),('S',48),('E',96),('I',1)):
            s.cycles.samples=smp
            img=bpy.data.images.new(ch,R,R,alpha=False,float_buffer=True);img.colorspace_settings.name='Non-Color';img.generated_color=(0,0,0,1)
            for o in objs:
                for m in o.data.materials:
                    t=m.node_tree;n=t.nodes.get('target') or t.nodes.new('ShaderNodeTexImage');n.name='target';n.image=img;t.nodes.active=n
                    t.links.new(t.nodes[ch].outputs[0],[x for x in t.nodes if x.type=='OUTPUT_MATERIAL'][0].inputs[0])
            bpy.ops.object.select_all(action='DESELECT')
            for o in objs:o.select_set(True)
            bpy.context.view_layer.objects.active=objs[0]
            if ch=='I':s.cycles.samples=1;
            bpy.ops.object.bake(type='EMIT')
            a=np.empty(R*R*4,np.float32);img.pixels.foreach_get(a);res[ch]=a.reshape(R,R,4)[...,:3].copy()
        np.savez(OUT+'/geo_%s.npz'%name,P=res['P'],T=res['T'].astype(np.float16),S=res['S'].astype(np.float16),E=res['E'].astype(np.float16),
            mat=(np.round(res['I'][...,0]*32)-1).astype(np.int8),part=(np.round(res['I'][...,1]*8)-1).astype(np.int8),mask=res['I'][...,2]>.5)
        # guide: straight side view of the pieces
        uv=res['I'][...,2]>.5
        d=[0,0]
        for o in objs:
            co=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',co)
        print('@@',name,round(time.time()-t0,1),'cover',uv.mean().round(3),'lo',res['P'][uv].min(0).round(1),'hi',res['P'][uv].max(0).round(1),flush=True)
main()

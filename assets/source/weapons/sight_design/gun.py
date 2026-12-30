import sys,os,math,json
sys.path[:0]=['/tmp/w/src/arsenal','/tmp/w/src/map','/tmp/w/src/weapons']
import bpy
from mathutils import Matrix,Vector
import kit,parts,close
import view_fn as V
def optic(kind,cup=False):
    k=kit.Kit(kind+'X')
    if kind=='RedDot':
        parts.foot(k,60); Z=36
        k.turn([(-14,20.4),(-14,23),(-13,23.8),(-7,23.8),(-6.5,22.6),(27,22.6),(27.5,24.2),(35,24.2),(36,23.4),(36,22.2),(-6,21.4),(-14,20.4)],'poly',z=Z,n=64,smooth=30)
        k.turn([(56,9),(60,11),(68,11),(70,9)],'poly',at=0,axis='z',n=24),k.turn([(20,9),(30,10.5),(33,9)],'poly',at=0,z=36,axis='y',n=24)
        for a in range(0,360,18):   # grip on the adjusters
            pass
    elif cup:
        Z=44
        k.turn([(-152,17.6),(-160,18.6),(-161,20),(-160,23.5),(-157,24.5),(-141,24.5),(-139,22.8),(-139,17.6),(-152,17.6)],'dark',z=Z,n=128,smooth=30)
    else:
        return parts.scope()
    return k
def main():
    gun,opt,out,w,h,spp=sys.argv[1:4]+[int(v) for v in sys.argv[4:7]]
    frames=json.load(open(sys.argv[7]))   # [{G:[x,y,z,p,y,r] | , fov, name, cup}]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    objs=close.gun(gun)
    left='Cup' if gun=='Revolver' else 'Support'; right='Pistol'
    with bpy.data.libraries.load('/tmp/w/src/weapons/baked/Hands.blend') as (a,b): b.objects=['Hands_'+left,'Hands_'+right]
    for i in bpy.data.images:
        f=os.path.join(close.PIC,os.path.basename(i.filepath))
        if i.filepath and os.path.isfile(f): i.filepath=f
    for o in b.objects: s.collection.objects.link(o)
    if left=='Support': b.objects[0].location=(345,0,19)
    M=close.mount(gun,opt)
    full=close.made(optic(opt),M)
    cup=close.made(optic(opt,True),M) if opt=='Scope' else None
    # light like the street: low warm sun from the left front, cool sky
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True
    wd.node_tree.nodes['Background'].inputs[0].default_value=(.42,.5,.62,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
    L=bpy.data.lights.new('S','SUN'); L.energy,L.color,L.angle=3.6,(1,.78,.52),.05
    sun=bpy.data.objects.new('S',L); s.collection.objects.link(sun); sun.rotation_euler=(Vector((.35,-.75,-.55))).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera=cam
    cam.data.sensor_fit='VERTICAL'; cam.data.clip_start,cam.data.clip_end=3,1e6
    close.cpu(spp); s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.render.use_persistent_data=True
    s.render.resolution_x,s.render.resolution_y=w,h
    for f in frames:
        G=V.pose(*f['G']); v=V.GAME.inverted()@G.inverted()
        cam.matrix_world=Matrix.Translation(v.translation)@v.to_quaternion().to_matrix().to_4x4()
        cam.data.angle=math.radians(f['fov'])
        c=bool(f.get('cup'))
        if cup:
            for o in cup.children: o.hide_render=not c
            for o in bpy.data.objects:
                if o.type=='MESH' and o.parent!=cup: o.hide_render=c
        s.render.filepath='%s/%s.png'%(out,f['name']); bpy.ops.render.render(write_still=True)
main()

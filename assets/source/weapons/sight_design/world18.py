import bpy,sys,math,time
from mathutils import Vector
out,w,h,spp,mut=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
fovs=[float(v) for v in sys.argv[6:]]
bpy.ops.wm.open_mainfile(filepath='/tmp/w/market.blend')
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True
s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=6
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
eye=Vector((70,170,5.2)); to=Vector((-190,173.1,-.3))
if mut!='-':
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath='/tmp/w/UTR/Models/'+mut)
    new=[o for o in bpy.data.objects if o not in before]
    for o in new: print(o.name,o.type,[round(v,2) for v in o.location],[round(v,2) for v in o.dimensions],[m.name for m in o.data.materials] if o.type=='MESH' else '')
    a=[o for o in new if o.type=='ARMATURE'][0]
    for o in new:
        if o.name.startswith('Icosphere'): o.hide_render=True
    a.rotation_mode='XYZ'; a.location=(-30,171.2,0); a.rotation_euler=(0,0,math.radians(float(__import__('os').environ.get('ROT','90'))))
    for b,r in (('armL',(0,0,0)),):
        pass
    a.scale=(1,1,1)
c=bpy.data.objects.new('C',bpy.data.cameras.new('C')); s.collection.objects.link(c); s.camera=c
c.location=eye; c.rotation_euler=(to-eye).to_track_quat('-Z','Y').to_euler()
c.data.sensor_fit='VERTICAL'; c.data.clip_end=5000; c.data.clip_start=.5
s.render.resolution_x,s.render.resolution_y=w,h; s.view_settings.exposure=.75
for f in fovs:
    t=time.time(); c.data.angle=math.radians(f); s.render.filepath='%s_%g.png'%(out,f); bpy.ops.render.render(write_still=True); print(f,time.time()-t,flush=True)

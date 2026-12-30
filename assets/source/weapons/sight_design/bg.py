import sys,os,math,time
sys.path.insert(0,'/tmp/w/src/map')
import bpy, importlib
from mathutils import Vector
import look_block, scene
t=time.time()
B=look_block.load(importlib.import_module(sys.argv[1]))
scene.light(sun=(58,0,-40),haze=0)
print('loaded',time.time()-t,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])

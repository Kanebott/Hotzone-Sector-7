"""blender -b --factory-startup --python snipers_upload.py : one model file with every mesh of the rifles, their attachments and the goggles that has no number yet,
UPLOAD TO ROBLOX/Snipers/HZ_Snipers.glb. The same .rbxm that Studio saves afterwards goes through weapons/ids.py, arsenal/ids.py and gear/ids.py."""
import importlib.util
import json
import os
import sys
import types
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, 'arsenal'), os.path.join(H, 'weapons'), os.path.join(H, 'map'), os.path.join(H, 'gear')]
import bpy
sys.modules.setdefault('hands', types.ModuleType('hands'))
os.environ.setdefault('HZ_OUT', os.path.join(H, 'out'))
spec = importlib.util.spec_from_file_location('weaponexport', os.path.join(H, 'weapons', 'export.py'))
wx = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, ['']
spec.loader.exec_module(wx)
load = lambda d: json.load(open(os.path.join(H, d, 'ids.json'))) if os.path.exists(os.path.join(H, d, 'ids.json')) else {}
M = []
for d, blend, name, scale in (*(('weapons', g, 'HZ_', wx.K) for g in ('MarksmanRifle', 'SniperRifle', 'HeavySniper')), ('arsenal', 'SniperParts', 'HZ_Arsenal_', wx.K), ('gear', 'NightVision', 'HZ_Gear_', 5 / 11.45 / 100)):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, d, 'baked', blend + '.blend'))
    wx.K = scale
    for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
        m = wx.arrays(o)
        assert len(m['idx']) < 20000, o.name
        if name + o.name not in load(d):
            M.append((name + o.name, m))
wx.mx.write_glb(os.path.join(wx.mx.UP, 'Snipers', 'HZ_Snipers.glb'), M)
print('@@', len(M), [(n, len(m['idx'])) for n, m in M])

"""python export.py [assets.csv ...] : from uploaded pictures to skins in the game. Needs only Python and rojo (or ROJO=<path>).
Reads HZS_<skin>_<C|N|R|M|E>,<asset id> out of the csv files into ids.json, then writes
  assets/weapons/Skins.rbxm            one SurfaceAppearance per finished skin (ReplicatedStorage.Skins)
  src/shared/Config/SkinArt.luau       which skins are finished; the others stay out of shop and crates"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
PICS = [os.path.join(ROOT, 'UPLOAD TO ROBLOX', *p) for p in (('Skin pictures',), ('Snipers', 'Pictures'))]
CHANNELS = dict(C='ColorMap', N='NormalMap', R='RoughnessMap', M='MetalnessMap')
GLOW = 2.2                                                   # same strength as in the renders


def main(*tables):
    F = os.path.join(HERE, 'ids.json')
    ids = json.load(open(F)) if os.path.exists(F) else {}
    for f in tables:
        for row in csv.reader(open(f, encoding='utf-8-sig')):
            t = ' '.join(row)
            n, i = re.search(r'HZS_[A-Z]+_[A-Za-z0-9]+_[CNRME](?![A-Za-z0-9])', t), re.search(r'(?<!\d)\d{9,}(?!\d)', re.sub(r'HZS_\w+', '', t))
            if n and i:
                ids[n.group()] = int(i.group())
    json.dump(ids, open(F, 'w', newline='\n'), indent=0, sort_keys=True)
    want = {f[:-4] for p in PICS for f in os.listdir(p) if f.startswith('HZS_') and f.endswith('.jpg')}
    keys = re.findall(r'^\t(\w+) = \{.*surface = true', open(os.path.join(ROOT, 'src', 'shared', 'Config', 'Skins.luau'), encoding='utf8').read(), re.M)
    out, ready = ['<roblox version="4"><Item class="Folder" referent="R0"><Properties><string name="Name">Skins</string></Properties>'], []
    for key in keys:
        maps = [c for c in 'CNRME' if 'HZS_%s_%s' % (key, c) in want]
        assert set('CNRM') <= set(maps), 'pictures missing for ' + key
        if any('HZS_%s_%s' % (key, c) not in ids for c in maps):
            continue
        ready.append(key)
        p = ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (CHANNELS[c], ids['HZS_%s_%s' % (key, c)]) for c in 'CNRM')
        if 'E' in maps:
            p += '<Content name="EmissiveMaskContent"><uri>rbxassetid://%d</uri></Content><float name="EmissiveStrength">%g</float><Color3 name="EmissiveTint"><R>1</R><G>1</G><B>1</B></Color3>' % (ids['HZS_%s_E' % key], GLOW)
        out.append('<Item class="SurfaceAppearance" referent="R%d"><Properties><string name="Name">%s</string><token name="AlphaMode">0</token>%s</Properties></Item>' % (len(ready), key, p))
    out.append('</Item></roblox>')
    with open(os.path.join(ROOT, 'src', 'shared', 'Config', 'SkinArt.luau'), 'w', newline='\n') as f:
        f.write('--!strict\n-- Written by assets/source/skins/export.py: the skins whose pictures are uploaded.\nlocal SkinArt: { [string]: boolean } = {\n%s}\n\nreturn table.freeze(SkinArt)\n' % ''.join('\t%s = true,\n' % k for k in ready))
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'Skins.rbxmx'), 'w').write(''.join(out))
        json.dump({'name': 'Skins', 'tree': {'$path': 'Skins.rbxmx'}}, open(os.path.join(d, 'Skins.project.json'), 'w'))
        subprocess.run([os.environ.get('ROJO', 'rojo'), 'build', os.path.join(d, 'Skins.project.json'), '-o', os.path.join(ROOT, 'assets', 'weapons', 'Skins.rbxm')], check=True, cwd=ROOT)
    missing = sorted(want - set(ids))
    print(len(ready), 'of', len(keys), 'skins ready;', len(missing), 'of', len(want), 'pictures without a number', missing[:8])


if __name__ == '__main__':
    main(*sys.argv[1:])

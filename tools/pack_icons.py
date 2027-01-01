"""Packs the menu pictures into four atlases for upload and writes where each one sits (Config/IconRects.luau).
Run after changing anything in assets/source/icons/png or art. Needs Pillow."""
import glob, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'assets', 'source', 'icons')
OUT = os.path.join(ROOT, 'UPLOAD TO ROBLOX', 'Menu pictures')
WEAPONS = 'AssaultRifle LightMachineGun BoltRifle Carbine Shotgun DoubleBarrel ServicePistol Revolver MachinePistol Knife Crowbar Axe'.split()
# What came with the sniper rifles has a sheet of its own, so the uploaded ones stay as they are: rifles on top, the rest below.
SNIPERS = 'RangerRifle SniperRifle FiftyCal'.split()
SNIPER_ITEMS = 'AmmoLight AmmoMedium AmmoHeavy ScopeShort ScopeVariable ScopeLong Bipod LongSuppressor HeavyBrake CheekRest NightVision'.split()
CELLS = {'items': (128, 128), 'weapons': (512, 170), 'art': (256, 340)}


def main():
    files = {os.path.basename(f)[:-4]: f for d in ('png', 'art') for f in glob.glob(os.path.join(SRC, d, '*.png'))}
    f = os.path.join(ROOT, 'src', 'shared', 'Config', 'IconRects.luau')
    more_keys = {q.split('=')[0].strip() for q in open(f) if '"more"' in q}
    groups = {
        'items': sorted(k for k, f in files.items() if os.sep + 'png' + os.sep in f and k not in WEAPONS + SNIPERS + SNIPER_ITEMS and k not in more_keys),
        'weapons': [k for k in WEAPONS if k in files],
        'art': sorted(k for k, f in files.items() if os.sep + 'art' + os.sep in f),
    }
    rects = {}
    os.makedirs(OUT, exist_ok=True)
    for name, keys in groups.items():
        w, h = CELLS[name]
        cols, rows = 1024 // w, 1024 // h
        assert len(keys) <= cols * rows, f'{name} atlas is full'
        atlas = Image.new('RGBA', (1024, 1024))
        for i, key in enumerate(keys):
            im = Image.open(files[key]).convert('RGBA')
            im.thumbnail((w - 4, h - 4), Image.LANCZOS)
            x, y = i % cols * w + (w - im.width) // 2, i // cols * h + (h - im.height) // 2
            atlas.paste(im, (x, y))
            rects[key] = (name, x, y, im.width, im.height)
        atlas.save(os.path.join(OUT, f'HZ_Menu_{name.title()}.png'), optimize=True)
    atlas = Image.new('RGBA', (1024, 1024))
    for keys, w, h, top in ((SNIPERS, 512, 170, 0), (SNIPER_ITEMS, 256, 226, 340)):
        for i, key in enumerate(keys):
            im = Image.open(files[key]).convert('RGBA')
            im.thumbnail((w - 4, h - 4), Image.LANCZOS)
            cols = 1024 // w
            x, y = i % cols * w + (w - im.width) // 2, top + i // cols * h + (h - im.height) // 2
            atlas.paste(im, (x, y))
            rects[key] = ('snipers', x, y, im.width, im.height)
    atlas.save(os.path.join(OUT, '..', 'Snipers', 'Pictures', 'HZ_Menu_Snipers.png'), optimize=True)
    f = os.path.join(ROOT, 'src', 'shared', 'Config', 'IconRects.luau')
    more = [q for q in open(f) if '"more"' in q]             # these come from assets/source/icons/more.py
    with open(os.path.join(ROOT, 'src', 'shared', 'Config', 'IconRects.luau'), 'w', newline='\n') as f:
        f.write('--!strict\n-- Written by tools/pack_icons.py: the atlas of each menu picture and its x, y, width and height there.\nlocal rects: { [string]: { any } } = {\n')
        taken = {q.split('=')[0].strip() for q in more}
        for key, (atlas, x, y, w, h) in sorted(rects.items()):
            if key in taken:
                continue
            f.write(f'\t{key} = {{ "{atlas}", {x}, {y}, {w}, {h} }},\n')
        f.writelines(more)
        f.write('}\nreturn rects\n')
    print({k: len(v) for k, v in groups.items()})


main()

"""Draws the two cut-corner panel pictures of the touch HUD and packs its button icons into one atlas.
Run after changing anything here or in assets/source/icons/hud. Needs Pillow.
The atlas order must match Config/HudArt.luau."""
import os
from PIL import Image, ImageDraw, ImageEnhance

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'assets', 'source', 'icons', 'hud')
OUT = os.path.join(ROOT, 'UPLOAD TO ROBLOX', 'HUD pictures')
ICONS = 'Run Duck Aim Bag Ping Bolt Reload Fire Heart Rad Weight Shield Exit Clock Crate Warn Mask Noise Money'.split()
CELL, COLS = 204, 5
# Pictures the inventory already has, used as they are.
BORROWED = {'Mask': 'MaskT2', 'Noise': 'Headset', 'Money': 'OldBanknotes'}
SIZE, CUT, UP = 256, 44, 4  # panel picture, its corner cut, supersampling


def outline(inset):
    """Top left and bottom right cut, the other two only nicked."""
    w = h = SIZE
    i, k = inset, CUT - inset * 0.42
    return [(k + i, i), (w - i - 10, i), (w - i, i + 10), (w - i, h - k - i), (w - k - i, h - i),
            (i + 10, h - i), (i, h - i - 10), (i, k + i)]


def panel(draw_on):
    im = Image.new('L', (SIZE * UP, SIZE * UP), 0)
    d = ImageDraw.Draw(im)

    def poly(points, value=255):
        d.polygon([(x * UP, y * UP) for x, y in points], fill=value)

    draw_on(d, poly)
    out = Image.new('RGBA', (SIZE, SIZE), (255, 255, 255, 0))
    out.putalpha(im.resize((SIZE, SIZE), Image.LANCZOS))
    return out


def fill(d, poly):
    poly(outline(1))


def lines(d, poly):
    w = h = SIZE
    c = CUT
    poly(outline(1))
    poly(outline(5), 0)
    poly(outline(12), 72)  # faint inner line
    poly(outline(14), 0)
    # heavy corner pieces
    poly([(1, c), (c, 1), (c + 44, 1), (c + 36, 11), (c + 4, 11), (11, c + 6), (11, c + 40), (1, c + 48)])
    poly([(w - 1, h - c), (w - c, h - 1), (w - c - 50, h - 1), (w - c - 42, h - 11), (w - c - 4, h - 11),
          (w - 11, h - c - 6)])
    for n in range(4):  # slashes, top right
        x = w - 88 + n * 18
        poly([(x, 36), (x + 12, 24), (x + 20, 24), (x + 8, 36)], 205)
    x = 24
    for n in range(7):  # bar code, bottom left
        poly([(x, h - 26), (x + 2 + n * 7 % 3 * 2, h - 26), (x + 2 + n * 7 % 3 * 2, h - 15), (x, h - 15)], 140)
        x += 8


def square(name):
    path = os.path.join(SRC, '..', 'png', BORROWED[name] + '.png') if name in BORROWED else os.path.join(SRC, f'Hud{name}.png')
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getbbox())
    alpha = im.getchannel('A')
    lit = ImageEnhance.Brightness(im.convert('RGB')).enhance(1.6 if name in ('Aim', 'Bolt') else 1.35).convert('RGBA')
    lit.putalpha(alpha)
    lit.thumbnail((CELL - 4, CELL - 4), Image.LANCZOS)
    cell = Image.new('RGBA', (CELL, CELL))
    cell.paste(lit, ((CELL - lit.width) // 2, (CELL - lit.height) // 2))
    return cell


def main():
    os.makedirs(OUT, exist_ok=True)
    panel(fill).save(os.path.join(OUT, 'HZ_Hud_PanelFill.png'), optimize=True)
    panel(lines).save(os.path.join(OUT, 'HZ_Hud_PanelLines.png'), optimize=True)
    atlas = Image.new('RGBA', (CELL * COLS, CELL * 4))
    for i, name in enumerate(ICONS):
        atlas.paste(square(name), (i % COLS * CELL, i // COLS * CELL))
    atlas.save(os.path.join(OUT, 'HZ_Hud_Icons.png'), optimize=True)


main()

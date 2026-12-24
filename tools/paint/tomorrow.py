"""What belongs to the second part: the wedding, their house, the cradle and the toys of the children. Each painter returns (picture, anchor); a pixel is one unit where not said otherwise."""
import numpy as np

import country as c
import land
import nature as n
import things as t
import village as v
from brush import Sheet, curve, grain, hexa, mix, noise, oval, smooth
from nature import BARK, WOOD
from shade import INK, block, box, closed, outline, plank
from things import BLUE, CREAM, GOLD, GREEN, IRON, PLUM, RED, WARM, rope, spokes
from wardrobe import CORAL, SKY

LINEN = ('#a9a08e', '#d3cab6', '#efe8d8', '#fbf7ec', '#ffffff')
STRAW = ('#7a5418', '#b98526', '#e2b04a', '#f6d48a', '#fff0c8')


# ---- the wedding ------------------------------------------------------------------------------------

def bow(sheet, x, y, r, tones=RED, seed=3):
    for side in (-1, 1):
        block(sheet, closed([(x, y), (x + side * r * .5, y - r * .5), (x + side * r, y - r * .34), (x + side * r * .96, y + r * .30), (x + side * r * .4, y + r * .30)], 30), tones, .62, seed, width=1.8)
        block(sheet, [(x, y), (x + side * r * .30, y + r * .20), (x + side * r * .72, y + r * 1.25), (x + side * r * .36, y + r * 1.15)], tones, .48, seed + 1, width=1.6)
    block(sheet, oval(x, y, r * .19, r * .20, 16), tones, .7, seed + 2, width=1.6)


def roses(width=120):
    """A bunch of red roses with a white ribbon."""
    sheet = Sheet(width, 140)
    x = width / 2
    for k in range(-3, 4):
        sheet.line(curve([(x + k * 3, 132), (x, 92), (x + k * 13, 46)], 14), hexa(c.STALK[1 + k % 2]), 5, 3)
    for dx, y in ((-38, 60), (38, 60), (-20, 78), (22, 76)):
        c.leaves_at(sheet, x + dx, y, 24, int(dx + 50))
    for k, (dx, y) in enumerate(((-34, 44), (34, 44), (-16, 22), (18, 22), (0, 50))):
        c.rose_at(sheet, x + dx, y, 17, k + 2)
    bow(sheet, x, 94, 20, LINEN)
    return sheet.picture(), (x, 132)


def bread(width=130):
    """The braided round bread of the feasts."""
    sheet = Sheet(width, 78)
    x, y = width / 2, 42
    crust = ('#6b3208', '#a85a18', '#d88c34', '#f2b965', '#ffe2a4')
    block(sheet, oval(x, y, x - 5, 32, 50), crust, .46, 3, width=2.2)
    for k, a in enumerate(np.linspace(0, 2 * np.pi, 13)[:-1]):
        px, py = x + np.cos(a) * (x - 24), y + np.sin(a) * 20
        block(sheet, oval(px, py, 16, 10, 24), crust, .60 + .10 * (k % 2), k, width=1.5)
    block(sheet, oval(x, y, 19, 10, 24), crust, .36, 8, width=1.6)
    return sheet.picture(), (x, 72)


def cake(width=150):
    """The cake of the wedding: three floors of cream, red roses and cherries, on a board."""
    sheet = Sheet(width, 178)
    x, low = width / 2, 170
    plank(sheet, box(x - 68, low - 10, x + 68, low), .6, 3, WOOD)
    pink = ('#b9546a', '#dd8093', '#f3b1bd', '#fbd9df', '#fff3f5')
    for k, (half, tall) in enumerate(((58, 46), (42, 40), (27, 34))):
        top = low - 10 - sum((46, 40, 34)[:k + 1])
        block(sheet, closed([(x - half, top + 6), (x, top), (x + half, top + 6), (x + half, top + tall - 4), (x, top + tall + 3), (x - half, top + tall - 4)], 60), LINEN, .72, k + 2, (-.5, 0), width=2.2)
        for i, dx in enumerate(np.linspace(-half + 9, half - 9, 7 - 2 * k)):
            block(sheet, closed([(x + dx - 9, top + 3), (x + dx + 9, top + 3), (x + dx + 5, top + 17 + 5 * (i % 2)), (x + dx - 5, top + 17 + 5 * (i % 2))], 20), pink, .62, i, width=1.3)
        for dx in (-half + 12, half - 12):
            c.rose_at(sheet, x + dx, top + tall - 10, 9, k + int(dx + 60))
    for dx in (-13, 0, 13):
        sheet.line(curve([(x + dx, 44), (x + dx + 3, 30), (x + dx + 9, 24)], 8), hexa(c.STALK[1]), 2.4)
        block(sheet, oval(x + dx, 47, 8, 8, 24), RED, .62, int(dx + 20), width=1.6)
    return sheet.picture(), (x, low)


def rainbow(radius=512):
    """A rainbow in watercolour: colours that run into each other, a second one outside it, faint and turned round. Its ends fade."""
    width, tall = 2 * radius + 8, round(radius * .90)
    y, x = np.mgrid[0:tall, 0:width].astype(np.float32)
    dx, dy = x - width / 2, radius - y
    far, high = np.hypot(dx, dy) + noise(tall, width, 90, 7, 1, 3) * 2.2, np.degrees(np.arctan2(dy, np.abs(dx)))
    tones = np.array([hexa(tone) for tone in ('#e8637a', '#f4935f', '#fbd06a', '#a6d77c', '#6cc5c4', '#6f9fe0', '#a98be0')])

    def bow(outer, wide, turned=False):
        # Every colour has its own broad stroke, and only the edge between two of them is wet.
        t = np.clip((outer - far) / wide, 0, 1)
        t = (1 - t if turned else t) * (len(tones) - 1)
        k = np.minimum(t.astype(int), len(tones) - 2)
        return mix(tones[k], tones[k + 1], smooth(.12, .88, t - k)[..., None]), smooth(outer, outer - wide * .16, far) * smooth(outer - wide, outer - wide * .80, far)

    inner, wide = radius * .87, radius * .150
    color, main = bow(inner, wide)
    second, faint = bow(radius - 4, radius * .075, True)
    paint = 1 + noise(tall, width, 46, 11, 2, 4) * .16
    main, faint = main * .80 * paint, faint * .20 * paint
    # Under the bow the sky is lighter.
    light = .20 * smooth(inner - wide * 2.6, inner - wide * .9, far) * (far < inner - wide * .5)
    ends = smooth(13, 42, high)
    alpha = np.clip(np.maximum(np.maximum(main, faint), light * (1 - main)) * ends, 0, 1)
    rgb = np.where((faint > main)[..., None], second, color)
    rgb = mix(hexa('#fff6de'), rgb, np.clip(np.maximum(main, faint * 4) / .30, 0, 1)[..., None])
    rgb = np.clip(rgb + grain(tall, width, 9, .035), 0, 1)
    return np.dstack([rgb, alpha]).astype(np.float32), (width / 2, radius)


def shelter(width=470, tall=440):
    """A roof of shingles on four posts, with a bench under it."""
    sheet = Sheet(width, tall)
    x, low = width / 2, tall - 5
    for dx in (-128, 128):
        plank(sheet, box(x + dx - 9, low - 270, x + dx + 9, low - 12), .36, int(dx + 200), BARK, False)
    plank(sheet, box(x - 124, low - 74, x + 124, low - 58), .58, 5, WOOD)
    for dx in (-100, 100):
        plank(sheet, box(x + dx - 8, low - 58, x + dx + 8, low - 8), .4, int(dx + 300), BARK, False)
    for dx in (-176, 176):
        t.carved(sheet, x + dx, low, low - 282, 26)
        side = 1 if dx < 0 else -1
        sheet.line([(x + dx, low - 210), (x + dx + side * 62, low - 272)], hexa(INK), 15)
        sheet.line([(x + dx, low - 210), (x + dx + side * 62, low - 272)], hexa(WOOD[2]), 10)
    plank(sheet, box(x - 204, low - 292, x + 204, low - 268), .55, 8, WOOD)
    v.rhombs(sheet, [(x + dx, low - 280) for dx in range(-180, 181, 40)], 7, (RED[2], LINEN[3]))
    v.roof(sheet, [(x - 96, 12), (x + 96, 12), (x + 228, low - 284), (x - 228, low - 284)], 14)
    return sheet.picture(), (x, low)


def table(width=520):
    """The long table in the yard: a white cloth with red signs, breads, candles and roses."""
    sheet = Sheet(width, 190)
    low, top = 184, 84
    for x in (46, width - 46):
        plank(sheet, box(x - 9, top, x + 9, low), .46, int(x), BARK, False)
    block(sheet, [(10, top), (width - 10, top), (width - 22, top + 62), (22, top + 62)], LINEN, .74, 4, width=2.2)
    for k, x in enumerate(np.arange(36, width - 24, 24)):
        sheet.poly([(x, top + 34), (x + 8, top + 44), (x, top + 54), (x - 8, top + 44)], hexa((RED[2], '#2b1d20')[k % 2]))
    plank(sheet, box(4, top - 9, width - 4, top + 3), .66, 3, WOOD)
    for x in (width * .22, width * .78):
        loaf, spot = bread(110)
        paste(sheet, loaf, x - 55, top - 80)
    for x in (width * .38, width * .62):
        block(sheet, box(x - 6, top - 50, x + 6, top - 8), CREAM, .7, 4, width=1.8)
        block(sheet, closed([(x - 6, top - 56), (x, top - 76), (x + 6, top - 56), (x, top - 50)], 20), t.WARM, .7, 5, ink='#a85a18', width=1.4)
    r, spot = roses(100)
    paste(sheet, r[:100], width / 2 - 50, top - 78)
    return sheet.picture(), (width / 2, low)


def paste(sheet, picture, x, y):
    """A finished picture on a sheet, its corner at x, y."""
    import cv2
    f = sheet.fine
    big = cv2.resize(np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]]), None, fx=f, fy=f, interpolation=cv2.INTER_LINEAR)
    x, y = int(round(x * f)), int(round(y * f))
    x0, y0 = max(0, -x), max(0, -y)
    h, w = min(big.shape[0], sheet.alpha.shape[0] - y), min(big.shape[1], sheet.alpha.shape[1] - x)
    big = big[y0:h, x0:w]
    a = big[..., 3]
    sheet.lay(np.where(a[..., None] > 1e-3, big[..., :3] / np.maximum(a[..., None], 1e-3), 0), np.clip(a, 0, 1), np.s_[y + y0:y + y0 + big.shape[0], x + x0:x + x0 + big.shape[1]])


def ribbon(opened=False, width=300, tall=400):
    """The road of a wedding is closed with a ribbon until the two have danced."""
    sheet = Sheet(width, tall)
    low = tall - 6
    for x in (30, width - 30):
        plank(sheet, box(x - 11, low - 340, x + 11, low), .56, int(x), WOOD, False, width=2.2)
        for k in range(8):
            y = low - 30 - k * 40
            sheet.line(curve([(x - 11, y), (x, y - 12), (x + 11, y - 18)], 8), hexa(RED[2]), 8)
        for k, (dx, dy) in enumerate(((-15, 6), (14, 0), (0, -16), (-2, 14))):
            c.leaves_at(sheet, x + dx, low - 346 + dy, 22, k + int(x))
        for k, (dx, dy) in enumerate(((-13, 2), (14, 4), (0, -14))):
            c.rose_at(sheet, x + dx, low - 346 + dy, 15, k + 1)
    if opened:
        for x, side in ((30, 1), (width - 30, -1)):
            block(sheet, closed([(x, low - 236), (x + side * 24, low - 170), (x + side * 14, low - 90), (x + side * 38, low - 20), (x + side * 16, low - 18), (x - side * 4, low - 90), (x + side * 4, low - 170)], 40), RED, .58, 6, width=2)
    else:
        for y in (low - 236, low - 130):
            sag = curve([(30, y), (width / 2, y + 26), (width - 30, y)], 30)
            block(sheet, np.vstack([sag - (0, 13), (sag + (0, 13))[::-1]]), RED, .60, int(y), width=2.2)
            for k in range(3, 28, 4):
                x, sy = sag[k]
                sheet.poly([(x, sy - 8), (x + 7, sy), (x, sy + 8), (x - 7, sy)], hexa(('#fff6e2', '#f3c961')[k // 4 % 2]))
        bow(sheet, width / 2, low - 212, 36)
    return sheet.picture(), (width / 2, low)


def fiddle(width=80):
    sheet = Sheet(width, 170)
    x = width / 2
    wood = ('#3a1408', '#7a3012', '#b85a22', '#e08e46', '#ffc98a')
    plank(sheet, box(x - 5, 16, x + 5, 90), .3, 3, BARK, False)
    block(sheet, closed([(x - 21, 84), (x, 74), (x + 21, 84), (x + 17, 108), (x + 28, 140), (x, 160), (x - 28, 140), (x - 17, 108)], 60), wood, .58, 4, width=2.4)
    for s in (-1, 1):
        sheet.line(curve([(x + s * 11, 106), (x + s * 14, 116), (x + s * 10, 128)], 10), hexa('#2b1208'), 3)
        sheet.poly(oval(x + s * 9, 20, 4, 3, 10), hexa(BARK[1]))
    for dx in (-3, 0, 3):
        sheet.line([(x + dx, 18), (x + dx, 146)], hexa('#f7ecd0'), 1.2)
    sheet.line([(x + 34, 12), (x + 22, 164)], hexa(INK), 6)
    sheet.line([(x + 34, 12), (x + 22, 164)], hexa(WOOD[3]), 3)
    return sheet.picture(), (x, 160)


def flute(width=150):
    sheet = Sheet(width, 56)
    plank(sheet, [(6, 34), (width - 14, 8), (width - 8, 22), (10, 48)], .66, 4, WOOD, width=2.4)
    for k in range(6):
        sheet.poly(oval(44 + k * 13, 34 - k * 2.4, 3.4, 3, 10), hexa(INK))
    sheet.line([(20, 30), (24, 45)], hexa(RED[2]), 6)
    return sheet.picture(), (width / 2, 48)


# ---- their house ------------------------------------------------------------------------------------

def old_home():
    """The house as they find it: grey, with holes in the roof and boards over the windows. A pixel is 1.6 units, as for all houses."""
    picture, anchor = v.home(v.LIME, 'none', v.WOOD, 5)
    grey = picture[..., :3].mean(axis=2, keepdims=True)
    dull = picture.copy()
    dull[..., :3] = (picture[..., :3] * .38 + grey * .62) * (.80, .78, .76)
    sheet = Sheet(picture.shape[1], picture.shape[0])
    for x, y, r in ((300, 150, 34), (470, 196, 28), (404, 104, 20)):
        block(sheet, closed([(x - r, y - r * .3), (x - r * .2, y - r * .7), (x + r, y - r * .4), (x + r * .7, y + r * .5), (x - r * .1, y + r * .7), (x - r * .8, y + r * .4)], 20), ('#14100f', '#241d1c', '#352b29'), .4, 3, width=2)
    for x in (222, 322, 548):
        for a in (-1, 1):
            plank(sheet, [(x - 46, 356 + a * 24), (x + 46, 356 - a * 24), (x + 48, 372 - a * 24), (x - 44, 372 + a * 24)], .5, x + a, WOOD, width=2)
    return over(dull, sheet.picture()), anchor


def over(under, top):
    """The second picture on the first."""
    return c.laid(under, top)


def new_home():
    """The same house, mended: warm windows, garlands of flowers, blue shutters."""
    return v.home(v.OCHRE, 'flowers', BLUE, 5, True)


def pane(width=110):
    """A new window."""
    sheet = Sheet(width, 130)
    x = width / 2
    block(sheet, box(6, 6, width - 6, 124), v.PALE, .8, 3, width=2.4)
    block(sheet, box(18, 18, width - 18, 112), v.GLASS, .66, 4, (-.6, -.6), width=2)
    sheet.line([(x, 18), (x, 112)], hexa(v.PALE[2]), 7)
    sheet.line([(18, 58), (width - 18, 58)], hexa(v.PALE[2]), 7)
    sheet.line([(28, 46), (40, 28)], hexa('#ffffff'), 5)
    return sheet.picture(), (x, 124)


def tools(width=140):
    """A wooden box with a hammer and a saw."""
    sheet = Sheet(width, 116)
    plank(sheet, [(86, 6), (98, 4), (92, 74), (80, 74)], .66, 3, WOOD, False)
    block(sheet, [(68, 4), (112, 0), (114, 18), (70, 22)], IRON, .5, 4, width=2)
    block(sheet, [(30, 20), (58, 26), (46, 78), (30, 78)], ('#6f7a84', '#a4aeb6', '#d2d9de', '#f2f5f7'), .6, 5, width=2)
    sheet.line(curve([(14, 62), (30, 34), (width - 30, 34), (width - 14, 62)], 20), hexa(INK), 10)
    sheet.line(curve([(14, 62), (30, 34), (width - 30, 34), (width - 14, 62)], 20), hexa(WOOD[3]), 6)
    plank(sheet, [(6, 58), (width - 6, 58), (width - 14, 110), (14, 110)], .56, 6, WOOD, width=2.4)
    return sheet.picture(), (width / 2, 110)


def cradle(width=230, child=None):
    """A wooden cradle on rockers; `child` is a pair of blanket tones when somebody sleeps in it."""
    sheet = Sheet(width, 190)
    x = width / 2
    rock = curve([(12, 158), (x, 196), (width - 12, 158)], 30)
    sheet.line(rock - (0, 8), hexa(INK), 15)
    sheet.line(rock - (0, 8), hexa(WOOD[2]), 10)
    plank(sheet, [(20, 34), (52, 20), (56, 150), (34, 154)], .44, 3, WOOD, False, width=2.2)
    block(sheet, closed([(40, 66), (80, 52), (150, 58), (width - 30, 74), (width - 32, 100), (44, 100)], 40), child or LINEN, .72, 5, width=2)
    if child:
        block(sheet, oval(74, 66, 20, 18, 30), ('#a8653f', '#d9966a', '#f4c096', '#ffdcbc'), .74, 6, width=1.8)
        for ex in (68, 81):
            sheet.line(curve([(ex - 4, 66), (ex, 69), (ex + 4, 66)], 8), hexa('#2a1710'), 2.2)
    plank(sheet, [(24, 88), (width - 24, 92), (width - 40, 158), (42, 158)], .60, 7, WOOD, width=2.4)
    for k in range(3):
        hx = 76 + k * 40
        sheet.poly(t.heart_line(hx, 126, 10), hexa((RED[2], PLUM[2], RED[2])[k]), False)
    return sheet.picture(), (x, 184)


def blanket(width=120, tones=CORAL):
    sheet = Sheet(width, 74)
    for k in range(3):
        block(sheet, closed([(8, 54 - k * 18), (14, 44 - k * 18), (width - 12, 42 - k * 18), (width - 6, 52 - k * 18), (width - 10, 66 - k * 18), (12, 68 - k * 18)], 30), tones, .56 + .08 * k, k + 3, width=2)
    for k in range(5):
        px = 22 + k * 19
        sheet.poly([(px, 12), (px + 6, 19), (px, 26), (px - 6, 19)], hexa(CREAM[3]))
    return sheet.picture(), (width / 2, 68)


def horse(width=150):
    """A rocking horse."""
    sheet = Sheet(width, 140)
    rock = curve([(8, 104), (width / 2, 144), (width - 8, 104)], 30)
    sheet.line(rock - (0, 6), hexa(INK), 12)
    sheet.line(rock - (0, 6), hexa(RED[2]), 7)
    for x in (48, 96):
        plank(sheet, box(x, 74, x + 12, 122), .5, x, WOOD, False)
    block(sheet, closed([(34, 62), (70, 54), (100, 56), (112, 28), (134, 22), (144, 40), (126, 50), (118, 84), (40, 86)], 60), WOOD, .66, 4, width=2.4)
    sheet.line(curve([(110, 18), (100, 40), (94, 56)], 12), hexa(BARK[1]), 11, 7)
    sheet.line(curve([(34, 64), (20, 78), (22, 98)], 12), hexa(BARK[1]), 11, 4)
    sheet.poly(oval(129, 33, 2.8, 2.8, 10), hexa(INK))
    block(sheet, closed([(60, 50), (90, 50), (94, 74), (58, 74)], 20), RED, .6, 5, width=2)
    return sheet.picture(), (width / 2, 134)


def room(tree=False):
    """Their room, seen as if one wall were away: the stove, a window on the winter night, a carpet, a lamp. A pixel is 1.6 units."""
    sheet = Sheet(760, 470)
    low, x0, x1, top = 460, 40, 720, 120
    block(sheet, box(x0, top, x1, low), v.OCHRE, .80, 4, (-.10, -.10), .06)
    v.bands(sheet, x0 + 4, x1 - 4, top + 4, low - 40, 'flowers')
    block(sheet, box(x0 + 18, top + 64, x1 - 18, low - 74), v.OCHRE, .84, 5, (-.05, -.05), .05, ink=None)
    plank(sheet, box(x0 - 6, low - 34, x1 + 6, low), .52, 6, WOOD, width=2.4)
    # The stove, with its bed of tiles.
    block(sheet, box(74, 214, 214, low - 30), v.LIME, .78, 7, (-.3, -.1), .06, width=2.6)
    block(sheet, box(96, top, 150, 216), v.LIME, .72, 8, (-.3, 0), .06, width=2.4)
    for r in range(3):
        for k in range(4):
            px, py = 92 + k * 35, 236 + r * 34
            sheet.poly([(px, py - 11), (px + 11, py), (px, py + 11), (px - 11, py)], hexa((BLUE[2], GREEN[2])[(r + k) % 2]))
            sheet.poly([(px, py - 5), (px + 5, py), (px, py + 5), (px - 5, py)], hexa('#ffffff'))
    block(sheet, closed([(112, low - 34), (112, low - 72), (144, low - 92), (176, low - 72), (176, low - 34)], 40), ('#7a1f0c', '#d2561c', '#ffa63a', '#ffe48c'), .7, 9, (0, .5), .2, width=3)
    # The window: snow outside.
    block(sheet, box(326, 190, 452, 326), v.PALE, .82, 10, width=2.4)
    block(sheet, box(338, 202, 440, 314), ('#1b2747', '#2c3f6c', '#4a6296'), .5, 11, (0, .5), .1, width=2)
    rng = np.random.default_rng(4)
    for _ in range(26):
        sheet.poly(oval(rng.uniform(342, 436), rng.uniform(206, 304), 2, 2, 8), hexa('#f4f8ff'))
    block(sheet, closed([(338, 314), (338, 296), (380, 290), (440, 300), (440, 314)], 20), ('#c5d3ea', '#e6eefa', '#ffffff'), .7, 12, width=1.2)
    sheet.line([(389, 202), (389, 314)], hexa(v.PALE[2]), 7)
    sheet.line([(338, 252), (440, 252)], hexa(v.PALE[2]), 7)
    for side in (-1, 1):
        block(sheet, closed([(389 + side * 8, 184), (389 + side * 78, 184), (389 + side * 74, 330), (389 + side * 52, 330), (389 + side * 44, 240)], 30), RED, .60, 13, width=2)
    # Shelf with plates, and a lamp.
    plank(sheet, box(530, 250, 690, 260), .6, 14, WOOD)
    for k, tones in enumerate((BLUE, RED, GREEN)):
        block(sheet, oval(560 + k * 48, 228, 21, 21, 30), CREAM, .8, k, width=2)
        sheet.ring(oval(560 + k * 48, 228, 14, 14, 30), hexa(tones[2]), 4)
    sheet.line([(500, top), (500, 152)], hexa(INK), 4)
    block(sheet, [(476, 176), (490, 150), (510, 150), (524, 176)], GOLD, .6, 15, width=2)
    sheet.poly(oval(500, 182, 9, 8, 14), hexa('#fff3c0'))
    # The carpet.
    block(sheet, [(250, low - 12), (690, low - 12), (720, low + 8), (222, low + 8)], RED, .56, 16, width=2)
    for k in range(13):
        px = 262 + k * 34
        sheet.poly([(px, low - 9), (px + 11, low - 2), (px, low + 5), (px - 11, low - 2)], hexa((CREAM[3], GOLD[2])[k % 2]))
    # The walls and the roof in section.
    for x in (x0, x1):
        plank(sheet, box(x - 13, top - 6, x + 13, low + 8), .44, int(x), BARK, False, width=2.6)
    v.roof(sheet, [(2, top + 14), (110, 14), (650, 14), (758, top + 14)], 7, v.SHINGLE, 13)
    plank(sheet, box(20, top + 4, 740, top + 22), .46, 18, BARK, width=2.4)
    return sheet.picture(), (380, low - 4)


# ---- the children -----------------------------------------------------------------------------------

def rattle(width=80):
    sheet = Sheet(width, 120)
    x = width / 2
    plank(sheet, box(x - 6, 56, x + 6, 108), .66, 3, WOOD, False)
    sheet.ring(oval(x, 108, 10, 9, 30), hexa(INK), 7)
    sheet.ring(oval(x, 108, 10, 9, 30), hexa(GOLD[2]), 4)
    block(sheet, oval(x, 36, 30, 29, 40), CORAL, .62, 4, width=2.4)
    for k in range(5):
        a = k * 1.256
        sheet.poly(oval(x + np.cos(a) * 17, 36 + np.sin(a) * 17, 5, 5, 12), hexa(CREAM[3]))
    return sheet.picture(), (x, 116)


def bear(width=110):
    sheet = Sheet(width, 136)
    x = width / 2
    fur = ('#4a2a12', '#7f4f26', '#b57d45', '#dcab72', '#f7d8a8')
    for s in (-1, 1):
        block(sheet, oval(x + s * 26, 122, 18, 12, 24), fur, .5, 3, width=2)
        block(sheet, oval(x + s * 34, 82, 11, 20, 24), fur, .52, 4, width=2)
        block(sheet, oval(x + s * 25, 16, 13, 13, 24), fur, .56, 5, width=2)
    block(sheet, oval(x, 94, 31, 33, 40), fur, .60, 6, width=2.2)
    block(sheet, oval(x, 40, 34, 31, 40), fur, .66, 7, width=2.2)
    block(sheet, oval(x, 50, 15, 12, 24), fur, .92, 8, width=1.4)
    sheet.poly(oval(x, 45, 5, 4, 12), hexa(INK))
    for s in (-1, 1):
        sheet.poly(oval(x + s * 13, 34, 3.4, 4, 12), hexa(INK))
    bow(sheet, x, 70, 15, RED)
    return sheet.picture(), (x, 132)


def swing(width=300, tall=430):
    """A swing on a wooden frame; the seat hangs by itself, so that it can move."""
    sheet = Sheet(width, tall)
    low = tall - 6
    for side in (-1, 1):
        x = width / 2 + side * 104
        plank(sheet, [(x - 8, 30), (x + 8, 30), (x + side * 32 + 9, low), (x + side * 32 - 9, low)], .54, int(x), WOOD, False, width=2.4)
    plank(sheet, box(20, 18, width - 20, 40), .60, 3, BARK, width=2.4)
    return sheet.picture(), (width / 2, low)


def seat(width=130, tall=330):
    sheet = Sheet(width, tall)
    for x in (20, width - 20):
        rope(sheet, [(x, 2), (x, tall - 16)], 6)
    plank(sheet, box(6, tall - 22, width - 6, tall - 6), .66, 4, WOOD, width=2.2)
    block(sheet, closed([(26, tall - 30), (width - 26, tall - 30), (width - 20, tall - 16), (20, tall - 16)], 20), CORAL, .64, 5, width=1.8)
    return sheet.picture(), (width / 2, 2)


def berries(width=116):
    """A small basket of wild strawberries."""
    sheet = Sheet(width, 100)
    x = width / 2
    sheet.line(curve([(16, 50), (30, 8), (width - 30, 8), (width - 16, 50)], 30), hexa(INK), 9)
    sheet.line(curve([(16, 50), (30, 8), (width - 30, 8), (width - 16, 50)], 30), hexa(GOLD[1]), 5)
    rng = np.random.default_rng(3)
    for k in range(16):
        px, py = 20 + (k % 8) * 11, 46 - 9 * (k // 8) - rng.uniform(0, 5)
        block(sheet, closed([(px - 7, py - 5), (px, py - 8), (px + 7, py - 5), (px, py + 9)], 16), RED, .64, k, width=1.2)
        sheet.line([(px - 4, py - 7), (px + 4, py - 7)], hexa(GREEN[2]), 3)
    block(sheet, [(10, 48), (width - 10, 48), (width - 22, 94), (22, 94)], GOLD, .44, 9, width=2.4)
    for k in range(3):
        sheet.line([(14 + k * 3, 58 + k * 12), (width - 14 - k * 3, 58 + k * 12)], hexa('#8a5a1c'), 2.2)
    return sheet.picture(), (x, 94)


def boat(width=130, tones=None):
    """A folded paper boat."""
    sheet = Sheet(width, 92)
    x = width / 2
    paper = tones or ('#8f9ab0', '#c3cad8', '#eceef3', '#ffffff')
    block(sheet, [(x, 6), (x + 32, 56), (x - 32, 56)], paper, .78, 3, (-.6, 0), width=2.2)
    sheet.line([(x, 8), (x, 56)], hexa(paper[1]), 2)
    block(sheet, [(4, 44), (30, 58), (width - 30, 58), (width - 4, 44), (width - 30, 86), (30, 86)], paper, .62, 4, (-.4, -.2), width=2.2)
    sheet.poly(t.heart_line(x, 71, 7), hexa(RED[2]), False)
    return sheet.picture(), (x, 86)


def dandelions(blown=False, width=270, tall=450):
    """Dandelions taller than people. When a child blows, the seeds fly and only the stalks are left, bent aside."""
    sheet = Sheet(width, tall)
    low = tall - 6
    for k, (dx, high, r) in enumerate(((-86, 300, 48), (84, 320, 50), (-34, 372, 56), (44, 236, 42), (8, 310, 46))):
        x = width / 2 + dx
        top = np.array([x + (dx * .3 if blown else 0), low - high * (.52 if blown else 1)])
        sheet.line(curve([(width / 2 + dx * .5, low), (x, low - high * .4), top], 20), hexa(c.STALK[0]), 11, 8)
        sheet.line(curve([(width / 2 + dx * .5, low), (x, low - high * .4), top], 20), hexa(c.STALK[3]), 7, 5)
        if not blown:
            for a in np.linspace(0, 2 * np.pi, 30)[:-1]:
                for f in (.62, 1):
                    p = top + np.array([np.cos(a + f), np.sin(a + f)]) * r * f
                    sheet.line([top, p], hexa('#f2f5ee'), 1.6)
                    sheet.poly(oval(*p, 6.4, 6.4, 10), hexa('#ffffff' if f == 1 else '#dfe6e6'))
        sheet.poly(oval(*top, 8, 8, 14), hexa('#8a6a34'))
    for k, side in enumerate((-1, 1, -1, 1, 1)):
        x = width / 2 + side * 20
        block(sheet, closed([(x, low), (x + side * 40, low - 50 - k * 8), (x + side * (92 + k * 6), low - 40 - k * 14), (x + side * 60, low - 14)], 30), c.STALK, .56 + .06 * k, k, width=1.8)
    return sheet.picture(), (width / 2, low)


def pram(whole=True, width=290):
    """The pram, before and after it was mended."""
    sheet = Sheet(width, 270)
    low = 262
    body = closed([(58, 110), (230, 110), (222, 168), (180, 196), (108, 196), (66, 168)], 60)
    sheet.line(curve([(226, 124), (262, 92), (282, 88)], 14), hexa(INK), 12)
    sheet.line(curve([(226, 124), (262, 92), (282, 88)], 14), hexa(IRON[3]), 7)
    if whole:
        block(sheet, closed([(58, 112), (54, 60), (92, 20), (140, 20), (150, 60), (146, 112)], 60), SKY, .56, 4, width=2.4)
        for k in range(3):
            sheet.line(curve([(146, 108), (120 - k * 22, 70 - k * 4), (96 - k * 16, 34 + k * 20)], 14), hexa(SKY[1]), 3)
        block(sheet, closed([(140, 110), (150, 94), (214, 98), (228, 112)], 30), CREAM, .7, 6, width=2)
    block(sheet, body, SKY, .62, 5, width=2.6)
    sheet.line([(62, 118), (228, 118)], hexa(CREAM[3]), 6)
    sheet.poly(t.heart_line(144, 156, 13), hexa(CREAM[3]), False)
    for a, b in (((108, 194), (196, 226)), ((180, 194), (92, 226))):
        sheet.line([a, b], hexa(INK), 10)
        sheet.line([a, b], hexa(IRON[3]), 5)
    for k, x in enumerate((92, 196)):
        if whole or k == 0:
            spokes(sheet, x, low - 36, 36, k + 4)
    return sheet.picture(), (width / 2, low)


def small_wheel(width=90):
    sheet = Sheet(width, width)
    spokes(sheet, width / 2, width / 2, 40, 5)
    return sheet.picture(), (width / 2, width - 6)


def hood(width=130):
    """The blue roof of the pram."""
    sheet = Sheet(width, 100)
    block(sheet, closed([(10, 92), (8, 46), (44, 8), (88, 8), (122, 50), (120, 92)], 60), SKY, .6, 4, width=2.4)
    for k in range(3):
        sheet.line(curve([(116, 88), (92 - k * 22, 54 - k * 4), (76 - k * 18, 18 + k * 16)], 14), hexa(SKY[1]), 3)
    sheet.line([(12, 88), (118, 88)], hexa(CREAM[3]), 6)
    return sheet.picture(), (width / 2, 94)


def kite(width=150):
    sheet = Sheet(width, 210)
    x = width / 2
    a, b, d, e = (x, 6), (width - 8, 72), (x, 186), (8, 72)
    m = (x, 72)
    for points, tones in (([a, b, m], RED), ([a, m, e], GOLD), ([m, b, d], PLUM), ([e, m, d], BLUE)):
        block(sheet, points, tones, .62, 4, width=2)
    outline(sheet, [a, b, d, e], INK, 3)
    for p, q in ((a, d), (e, b)):
        sheet.line([p, q], hexa(WOOD[1]), 4)
    return sheet.picture(), (x, 190)


def spool(width=90):
    sheet = Sheet(width, 84)
    for y in (8, 62):
        plank(sheet, box(6, y, width - 6, y + 14), .6, y, WOOD, width=2.2)
    block(sheet, box(20, 22, width - 20, 62), RED, .6, 4, width=2)
    for y in range(26, 62, 6):
        sheet.line([(20, y), (width - 20, y + 3)], hexa(RED[1]), 1.8)
    return sheet.picture(), (width / 2, 78)


def tail(width=130):
    """The tail of the kite: bows on a string."""
    sheet = Sheet(width, 90)
    path = curve([(8, 20), (44, 60), (82, 26), (122, 70)], 40)
    sheet.line(path, hexa(INK), 4)
    for k, i in enumerate((5, 14, 24, 34)):
        bow(sheet, *path[i], 14, (RED, GOLD, PLUM, BLUE)[k], k)
    return sheet.picture(), (width / 2, 84)


def fir_tree(lit=False):
    """The tree in the snow, before and after it was dressed."""
    picture, anchor = n.fir(560, 4, n.FIR)
    if not lit:
        return picture, anchor
    h, w = picture.shape[:2]
    sheet = Sheet(w, h)
    rng = np.random.default_rng(7)
    solid = picture[..., 3]
    for row in range(5):
        y = h * (.26 + row * .135)
        inside = np.flatnonzero(solid[int(y)] > .6)
        if not len(inside):
            continue
        a, b = inside[0] + 10, inside[-1] - 10
        sag = curve([(a, y), ((a + b) / 2, y + 24), (b, y - 4)], 30)
        sheet.line(sag, hexa(GOLD[3]), 4)
        for k, x in enumerate(np.linspace(a + 14, b - 14, 2 + row)):
            block(sheet, oval(x, y + 30 + rng.uniform(-6, 10), 11, 11, 24), (RED, GOLD, PLUM, BLUE)[(k + row) % 4], .62, k, width=1.8)
        for x, sy in sag[2:-2:5]:
            sheet.poly(oval(x, sy, 5, 5, 12), hexa('#fff6c4'))
    t.star(sheet, w / 2, h * .075, 34)
    return over(picture, sheet.picture()), anchor


def bauble(width=84):
    """A red glass ball for the tree."""
    sheet = Sheet(width, 100)
    x = width / 2
    sheet.ring(oval(x, 14, 8, 9, 24), hexa(GOLD[1]), 4)
    block(sheet, box(x - 9, 20, x + 9, 32), GOLD, .7, 3, width=1.8)
    block(sheet, oval(x, 62, 33, 33, 40), RED, .60, 4, (-.5, -.5), .06, width=2.4)
    for k in range(5):
        px = x - 24 + k * 12
        sheet.poly([(px, 56), (px + 6, 63), (px, 70), (px - 6, 63)], hexa(CREAM[3]))
    sheet.poly(oval(x - 13, 46, 7, 5, 14), hexa('#ffd9cf'))
    return sheet.picture(), (x, 95)


def garland(width=150):
    """Golden beads on a string, rolled up."""
    sheet = Sheet(width, 76)
    for k, (cy, r) in enumerate(((50, 62), (38, 50), (28, 38))):
        path = oval(width / 2, cy, r, 17, 26)
        sheet.ring(path, hexa(INK), 5)
        for x, y in path[::2]:
            block(sheet, oval(x, y, 6.5, 6.5, 14), (GOLD, WARM)[k % 2], .64, k, width=1.2)
    return sheet.picture(), (width / 2, 70)


def cloth(width=430):
    """The blanket on the hill, with bread and apples."""
    sheet = Sheet(width, 120)
    block(sheet, closed([(6, 92), (70, 66), (width - 60, 66), (width - 6, 94), (width - 80, 114), (60, 114)], 60), CORAL, .56, 3, width=2.2)
    for k in range(9):
        sheet.line([(70 + k * 36, 68), (38 + k * 44, 112)], hexa(CREAM[3]), 3)
    loaf, _ = bread(104)
    paste(sheet, loaf, 150, 28)
    fruit, _ = c.basket_of('apples', 104)
    paste(sheet, fruit[:104], 268, 0)
    return sheet.picture(), (width / 2, 110)

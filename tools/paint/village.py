"""Houses of the north and what stands around them. Each painter returns (picture, anchor). Winter lays snow on the roofs."""
import numpy as np

import land
from brush import Sheet, curve, hexa, mix, noise, oval, smooth
from nature import BARK, SNOW, WOOD, fir
from shade import INK, block, box, outline, plank, ramp, shaded
from things import BLUE, CREAM, GOLD, GREEN, PLUM, RED, WARM, rope, snow_on

LIME = ('#8f8a80', '#bdb6a8', '#dfd8c8', '#f5efe0', '#fffdf6')
SHINGLE = ('#2c2422', '#4a3d38', '#6c5b52', '#937f71', '#bba795')
ROCK = ('#5a544c', '#857c70', '#afa596', '#d4cbba', '#efe8d9')
SKY = ('#4f6680', '#86a0b8', '#b7cbdb', '#dfe9f0', '#f8fbfd')
OCHRE = ('#7d5a24', '#b58a42', '#dcb56c', '#f3d9a0', '#fdf2d4')
BRICK = ('#5c2618', '#8f4028', '#bd6641', '#dc9468', '#f5cba2')
PALE = ('#9aa3b0', '#c9d0d8', '#edf0f3', '#ffffff')
GLASS = ('#26323e', '#3d5364', '#6f8ba0', '#b9d0dc')


def snowy():
    return land.LOOK.get('name') == 'winter'


def shingles(sheet, points, seed, tones=SHINGLE, step=11, light=.55):
    points = np.asarray(points, np.float64)
    block(sheet, points, tones, light, seed, (-.45, .1), .12)
    inside, low, high = sheet.mask(points), points.min(0), points.max(0)
    rows = Sheet(sheet.width, sheet.height, sheet.fine)
    rng = np.random.default_rng(seed)
    for k, y in enumerate(np.arange(low[1], high[1] + step, step)):
        for x in np.arange(low[0] - step + (k % 2) * step * .5, high[0] + step, step):
            tone = ramp(tones, light + rng.normal(0, .10) - .3 * ((x - low[0]) / max(1, high[0] - low[0]) - .5))
            rows.poly([(x, y - step * .2), (x + step * .92, y - step * .2), (x + step * .92, y + step * .75), (x + step * .46, y + step * .98), (x, y + step * .75)], tone, False)
        rows.line([(low[0], y + step * .86), (high[0], y + step * .86)], hexa(tones[0]), 1.0)
    sheet.lay(rows.rgb, rows.alpha * inside * .62)
    outline(sheet, points, INK, 2.6)


def roof(sheet, points, seed, tones=SHINGLE, step=12, light=.55):
    shingles(sheet, points, seed, tones, step, light)
    if not snowy():
        return
    points = np.asarray(points, np.float64)
    low, high = points.min(0), points.max(0)
    rng = np.random.default_rng(seed)
    tall = high[1] - low[1]
    edge = [(x, high[1] - tall * rng.uniform(.08, .26)) for x in np.linspace(low[0] - 4, high[0] + 4, max(5, int((high[0] - low[0]) / 40)))]
    shape = np.vstack([[(low[0] - 6, low[1] - 6), (high[0] + 6, low[1] - 6)], curve(edge[::-1], 60)])
    x, _ = sheet.grid()
    shaded(sheet, sheet.mask(points) * sheet.mask(shape), .90 - .20 * (x - low[0]) / max(1, high[0] - low[0]), SNOW, seed, .08, .02)
    outline(sheet, points, INK, 2.4)
    for px in np.arange(low[0] + 18, high[0] - 10, 23):       # icicles
        long = rng.uniform(8, 30)
        sheet.line([(px, high[1] - 2), (px + 1, high[1] + long)], hexa('#dff1f8'), 6, 1)


def window(sheet, x, low, w, h, seed, warm=False, shutters=None):
    block(sheet, box(x - w * .64, low - h * 1.08, x + w * .64, low + h * .06), PALE, .74, seed, width=1.8)
    block(sheet, box(x - w * .5, low - h, x + w * .5, low), WARM if warm else GLASS, .62 if warm else .50, seed + 1, (-.5, -.5), width=1.4)
    for line in (((x, low - h), (x, low)), ((x - w * .5, low - h * .58), (x + w * .5, low - h * .58))):
        sheet.line(line, hexa(PALE[2]), max(2, w * .09))
    if shutters:
        for side in (-1, 1):
            a, b = sorted((x + side * w * .70, x + side * w * 1.14))
            block(sheet, box(a, low - h * 1.04, b, low + h * .03), shutters, .55, seed + 2, width=1.6)
            sheet.poly([((a + b) / 2, low - h * .62), (b - 4, low - h * .5), ((a + b) / 2, low - h * .38), (a + 4, low - h * .5)], hexa(CREAM[3]))
    if snowy():
        snow_on(sheet, x - w * .66, x + w * .66, low + h * .04, seed, 8)


def door(sheet, x, low, w, h, seed, tones=WOOD, warm=False):
    plank(sheet, box(x - w * .62, low - h * 1.07, x + w * .62, low), .62, seed, WOOD, False)
    for k in range(4):
        plank(sheet, box(x - w / 2 + k * w / 4, low - h, x - w / 2 + (k + 1) * w / 4, low), .48 + .07 * (k % 2), seed + k, tones, False, width=1.4)
    block(sheet, box(x - w * .28, low - h * .86, x + w * .28, low - h * .56), WARM if warm else GLASS, .55, seed + 6, (-.5, -.5), width=1.8)
    sheet.line([(x, low - h * .86), (x, low - h * .56)], hexa(tones[1]), 3)
    sheet.poly(oval(x + w * .34, low - h * .44, 4, 4, 14), hexa(GOLD[3]))


def fence(sheet, x0, x1, low, high=78, tones=WOOD):
    for y in (low - high * .30, low - high * .74):
        plank(sheet, box(x0, y - 5, x1, y + 5), .5, int(y), tones, width=1.6)
    for k, x in enumerate(np.arange(x0 + 8, x1 - 5, 25)):
        plank(sheet, [(x - 8, low), (x - 8, low - high * .88), (x, low - high), (x + 8, low - high * .88), (x + 8, low)], .58 + .06 * (k % 2), int(x), tones, False, width=1.6)
        if snowy():
            sheet.poly(oval(x, low - high * .94, 9, 6, 14), hexa('#ffffff'))


def rhombs(sheet, points, r, tones):
    for k, (x, y) in enumerate(points):
        sheet.poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], hexa('#2b1d20'))
        q = r * .62
        sheet.poly([(x, y - q), (x + q, y), (x, y + q), (x - q, y)], hexa(tones[k % len(tones)]))


def bands(sheet, x0, x1, top, low, kind):
    """The painted wall: rows of signs, flowers and rhombs, as in the villages of Bucovina."""
    if kind == 'signs':                 # black and red signs on white
        rhombs(sheet, [(x, top + 24) for x in np.arange(x0 + 26, x1 - 14, 33)], 14, (RED[2], GOLD[2]))
        for x in (x0 + 24, x1 - 24):
            rhombs(sheet, [(x, y) for y in np.arange(top + 62, low - 40, 28)], 12, (GOLD[2], RED[2]))
        for y in (top + 46, low - 30):
            sheet.line([(x0 + 8, y), (x1 - 8, y)], hexa('#2b1d20'), 3)
            for x in np.arange(x0 + 14, x1 - 12, 14):
                sheet.line([(x, y + 3), (x + 5, y + 9), (x + 10, y + 3)], hexa(RED[2]), 2.6)
    else:                               # garlands of flowers
        for y in (top + 26, low - 40):
            sheet.line([(x, y + 6 * np.sin(x * .07)) for x in np.arange(x0 + 10, x1 - 8, 5)], hexa(GREEN[2]), 3.4)
            for k, x in enumerate(np.arange(x0 + 26, x1 - 16, 38)):
                cy = y + 6 * np.sin(x * .07)
                for a in np.linspace(0, 2 * np.pi, 6)[:-1]:
                    sheet.poly(oval(x + np.cos(a) * 7, cy + np.sin(a) * 7, 5.4, 5.4, 12), hexa((RED[2], '#ffffff', PLUM[3])[k % 3]))
                sheet.poly(oval(x, cy, 4, 4, 12), hexa(GOLD[3]))
                sheet.poly(oval(x + 18, cy + 5, 7, 3.4, 12), hexa(GREEN[3]))


def home(wall=LIME, kind='signs', shutters=BLUE, seed=3, warm=False):
    """A house with a veranda on carved posts; its door is as tall as people need. A pixel is 1.6 units."""
    sheet = Sheet(760, 500)
    low, x0, x1, high = 490, 130, 630, 214
    top = low - high
    block(sheet, box(x0, top, x1, low), wall, .72, seed, (-.22, -.12), .08)
    bands(sheet, x0, x1, top, low, kind)
    block(sheet, box(x0 - 5, low - 22, x1 + 5, low), ROCK, .58, seed, (-.1, -.3), .2, width=2)
    for x in (222, 322, 548):
        window(sheet, x, low - 74, 48, 78, seed + x, warm, shutters)
    door(sheet, 437, low - 8, 66, 168, seed + 5, warm=warm)
    for x in (x0 - 14, 272, 384, 490, x1 + 14):
        plank(sheet, box(x - 7, top - 4, x + 7, low), .62, int(x), WOOD, False)
        sheet.poly([(x, top + 24), (x + 7, top + 33), (x, top + 42), (x - 7, top + 33)], hexa(RED[2]))
    for a, b in ((x0 - 22, 392), (482, x1 + 22)):
        plank(sheet, box(a, low - 66, b, low - 57), .66, int(a), WOOD)
        for x in np.arange(a + 14, b - 8, 22):
            plank(sheet, box(x - 4, low - 58, x + 4, low - 8), .54, int(x), WOOD, False, width=1.4)
    block(sheet, box(520, top - 226, 552, top - 150), BRICK, .55, seed + 6, width=2.2)
    roof(sheet, [(x0 - 62, top + 14), (x0 + 74, top - 206), (x1 - 74, top - 206), (x1 + 62, top + 14)], seed + 7, SHINGLE, 13)
    if snowy():
        snow_on(sheet, 516, 556, top - 226, 3, 14)
    fence(sheet, 2, x0 - 30, low)
    fence(sheet, x1 + 30, 758, low)
    return sheet.picture(), (380, low)


def cabin(part='dark'):
    """A cabin of logs at the edge of the woods. `light` paints only what shines: it is laid over the dark one. A pixel is 1.6 units."""
    sheet = Sheet(620, 500)
    low, x0, x1, high = 490, 90, 530, 206
    top = low - high
    warm = part == 'light'
    if not warm:
        for k, y in enumerate(np.arange(top, low - 20, 23)):
            plank(sheet, box(x0 - 12 * (k % 2), y, x1 + 12 * (k % 2), y + 23), .48 + .06 * (k % 2), k + 3, BARK)
            for x in (x0 - 4, x1 + 4):
                block(sheet, oval(x, y + 11, 11, 11, 24), WOOD, .66, k, width=1.6)
        block(sheet, box(x0 - 8, low - 20, x1 + 8, low), ROCK, .58, 3, width=2)
        block(sheet, box(412, top - 262, 452, top - 120), ROCK, .55, 6, width=2.2)
        roof(sheet, [(x0 - 56, top + 16), (x0 + 96, top - 228), (x1 - 96, top - 228), (x1 + 56, top + 16)], 7, SHINGLE, 14)
        snow_on(sheet, 406, 458, top - 260, 3, 18)
    for x in (178, 446):
        window(sheet, x, low - 72, 58, 84, x, warm, None if warm else GREEN)
    door(sheet, 312, low - 6, 74, 172, 5, warm=warm)
    if not warm:
        plank(sheet, box(250, top - 4, 374, top + 12), .5, 8, WOOD)
        rhombs(sheet, [(x, top + 4) for x in (268, 290, 312, 334, 356)], 8, (RED[2], CREAM[3]))
    return sheet.picture(), (312, low)


def church():
    """A wooden church with a steep roof, seen from afar. A pixel is 1.6 units."""
    sheet = Sheet(520, 660)
    low = 650
    for k, y in enumerate(np.arange(low - 130, low - 16, 16)):
        plank(sheet, box(110, y, 440, y + 16), .44 + .06 * (k % 2), k, BARK)
    block(sheet, box(104, low - 16, 446, low), ROCK, .55, 3, width=2)
    for x in (170, 330, 392):
        window(sheet, x, low - 44, 22, 44, x)
    door(sheet, 248, low - 4, 44, 92, 6)
    plank(sheet, box(206, low - 430, 290, low - 270), .42, 4, BARK, False)
    for x in (228, 268):
        block(sheet, box(x - 9, low - 372, x + 9, low - 322), GLASS, .3, x, width=1.8)
    roof(sheet, [(60, low - 112), (150, low - 292), (400, low - 292), (490, low - 112)], 5, SHINGLE, 12)
    plank(sheet, box(206, low - 430, 290, low - 288), .42, 4, BARK, False)
    for x in (228, 268):
        block(sheet, box(x - 9, low - 376, x + 9, low - 326), GLASS, .3, x, width=1.8)
    roof(sheet, [(184, low - 414), (236, low - 500), (248, low - 612), (260, low - 500), (312, low - 414)], 8, SHINGLE, 11)
    for a, b, w in (((248, low - 606), (248, low - 642), 5), ((238, low - 630), (258, low - 630), 4)):
        sheet.line([a, b], hexa(INK), w + 3)
        sheet.line([a, b], hexa(GOLD[3]), w)
    fence(sheet, 2, 96, low, 58)
    fence(sheet, 452, 518, low, 58)
    return sheet.picture(), (260, low)


def well(tall=470):
    """A well with a long balanced pole, its bucket hanging over the ring."""
    sheet = Sheet(520, tall)
    low = tall - 6
    plank(sheet, box(300, low - 250, 324, low), .5, 3, WOOD, False)
    a, b = np.array([96, low - 420]), np.array([500, low - 120])
    sheet.line([a, b], hexa(INK), 13, 20)
    sheet.line([a, b], hexa(WOOD[2]), 9, 15)
    block(sheet, oval(488, low - 112, 27, 22, 30), ROCK, .5, 4, width=2)
    rope(sheet, [(98, low - 416), (98, low - 140)], 5)
    block(sheet, [(76, low - 146), (122, low - 146), (116, low - 98), (82, low - 98)], WOOD, .55, 6, width=2)
    for y in (low - 136, low - 108):
        sheet.line([(78, y), (120, y)], hexa(INK), 3)
    for k, y in enumerate((low - 84, low - 63, low - 42, low - 21)):
        plank(sheet, box(24 - 8 * (k % 2), y, 172 + 8 * (k % 2), y + 21), .5 + .06 * (k % 2), k, WOOD)
    if snowy():
        snow_on(sheet, 14, 182, low - 82, 5, 22)
        snow_on(sheet, 292, 332, low - 250, 6, 14)
    return sheet.picture(), (180, low)


def yard():
    """A stretch of fence with a bush of dry stalks: it goes between two houses."""
    sheet = Sheet(420, 130)
    fence(sheet, 4, 416, 124, 92)
    return sheet.picture(), (210, 124)

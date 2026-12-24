"""What belongs to spring, summer and autumn: roses, hay, fruit, the mill, painted eggs. Each painter returns (picture, anchor); a pixel is one unit where not said otherwise."""
import numpy as np

import nature as n
from brush import Sheet, curve, hexa, mix, oval
from nature import BARK, HAY, WOOD
from shade import INK, block, box, closed, outline, plank
from things import BLUE, CREAM, GOLD, IRON, PLUM, RED, rope, spokes

THORN = ('#1c2616', '#33431f', '#51652c', '#7a8f42', '#a9bb6b')
STALK = ('#173a1c', '#2c6128', '#4f8d33', '#8bbb46', '#d6e27c')
ROSE = ('#5a0a14', '#a01522', '#d42a34', '#f0585a', '#ffa09a')
APPLE = ('#6b1512', '#a82a1e', '#d9472c', '#f07a48', '#ffc890')
CLOTH = ('#7d6a4a', '#b09a70', '#d6c398', '#efe2c0', '#fffaea')
YOLK = ('#8a6410', '#c7981c', '#f0c832', '#ffe672', '#fffbc8')


def rose_at(sheet, x, y, r, seed=1):
    """A red rose seen from the front."""
    block(sheet, closed([(x + np.cos(a) * r * (1.0 + .10 * (k % 2)), y + np.sin(a) * r * (.96 + .10 * (k % 2))) for k, a in enumerate(np.linspace(0, 2 * np.pi, 11)[:-1])], 50), ROSE, .52, seed, ink='#4a0810', width=1.8)
    for k in range(5):
        a = k * 1.256 + seed
        sheet.line(curve([(x + np.cos(a) * r * .80, y + np.sin(a) * r * .80), (x + np.cos(a + .55) * r * .74, y + np.sin(a + .55) * r * .74), (x + np.cos(a + 1.1) * r * .52, y + np.sin(a + 1.1) * r * .52)], 12), hexa('#7c0f1c'), 2.6, 1)
    sheet.line(curve([(x + np.cos(a) * r * .42 * (1 - a / 14), y + np.sin(a) * r * .42 * (1 - a / 14)) for a in np.linspace(0, 11, 16)], 40), hexa('#ff9a94'), 2.2, 1)


def leaves_at(sheet, x, y, size, seed, tones=STALK):
    rng = np.random.default_rng(seed)
    for a in rng.uniform(0, 6.28, 3):
        d, s = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        p = np.array([x, y])
        block(sheet, closed([p, p + d * size * .5 + s * size * .26, p + d * size, p + d * size * .5 - s * size * .26], 20), tones, rng.uniform(.45, .8), seed, width=1.3)


def brambles(width=250, tall=440):
    """A wall of thorny stalks: nobody gets through."""
    sheet = Sheet(width, tall)
    rng = np.random.default_rng(3)
    for k in range(34):
        x, turn = rng.uniform(.10, .90) * width, rng.uniform(-1, 1)
        high = tall * rng.uniform(.10, .50)
        line = curve([(x, tall - 4), (x + turn * 40, tall * .7), (np.clip(x - turn * 60, 14, width - 14), mix(high, tall, .35)), (np.clip(x + turn * 30, 12, width - 12), high)], 40)
        wide = rng.uniform(5, 9)
        sheet.line(line, hexa(INK), wide + 3, 4)
        sheet.line(line, hexa(THORN[1 + k % 3]), wide, 2)
        for i in range(5, 40, 6):
            side = 1 if (i + k) % 12 < 6 else -1
            p, d = line[i], line[min(i + 1, 39)] - line[i]
            m = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * side
            sheet.poly([p - d * .6, p + m * 13, p + d * .6], hexa('#8b7a4a'))
        if k % 2:
            leaves_at(sheet, *line[rng.integers(12, 38)], 20, k, THORN)
    return sheet.picture(), (width / 2, tall - 6)


def arbour(width=360, tall=440):
    """The same stalks, grown into an arch full of roses."""
    sheet = Sheet(width, tall)
    rng = np.random.default_rng(8)
    mid, low = width / 2, tall - 4
    arch = lambda off: curve([(mid - 128 + off, low), (mid - 134 + off, low - 190), (mid - 96 + off * .7, low - 330), (mid, low - 372 + off), (mid + 96 - off * .7, low - 330), (mid + 134 - off, low - 190), (mid + 128 - off, low)], 90)
    for off, tone in ((0, 1), (18, 2), (-14, 2), (8, 3)):
        line = arch(off) + rng.normal(0, 1.6, (90, 2))
        sheet.line(line, hexa(INK), 11)
        sheet.line(line, hexa(THORN[tone]), 7)
    for k in range(86):
        p = arch(rng.uniform(-22, 26))[rng.integers(4, 88)]
        leaves_at(sheet, *p, rng.uniform(18, 27), k)
    path = arch(4)
    for k, i in enumerate(range(5, 88, 6)):
        rose_at(sheet, *(path[i] + rng.normal(0, 11, 2)), rng.uniform(14, 20), k)
    return sheet.picture(), (mid, low - 2)


def rosebush(blooms=True, width=300):
    tall = 210
    sheet = Sheet(width, tall)
    rng = np.random.default_rng(6)
    tones = STALK if blooms else ('#3a3120', '#5f5232', '#857548', '#ab9b68', '#cfc395')
    tips = []
    for k in range(11):
        a = np.linspace(-1.05, 1.05, 11)[k]
        long = rng.uniform(120, 176) * (1 if blooms else .86)
        droop = 0 if blooms else 46 * abs(a)
        tip = (width / 2 + np.sin(a) * long * .82, tall - 8 - np.cos(a) * long + droop)
        line = curve([(width / 2 + a * 16, tall - 4), (width / 2 + np.sin(a) * long * .5, tall - 8 - np.cos(a * .7) * long * .62), tip], 24)
        sheet.line(line, hexa(INK), 8, 4)
        sheet.line(line, hexa(tones[1]), 5, 2)
        for i in (8, 13, 18, 22):
            leaves_at(sheet, *line[i], 25 if blooms else 17, k * 5 + i, tones)
        tips.append(tip)
    for k, tip in enumerate(tips):
        if blooms:
            rose_at(sheet, tip[0], max(22, tip[1]), rng.uniform(15, 20), k)
        elif k % 2:
            block(sheet, oval(tip[0], tip[1], 7, 9, 16), ('#4a2a1c', '#7a4a34', '#a06a4a'), .5, k, width=1.4)
    return sheet.picture(), (width / 2, tall - 6)


def bucket(width=92):
    sheet = Sheet(width, 118)
    sheet.line(curve([(12, 46), (24, 10), (68, 10), (80, 46)], 20), hexa(INK), 6)
    sheet.line(curve([(12, 46), (24, 10), (68, 10), (80, 46)], 20), hexa(IRON[3]), 3)
    block(sheet, [(8, 44), (84, 44), (74, 112), (18, 112)], WOOD, .58, 3, width=2.4)
    for x in (24, 40, 55, 69):
        sheet.line([(x, 46), (mix(46, x, .80), 110)], hexa(WOOD[1]), 1.8)
    for y in (58, 98):
        sheet.line([(11, y), (81 if y < 70 else 77, y)], hexa(IRON[1]), 5)
    block(sheet, oval(46, 44, 38, 9, 30), ('#1f5a86', '#3f8ab8', '#8cc8e4', '#dff4fc'), .7, 4, width=2)
    return sheet.picture(), (46, 114)


def sheaf(width=130):
    """A bundle of hay with a red band."""
    sheet = Sheet(width, 120)
    rng = np.random.default_rng(4)
    for k in range(120):
        a, b = rng.uniform(-1, 1), rng.uniform(-1, 1)
        line = curve([(65 + a * 50, rng.uniform(6, 22)), (65 + a * 17, 62), (65 + b * 46, rng.uniform(102, 116))], 12)
        sheet.line(line, hexa(HAY[int(np.clip(2 - a * 1.2 + rng.normal(0, .8), 0, 4))]), 4, 2)
    block(sheet, closed([(44, 54), (65, 49), (86, 54), (87, 70), (65, 74), (43, 70)], 30), RED, .6, 5, width=2)
    return sheet.picture(), (65, 114)


def wagon(width=440):
    """A wagon with ladders for the hay."""
    sheet = Sheet(width, 230)
    low = 222
    for y in (96, 128):
        plank(sheet, [(20, y - 34 + (y - 96) * .5), (width - 20, y - 34 + (y - 96) * .5), (width - 20, y - 24 + (y - 96) * .5), (20, y - 24 + (y - 96) * .5)], .58, y, WOOD)
    for x in np.linspace(34, width - 34, 11):
        plank(sheet, box(x - 5, 46, x + 5, 142), .52, int(x), WOOD, False, width=1.6)
    plank(sheet, box(12, 138, width - 12, 158), .44, 7, BARK)
    for x in (100, width - 100):
        spokes(sheet, x, low - 62, 60, int(x))
    return sheet.picture(), (width / 2, low)


def fold(width=460):
    """The fold of the sheep: rails between posts."""
    sheet = Sheet(width, 170)
    low = 164
    for y in (low - 126, low - 84, low - 42):
        plank(sheet, [(6, y - 8), (width - 6, y - 13), (width - 6, y + 4), (6, y + 9)], .55 + .05 * (y % 3), y, WOOD)
    for x in np.linspace(20, width - 20, 5):
        plank(sheet, box(x - 9, low - 152, x + 9, low), .48, int(x), BARK, False)
    return sheet.picture(), (width / 2, low)


def basket_of(kind, width=130):
    """A woven basket with apples or painted eggs."""
    sheet = Sheet(width, 126)
    c = width / 2
    sheet.line(curve([(16, 62), (30, 10), (width - 30, 10), (width - 16, 62)], 30), hexa(INK), 11)
    sheet.line(curve([(16, 62), (30, 10), (width - 30, 10), (width - 16, 62)], 30), hexa(GOLD[1]), 7)
    if kind == 'apples':
        for x, y, r in ((36, 50, 17), (64, 42, 19), (94, 50, 17), (50, 58, 16), (80, 58, 16)):
            block(sheet, oval(x, y, r, r * .94, 30), APPLE, .58, int(x), width=1.8)
            sheet.line([(x, y - r * .8), (x + 3, y - r * 1.25)], hexa(BARK[1]), 3)
    block(sheet, [(10, 60), (width - 10, 60), (width - 22, 120), (22, 120)], GOLD, .42, 9, width=2.4)
    for k in range(4):
        sheet.line([(12 + k * 3, 72 + k * 13), (width - 12 - k * 3, 72 + k * 13)], hexa('#8a5a1c'), 2.2)
        for x in np.arange(20 + 9 * (k % 2) + k * 2, width - 18 - k * 2, 18):
            sheet.line([(x, 62 + k * 13), (x, 72 + k * 13)], hexa('#f6d489'), 3)
    return sheet.picture(), (c, 120)


def apple_tree(tall=560, seed=5):
    picture, anchor = n.tree(tall, seed, n.GOLDEN)
    rng = np.random.default_rng(2)
    sheet = Sheet(picture.shape[1], picture.shape[0])
    w = picture.shape[1]
    for _ in range(26):
        a, r = rng.uniform(0, 6.28), rng.uniform(.2, .95) ** .6
        x, y = w / 2 + np.cos(a) * r * w * .36, tall * .38 + np.sin(a) * r * tall * .26
        block(sheet, oval(x, y, 11, 10.5, 24), APPLE, .60, int(x), width=1.5)
    over = sheet.picture()
    return laid(picture, over), anchor


def laid(under, over):
    """One picture over the other, both of the same size."""
    a, b = over[..., 3:], under[..., 3:]
    alpha = a + b * (1 - a)
    rgb = (over[..., :3] * a + under[..., :3] * b * (1 - a)) / np.maximum(alpha, 1e-4)
    return np.dstack([rgb, alpha]).astype(np.float32)


def pumpkin(size=240):
    """As large as a barrel: round, because it has to roll."""
    sheet = Sheet(size, size)
    c, r = size / 2, size * .47
    tones = ('#6e2a0c', '#b34e14', '#e7812a', '#f9b356', '#ffe0a0')
    block(sheet, oval(c, c, r, r, 70), tones, .52, 4, (-.5, -.5), .06, '#5a220b', 2.4)
    for k in range(8):
        a = k * np.pi / 4 + .2
        sheet.line(curve([(c + np.cos(a) * r * .12, c + np.sin(a) * r * .12), (c + np.cos(a + .16) * r * .6, c + np.sin(a + .16) * r * .6), (c + np.cos(a) * r * .97, c + np.sin(a) * r * .97)], 16), hexa('#a8480f'), 6, 3)
        sheet.line(curve([(c + np.cos(a + .30) * r * .3, c + np.sin(a + .30) * r * .3), (c + np.cos(a + .38) * r * .84, c + np.sin(a + .38) * r * .84)], 10), hexa('#ffc978'), 5, 1)
    block(sheet, oval(c, c, r * .15, r * .14, 20), STALK, .4, 5, width=2)
    return sheet.picture(), (c, c)


def sack(width=110):
    sheet = Sheet(width, 132)
    c = width / 2
    block(sheet, closed([(c - 22, 24), (c - 12, 34), (c - 40, 62), (c - 46, 108), (c - 34, 128), (c + 34, 128), (c + 46, 108), (c + 40, 62), (c + 12, 34), (c + 22, 24), (c + 8, 8), (c - 10, 10)], 70), CLOTH, .60, 4, width=2.4, cell=16)
    sheet.line([(c - 14, 33), (c + 14, 33)], hexa('#8c1f22'), 7)
    sheet.line(curve([(c, 72), (c, 114)], 8), hexa('#a8772c'), 4)
    for y in (76, 88, 100):
        for s in (-1, 1):
            sheet.line([(c, y + 8), (c + s * 13, y)], hexa('#a8772c'), 4, 2)
    return sheet.picture(), (c, 126)


def board(width=190):
    sheet = Sheet(width, 60)
    for k in range(2):
        plank(sheet, [(6 + k * 8, 10 + k * 20), (width - 12 + k * 4, 6 + k * 20), (width - 10 + k * 4, 24 + k * 20), (4 + k * 8, 28 + k * 20)], .62 - .1 * k, k + 4, WOOD, width=2.2)
    return sheet.picture(), (width / 2, 54)


def mill():
    """The house of the mill; the wheel turns by itself, so it is not here. A pixel is 1.6 units."""
    import village as v
    sheet = Sheet(560, 540)
    low, x0, x1 = 530, 90, 450
    top = low - 250
    block(sheet, box(x0, low - 96, x1, low), v.ROCK, .56, 3, (-.2, -.2), .2, width=2.4)
    for k, y in enumerate(np.arange(top, low - 100, 22)):
        plank(sheet, box(x0 - 8 * (k % 2), y, x1 + 8 * (k % 2), y + 22), .50 + .06 * (k % 2), k + 3, WOOD)
    v.window(sheet, 180, low - 126, 52, 74, 4, False, BLUE)
    v.window(sheet, 270, low - 126, 52, 74, 5, False, BLUE)
    v.door(sheet, 226, low - 4, 70, 92, 6)
    v.roof(sheet, [(x0 - 56, top + 14), (x0 + 70, top - 190), (x1 - 70, top - 190), (x1 + 56, top + 14)], 7, v.SHINGLE, 13)
    plank(sheet, box(446, low - 214, 556, low - 200), .4, 8, BARK)
    return sheet.picture(), (270, low)


def mill_wheel(size=420):
    """The great wheel, with a paddle at the end of every spoke."""
    sheet = Sheet(size, size)
    c, r = size / 2, size * .40
    for k in range(12):
        a = k * np.pi / 6
        d, s = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        p = np.array([c, c]) + d * r
        plank(sheet, [p - s * 24 - d * 6, p + s * 24 - d * 6, p + s * 27 + d * 32, p - s * 27 + d * 32], .46, k, BARK, width=2)
    spokes(sheet, c, c, r + 8, 5, WOOD, 6, .09)
    return sheet.picture(), (c, c)


def egg(tones, sign, size=78):
    """A painted egg: bands, rhombs and crosses, each different."""
    sheet = Sheet(size, size * 1.24)
    c, cy = size / 2, size * .64
    shape = closed([(c, 5), (c + size * .30, size * .30), (c + size * .42, size * .70), (c + size * .26, size * 1.10), (c, size * 1.19), (c - size * .26, size * 1.10), (c - size * .42, size * .70), (c - size * .30, size * .30)], 70)
    block(sheet, shape, tones, .56, 3, (-.5, -.5), .05, width=2.4)
    x, y = sheet.grid()
    inside = sheet.mask(shape)
    marks = Sheet(sheet.width, sheet.height, sheet.fine)
    for y0 in (size * .40, size * .92):
        marks.line(curve([(0, y0 - 5), (c, y0 + 5), (size, y0 - 5)], 16), hexa(CREAM[4]), 3.6)
    if sign == 'rhombs':
        for k in range(4):
            px = size * (.2 + .2 * k)
            for r, tone in ((11, CREAM[4]), (6, '#2b1d20')):
                marks.poly([(px, cy - r), (px + r, cy), (px, cy + r), (px - r, cy)], hexa(tone))
    elif sign == 'star':
        for k in range(8):
            a = k * np.pi / 4
            marks.line([(c, cy), (c + np.cos(a) * 19, cy + np.sin(a) * 19)], hexa((CREAM[4], '#f3c961')[k % 2]), 5, 2)
    else:
        for k in range(7):
            marks.line([(size * .14 * k, cy + 9), (size * (.14 * k + .07), cy - 9), (size * .14 * (k + 1), cy + 9)], hexa((CREAM[4], '#2b1d20')[k % 2]), 3.4)
    for k in range(5):
        marks.poly(oval(size * (.18 + .16 * k), size * .26, 2.8, 2.8, 10), hexa(CREAM[4]))
        marks.poly(oval(size * (.18 + .16 * k), size * 1.03, 2.8, 2.8, 10), hexa(CREAM[4]))
    sheet.lay(marks.rgb, marks.alpha * inside * .94)
    return sheet.picture(), (c, size * 1.16)


def bough(blooms, width=300):
    """A branch grown over the way. In bloom it is thick and carries them."""
    sheet = Sheet(width, 150)
    rng = np.random.default_rng(5)
    line = curve([(6, 78), (width * .3, 62), (width * .62, 66), (width - 8, 58)], 60)
    sheet.line(line, hexa(INK), 25 if blooms else 14, 9)
    sheet.line(line, hexa(BARK[2]), 19 if blooms else 9, 5)
    sheet.line(line - (0, 4), hexa(BARK[3]), 4, 2)
    for k in range(12):
        i = 4 + k * 4
        p = line[i]
        tip = p + (rng.uniform(4, 22), (-1 if k % 2 else 1) * rng.uniform(20, 42) * (1 if blooms else .8))
        sheet.line([p, tip], hexa(BARK[1]), 5, 2)
        if blooms:
            leaves_at(sheet, *tip, 17, k, n.FRESH)
        else:
            sheet.poly(oval(*tip, 4, 5, 10), hexa('#cd8aa2'))
    if blooms:
        for k in range(64):
            p = line[rng.integers(1, 58)] + (rng.normal(0, 9), rng.normal(0, 19))
            r = rng.uniform(7, 11)
            for a in np.linspace(0, 6.28, 6)[:-1] + rng.uniform(0, 1):
                sheet.poly(oval(p[0] + np.cos(a) * r * .62, p[1] + np.sin(a) * r * .62, r * .52, r * .52, 10), hexa(n.BLOOM[2 + (k % 3 > 0) + (k % 5 == 0)]))
            sheet.poly(oval(p[0], p[1], r * .28, r * .28, 8), hexa('#e8b23c'))
    return sheet.picture(), (width / 2, 52)


def yellow_flowers(width=110):
    """A bunch of lady's bedstraw, the flower of midsummer night."""
    sheet = Sheet(width, 130)
    rng = np.random.default_rng(3)
    for k in range(13):
        a = np.linspace(-.62, .62, 13)[k]
        line = curve([(55 + a * 8, 124), (55 + a * 14, 84), (55 + np.sin(a) * 78, 118 - np.cos(a) * rng.uniform(80, 106))], 16)
        sheet.line(line, hexa(STALK[1]), 4, 2)
        for i in range(8, 16):
            for _ in range(5):
                p = line[i] + rng.normal(0, 5.5, 2)
                sheet.poly(oval(p[0], p[1], 3.4, 3.4, 8), hexa(YOLK[rng.integers(1, 5)]))
    block(sheet, closed([(43, 86), (67, 86), (66, 98), (44, 98)], 20), RED, .6, 4, width=1.8)
    return sheet.picture(), (55, 126)


def wreath(size=130):
    sheet = Sheet(size, size)
    rng = np.random.default_rng(9)
    c = size / 2
    for k in range(60):
        a = rng.uniform(0, 6.28)
        p = np.array([c + np.cos(a) * size * .35, c + np.sin(a) * size * .35])
        leaves_at(sheet, *p, 14, k)
    for k in range(130):
        a, r = rng.uniform(0, 6.28), size * rng.normal(.35, .035)
        sheet.poly(oval(c + np.cos(a) * r, c + np.sin(a) * r, 4, 4, 8), hexa(YOLK[rng.integers(1, 5)]))
    return sheet.picture(), (c, c)


def boulder(width=284, tall=352):
    """Rocks one over the other: too high for one alone."""
    sheet = Sheet(width, tall)
    low = tall - 4
    stone = ('#3b3834', '#645f58', '#938b80', '#bdb5a8', '#e4ded2')
    for points, light in (([(6, low), (10, low - 90), (60, low - 132), (150, low - 120), (190, low - 60), (184, low)], .48), ([(150, low), (160, low - 100), (222, low - 126), (262, low - 70), (264, low)], .56),
                          ([(26, low - 110), (30, low - 206), (96, low - 238), (170, low - 214), (182, low - 116)], .58), ([(138, low - 112), (150, low - 214), (212, low - 232), (250, low - 180), (246, low - 106)], .50),
                          ([(28, low - 212), (34, low - 326), (92, low - 338), (190, low - 338), (244, low - 326), (246, low - 218), (140, low - 204)], .62)):
        block(sheet, closed(points, 50), stone, light, int(light * 100), (-.4, -.5), .16, width=2.6)
    for x in np.arange(30, 250, 9):
        sheet.poly(oval(x, low - 334 + 3 * np.sin(x), 8, 6, 12), hexa(STALK[2 + int(x) % 2]))
    return sheet.picture(), (width / 2, low)


def raft(width=250):
    """Three trunks tied together."""
    sheet = Sheet(width, 66)
    for k, y in enumerate((36, 24)):
        plank(sheet, box(6 + 6 * k, y, width - 6 - 5 * k, y + 22), .44 + .16 * k, k + 3, BARK, width=2.2)
        for x in (6 + 6 * k, width - 6 - 5 * k):
            block(sheet, oval(x, y + 11, 7, 11, 20), WOOD, .7, k, width=1.6)
    for x in (54, width - 54):
        rope(sheet, [(x, 22), (x + 3, 58)], 6)
    return sheet.picture(), (width / 2, 26)

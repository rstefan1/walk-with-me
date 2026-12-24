"""What is found, pushed, climbed and carried on the way. Each painter returns (picture, anchor); a pixel is one unit where not said otherwise."""
import numpy as np

import land

from brush import Sheet, curve, hexa, mix, noise, oval, smooth
from nature import BARK, SNOW, STONE, WOOD
from shade import INK, block, box, closed, outline, plank, ramp, shaded

RED = ('#4a0f14', '#8c1f22', '#c23a30', '#e96a4c', '#ffb08c')
GREEN = ('#0f3324', '#1f6140', '#38905a', '#74bd78', '#c0e4a6')
BLUE = ('#14244f', '#28488a', '#4777bd', '#82aee0', '#cfe4f7')
GOLD = ('#6e3d12', '#a3661f', '#d59a33', '#f3c961', '#fff0b8')
CREAM = ('#8b7657', '#bfa680', '#e5d3b0', '#f8eed6', '#fffdf4')
PLUM = ('#33163f', '#5b2b6b', '#8a4a99', '#b77cc3', '#e3bde6')
IRON = ('#1b1c20', '#383b42', '#5f646d', '#959ba4', '#d5dadf')
BRASS = ('#54340c', '#8f6218', '#c99730', '#efcb62', '#fff3bd')
ICE = ('#4d86b4', '#86b9da', '#b9dff0', '#e4f6fb', '#ffffff')
WARM = ('#8a5a14', '#e0a83a', '#ffe28a', '#fffbe0')
RIM = '#8ba0bf'          # the edge of snow


def rope(sheet, points, width=6):
    sheet.line(points, hexa('#4e371f'), width + 2)
    sheet.line(points, hexa('#c39c62'), width)
    points = np.asarray(points, np.float64)
    long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    for d in np.arange(3, long[-1], width * 1.3):
        x, y = np.interp(d, long, points[:, 0]), np.interp(d, long, points[:, 1])
        sheet.line([(x - width * .4, y + width * .35), (x + width * .4, y - width * .35)], hexa('#7d5c33'), 1.4)


def spokes(sheet, cx, cy, r, seed, tones=WOOD, count=8, rim=.17):
    for a in np.linspace(0, 6.283, count + 1)[:-1]:
        d = np.array([np.cos(a + .2), np.sin(a + .2)])
        sheet.line([(cx, cy), np.array([cx, cy]) + d * r * .9], hexa(INK), r * .17)
        sheet.line([(cx, cy), np.array([cx, cy]) + d * r * .9], ramp(tones, .6), r * .11)
    for q, color in ((1, hexa(INK)), (.97, ramp(tones, .5))):
        sheet.ring(oval(cx, cy, r * (1 - rim / 2), r * (1 - rim / 2), 60), color, r * rim * (1.25 if q == 1 else .85))
    block(sheet, oval(cx, cy, r * .22, r * .22, 24), tones, .7, seed, width=2)


def leg(tall=400):
    """Stretched by the game from a ledge down to the ground."""
    sheet = Sheet(210, tall)
    for x in (14, 176):
        plank(sheet, box(x, 0, x + 20, tall), .46, x, WOOD, False)
    for a, b in (((24, tall * .18), (186, tall * .62)), ((186, tall * .18), (24, tall * .62))):
        sheet.line([a, b], hexa(INK), 13)
        sheet.line([a, b], hexa(WOOD[2]), 9)
    return sheet.picture(), (105, 0)


def sled(width=330):
    tall = 120
    sheet = Sheet(width, tall)
    low = tall - 5
    runner = curve([(14, low - 4), (width * .6, low - 4), (width - 40, low - 8), (width - 10, low - 44), (width - 26, low - 74)], 50)
    sheet.line(runner, hexa(INK), 15)
    sheet.line(runner, hexa(RED[2]), 10)
    for x in (54, 150, 246):
        plank(sheet, box(x - 8, low - 58, x + 8, low - 10), .55, x, WOOD, False)
    for k in range(3):
        plank(sheet, box(10 + k * 96, low - 78, 10 + (k + 1) * 96, low - 56), .72, k, WOOD)
    cloth = [(30, low - 80), (260, low - 80), (252, low - 46), (38, low - 46)]
    block(sheet, cloth, RED, .56, 4, width=2)
    for x in range(54, 250, 28):
        c = np.array([x, low - 63])
        sheet.poly([c - (0, 9), c + (9, 0), c + (0, 9), c - (9, 0)], hexa('#f8eed6'))
    return sheet.picture(), (width / 2, low)


def post():
    sheet = Sheet(70, 124)
    plank(sheet, box(24, 10, 46, 116), .5, 4, WOOD, False)
    plank(sheet, box(6, 104, 64, 120), .42, 5, WOOD)
    return sheet.picture(), (35, 117)


def wheel(tones=WOOD, size=128):
    sheet = Sheet(size, size)
    c = size / 2
    for a in np.linspace(0, 6.283, 9)[:-1]:
        d = np.array([np.cos(a), np.sin(a)])
        sheet.line([(c, c) + d * c * .5, (c, c) + d * c * .96], hexa(INK), 14)
        sheet.line([(c, c) + d * c * .5, (c, c) + d * c * .94], ramp(tones, .7), 9)
    spokes(sheet, c, c, c * .74, 5, tones, 8, .2)
    return sheet.picture(), (c, c)


def bell(size=190):
    sheet = Sheet(size, size * 1.18)
    c, s = size / 2, size
    plank(sheet, box(c - s * .10, 2, c + s * .10, s * .16), .4, 3, WOOD, False)
    sheet.poly(oval(c, s * 1.06, s * .075, s * .075, 24), hexa(BRASS[0]))
    body = np.vstack([curve([(c, s * .12), (c + s * .17, s * .17), (c + s * .24, s * .40), (c + s * .29, s * .72), (c + s * .45, s * .98)], 40), curve([(c - s * .45, s * .98), (c - s * .29, s * .72), (c - s * .24, s * .40), (c - s * .17, s * .17), (c, s * .12)], 40)])
    block(sheet, body, BRASS, .60, 4, (-.75, -.1), .08, width=3)
    block(sheet, closed([(c - s * .46, s * .95), (c, s * .99), (c + s * .46, s * .95), (c + s * .46, s * 1.02), (c, s * 1.06), (c - s * .46, s * 1.02)], 50), BRASS, .68, 5)
    for y, half in ((.34, .22), (.78, .32)):
        sheet.line(curve([(c - s * half, s * y), (c, s * (y + .035)), (c + s * half, s * y)], 20), hexa(BRASS[1]), 5)
    return sheet.picture(), (c, 6)


def firewood(width=140):
    sheet = Sheet(width, 86)
    for x, y in ((34, 62), (72, 62), (108, 62), (52, 34), (90, 34)):
        block(sheet, oval(x, y, 21, 19, 40), BARK, .4, x)
        block(sheet, oval(x, y, 16, 14, 40), WOOD, .80, x + 1, width=1.4)
        outline(sheet, oval(x, y, 8, 7, 24), '#a77f50', 1.6)
    rope(sheet, curve([(28, 30), (70, 14), (116, 32), (124, 70)], 24), 5)
    return sheet.picture(), (width / 2, 80)


def fire(width=230):
    """The logs of the campfire; the flames are light."""
    sheet = Sheet(width, 120)
    c = width / 2
    for x in np.linspace(24, width - 24, 9):
        block(sheet, closed([(x - 17, 114), (x - 14, 94), (x + 2, 88), (x + 16, 96), (x + 17, 114)], 24), STONE, .5, int(x), width=2)
    for a, b in (((40, 104), (150, 46)), ((190, 104), (80, 46)), ((84, 108), (124, 30)), ((60, 106), (178, 100))):
        sheet.line([a, b], hexa(INK), 25)
        sheet.line([a, b], hexa(BARK[1]), 20)
        sheet.line([np.array(a) - (0, 4), np.array(b) - (0, 4)], hexa('#c8632a'), 6, 9)
    for x, h, tone in ((-20, 80, '#ff8a24'), (18, 86, '#ff8a24'), (0, 108, '#ffc84a'), (-6, 60, '#fff3b8')):
        sheet.poly(closed([(c + x - 19, 104), (c + x - 14, 104 - h * .5), (c + x, 104 - h), (c + x + 14, 104 - h * .45), (c + x + 19, 104)], 30), hexa(tone), False)
    return sheet.picture(), (c, 108)


def bench(width=260):
    sheet = Sheet(width, 100)
    for x in (40, width - 60):
        plank(sheet, box(x, 44, x + 24, 96), .42, x, BARK, False)
    plank(sheet, closed([(6, 24), (width * .5, 18), (width - 8, 24), (width - 2, 42), (width - 8, 58), (width * .5, 60), (6, 58), (0, 42)], 60), .62, 3, BARK)
    block(sheet, oval(width - 12, 40, 10, 17, 30), WOOD, .8, 4)
    return sheet.picture(), (width / 2, 90)


def snowman(tall=300):
    from nature import SNOW
    sheet = Sheet(220, tall)
    for y, r in ((236, 62), (140, 48), (64, 36)):
        block(sheet, oval(110, y, r * 1.06, r, 60), SNOW, .84, int(r), (-.6, -.5), .08, '#7f95b8', 2.4)
    for x in (98, 124):
        sheet.poly(oval(x, 56, 4.5, 5.5, 14), hexa(INK))
    block(sheet, [(110, 62), (110, 74), (150, 74)], ('#a84b10', '#e8792a', '#ffb060'), .6, 3, width=1.8)
    sheet.line(curve([(94, 80), (110, 88), (128, 79)], 14), hexa(INK), 4)
    for y in (126, 150):
        sheet.poly(oval(112, y, 5, 5, 14), hexa(INK))
    for a, b in (((66, 134), (12, 96)), ((154, 134), (206, 90))):
        sheet.line([a, b], hexa(BARK[1]), 8, 4)
    scarf = closed([(70, 94), (110, 106), (150, 94), (154, 108), (110, 122), (66, 108)], 40)
    block(sheet, scarf, RED, .6, 4, width=2)
    block(sheet, [(134, 108), (152, 104), (160, 162), (140, 164)], RED, .55, 5, width=2)
    block(sheet, [(78, 40), (84, 4), (138, 4), (142, 40)], IRON, .4, 6)
    block(sheet, closed([(64, 38), (110, 30), (156, 38), (110, 48)], 40), IRON, .5, 7)
    return sheet.picture(), (110, tall - 6)


def drum(width=170):
    sheet = Sheet(width, 150)
    c = width / 2
    body = np.vstack([[(8, 34)], oval(c, 118, c - 8, 24, 30, np.pi, 0), [(width - 8, 34)]])
    block(sheet, body, RED, .56, 4, (-.6, -.1), .06)
    for k in range(6):
        x = 10 + k * (width - 20) / 6
        sheet.line([(x, 44), (x + (width - 20) / 12, 128), (x + (width - 20) / 6, 44)], hexa('#f3dca0'), 3.4)
    for y in (34, 118):
        sheet.line(oval(c, y, c - 7, 24, 40, np.pi, 0), hexa(INK), 12)
        sheet.line(oval(c, y, c - 7, 24, 40, np.pi, 0), hexa(BRASS[3]), 8)
    block(sheet, oval(c, 32, c - 8, 24, 50), CREAM, .82, 5)
    for a, b in (((40, 8), (96, 34)), ((130, 6), (84, 32))):
        sheet.line([a, b], hexa(INK), 8)
        sheet.line([a, b], hexa(WOOD[3]), 5)
        sheet.poly(oval(*b, 7, 6, 14), hexa(WOOD[4]))
    return sheet.picture(), (c, 140)


def log(width=250, seed=10):
    tall = width * .36
    sheet = Sheet(width, tall)
    body = closed([(width * .05, tall * .12), (width * .5, tall * .08), (width * .93, tall * .12), (width * .985, tall * .45), (width * .93, tall * .82), (width * .5, tall * .88), (width * .05, tall * .84), (width * .01, tall * .45)], 90)
    plank(sheet, body, .56, seed, BARK)
    x, y = sheet.grid()
    sheet.lay(hexa('#0e0906'), sheet.mask(body) * smooth(tall * .45, tall * .9, y) * .45)
    end = oval(width * .93, tall * .47, width * .055, tall * .355, 40)
    block(sheet, end, WOOD, .75, seed + 1)
    for k in (.7, .42, .16):
        outline(sheet, oval(width * .93, tall * .47, width * .055 * k, tall * .355 * k, 30), '#7f5a3a', 1.6)
    return sheet.picture(), (width / 2, tall * .14)



# ---- what is gathered ------------------------------------------------------------------------------

def heart_line(cx, cy, r, count=60):
    t = np.linspace(0, 2 * np.pi, count, endpoint=False)
    return np.stack([cx + r * 1.02 * np.sin(t) ** 3, cy - r * (.86 * np.cos(t) - .34 * np.cos(2 * t) - .13 * np.cos(3 * t) - .05 * np.cos(4 * t))], 1)


def heart(tones, r=34):
    """A small heart of woven wool, with a loop to hang it by."""
    sheet = Sheet(r * 2.6, r * 2.9)
    cx, cy = r * 1.3, r * 1.62
    sheet.line(curve([(cx, cy - r * .5), (cx - r * .30, cy - r * 1.25), (cx, cy - r * 1.5), (cx + r * .30, cy - r * 1.25), (cx, cy - r * .5)], 30), hexa(tones[1]), 3.4)
    shape = heart_line(cx, cy, r)
    block(sheet, shape, tones, .58, 3, (-.5, -.5), .06, width=2.6)
    x, y = sheet.grid()
    inside = sheet.mask(heart_line(cx, cy, r * .93))
    # Over and under: small squares, lighter and darker in turn.
    u, v = (x - y) / (r * .30), (x + y) / (r * .30)
    over = (np.floor(u) + np.floor(v)) % 2
    edge = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    sheet.lay(hexa(tones[4]), inside * over * .26)
    sheet.lay(hexa(tones[0]), inside * smooth(.12, .03, edge) * .34)
    sheet.line(curve([(cx - r * .66, cy - r * .30), (cx - r * .56, cy - r * .56), (cx - r * .30, cy - r * .62)], 14), hexa(tones[4]), 4.5, 1.5)
    return sheet.picture(), (cx, cy)


def note(width=84):
    """A folded letter with a red thread."""
    sheet = Sheet(width, width * .86)
    w, h = width, width * .86
    block(sheet, [(6, 14), (w - 10, 6), (w - 4, h - 12), (12, h - 5)], CREAM, .86, 2, (-.3, -.2), .05, width=2.2)
    sheet.line([(7, 15), (w * .52, h * .52), (w - 10, 7)], hexa('#bfa680'), 2.2)
    sheet.line([(9, h * .60), (w - 7, h * .52)], hexa(RED[1]), 4.4)
    sheet.line([(9, h * .59), (w - 7, h * .51)], hexa(RED[2]), 2.6)
    block(sheet, heart_line(w * .50, h * .60, 9.5, 40), RED, .62, 4, width=1.8)
    return sheet.picture(), (w / 2, h / 2)


def marker(width=76):
    """An arrow that hangs over the place to go to."""
    tall = 84
    sheet = Sheet(width, tall)
    c = width / 2
    shape = np.array([(c - 13, 5), (c + 13, 5), (c + 13, 38), (width - 5, 38), (c, tall - 5), (5, 38), (c - 13, 38)], float)
    sheet.poly(shape + (0, 2), hexa(INK), False)
    block(sheet, shape, GOLD, .66, 3, (-.3, -.5), .06, width=5)
    block(sheet, heart_line(c, 45, 11), RED, .55, 4, width=2)
    return sheet.picture(), (c, tall / 2)


def frame(width=150):
    """An empty picture frame: here a memory can be kept."""
    sheet = Sheet(width, width)
    outer, inner = box(6, 24, width - 6, width - 6), box(26, 44, width - 26, width - 26)
    sheet.line([(width * .30, 28), (width / 2, 6), (width * .70, 28)], hexa(INK), 4)
    block(sheet, outer, GOLD, .60, 3, (-.4, -.5), .12, width=2.6)
    outline(sheet, box(12, 30, width - 12, width - 12), GOLD[1], 2)
    block(sheet, inner, ('#cfe0ee', '#e6f0f7', '#f7fbfd'), .7, 5, (-.6, -.6), .06, width=2.2)
    block(sheet, heart_line(width / 2, 86, 17), RED, .60, 4, width=2)
    for x, y in ((16, 34), (width - 16, 34), (16, width - 16), (width - 16, width - 16)):
        sheet.poly([(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)], hexa(RED[2]))
    return sheet.picture(), (width / 2, width / 2)


# ---- what stands in the way ------------------------------------------------------------------------

def snow_on(sheet, x0, x1, y, seed, thick=16):
    """A pillow of snow on something flat, in winter: its lower edge hangs down unevenly."""
    if land.LOOK.get('name') != 'winter':
        return
    rng = np.random.default_rng(seed)
    low = [(x, y + rng.uniform(1, thick * .55)) for x in np.linspace(x1, x0, max(4, int((x1 - x0) / 36)))]
    top = [(x0, y - 2), (mix(x0, x1, .12), y - thick * .8), (mix(x0, x1, .4), y - thick), (mix(x0, x1, .75), y - thick * .85), (x1, y - 2)]
    block(sheet, np.vstack([curve(top, 40), curve(low, 40)]), SNOW, .88, seed, (-.2, -.2), .06, RIM, 2)


def ledge(width=274):
    """Boards to stand on, with snow."""
    sheet = Sheet(width, 60)
    for k in range(3):
        plank(sheet, box(3 + k * (width - 6) / 3, 20, 3 + (k + 1) * (width - 6) / 3, 44), .60 + .08 * (k % 2), 3 + k, WOOD)
    plank(sheet, box(width * .06, 44, width * .94, 56), .32, 23, WOOD)
    snow_on(sheet, 4, width - 4, 20, 5)
    return sheet.picture(), (width / 2, 12)


def woodpile(width=270, tall=352):
    """Logs piled up for the winter: too high for one alone."""
    sheet = Sheet(width, tall)
    r, seed = 25, 0
    for x in (12, width - 30):
        plank(sheet, box(x, 26, x + 18, tall - 2), .44, x, WOOD, False)
    y, row = tall - r - 2, 0
    while y > 44:
        for x in np.arange(36 + r * (row % 2), width - 52, r * 2 + 1):
            seed += 1
            rx, ry = r * (.94 + .06 * (seed % 3)), r * .95
            block(sheet, oval(x + r * .5, y, rx, ry, 40), BARK, .42, seed, width=2)
            block(sheet, oval(x + r * .5, y, rx * .80, ry * .80, 40), WOOD, .70 + .06 * (seed % 4), seed + 1, width=1.4)
            for k in (.5, .22):
                outline(sheet, oval(x + r * .5, y, rx * k, ry * k, 24), '#a77f50', 1.5)
        y -= r * 1.72
        row += 1
    snow_on(sheet, 6, width - 6, 34, 8, 28)
    return sheet.picture(), (width / 2, tall - 4)


def ice(width=250, tall=470):
    """A frozen waterfall over the way; behind the ice a warm light waits."""
    sheet = Sheet(width, tall)
    x, y = sheet.grid()
    rng = np.random.default_rng(4)
    tops = [(-.46, .30), (-.34, .10), (-.20, .16), (-.05, .02), (.12, .12), (.26, .06), (.40, .26), (.48, .40)]
    shape = [(width * .04, tall - 4)] + [(width * (.5 + a), tall * b + 8) for a, b in tops] + [(width * .97, tall - 4)]
    light = .52 + noise(*x.shape, 60, 5, .35, 4) * .24 + .22 * smooth(.9, .1, x / width) - .16 * smooth(.5, 1, y / tall)
    shaded(sheet, sheet.mask(shape), light, ICE, 3, .10, .02)
    for k in range(13):                 # long crystals, one beside the other
        a = rng.uniform(.06, .92)
        px, top = width * a, tall * rng.uniform(.12, .5)
        w = rng.uniform(9, 20)
        spear = [(px, top), (px + w, top + 46), (px + w * .8, tall - 6), (px - w * .8, tall - 6), (px - w, top + 46)]
        block(sheet, spear, ICE, rng.uniform(.52, .86), k, (-.8, -.2), .10, '#7fb2d2', 1.6)
        sheet.line([(px - w * .35, top + 40), (px - w * .3, tall * .92)], hexa('#ffffff'), 3, 1)
    outline(sheet, shape, '#3f6f98', 2.6)
    block(sheet, closed([(2, tall - 2), (width * .1, tall - 40), (width * .34, tall - 26), (width * .62, tall - 44), (width * .92, tall - 32), (width - 2, tall - 2)], 60), SNOW, .86, 6, ink=RIM, width=2)
    cover = sheet.picture()
    cover[..., 3] *= .93
    return cover, (width / 2, tall - 8)


def snowball(size=230):
    sheet = Sheet(size, size)
    c = size / 2
    x, y = sheet.grid()
    u, v = (x - c) / (c - 4), (y - c) / (c - 4)
    far = np.hypot(u, v)
    a = np.arctan2(v, u)
    shaded(sheet, smooth(1.0, .985, far + .012 * np.sin(a * 7) + .010 * np.sin(a * 11)), .92 - .30 * smooth(.2, 1, far) + noise(*x.shape, 46, 6, 1.6, 4) * .20, SNOW, 6, .10, .03)
    for r, start in ((.78, .4), (.52, 2.2), (.30, 4.3)):
        sheet.line(oval(c, c, c * r, c * r, 40, start, start + 1.7), hexa('#c2d2e4'), 2, 7)
    outline(sheet, oval(c, c, c - 5, c - 5, 80), RIM, 2.6)
    return sheet.picture(), (c, c)


def heap(width=300):
    sheet = Sheet(width, 116)
    block(sheet, closed([(4, 110), (width * .14, 58), (width * .36, 24), (width * .62, 14), (width * .86, 52), (width - 4, 110), (width * .5, 113)], 80), SNOW, .86, 3, (-.4, -.4), .1, RIM, 2)
    return sheet.picture(), (width / 2, 100)


def river_bridge(mended=False, width=330, tall=330):
    """The bridge between the two banks, seen from its end: broken in the middle, or with its ropes tied again."""
    sheet = Sheet(width, tall)
    c, low, far = width / 2, tall - 14, tall - 14 - 126
    side = lambda k: 128 + (82 - 128) * k
    line = lambda k: low + (far - low) * k
    rope = lambda points, thick: [sheet.line(curve(points, 40), hexa(tone), thick + extra) for tone, extra in ((INK, 5), ('#c9a063', 0))]
    for s in (-1, 1):
        plank(sheet, [(c + s * (side(0) - 26), low), (c + s * (side(0) - 6), low), (c + s * (side(1) - 6), far), (c + s * (side(1) - 18), far)], .34, 3, BARK, False, width=2.6)
    for k, (a, b) in enumerate(((.86, 1.0), (.72, .84))):
        jag = 0 if k == 0 else 34
        plank(sheet, [(c - side(a), line(a)), (c + side(a) - jag, line(a)), (c + side(b) - jag * 1.5, line(b)), (c - side(b), line(b))], .56 + .06 * k, 5 + k, WOOD, width=2.6)
    for k, (a, b) in enumerate(((-.05, .09), (.11, .22))):
        jag = 0 if k == 0 else 52
        plank(sheet, [(c - side(a) + jag, line(a)), (c + side(a), line(a)), (c + side(b), line(b)), (c - side(b) + jag * 1.4, line(b))], .60 + .06 * k, 8 + k, WOOD, width=2.6)
    for s in (-1, 1):
        x0, x1 = c + s * (side(0) + 8), c + s * (side(1) + 5)
        plank(sheet, box(x1 - 7, far - 92, x1 + 7, far + 8), .50, 12 + s, WOOD, False, width=2.6)
        if mended:
            for up in (.86, .48):
                rope([(x0, low - 150 * up), ((x0 + x1) / 2, (low - 150 * up + far - 92 * up) / 2 + 13), (x1, far - 92 * up)], 5)
        else:
            rope([(x1, far - 78), (x1 - s * 5, far - 40), (x1 - s * 16, far + 14)], 4)
            rope([(x0, low - 128), (x0 - s * 9, low - 84), (x0 - s * 4, low - 40), (x0 - s * 20, low - 12)], 5)
        plank(sheet, box(x0 - 11, low - 156, x0 + 11, low + 6), .56, 15 + s, WOOD, False, width=2.8)
        block(sheet, oval(x0, low - 156, 14, 8, 30), WOOD, .8, 4, width=2.6)
    return sheet.picture(), (c, low)


def lantern(lit=True, tall=250):
    """A lantern on its post, with a cap of snow."""
    sheet = Sheet(126, tall)
    plank(sheet, box(30, 26, 45, tall - 2), .5, 3, WOOD, False)
    plank(sheet, box(22, 30, 98, 42), .58, 4, WOOD)
    sheet.line([(80, 42), (80, 56)], hexa(IRON[1]), 4)
    block(sheet, [(54, 74), (80, 52), (106, 74)], IRON, .5, 5, width=2)
    block(sheet, box(60, 74, 100, 124), WARM if lit else ('#2b3848', '#46586c', '#7d92a6', '#b6c6d4'), .75 if lit else .45, 6, width=2.4)
    if lit:
        sheet.poly(closed([(73, 118), (74, 102), (80, 86), (86, 102), (87, 118)], 24), hexa('#fffdf0'), False)
    sheet.line([(80, 74), (80, 124)], hexa(IRON[1]), 3)
    block(sheet, box(55, 122, 105, 133), IRON, .5, 7, width=2)
    snow_on(sheet, 20, 100, 30, 9, 15)
    return sheet.picture(), (62, tall - 6)


def star(sheet, cx, cy, r):
    """The carollers' star, in coloured paper with tassels."""
    for k, a in enumerate(np.linspace(0, 2 * np.pi, 7)[:-1]):
        d, n = np.array([np.sin(a), -np.cos(a)]), np.array([np.cos(a), np.sin(a)])
        c = np.array([cx, cy])
        tones = (RED, GOLD, BLUE)[k % 3]
        tip = c + d * r * .96
        block(sheet, [c + d * r * .34 - n * r * .30, tip, c + d * r * .34 + n * r * .30], tones, .60, k, width=2)
        block(sheet, [c + d * r * .42 - n * r * .13, c + d * r * .76, c + d * r * .42 + n * r * .13], CREAM, .82, k + 9, width=1.2)
        for s in (-1, 0, 1):
            sheet.line([tip, tip + d * 4 + n * s * 6 + (0, 9)], hexa(tones[2]), 2.6)
    block(sheet, oval(cx, cy, r * .44, r * .44, 50), GOLD, .66, 3, width=2.4)
    block(sheet, oval(cx, cy, r * .33, r * .33, 50), ('#1d2f5e', '#2f4a8c', '#5474b8'), .5, 4, width=1.6)
    for k, a in enumerate(np.linspace(0, 2 * np.pi, 9)[:-1]):
        sheet.line([(cx, cy), (cx + np.sin(a) * r * .24, cy - np.cos(a) * r * .24)], hexa('#ffe9a8'), 5, 1)
    sheet.poly(oval(cx, cy, r * .08, r * .08, 16), hexa('#fffbe0'))


def star_alone(size=200):
    sheet = Sheet(size, size)
    star(sheet, size / 2, size / 2, size * .46)
    return sheet.picture(), (size / 2, size * .92)


def handbell(size=120):
    sheet = Sheet(size, size * 1.3)
    c = size / 2
    plank(sheet, box(c - 9, 4, c + 9, 54), .5, 3, WOOD, False)
    block(sheet, oval(c, 142, 11, 10, 24), BRASS, .5, 5, width=2)
    block(sheet, closed([(c - 16, 52), (c + 16, 52), (c + 26, 78), (c + 36, 118), (c + 52, 138), (c - 52, 138), (c - 36, 118), (c - 26, 78)], 80), BRASS, .62, 4, (-.7, -.2))
    for y, w in ((116, 36), (124, 42)):
        sheet.line([(c - w, y), (c + w, y)], hexa(BRASS[1]), 2.4)
    return sheet.picture(), (c, 146)


# ---- gates -----------------------------------------------------------------------------------------

def carved(sheet, x, low, high, wide=44):
    """A post with a twisted rope, a sun and a rosette, as the gates of the north have."""
    plank(sheet, box(x - wide / 2, low - high, x + wide / 2, low), .60, int(x), WOOD, False, width=2.4)
    for k, y in enumerate(np.arange(low - high * .50, low - 26, 17)):
        sheet.line(curve([(x - wide * .30, y), (x, y + 7), (x + wide * .30, y + 17)], 10), hexa(WOOD[0]), 7, 5)
        sheet.line(curve([(x - wide * .30, y - 2), (x, y + 5), (x + wide * .30, y + 15)], 10), hexa(WOOD[3]), 2.6)
    for y, r in ((low - high * .82, wide * .36), (low - high * .62, wide * .32)):
        block(sheet, oval(x, y, r, r, 30), WOOD, .80, 5, width=1.8)
        for a in np.linspace(0, 2 * np.pi, 7)[:-1]:
            sheet.poly(oval(x + np.cos(a) * r * .5, y + np.sin(a) * r * .5, r * .24, r * .24, 12), hexa(WOOD[1]))
        sheet.poly(oval(x, y, r * .18, r * .18, 12), hexa(RED[2]))


def gate(opened=False, width=500, tall=560):
    """The gate of a village, with a small shingled roof."""
    sheet = Sheet(width, tall)
    low, mid = tall - 4, width / 2
    leaf = 128
    if opened:                          # the two leaves are turned away: narrow and dark
        for side in (-1, 1):
            x = mid + side * 118
            plank(sheet, [(x - 17, low - 300 + 16 * side), (x + 17, low - 300 - 16 * side), (x + 17, low), (x - 17, low)], .34, 7, WOOD, False)
    else:
        for side in (-1, 1):
            for k in range(5):
                x = mid + side * (12 + k * leaf / 5.0)
                y = low - 300 - 34 * np.sin((k + .5) / 5 * np.pi / 2 + (0 if side > 0 else 0)) * .0 - 9 * (4 - k)
                plank(sheet, [(x - 13, y), (x + 13, y), (x + 13, low - 6), (x - 13, low - 6)], .56 + .06 * (k % 2), k + 9, WOOD, False, width=1.8)
            for y in (low - 250, low - 60):
                plank(sheet, box(min(mid + side * 4, mid + side * 134), y - 9, max(mid + side * 4, mid + side * 134), y + 9), .42, int(y), WOOD)
            c = np.array([mid + side * 66, low - 156])
            for r, tone in ((40, WOOD[0]), (34, RED[2]), (23, CREAM[3]), (12, PLUM[2])):
                sheet.poly([c - (0, r), c + (r, 0), c + (0, r), c - (r, 0)], hexa(tone))
    for x in (mid - 156, mid + 156):
        carved(sheet, x, low, 400)
    plank(sheet, box(mid - 196, low - 424, mid + 196, low - 392), .58, 21, WOOD, width=2.4)
    for k, x in enumerate(np.linspace(mid - 176, mid + 176, 13)):
        sheet.poly([(x, low - 419), (x + 10, low - 408), (x, low - 397), (x - 10, low - 408)], hexa((RED[2], CREAM[3], PLUM[2])[k % 3]))
    for side in (-1, 1):
        sheet.line(curve([(mid + side * 134, low - 330), (mid + side * 124, low - 372), (mid + side * 84, low - 392)], 16), hexa(INK), 17)
        sheet.line(curve([(mid + side * 134, low - 330), (mid + side * 124, low - 372), (mid + side * 84, low - 392)], 16), hexa(WOOD[2]), 12)
    block(sheet, [(mid - 232, low - 420), (mid - 186, low - 500), (mid + 186, low - 500), (mid + 232, low - 420)], ('#2c2422', '#4a3d38', '#6c5b52', '#937f71'), .5, 22)
    for y in (low - 440, low - 460, low - 480):
        sheet.line([(mid - 226 + (low - 420 - y) * .58, y), (mid + 226 - (low - 420 - y) * .58, y)], hexa('#2c2422'), 2)
    snow_on(sheet, mid - 214, mid + 214, low - 462, 12, 52)
    return sheet.picture(), (mid, low - 4)

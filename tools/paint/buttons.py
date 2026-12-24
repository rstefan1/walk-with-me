"""What lies over the picture: the round buttons, the letters and the board with the name of the game."""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from brush import Sheet, curve, hexa, oval, smooth
from nature import WOOD
from shade import INK, block, closed, outline, shaded
from things import GOLD, IRON, RED, heart_line
from tomorrow import LINEN
from village import rhombs

DARK = ('#24160e', '#4a2f1c', '#6d4729', '#8f6239', '#b58755')
TEAL = ('#0d3440', '#17586a', '#2b8294', '#63b3bb', '#b5e0dd')
OCHRE = ('#5a3410', '#94601d', '#c98d2e', '#e9bd5e', '#fbe3a2')
PALE = ('#b79c70', '#dcc79c', '#f3e6c6', '#fdf5e0', '#fffdf4')


def strokes(sheet, lines, thick):
    """Thick cream strokes with a dark edge, all of them one figure."""
    for extra, tone in ((11, INK), (0, PALE[3])):
        for points in lines:
            for a, b in zip(points, points[1:]):
                sheet.line([a, b], hexa(tone), thick + extra, thick + extra)
            for x, y in points:
                sheet.poly(oval(x, y, (thick + extra) / 2, (thick + extra) / 2, 24), hexa(tone))


def up(sheet, x, y):
    strokes(sheet, [[(x - 29, y + dy + 13), (x, y + dy - 13), (x + 29, y + dy + 13)] for dy in (-15, 20)], 12)


def heart(sheet, x, y):
    sheet.poly(heart_line(x, y + 2, 49), hexa(INK), False)
    sheet.poly(heart_line(x, y + 2, 42), hexa(PALE[3]), False)


def hand(sheet, x, y):
    fingers = [((x - 17, y + 6), (x - 23, y - 30)), ((x - 5, y), (x - 7, y - 41)), ((x + 8, y), (x + 10, y - 39)), ((x + 20, y + 6), (x + 26, y - 27)), ((x - 18, y + 26), (x - 41, y + 4))]
    palm = closed([(x - 24, y + 2), (x + 25, y + 2), (x + 26, y + 24), (x + 13, y + 43), (x - 12, y + 43), (x - 25, y + 26)], 40)
    middle = np.array([x, y + 22])
    sheet.poly(middle + (palm - middle) * 1.20, hexa(INK))
    for extra, tone in ((10, INK), (0, PALE[3])):
        for a, b in fingers:
            sheet.line([a, b], hexa(tone), 12.5 + extra, 12.5 + extra)
            sheet.poly(oval(*b, (12.5 + extra) / 2, (12.5 + extra) / 2, 24), hexa(tone))
    sheet.poly(palm, hexa(PALE[3]))
    sheet.line(curve([(x - 14, y + 16), (x, y + 21), (x + 15, y + 14)], 12), hexa(PALE[1]), 3)


def ahead(sheet, x, y, tone=INK):
    points = [(x - 14, y - 32), (x + 19, y), (x - 14, y + 32)]
    for a, b in zip(points, points[1:]):
        sheet.line([a, b], hexa(tone), 17, 17)
    for a in points:
        sheet.poly(oval(*a, 8.5, 8.5, 24), hexa(tone))


def disc(tones, figure, size=200):
    """A round spot of colour with an ink line around it, not quite even, painted like the clothes of the two."""
    sheet = Sheet(size, size)
    c, turn = size / 2, np.linspace(0, 2 * np.pi, 120, endpoint=False)
    r = c - 9 + 1.5 * np.sin(turn * 2 + .6) + .9 * np.sin(turn * 3 + 2)
    ring = np.stack([c + r * np.cos(turn), c + r * np.sin(turn)], 1)
    sheet.poly(ring, hexa(INK), False)
    block(sheet, c + (ring - c) * .925, tones, .57, 8, (-.12, -.34), .05, ink=None)
    figure(sheet, c, c)
    return sheet.picture()


def rim(width, tall, r, inset, wobble, seed):
    """The edge of a box with round corners that was cut by hand."""
    x0, y0, x1, y1 = inset, inset, width - inset, tall - inset
    points = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        points += [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in np.radians(np.linspace(a, a + 90, 14))]
    line = []
    for a, b in zip(points, points[1:] + points[:1]):
        n = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) / 14))
        line += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    line, turn = np.array(line), np.linspace(0, 2 * np.pi, len(line), endpoint=False)
    middle = np.array([width / 2, tall / 2])
    away = np.sign(line - middle)
    rng = np.random.default_rng(seed)
    swing = sum(np.sin(turn * k + rng.uniform(0, 6)) / 2 for k in (5, 9, 14))
    return line + away * (swing * wobble)[:, None]


def panel(tones, light, seed, width=560, tall=150):
    """What words are written on. It is cut in nine: the corners (40 wide) keep their size, the rest is stretched."""
    sheet = Sheet(width, tall)
    sheet.poly(rim(width, tall, 36, 3, 1.1, seed), hexa(INK), False)
    block(sheet, rim(width, tall, 30, 10, 1.0, seed), tones, light - .16, seed, (-.1, -.2), .10, ink=None, cell=26)
    block(sheet, rim(width, tall, 26, 14, 1.2, seed + 1), tones, light, seed + 2, (-.12, -.22), .09, ink=None, cell=30)
    return sheet.picture()


def tail(width=60, tall=58):
    """The point under a bubble; its upper part is paper that hides the line of the bubble."""
    sheet, up = Sheet(width, tall), 15
    sheet.poly([(2, up), (width / 2 - 3, tall - 3), (width / 2 + 2, tall - 3), (width - 2, up)], hexa(INK), False)
    block(sheet, [(8, 0), (8, up - 1), (width / 2, tall - 12), (width - 8, up - 1), (width - 8, 0)], PAPER, .70, 3, (-.02, -.02), .05, ink=None)
    art = sheet.picture()
    art[..., 3] *= smooth(0, 6, np.arange(tall))[:, None]
    return art


SAND = ('#a07a45', '#d2ac6c', '#ecd19a', '#f6e3b8', '#fbeecd')      # what the keys do: warmer than what they say
PAPER = ('#a98a5e', '#dcc79c', '#f3e6c6', '#fbf3dd', '#fffaf0')
KRAFT = ('#6a4526', '#a87b4c', '#cfa673', '#e6c799', '#f7e4c0')


def letter(width=320, tall=240):
    """A sheet of old paper with a sewn border. The middle is one plain colour, since it is stretched under the words."""
    sheet = Sheet(width, tall)
    rng = np.random.default_rng(5)
    x0, y0, x1, y1 = 6, 6, width - 6, tall - 6
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    rim = np.vstack([np.linspace(a, b, 28, endpoint=False) for a, b in zip(corners, corners[1:])])
    sheet.poly(rim + rng.uniform(-1.7, 1.7, rim.shape), hexa(INK), False)
    inside = np.clip(rim, (x0 + 3.4, y0 + 3.4), (x1 - 3.4, y1 - 3.4))
    sheet.poly(inside + rng.uniform(-.8, .8, rim.shape), hexa(PAPER[1]), False)
    sheet.poly([(x0 + 8, y0 + 8), (x1 - 8, y0 + 8), (x1 - 8, y1 - 8), (x0 + 8, y1 - 8)], hexa(PAPER[3]))
    for y in (27, tall - 27):
        for side in (-10, 10):
            sheet.line([(20, y + side), (width - 20, y + side)], hexa(RED[1]), 2)
        rhombs(sheet, [(x, y) for x in range(30, width - 20, 20)], 8, (RED[2], TEAL[2]))
    for x in (17, width - 17):
        for y in range(46, tall - 40, 10):
            sheet.line([(x, y), (x, y + 5)], hexa(RED[2]), 2.4)
    return sheet.picture()


def pocket(width=560, tall=200):
    """The front of an open envelope: the letter stands in it."""
    sheet = Sheet(width, tall)
    x0, y0, x1, y1, middle = 6, 8, width - 6, tall - 8, width / 2
    sheet.poly([(x0, y0), (middle, 92), (x1, y0), (x1, y1), (x0, y1)], hexa(KRAFT[1]), False)
    block(sheet, [(x0, y0), (middle - 6, 108), (x0, y1)], KRAFT, .56, 4, (-.2, -.2), .05, width=4)
    block(sheet, [(x1, y0), (middle + 6, 108), (x1, y1)], KRAFT, .46, 5, (-.2, -.2), .05, width=4)
    block(sheet, [(x0, y1), (middle - 24, 86), (middle, 76), (middle + 24, 86), (x1, y1)], KRAFT, .62, 6, (-.1, -.25), .05, width=4)
    outline(sheet, [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x1, y1), (x0, y1)], INK, 5)
    rhombs(sheet, [(x, y1 - 14) for x in range(40, width - 30, 24)], 8, (RED[2], PAPER[4]))
    return sheet.picture()


def seal(size=120):
    """Red wax with a heart pressed in it."""
    sheet = Sheet(size, size)
    c = size / 2
    turn = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    r = c - 9 + 3.2 * np.sin(turn * 5 + 1) + 2 * np.sin(turn * 8)
    block(sheet, np.stack([c + r * np.cos(turn), c + r * np.sin(turn)], 1), RED, .46, 3, (-.4, -.5), .06, width=5)
    block(sheet, oval(c, c, c - 21, c - 21, 60), RED, .34, 4, (.35, .4), .05, ink=RED[0], width=3)
    sheet.poly(heart_line(c, c + 2, 24), hexa(RED[0]), False)
    sheet.poly(heart_line(c, c + 3, 20), hexa(RED[3]), False)
    return sheet.picture()


FONTS = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/fonts/baloo2-latin%s.woff2' % more) for more in ('', '-ext')]


def painted(sheet, words, x, y, size, tones, edge=7, seed=1, swing=3.0, step=0):
    """Letters cut out one by one: none stands quite straight. `x` is their middle, `y` the line they stand on."""
    fine, rng = sheet.fine, np.random.default_rng(seed)
    fonts = [ImageFont.truetype(name, int(size * fine)) for name in FONTS]
    for font in fonts:
        font.set_variation_by_axes([800])
    # The letters ș and ț are in the second file.
    font_of = lambda letter: fonts[ord(letter) > 255]
    wide = [font_of(letter).getlength(letter) * (1.02 if letter != ' ' else .9) for letter in words]
    pen, mask = x * fine - sum(wide) / 2, np.zeros(sheet.alpha.shape, np.float32)
    for k, letter in enumerate(words):
        picture = Image.new('L', (int(size * fine * 2),) * 2)
        middle = size * fine
        ImageDraw.Draw(picture).text((middle, middle * 1.35), letter, 255, font_of(letter), anchor='ms')
        picture = picture.rotate(rng.uniform(-swing, swing), Image.Resampling.BICUBIC)
        left, top = int(pen + wide[k] / 2 - middle), int((y + (step if k % 2 else -step)) * fine - middle * 1.35)
        part = np.asarray(picture, np.float32) / 255
        r0, c0 = max(0, -top), max(0, -left)
        area = mask[max(0, top):top + part.shape[0], max(0, left):left + part.shape[1]]
        np.maximum(area, part[r0:r0 + area.shape[0], c0:c0 + area.shape[1]], out=area)
        pen += wide[k]
    grow = lambda by: cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(by * fine) * 2 + 1,) * 2))
    dark = grow(edge)
    low = np.roll(dark, int(edge * .8 * fine), 0)
    sheet.lay(hexa(INK), np.maximum(dark, low))
    rows = np.linspace(0, 1, mask.shape[0], dtype=np.float32)
    span = np.flatnonzero(mask.max(1) > .1)
    light = 1 - (np.arange(mask.shape[0]) - span[0]) / max(1, span[-1] - span[0])
    shaded(sheet, mask, np.repeat((.42 + .4 * light[:, None]).astype(np.float32), mask.shape[1], 1), tones, seed, .05)


def hung(words, hearts, width=760, tall=280):
    """Words on a carved board on two ropes. The dots of the letters i, at `hearts`, are hearts."""
    sheet = Sheet(width, tall)
    middle = width / 2
    for x in (150, width - 150):
        for tone, thick in ((INK, 13), (OCHRE[2], 7)):
            sheet.line([(x, 0), (x, 50)], hexa(tone), thick)
        for y in range(4, 46, 9):
            sheet.line([(x - 3, y + 4), (x + 3, y)], hexa(OCHRE[0]), 2)
    edge = lambda grow, down=0: np.array([(26 - grow, 62 - grow), (46 - grow, 40 - grow), (width - 46 + grow, 40 - grow), (width - 26 + grow, 62 - grow), (width - 26 + grow, 226 + grow), (width - 46 + grow, 248 + grow), (46 - grow, 248 + grow), (26 - grow, 226 + grow)], float) + (0, down)
    block(sheet, edge(10, 13), DARK, .30, 3, width=6)
    block(sheet, edge(10), WOOD, .66, 5, (-.1, -.5), .06, width=5.5)
    block(sheet, edge(-13), WOOD, .30, 6, (-.1, -.3), .06, width=4)
    for k, y in enumerate((92, 143, 196)):
        sheet.line(curve([(42, y), (middle, y + 6 - 5 * k), (width - 42, y + 1)], 60), hexa(WOOD[0]), 2, 3)
    rhombs(sheet, [(x, 41.5) for x in range(64, width - 50, 26)], 8, (RED[2], LINEN[3], TEAL[2], LINEN[3]))
    for x in (30, width - 30):
        rhombs(sheet, [(x, y) for y in range(80, 220, 26)], 8, (RED[2], LINEN[3], TEAL[2], LINEN[3]))
    painted(sheet, words, middle, 180, 122, PAPER, 6.5, 4, 3.4, 3)
    for x in hearts:
        sheet.poly(heart_line(x, 103, 31), hexa(INK), False)
        block(sheet, heart_line(x, 102, 24), RED, .58, 4, (-.4, -.5), .06, ink=None)
    return sheet.picture()


def stitch(width=64, tall=30):
    """One turn of the seam on a sheet of paper, as on the sleeves of their shirts."""
    sheet = Sheet(width * 3, tall)
    for k in range(3):
        x = k * width
        for a, b in (((x, 4), (x + width, 4)), ((x, tall - 4), (x + width, tall - 4))):
            sheet.line([a, b], hexa(RED[1]), 2.4)
        rhombs(sheet, [(x + width / 2, tall / 2)], 10, (RED[2],))
        rhombs(sheet, [(x + 6, tall / 2), (x + width - 6, tall / 2)], 6, (TEAL[2], TEAL[2]))
    return sheet.picture()[:, width:width * 2]


ALL = {'stitch': stitch, 'said': lambda: panel(PAPER, .78, 3), 'tail': tail, 'told': lambda: panel(SAND, .72, 5), 'title': lambda: hung('Hai cu mine', (224.5, 542)), 'final': lambda: hung('Sfârșit', (437,), 620), 'letter': letter, 'pocket': pocket, 'seal': seal, 'arrow': lambda: disc(PALE, ahead), 'arrow-red': lambda: disc(RED, lambda sheet, x, y: strokes(sheet, [[(x - 13, y - 30), (x + 18, y), (x - 13, y + 30)]], 14)), 'jump': lambda: disc(TEAL, up), 'act': lambda: disc(OCHRE, hand), 'love': lambda: disc(RED, heart)}


def write(folder):
    """As PNG with few colours, which every browser opens."""
    os.makedirs(folder, exist_ok=True)
    for name, paint in ALL.items():
        picture = Image.fromarray((np.clip(paint(), 0, 1) * 255).round().astype(np.uint8), 'RGBA')
        path = os.path.join(folder, name + '.png')
        picture.quantize(200, Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
        print('ui/%-19s %4d %4d %4d KB' % (name, *picture.size, os.path.getsize(path) / 1024))

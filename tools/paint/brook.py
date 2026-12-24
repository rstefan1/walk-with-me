"""Water and what leads over it: waves that go on without an end, ropes, boards and carved posts."""
import numpy as np

from brush import Sheet, curve, hexa, noise, oval, smooth
from nature import BARK, WOOD
from shade import INK, block, box, closed, plank
from things import GOLD, IRON, RED
from village import rhombs

LONG, DEEP, EDGE = 640, 170, 6           # one turn of the waves, how deep it is painted, and what it has more on both sides
SURFACE = 22                             # where the middle of the waves is, from the top of the picture
WATER = ('#123c58', '#1c5878', '#2d7f9b', '#4fa9b8', '#8fd3d2', '#dff5ec')


def crest(x, high=9.0, waves=8):
    """Waves as a child cuts them out of paper: round below, with a soft point on top."""
    a = 2 * np.pi * x / LONG
    return SURFACE - high * ((1 - np.abs(np.sin(a * waves / 2 + .25 * np.sin(a * 2)))) ** 1.25 - .36) - 1.6 * np.sin(a * 3 + 1)


def water():
    fine = 2
    wide, over = LONG * fine, 240
    tall = DEEP * fine

    def loop(cell, seed, stretch):
        art, t = noise(tall, wide + over, cell, seed, stretch), np.linspace(0, 1, over)
        out = art[:, :wide].copy()
        out[:, :over] = art[:, :over] * np.sqrt(t) + art[:, wide:] * np.sqrt(1 - t)
        return out

    v, u = np.mgrid[0:tall, 0:wide].astype(np.float32) / fine
    down = v - crest(u)
    # Light on top, then broad brush marks that follow the waves, and one colour at the end, which goes on below.
    calm = 1 - smooth(DEEP - 60, DEEP - 12, v)
    value = .80 * np.exp(-np.clip(down, 0, None) / 38) + .12 + (loop(26, 4, 5) * .085 + loop(9, 8, 6) * .04) * calm
    stops, place = np.stack([hexa(tone) for tone in WATER]), np.clip(value, 0, .82) * 5
    low = place.astype(int)
    part = smooth(.18, .82, place - low)[..., None]
    rgb = stops[low] * (1 - part) + stops[np.minimum(low + 1, 5)] * part
    foam = smooth(7.2, 5.4, down + loop(16, 5, 2) * 1.6)[..., None]
    rgb = rgb * (1 - foam) + hexa('#f3fbf2') * foam
    line = (smooth(6.2, 7.4, down) * smooth(10.5, 8.6, down))[..., None] * .55
    rgb = rgb * (1 - line) + hexa('#1f6480') * line
    rgb = np.dstack([rgb, smooth(-.4, .4, down)])
    sheet = Sheet(LONG * 3, DEEP)
    sheet.rgb[:], sheet.alpha[:] = np.tile(rgb[..., :3], (1, 3, 1)), np.tile(rgb[..., 3], (1, 3))
    # Short strokes of light, bent like the waves.
    rng = np.random.default_rng(12)
    for k in range(15):
        x, y, long = (k * 43 + rng.uniform(-14, 14)) % LONG, 26 + (k * 37 % 5) * 19 + rng.uniform(-5, 5), rng.uniform(30, 62)
        dim = np.clip((y - 20) / 110, 0, 1)
        tone = hexa('#c9efe6') * (1 - dim) + hexa('#3f93ab') * dim
        for turn in range(3):
            x0 = x + turn * LONG
            for a, b in ((0, .5), (.5, 1)):
                t = np.linspace(a, b, 14)
                points = np.stack([x0 + t * long, SURFACE + y + 7 * np.sin(t * np.pi)], 1)
                sheet.line(points, tone, 1 + 3.2 * a * 2 if a == 0 else 4.2, 4.2 if a == 0 else 1)
    art = sheet.picture()
    return art[:, LONG - EDGE:LONG * 2 + EDGE], (EDGE, SURFACE)


def rope(long=72):
    """A piece of twisted rope: the pieces are laid one into the other."""
    sheet = Sheet(long, 16)
    sheet.line([(1, 8), (long - 1, 8)], hexa(INK), 13)
    sheet.line([(0, 8), (long, 8)], hexa('#c79a58'), 8.4)
    sheet.line([(0, 6), (long, 6)], hexa('#e8c98c'), 3)
    for x in range(-4, long, 9):
        sheet.line([(x, 11.6), (x + 7, 4.4)], hexa('#7d5526'), 1.9)
    return sheet.picture(), (long / 2, 8)


def slat(k, long=54):
    """One board of a hanging bridge, seen from its side."""
    sheet = Sheet(long, 26)
    plank(sheet, closed([(4, 6), (long * .5, 4 + k), (long - 4, 6), (long - 2, 13), (long - 5, 21), (long * .5, 22 - k), (5, 21), (2, 13)], 40), .62 + .10 * k, 31 + k, WOOD, width=2.6)
    for x in (12, long - 12):
        sheet.poly(oval(x, 12.5, 2.4, 2.4, 12), hexa(IRON[0]))
    return sheet.picture(), (long / 2, 13)


def pillar(tall=176):
    """A carved post that holds the ropes of a bridge, with a small roof and a painted band."""
    sheet = Sheet(62, tall)
    x = 31
    plank(sheet, [(x - 13, 30), (x + 13, 30), (x + 15, tall - 3), (x - 15, tall - 3)], .52, 5, WOOD, False, width=2.8)
    for y in (tall - 54, tall - 34):
        plank(sheet, box(x - 17, y, x + 17, y + 9), .66, y, WOOD, width=2.2)
    plank(sheet, box(x - 18, 56, x + 18, 86), .74, 9, WOOD, width=2.4)
    rhombs(sheet, [(x - 8, 71), (x + 8, 71)], 9, (RED[2], GOLD[3]))
    plank(sheet, closed([(x - 25, 33), (x - 14, 17), (x, 5), (x + 14, 17), (x + 25, 33), (x, 30)], 50), .40, 7, BARK, width=2.8)
    return sheet.picture(), (x, tall - 5)


def bridge(width=560):
    """Boards on two beams with a railing, let down with a rope; its hinge is at the far end."""
    up = 74
    sheet = Sheet(width, up + 58)
    xs = np.linspace(34, width - 34, 6)
    for a, b in zip(xs[:-1], xs[1:]):
        for y, sag in ((up - 52, 9), (up - 24, 7)):
            line = curve([(a, y), ((a + b) / 2, y + sag), (b, y)], 24)
            sheet.line(line, hexa(INK), 9)
            sheet.line(line, hexa('#cda063'), 4.6)
    for k, x in enumerate(xs):
        plank(sheet, box(x - 7, up - 62, x + 7, up + 22), .56, 40 + k, WOOD, False, width=2.4)
        block(sheet, oval(x, up - 64, 9.5, 7, 24), WOOD, .82, k, width=2.4)
    plank(sheet, box(8, up + 32, width - 6, up + 50), .36, 3, BARK, width=2.6)
    count = 13
    for k in range(count):
        a, b = 6 + k * (width - 12) / count, 6 + (k + 1) * (width - 12) / count - 1
        plank(sheet, box(a, up + 14, b, up + 34), .60 + .11 * (k % 2), k, WOOD, width=2.4)
    block(sheet, oval(width - 14, up + 40, 10, 10, 24), IRON, .55, 5, width=2.4)
    return sheet.picture(), (width - 12, up + 16)


def reeds(tones, seed=3, snow=False):
    """Reeds at the edge of the water, some with their brown heads."""
    rng = np.random.default_rng(seed)
    sheet = Sheet(130, 176)
    for k in range(17):
        x, lean, tall = 65 + rng.normal(0, 17), rng.normal(0, 17), rng.uniform(70, 140)
        line = curve([(x, 174), (x + lean * .3, 174 - tall * .55), (x + lean * 1.3, 174 - tall)], 14)
        sheet.line(line, hexa(tones[0]), 8, 2.4)
        sheet.line(line, hexa(tones[1 + k % 3]), 5, .8)
    for k, (x, lean, tall) in enumerate(((46, -14, 140), (72, 4, 158), (90, 16, 126))):
        line = curve([(x, 174), (x + lean * .4, 174 - tall * .5), (x + lean, 174 - tall)], 16)
        sheet.line(line, hexa(tones[0]), 5, 3.4)
        head = curve([line[-1], line[-3], line[-5]], 10)
        sheet.line(head, hexa(INK), 14, 14)
        sheet.poly(oval(*head[0], 7, 7, 16), hexa(INK))
        sheet.poly(oval(*head[-1], 7, 7, 16), hexa(INK))
        sheet.line(head, hexa('#7a4a26'), 9, 9)
        sheet.line(head + (-1.8, 0), hexa('#b47a44'), 2.8, 2.8)
        if snow:
            block(sheet, oval(head[0][0], head[0][1] - 4, 8, 5, 20), ('#a9bdd2', '#d4e0ec', '#f4f9fd', '#ffffff'), .8, k, width=1.4)
    return sheet.picture(), (65, 172)

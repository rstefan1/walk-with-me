"""Skies, mountains, hills and the ground they walk on, in the colours of each season: call `use` first."""
import numpy as np

from brush import Sheet, glow, grain, hexa, mix, noise, oval, smooth
from shade import closed, ramp, shaded

EARTH = ('#2a1911', '#48301f', '#6d4c30', '#93704a', '#bd9a6b')
SUMMER = {
    'grass': ('#1d3a1c', '#33602a', '#568a35', '#8db548', '#cfdc78'), 'path': ('#6b4e30', '#977548', '#c4a06a', '#e4c892', '#f7e8bd'),
    'flowers': ['#fffdf0', '#fffdf0', '#ffd94f', '#e2483c', '#7f7bd0', '#e89ac0'],
    'ranges': [('#7fa9c0', '#a9c9cf'), ('#5b8ba0', '#93bcb6'), ('#457a7a', '#83b094')],
    'hills': [('#3f7050', '#5f9560', '#93b970', '#c5d88c'), ('#34683c', '#5a9445', '#90ba55', '#cbda7c'), ('#2c5c2c', '#4f8a37', '#86b349', '#c9d76e')],
    'firs': [('#24483f', '#3f6d50', '#6f9a63'), ('#183c2a', '#2f6138', '#649148'), ('#123021', '#28552c', '#5a873d')], 'leaves': None,
    'sky': ([(0, '#3f86b8'), (.3, '#6fb0d0'), (.62, '#b5dbe0'), (.95, '#f3ecc9')], '#fffaf0', '#a9c6d6', .7), 'roofs': ['#8c3f2c', '#6e4a35', '#7d3a34']}
AUTUMN = {
    'grass': ('#3d3116', '#6a5a22', '#9c8a33', '#cdb350', '#efdf97'), 'path': ('#5f4129', '#8b6640', '#b98f5c', '#dbb986', '#f3dfb4'),
    'flowers': ['#d9772b', '#c8452b', '#f0b63c', '#8d3f2a', '#e9a24a'],
    'ranges': [('#8f9fbd', '#c3bfca'), ('#76809c', '#b9a8a6'), ('#7d6f6a', '#c2a377')],
    'hills': [('#6d6a3f', '#9a8f4c', '#c7b264', '#e8d795'), ('#6b5a2a', '#9c8436', '#cbab4d', '#ecd384'), ('#584d20', '#8b7a2f', '#bfa444', '#e6cd77')],
    'firs': [('#3b4a3c', '#5c6a48', '#8b8f5a'), ('#2e3f2b', '#4c5c35', '#7d8245'), ('#24331f', '#43522b', '#717a3b')],
    'leaves': [('#6b2a18', '#b0482a', '#e07f3c'), ('#7d4a14', '#c98625', '#f3c04e'), ('#5a1f1a', '#97302a', '#cf5a3c'), ('#6b5a1a', '#a8923a', '#dfc865')],
    'sky': ([(0, '#5b86a8'), (.3, '#94b3c2'), (.62, '#e2d6bd'), (.95, '#fbe3b0')], '#fff4df', '#b9b0b4', .8), 'roofs': ['#9a4a30', '#8a3d2b', '#a65a3a']}
WINTER = {
    'grass': ('#7e93b4', '#a7bad3', '#cddbe9', '#ecf3f8', '#ffffff'), 'path': ('#8c9cb8', '#b1c0d6', '#d3deea', '#eef4f8', '#ffffff'),
    'flowers': ['#ffffff', '#dfeaf5'],
    'ranges': [('#9db4cf', '#d6e2ec'), ('#87a2c1', '#e4edf4'), ('#7690b0', '#eaf1f6')],
    'hills': [('#8ba3bf', '#b3c6d9', '#d8e4ee', '#f3f7fa'), ('#8199b8', '#adc1d6', '#d6e2ed', '#f5f9fb'), ('#7c94b4', '#a8bcd3', '#d3e0ec', '#f8fbfd')],
    'firs': [('#4b6a78', '#7f9fab', '#dfeaf0'), ('#2f4f5a', '#5f8390', '#d4e4eb'), ('#20404a', '#4b707b', '#cfe1e9')], 'leaves': None,
    'sky': ([(0, '#7da3c6'), (.3, '#a8c5dc'), (.62, '#d9e5ee'), (.95, '#f8ecdf')], '#ffffff', '#b4c6d8', 1.0), 'roofs': ['#dfe9f2', '#eef4f8', '#c9d8e6']}
SPRING = {
    'grass': ('#28521f', '#47802f', '#78b040', '#aed45c', '#e3f0a0'), 'path': ('#6d5136', '#9b7a50', '#c9a673', '#e8cd9a', '#faecc6'),
    'flowers': ['#ffffff', '#ffe04f', '#ffe04f', '#f7b6d0', '#a98be0', '#ffffff'],
    'ranges': [('#8db6cc', '#bcd9da'), ('#6ba0ab', '#a9d0be'), ('#559080', '#9cc89b')],
    'hills': [('#4e8558', '#74ab66', '#a8cf7a', '#d9ec9d'), ('#437c40', '#6cac49', '#a4d05c', '#ddf08c'), ('#3a7030', '#62a23c', '#9bcc50', '#d9ee80')],
    'firs': [('#2f5d4a', '#4c8259', '#83b36c'), ('#235235', '#3f7a42', '#77ac52'), ('#1c4629', '#386d35', '#6da147')],
    'leaves': [('#a8607c', '#e6a3bb', '#fde3ea'), ('#4d7a2a', '#86b83f', '#cde67a'), ('#8f86a8', '#d9d2e6', '#ffffff'), ('#3f6d2c', '#74a83c', '#bcdc6a')],
    'sky': ([(0, '#4b97cc'), (.3, '#84c1de'), (.62, '#c6e6e6'), (.95, '#fdf0cf')], '#ffffff', '#b2cfdf', .6), 'roofs': ['#a5482f', '#8c3f2c', '#b0623f']}
SEASONS = {'summer': SUMMER, 'autumn': AUTUMN, 'winter': WINTER, 'spring': SPRING}
LOOK = dict(SUMMER)


def use(season):
    LOOK.clear()
    LOOK.update(SEASONS[season], name=season)


def sky(width, tall, stops, seed, cloud, shadow, amount=.5):
    """A painted sky: `stops` are (height 0..1, colour)."""
    y, x = np.mgrid[0:tall, 0:width].astype(np.float32)
    t = np.clip(y / tall + noise(tall, width, 160, seed, 5, 3) * .035, 0, 1)
    picture = np.zeros((tall, width, 3), np.float32) + hexa(stops[0][1])
    for (a, _), (b, color) in zip(stops, stops[1:]):
        picture = mix(picture, hexa(color), smooth(a, b, t)[..., None])
    rng = np.random.default_rng(seed)
    # Clouds: heaps of round puffs, lit from the upper left.
    for _ in range(int(9 * amount) + 3):
        cx, cy, size = rng.uniform(0, width), rng.uniform(.12, .56) * tall, rng.uniform(60, 150)
        size *= .55 + .7 * (1 - cy / tall)
        cover, light = np.zeros((tall, width), np.float32), np.zeros((tall, width), np.float32)
        for k in range(16):
            px, r = cx + rng.normal(0, size * 1.25), size * rng.uniform(.25, .62)
            py = cy - rng.uniform(0, .55) * size * np.exp(-((px - cx) / size / 1.5) ** 2)
            far = np.hypot(x - px, (y - py) * 1.35) / r
            puff = smooth(1.05, .72, far + noise(tall, width, 26, seed + k, 1.5, 3) * .13)
            lit = np.clip(.62 - .42 * (x - px) / r * .6 - .55 * (y - py) / r, 0, 1)
            light = light * (1 - puff) + lit * puff
            cover = np.maximum(cover, puff)
        cover *= smooth(cy + size * .42, cy + size * .02, y + noise(tall, width, 40, seed + 5, 3, 3) * 9)
        color = mix(hexa(shadow), hexa(cloud), smooth(.15, .8, light)[..., None])
        picture = mix(picture, color, (cover * rng.uniform(.72, .95))[..., None])
    return np.clip(picture + grain(tall, width, seed, .016), 0, 1)


def day():
    stops, cloud, shadow, amount = LOOK['sky']
    return sky(1400, 900, stops, 4 + len(LOOK['name']) * 3, cloud, shadow, amount)


def evening():
    picture = sky(1400, 900, [(0, '#35406f'), (.25, '#6d5f8e'), (.5, '#c97f7d'), (.72, '#f3ae6f'), (.95, '#ffe0a0')], 11, '#ffd9a6', '#a56f86', .25)
    glow(picture, 980, 600, 520, hexa('#ffcf78'), .9)
    return picture


def night():
    picture = sky(1400, 900, [(0, '#101a3a'), (.35, '#1f2f5c'), (.7, '#3c4b7e'), (.95, '#6f6f9c')], 15, '#6f7aa8', '#2a3767', .3)
    glow(picture, 1060, 210, 300, hexa('#dfe6ff'), .55)
    sheet = Sheet(1400, 900, 2)
    sheet.poly(oval(1060, 210, 46, 46, 60), hexa('#fdf6dc'))
    for dx, dy, r in ((-14, -10, 9), (12, 8, 12), (-6, 20, 6), (20, -18, 6)):
        sheet.poly(oval(1060 + dx, 210 + dy, r, r * .9, 24), hexa('#e9dfc0'))
    moon = sheet.picture()
    return np.clip(picture * (1 - moon[..., 3:]) + moon[..., :3] * moon[..., 3:], 0, 1)


def cave():
    """The far wall of the cave, with folds of stone."""
    tall, width = 900, 1400
    y, x = np.mgrid[0:tall, 0:width].astype(np.float32)
    folds = noise(tall, width, 90, 3, .5, 4) + .5 * np.sin(x / 46 + noise(tall, width, 200, 4, 1, 2) * 5)
    light = np.clip(.42 + folds * .16 - .25 * np.abs(y / tall - .55), 0, 1)
    picture = mix(hexa('#232a40'), hexa('#8d93a8'), light[..., None])
    glow(picture, 420, 420, 420, hexa('#4aa6b8'), .35)
    glow(picture, 1040, 300, 380, hexa('#8a6fd0'), .30)
    return np.clip(picture + grain(tall, width, 5, .02), 0, 1)


def wave(width, seed, parts):
    """A line that ends as it begins: sums of whole waves."""
    rng = np.random.default_rng(seed)
    x = np.arange(width) / width * 2 * np.pi
    return sum(high * np.sin(x * count + rng.uniform(0, 6.28)) for count, high in parts)


def loops(height_, width, cell, seed, stretch=1.0, octaves=4):
    """Noise that repeats at the sides."""
    edge = width // 6
    wide = noise(height_, width + edge, cell, seed, stretch, octaves)
    t = np.linspace(0, 1, edge)[None, :]
    out = wide[:, :width].copy()
    out[:, :edge] = wide[:, :edge] * t + wide[:, width:] * (1 - t)
    return out


def mountains(width=2200, tall=620):
    """The far mountains: long, wooded, blue."""
    out = np.zeros((tall, width, 4), np.float32)
    out[..., :3] = hexa(LOOK['ranges'][0][0])
    y = np.mgrid[0:tall, 0:width][0].astype(np.float32)
    x = np.mgrid[0:tall, 0:width][1].astype(np.float32)
    ranges = [(150, 21, [(2, 46), (3, 34), (7, 16), (17, 5)], *LOOK['ranges'][0]),
              (265, 22, [(1, 34), (3, 40), (5, 22), (11, 9), (37, 2.5)], *LOOK['ranges'][1]),
              (380, 23, [(2, 36), (4, 30), (9, 13), (23, 6), (61, 2.5)], *LOOK['ranges'][2])]
    for k, (base, seed, parts, near, far) in enumerate(ranges):
        line = base + wave(width, seed, parts)[None, :] + np.abs(loops(1, width, 7, seed, 1, 2)) * (1 + 3 * k)
        land = smooth(line - 1.2, line + 1.2, y)
        ridge = loops(tall, width, 120, seed + 3, 1.5, 4)
        depth = np.clip((y - line) / 260 + ridge * .10, 0, 1)
        color = mix(hexa(near), hexa(far), smooth(.05, .95, depth)[..., None])
        lit = smooth(.0, .6, ridge) * .09 * smooth(190, 0, y - line)
        color = color + lit[..., None] * hexa('#ffe9b8')
        out[..., :3] = mix(out[..., :3], color, land[..., None])
        out[..., 3] = np.maximum(out[..., 3], land)
    out[..., :3] = np.clip(out[..., :3] + grain(tall, width, 5, .02), 0, 1)
    return out


def tiny_fir(sheet, x, y, size, tones, rng):
    for level in range(4):
        top = y - size * (1 - level * .22)
        half = size * (.10 + .075 * level)
        points = [(x, top), (x + half, top + size * .36), (x, top + size * .31), (x - half, top + size * .36)]
        sheet.poly(points, ramp(tones, .35 + .12 * level + rng.uniform(-.1, .1)), False)
        sheet.poly([(x, top), (x - half, top + size * .36), (x - half * .2, top + size * .31)], ramp(tones, .68 + rng.uniform(-.1, .1)), False)


def tiny_tree(sheet, x, y, size, tones, rng):
    sheet.poly([(x - size * .05, y), (x - size * .03, y - size * .5), (x + size * .03, y - size * .5), (x + size * .05, y)], hexa('#4a3424'))
    for dx, dy, r in ((-.20, -.48, .22), (.20, -.46, .22), (0, -.42, .24), (-.08, -.74, .23), (.12, -.70, .20)):
        sheet.poly(oval(x + dx * size, y + dy * size, r * size, r * size, 14), ramp(tones, .22 + rng.uniform(0, .15)))
        sheet.poly(oval(x + (dx - .05) * size, y + (dy - .06) * size, r * size * .7, r * size * .66, 12), ramp(tones, .70 + rng.uniform(-.15, .2)))


def tiny_house(sheet, x, y, s, rng):
    wall, roof = rng.choice(['#f3e6cc', '#e8d2a6', '#dfe6e2']), rng.choice(LOOK['roofs'])
    sheet.poly([(x - s * .5, y - s * .5), (x + s * .5, y - s * .5), (x + s * .5, y), (x - s * .5, y)], hexa(wall))
    sheet.poly([(x + s * .12, y - s * .5), (x + s * .5, y - s * .5), (x + s * .5, y), (x + s * .12, y)], hexa(wall) * .82)
    sheet.poly([(x - s * .66, y - s * .46), (x - s * .3, y - s * 1.0), (x + s * .3, y - s * 1.0), (x + s * .66, y - s * .46)], hexa(roof))
    sheet.poly([(x - s * .66, y - s * .46), (x - s * .3, y - s * 1.0), (x, y - s * 1.0), (x - s * .1, y - s * .46)], hexa(roof) * 1.18)
    sheet.poly([(x - s * .3, y - s * .36), (x - s * .1, y - s * .36), (x - s * .1, y - s * .14), (x - s * .3, y - s * .14)], hexa('#4d5d6a'))


def tiny_hay(sheet, x, y, s):
    sheet.poly([(x - s * .32, y), (x - s * .30, y - s * .4), (x - s * .1, y - s * .85), (x, y - s), (x + s * .1, y - s * .85), (x + s * .30, y - s * .4), (x + s * .32, y)], hexa('#c79b48'), False)
    sheet.poly([(x - s * .30, y), (x - s * .28, y - s * .4), (x - s * .08, y - s * .85), (x - s * .02, y)], hexa('#ecca74'), False)


def hills(width=2400, tall=700):
    """Rolling hills with meadows, fir woods, houses and haystacks."""
    sheet = Sheet(width, tall, 1)
    x, y = sheet.grid()
    rng = np.random.default_rng(31)
    sets = [(120, 41, [(1, 30), (2, 26), (5, 12)], LOOK['hills'][0], 110, 34),
            (245, 42, [(1, 26), (3, 34), (4, 14)], LOOK['hills'][1], 80, 46),
            (400, 43, [(2, 34), (3, 22), (7, 8)], LOOK['hills'][2], 40, 66)]
    for k, (base, seed, parts, tones, trees, size) in enumerate(sets):
        line = base + wave(width, seed, parts)
        land = smooth(line - 1, line + 1, y)
        slope = -np.gradient(line)
        patches = loops(tall, width, 170, seed + 1, 2.6, 2)
        light = .66 + .9 * slope[None, :] - .30 * smooth(0, 260, y - line) + .22 * np.round(patches * 1.6) / 1.6
        shaded(sheet, land, light, tones, seed, .07, .018)
        # Rows of bushes between the fields.
        for _ in range(7):
            sx, lean, down = rng.uniform(160, width - 160), rng.uniform(-150, 150), rng.uniform(50, 130)
            for run in np.linspace(0, 1, 26):
                px = sx + run * lean + 14 * np.sin(run * 4)
                py = line[int(px)] + 8 + run * down
                r = (3 + 2.2 * k) * rng.uniform(.6, 1.2) * (.6 + .5 * run)
                sheet.poly(oval(px, py, r * 1.2, r, 12), ramp(tones, .14 + rng.uniform(0, .10)))
                sheet.poly(oval(px - r * .3, py - r * .35, r * .7, r * .5, 10), ramp(tones, .42 + rng.uniform(0, .12)))
        spots = []
        while len(spots) < trees:
            middle = rng.uniform(0, width)
            for _ in range(rng.integers(5, 16)):
                tx = middle + rng.normal(0, 70)
                if 24 < tx < width - 24:
                    spots.append((line[int(tx)] + abs(rng.normal(0, 46)) + 4, tx))
        for ty, tx in sorted(spots):
            if LOOK['leaves'] and rng.random() < .72:
                tiny_tree(sheet, tx, ty, size * rng.uniform(.6, 1.0), LOOK['leaves'][rng.integers(len(LOOK['leaves']))], rng)
            else:
                tiny_fir(sheet, tx, ty, size * rng.uniform(.75, 1.3), LOOK['firs'][k], rng)
        for _ in range(3 + k * 2):
            tx = rng.uniform(60, width - 60)
            ty = line[int(tx)] + rng.uniform(22, 70)
            (tiny_house if rng.random() < .55 else lambda s, a, b, c, r: tiny_hay(s, a, b, c))(sheet, tx, ty, size * .62, rng)
    return sheet.picture()


def meadow(width=2000, tall=420):
    """The meadow just behind the path."""
    sheet = Sheet(width, tall, 1)
    x, y = sheet.grid()
    line = 70 + wave(width, 61, [(1, 14), (3, 9), (8, 3)])
    shaded(sheet, smooth(line - 1, line + 1, y), .80 - .36 * smooth(0, 260, y - line) + loops(tall, width, 120, 62, 3, 3) * .10, LOOK['grass'], 63, .10, .02)
    rng = np.random.default_rng(64)
    spots = sorted((rng.uniform(-10, 300), rng.uniform(8, width - 8)) for _ in range(900 if LOOK['name'] == 'winter' else 5200))
    for down, sx in spots:
        sy = line[int(sx)] + down
        long = 7 + down * .07
        lit = np.clip(.84 - down * .0014 + rng.normal(0, .13), .1, .98)
        lean = rng.normal(1.5, 3.5)
        sheet.line([(sx, sy + 2), (sx + lean * .4, sy - long * .5), (sx + lean, sy - long)], ramp(LOOK['grass'], lit), 1.6 + down * .008, .5)
    for _ in range(300):
        down = rng.uniform(4, 210)
        sx = rng.uniform(8, width - 8)
        size = 1.5 + down * .014
        sheet.poly(oval(sx, line[int(sx)] + down, size, size * .8, 10), hexa(rng.choice(LOOK['flowers'])))
    return sheet.picture()


# ---- the strip of ground, bent by the game along the line of the board ------------------------------

LONG, OVER, ABOVE, UNDER, UNIT = 2560, 200, 46, 430, 1.25


def looped(picture):
    """Lets the end of a strip go over into its beginning."""
    ready = np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]])
    t = np.linspace(0, 1, OVER)[None, :, None]
    out = ready[:, :LONG].copy()
    out[:, :OVER] = ready[:, :OVER] * t + ready[:, LONG:] * (1 - t)
    out[..., :3] = np.where(out[..., 3:] > 1e-3, out[..., :3] / np.maximum(out[..., 3:], 1e-3), 0)
    return out


def earth(seed):
    """Earth with stones; below it ends in one colour, which the game goes on with. `down` is in units under the line."""
    width, tall = LONG + OVER, int((ABOVE + UNDER) / UNIT)
    sheet = Sheet(width, tall, 2)
    gx, gy = sheet.grid()
    down = gy * UNIT - ABOVE
    rng = np.random.default_rng(seed)
    shaded(sheet, smooth(0, 1.4, down), .60 - .42 * smooth(60, 380, down) + noise(*gx.shape, 60, seed + 1, 3, 3) * .10, EARTH, seed, .12, .03)
    for _ in range(int(width / 26)):
        px, py = rng.uniform(4, width - 4), rng.uniform(150, 420)
        ry = rng.uniform(5, 17)
        rx, cy = ry * rng.uniform(1.1, 1.8), (ABOVE + py) / UNIT
        a = np.linspace(0, 2 * np.pi, 9)[:-1]
        stone = np.stack([px + np.cos(a) * rx * rng.uniform(.82, 1.1, 8), cy + np.sin(a) * ry * rng.uniform(.82, 1.1, 8)], 1)
        dark = smooth(420, 120, py)
        sheet.poly(stone, mix(hexa('#3a2a20'), hexa('#8c7a66'), .75 * dark), False)
        sheet.poly(stone * .72 + stone.mean(0) * .28 - (rx * .10, ry * .22), mix(hexa('#49372a'), hexa('#b5a288'), .75 * dark), False)
    return sheet, gx, down, rng


def finish(sheet, down):
    picture = sheet.picture()
    under = (np.arange(sheet.height) * UNIT - ABOVE)[:, None]
    picture[..., :3] = mix(picture[..., :3], hexa('#2a1911'), smooth(230, 415, under)[..., None])
    return looped(picture)


def land(seed=5):
    """A path in the grass."""
    sheet, gx, down, rng = earth(seed)
    width, grass, snow = sheet.width, LOOK['grass'], LOOK['name'] == 'winter'
    rough = noise(*gx.shape, 60, seed, 2, 3) * 7
    turf = smooth(112 + 14, 112 - 6, down + rough * (2.6 if snow else 1.6))
    shaded(sheet, turf * smooth(0, 1.4, down), .74 - .46 * smooth(34, 118, down) + rough * .01, grass, seed + 2, .12, .025)
    way = smooth(2, 5, down + rough * .1) * smooth(52, 44, down + rough)
    shaded(sheet, way, (.80 if snow else .74) - .30 * smooth(8, 50, down) + noise(*gx.shape, 22, seed + 3, 5, 3) * .10, LOOK['path'], seed + 4, .10, .035)
    line = ABOVE / UNIT
    for _ in range(int(width / 7)):
        px, d, r = rng.uniform(0, width), rng.uniform(12, 44), rng.uniform(1.2, 3.6)
        sheet.poly(oval(px, line + d / UNIT, r * 1.5, r * .8, 10), ramp(LOOK['path'], rng.choice([.15, .3, .95])))
    thin = .12 if snow else 1
    blades = [(rng.uniform(0, width), rng.uniform(-1, 5), rng.uniform(10, 25)) for _ in range(int(width * .55 * thin))]
    blades += [(rng.uniform(0, width), rng.uniform(46, 62), rng.uniform(9, 20)) for _ in range(int(width * .9 * thin))]
    blades += [(rng.uniform(0, width), rng.uniform(62, 122), rng.uniform(-22, 15)) for _ in range(int(width * 1.5 * (0 if snow else 1)))]
    for px, d, long in sorted(blades, key=lambda blade: blade[1]):
        base = line + d / UNIT
        lean = rng.normal(1, 5)
        color = ramp(('#6b6146', '#a59a72', '#d9cfa8'), rng.random()) if snow else ramp(grass, np.clip(.80 - d * .0046 + rng.normal(0, .13), .05, .97))
        sheet.line([(px, base), (px + lean * .4, base - long * .55), (px + lean, base - long)], color, rng.uniform(2, 3.4), .6)
    # What lies on the ground: fallen leaves in autumn, small flowers in spring.
    if LOOK['name'] in ('autumn', 'spring'):
        for _ in range(420 if LOOK['name'] == 'autumn' else 260):
            px, d, r = rng.uniform(0, width), rng.uniform(4, 108), rng.uniform(2.4, 5)
            if LOOK['name'] == 'spring' and d < 52:
                continue
            a = rng.uniform(0, 3.14)
            c, s = np.cos(a) * r, np.sin(a) * r * .6
            cy = line + d / UNIT
            sheet.poly([(px - c, cy - s), (px + s * .8, cy - c * .4), (px + c, cy + s), (px - s * .8, cy + c * .4)], hexa(rng.choice(LOOK['flowers'])))
    return finish(sheet, down)


def town(seed=8):
    """Paving stones of an old town."""
    sheet, gx, down, rng = earth(seed)
    tones = ('#4a4542', '#77706a', '#a39b91', '#cbc3b6', '#ece6da')
    shaded(sheet, smooth(0, 1.4, down) * smooth(74, 66, down), .22, tones, seed, .08)
    line = ABOVE / UNIT
    for row, (d, high) in enumerate(((6, 11), (18, 13), (32, 15))):
        px = -10.
        while px < sheet.width + 10:
            long = rng.uniform(20, 34) * (1 + row * .15)
            c, y0 = px + long / 2, line + (d + high / 2) / UNIT
            sheet.poly(oval(c, y0, long * .47, high * .42, 20), ramp(tones, .50 + rng.normal(0, .10) - row * .04))
            sheet.poly(oval(c - long * .08, y0 - high * .10, long * .30, high * .20, 16), ramp(tones, .78 + rng.normal(0, .07)))
            px += long
    px = 0.
    while px < sheet.width:
        long = rng.uniform(56, 92)
        sheet.poly([(px + 1, line + 40), (px + long - 1, line + 40), (px + long - 1, line + 58), (px + 1, line + 58)], ramp(tones, .60 + rng.normal(0, .07)))
        sheet.line([(px + 1, line + 40.5), (px + long - 1, line + 40.5)], ramp(tones, .95), 2.4)
        sheet.line([(px + 1, line + 58), (px + long - 1, line + 58)], ramp(tones, .05), 3)
        px += long
    return finish(sheet, down)


def stone(seed=12):
    """The floor of a cave."""
    sheet, gx, down, rng = earth(seed)
    tones = ('#2b2f42', '#4d536b', '#7a8096', '#a9afbf', '#dfe3ea')
    rough = noise(*gx.shape, 60, seed, 2, 3) * 9
    shaded(sheet, smooth(0, 1.4, down) * smooth(170, 120, down + rough * 2), .72 - .50 * smooth(8, 140, down) + noise(*gx.shape, 30, seed + 2, 4, 3) * .16, tones, seed, .14, .03)
    line = ABOVE / UNIT
    for _ in range(130):
        px, r = rng.uniform(0, sheet.width), rng.uniform(5, 16)
        d = rng.uniform(4, 60)
        sheet.poly(oval(px, line + d / UNIT, r * 1.5, r * .5, 20), ramp(tones, .28))
        sheet.poly(oval(px - r * .2, line + d / UNIT - r * .16, r * 1.1, r * .3, 18), ramp(tones, .80))
    return finish(sheet, down)


def rails(seed=14):
    """A railway line on its bed of stones."""
    sheet, gx, down, rng = earth(seed)
    line, tones = ABOVE / UNIT, ('#3d3833', '#6d655c', '#9c9284', '#c7bda9')
    shaded(sheet, smooth(0, 1.4, down - 8) * smooth(92, 84, down), .3, tones, seed, .2)
    for _ in range(5200):
        px, d, r = rng.uniform(0, sheet.width), rng.uniform(12, 86), rng.uniform(2.4, 5)
        sheet.poly(oval(px, line + d / UNIT, r * 1.2, r * .8, 8), ramp(tones, rng.uniform(.1, .95)))
    for px in np.arange(10, sheet.width, 40):
        sheet.poly([(px, line + 8), (px + 20, line + 8), (px + 23, line + 24), (px - 3, line + 24)], hexa('#4d3524'))
        sheet.poly([(px, line + 8), (px + 20, line + 8), (px + 20.5, line + 11), (px - .5, line + 11)], hexa('#8a6444'))
    for y0, dark, lit in ((2, '#3a3535', '#e3dcd2'), (14, '#2c2828', '#b9b1a5')):
        sheet.line([(0, line + y0 + 2), (sheet.width, line + y0 + 2)], hexa(dark), 8)
        sheet.line([(0, line + y0 - .5), (sheet.width, line + y0 - .5)], hexa(lit), 2.6)
    return finish(sheet, down)

"""Trees, haystacks, mushrooms, flowers, stones and animals. Each painter returns (picture, anchor)."""
import numpy as np

from brush import Sheet, curve, hexa, mix, noise, oval, smooth
from shade import INK, block, box, closed, outline, plank, ramp, shaded

FIR = ('#0f2a22', '#1d4632', '#2f6a3e', '#5b9450', '#a5c56c')
LEAF = ('#173a1c', '#2c6128', '#4f8d33', '#8bbb46', '#d6e27c')
BIRCH = ('#264a1e', '#467a2c', '#79a93c', '#b3cf56', '#e8ec94')
BARK = ('#1f120c', '#40291b', '#69472e', '#977050', '#c5a27c')
HAY = ('#5f3d14', '#94682a', '#c99a45', '#ecca74', '#fbeeb4')
WOOD = ('#2b1a10', '#523622', '#7f5a3a', '#ae8659', '#d8b888')
STONE = ('#33302f', '#5c5753', '#8c857d', '#b9b1a5', '#e2dccf')


def fir(tall, seed, tones=FIR):
    rng = np.random.default_rng(seed)
    w = tall * .56
    sheet = Sheet(w, tall)
    cx = w / 2
    plank(sheet, np.array([(cx - tall * .022, tall * .6), (cx + tall * .022, tall * .6), (cx + tall * .030, tall - 2), (cx - tall * .030, tall - 2)]), .4, seed, BARK, False)
    levels = 19
    for k in range(levels, -1, -1):
        t = k / levels
        y = tall * (.03 + .80 * t)
        half = w * .48 * (.04 + .96 * t ** .88) * rng.uniform(.88, 1.06)
        count = int(12 + 74 * t)
        for u in sorted(rng.uniform(-1, 1, count), key=lambda v: -abs(v)):
            reach = half * u
            droop = tall * (.030 + .055 * abs(u) + .010 * rng.random())
            light = .52 - .30 * u + rng.normal(0, .12) - .14 * (1 - abs(u)) * t
            thick = tall * (.012 + .008 * t)
            sheet.line(curve([(cx + reach * .04, y - tall * .004), (cx + reach * .72, y + droop * .45), (cx + reach, y + droop)], 7), ramp(tones, light), thick, thick * .15)
            for side in (.55, .8):
                sx, sy = cx + reach * side, y + droop * side * .7
                sheet.line([(sx, sy), (sx + reach * .10, sy + tall * .026)], ramp(tones, light - .10), thick * .55, 1)
    sheet.line([(cx, 2), (cx, tall * .1)], ramp(tones, .6), 1, tall * .012)
    return sheet.picture(), (cx, tall - 4)


def tree(tall, seed, tones=LEAF, trunk=BARK, wide=.86):
    """A leafy tree: clouds of leaves, the lit ones in front."""
    rng = np.random.default_rng(seed)
    w = tall * wide
    sheet = Sheet(w, tall)
    cx = w / 2
    foot = curve([(cx - tall * .055, tall), (cx - tall * .026, tall * .86), (cx - tall * .024, tall * .5)], 20)
    side = curve([(cx + tall * .022, tall * .5), (cx + tall * .030, tall * .86), (cx + tall * .062, tall)], 20)
    plank(sheet, np.vstack([foot, side]), .5, seed, trunk, False)
    for a in (-.7, .55, -.25):
        sheet.line(curve([(cx, tall * .66), (cx + a * w * .18, tall * .52), (cx + a * w * .42, tall * .38)], 14), hexa(trunk[1]), tall * .030, tall * .008)
    puffs = []
    for _ in range(34):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 1) ** .6
        puffs.append((cx + np.cos(a) * r * w * .33, tall * .37 + np.sin(a) * r * tall * .24, tall * rng.uniform(.085, .15)))
    puffs.sort(key=lambda puff: puff[1] * .2 + puff[2] * -1.0 + rng.uniform(0, 30))
    for n, (px, py, r) in enumerate(puffs):
        place = -.30 * (px - cx) / (w * .4) - .34 * (py - tall * .37) / (tall * .28)
        sheet.poly(oval(px, py, r * .84, r * .78, 26), ramp(tones, .22 + .25 * place))
        for _ in range(int(150 + 60 * r / 30)):
            a, far = rng.uniform(0, 6.28), rng.uniform(0, 1) ** .5
            lx, ly = px + np.cos(a) * far * r, py + np.sin(a) * far * r * .92
            light = .46 + .55 * place - .26 * np.cos(a) * far - .34 * np.sin(a) * far + rng.normal(0, .09)
            size = tall * rng.uniform(.0065, .012)
            turn = a + rng.normal(0, .7)
            d = np.array([np.cos(turn), np.sin(turn)]) * size
            n_ = np.array([-d[1], d[0]]) * .5
            c = np.array([lx, ly])
            sheet.poly([c - d, c + n_, c + d, c - n_], ramp(tones, light))
    return sheet.picture(), (cx, tall - 4)


def birch(tall, seed, tones=BIRCH):
    return tree(tall, seed, tones, ('#3a3632', '#a7a197', '#ddd8cc', '#f4f0e4', '#ffffff'), .62)


def bush(width, seed, tones=LEAF):
    rng = np.random.default_rng(seed)
    tall = width * .62
    sheet = Sheet(width, tall)
    for n in range(15):
        px, r = rng.uniform(.18, .82) * width, width * rng.uniform(.10, .18)
        py = tall * (1 - rng.uniform(.18, .66) * (1 - abs(px / width - .5) * 1.1))
        sheet.poly(oval(px, py, r * .85, r * .75, 24), ramp(tones, .16))
        for _ in range(190):
            a, far = rng.uniform(0, 6.28), rng.uniform(0, 1) ** .5
            c = np.array([px + np.cos(a) * far * r, py + np.sin(a) * far * r])
            light = .58 - .24 * np.cos(a) * far - .34 * np.sin(a) * far + rng.normal(0, .1) - .3 * (py / tall - .5)
            size, turn = width * rng.uniform(.010, .019), a + rng.normal(0, .7)
            d = np.array([np.cos(turn), np.sin(turn)]) * size
            m = np.array([-d[1], d[0]]) * .5
            sheet.poly([c - d, c + m, c + d, c - m], ramp(tones, light))
    return sheet.picture(), (width / 2, tall - 6)


def haystack(tall=330, seed=3):
    """A stack of hay around its pole, as in Bucovina; soft enough to bounce on."""
    rng = np.random.default_rng(seed)
    w = tall * 1.02
    sheet = Sheet(w, tall)
    cx = w / 2
    plank(sheet, box(cx - 5, 2, cx + 5, tall * .3), .55, seed, WOOD, False)
    shape = closed([(cx, tall * .10), (cx + w * .10, tall * .14), (cx + w * .27, tall * .34), (cx + w * .42, tall * .62), (cx + w * .455, tall * .86), (cx + w * .40, tall * .985),
                    (cx, tall * .995), (cx - w * .40, tall * .985), (cx - w * .455, tall * .86), (cx - w * .42, tall * .62), (cx - w * .27, tall * .34), (cx - w * .10, tall * .14)], 120)
    x, y = sheet.grid()
    u, v = (x - cx) / (w * .45), (y - tall * .1) / (tall * .9)
    inside = sheet.mask(shape)
    shaded(sheet, inside, .66 - .34 * u - .30 * v ** 2, HAY, seed, .16)
    blades = Sheet(w, tall)
    for _ in range(2600):
        t = rng.uniform(.02, 1) ** .7
        half = w * .455 * min(1, (.12 + t * 1.12) ** .8)
        q = rng.uniform(-1, 1)
        sx, sy = cx + q * half, tall * (.10 + .89 * t)
        long = rng.uniform(14, 34)
        lean = q * (.75 - .55 * t) + rng.normal(0, .16)
        light = .62 - .30 * q - .28 * t ** 2 + rng.normal(0, .17)
        blades.line([(sx, sy - long * .4), (sx + lean * long * .5, sy + long * .1), (sx + lean * long, sy + long * .6)], ramp(HAY, light), rng.uniform(1.6, 3), .6)
    sheet.lay(blades.rgb, blades.alpha * np.maximum(inside, smooth(.4, .9, noise(*inside.shape, 6, seed, 1, 1)) * smooth(tall * .8, tall, y)))
    return sheet.picture(), (cx, tall - 6)


def mushroom(width=250, seed=5, spots=True, cap=('#5c0f12', '#99201d', '#cf3b2c', '#f0694a', '#ffb18a')):
    sheet = Sheet(width, width * .86)
    w, cx = width, width / 2
    x, y = sheet.grid()
    stem = closed([(cx - w * .10, w * .38), (cx + w * .10, w * .38), (cx + w * .105, w * .62), (cx + w * .165, w * .83), (cx, w * .85), (cx - w * .165, w * .83), (cx - w * .105, w * .62)], 80)
    block(sheet, stem, ('#6f5c46', '#a8937a', '#dccbb0', '#f6ecd6', '#fffdf2'), .74, seed, (-.55, -.25))
    skirt = closed([(cx - w * .115, w * .46), (cx + w * .115, w * .46), (cx + w * .19, w * .55), (cx + w * .06, w * .575), (cx - w * .08, w * .57), (cx - w * .19, w * .55)], 60)
    block(sheet, skirt, ('#8a765c', '#c9b698', '#efe3cb', '#fffaf0'), .74, seed + 1, (-.4, -.3))
    under = closed([(cx - w * .43, w * .36), (cx, w * .30), (cx + w * .43, w * .36), (cx + w * .22, w * .445), (cx, w * .46), (cx - w * .22, w * .445)], 70)
    block(sheet, under, ('#7b5d47', '#b0917a', '#dfc7ac', '#f6e8d2'), .50, seed + 2)
    top = closed([(cx - w * .47, w * .335), (cx - w * .42, w * .18), (cx - w * .24, w * .055), (cx, w * .02), (cx + w * .24, w * .055), (cx + w * .42, w * .18), (cx + w * .47, w * .335), (cx + w * .24, w * .39), (cx, w * .40), (cx - w * .24, w * .39)], 110)
    inside = sheet.mask(top)
    shaded(sheet, inside, .70 - .42 * (x - cx) / w - 1.0 * (y - w * .14) / w, cap, seed + 3, .08)
    rng = np.random.default_rng(seed)
    for px, py, r in ((-.27, .20, .055), (-.05, .11, .062), (.18, .17, .055), (.33, .26, .040), (-.13, .29, .046), (.09, .30, .042), (-.39, .28, .026), (.05, .20, .024)) if spots else ():
        spot = closed([(cx + px * w + np.cos(a) * r * w * rng.uniform(.85, 1.2) * (1 - .3 * abs(px)), py * w + np.sin(a) * r * w * .72 * rng.uniform(.85, 1.2)) for a in np.linspace(0, 6.28, 9)[:-1]], 40)
        block(sheet, spot, ('#bfa58d', '#e9dac2', '#fff8e8', '#ffffff'), .74, seed + 4, ink='#7b231c', width=1.4)
    sheet.lay(hexa('#fff3dc'), smooth(1.1, .3, np.hypot((x - cx + w * .24) / (w * .13), (y - w * .10) / (w * .035))) * .5 * inside)
    outline(sheet, top, '#3a0c0c', 2.6)
    return sheet.picture(), (cx, w * .83)


def tuft(width, seed, tones=('#1d3a1c', '#33602a', '#568a35', '#8db548', '#cfdc78'), flowers=()):
    """Long grass in front of the path, with flowers of the hay meadows."""
    rng = np.random.default_rng(seed)
    tall = width * .8
    sheet = Sheet(width, tall)
    for _ in range(int(width * .55)):
        sx = width * .5 + rng.normal(0, width * .16)
        lean, long = (sx - width * .5) * .5 + rng.normal(0, width * .05), tall * rng.uniform(.35, .82)
        sheet.line(curve([(sx, tall - 1), (sx + lean * .3, tall - long * .55), (sx + lean, tall - long)], 9), ramp(tones, rng.uniform(.15, .95)), rng.uniform(3, 5.5), .7)
    for kind in flowers:
        sx = width * rng.uniform(.28, .72)
        px, py = sx + (sx - width * .5) * .7, tall * rng.uniform(.12, .42)
        sheet.line(curve([(sx, tall - 1), (mix(sx, px, .4), mix(tall, py, .55)), (px, py)], 14), ramp(tones, .5), 3, 2)
        s = width * .075
        if kind == 'daisy':
            for a in np.linspace(0, 6.28, 12)[:-1]:
                sheet.poly(oval(px + np.cos(a) * s * .75, py + np.sin(a) * s * .62, s * .36, s * .26, 14) , mix(hexa('#fffdf2'), hexa('#cfd4dd'), .5 * (np.sin(a) > .3)))
            sheet.poly(oval(px, py, s * .42, s * .36, 18), hexa('#f2b92c'))
            sheet.poly(oval(px - s * .1, py - s * .1, s * .2, s * .15, 12), hexa('#ffdf74'))
        elif kind == 'poppy':
            for dx, dy, light in ((-.4, .05, .5), (.42, .05, .3), (0, -.28, .72), (0, .2, .42)):
                sheet.poly(oval(px + dx * s, py + dy * s, s * .72, s * .62, 22), ramp(('#7b1414', '#c42a20', '#ee5236', '#ff9a70'), light))
            sheet.poly(oval(px, py, s * .22, s * .20, 14), hexa('#25120f'))
        else:
            for k in range(3):
                bx, by = px + (k - 1) * s * .75, py + k * s * .85
                bell = closed([(bx - s * .22, by - s * .5), (bx + s * .22, by - s * .5), (bx + s * .36, by + s * .2), (bx + s * .5, by + s * .5), (bx, by + s * .36), (bx - s * .5, by + s * .5), (bx - s * .36, by + s * .2)], 40)
                block(sheet, bell, ('#3d3a86', '#6660b8', '#9a92dd', '#d3cdf6'), .6, seed + k, ink='#2c2960', width=1.2)
    return sheet.picture(), (width / 2, tall - 4)


def rock(width, seed, moss=True):
    rng = np.random.default_rng(seed)
    tall = width * .62
    sheet = Sheet(width, tall)
    a = np.linspace(np.pi, 2 * np.pi, 9)
    top = np.stack([width / 2 + np.cos(a) * width * .47 * rng.uniform(.88, 1.02, 9), tall * .96 + np.sin(a) * tall * .88 * rng.uniform(.82, 1.04, 9)], 1)
    shape = np.vstack([top, [(width * .93, tall * .98), (width * .07, tall * .98)]])
    block(sheet, shape, STONE, .56, seed, (-.4, -.5), .22)
    inside = sheet.mask(shape)
    x, y = sheet.grid()
    facet = np.array([top[2], top[4], (width * .52, tall * .62), (width * .2, tall * .7)])
    sheet.lay(hexa('#f4ecdb'), sheet.mask(facet) * .22)
    for k in (3, 5, 6):
        sheet.line(curve([top[k], (top[k] + (width * .5, tall * .8)) / 2 + rng.normal(0, 6, 2), (width * rng.uniform(.4, .7), tall * .9)], 12), hexa('#3f3a37'), 2.4, .8)
    if moss:
        shaded(sheet, inside * smooth(.08, -.06, (y - tall * .30) / tall + noise(*x.shape, 26, seed, 1, 3) * .16), .7 - .5 * (x / width - .4), ('#2c4a1f', '#4d7a2c', '#86ac42', '#c3d56c'), seed + 3, .2)
        outline(sheet, shape, INK, 2.4)
    return sheet.picture(), (width / 2, tall * .94)


def branch(width=420, seed=8):
    """A thick mossy bough to stand on, growing from a trunk at its left: its root goes over the trunk and is lost in the bark."""
    tall = width * .34
    root = 64
    sheet = Sheet(width + root, tall)
    at = lambda points: [(px + root, py) for px, py in points]
    shape = closed(at([(-root, tall * .10), (-root * .3, tall * .25), (20, tall * .29), (width * .3, tall * .26), (width * .7, tall * .22), (width * .97, tall * .20), (width * .985, tall * .30), (width * .7, tall * .40), (width * .35, tall * .52), (20, tall * .70), (-root * .3, tall * .82), (-root, tall * .98)]), 90)
    plank(sheet, shape, .5, seed, BARK)
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(shape) * smooth(tall * .34, tall * .27, y + noise(*x.shape, 24, seed, 1, 3) * 9), .72, ('#2c4a1f', '#4d7a2c', '#86ac42', '#c3d56c'), seed + 2, .22)
    rng = np.random.default_rng(seed)
    for _ in range(130):
        px = rng.uniform(.05, .96) * width
        py = tall * (.30 - .09 * px / width)
        px += root
        sheet.line([(px, py + 4), (px + rng.normal(0, 4), py - rng.uniform(4, 12))], ramp(('#2c4a1f', '#4d7a2c', '#86ac42', '#c3d56c'), rng.random()), 2.4, .6)
    for _ in range(60):
        px = rng.uniform(.2, .98) * width + root
        py = tall * rng.uniform(.38, .46)
        long = rng.uniform(18, 46)
        sheet.line(curve([(px, py), (px + 10, py + long * .5), (px + 8, py + long)], 8), ramp(FIR, rng.uniform(.2, .8)), 6, 1)
    sheet.alpha *= smooth(root * .15, root * .75, x)
    return sheet.picture(), (root, tall * .25)


def sheep(width=230, seed=12):
    w = width
    sheet = Sheet(w, w * .78)
    for lx in (.28, .38, .60, .70):
        block(sheet, box(w * lx, w * .5, w * (lx + .055), w * .74), ('#1a1513', '#352b27', '#5a4b43'), .5, seed, width=1.6)
        block(sheet, closed([(w * (lx - .006), w * .705), (w * (lx + .058), w * .705), (w * (lx + .072), w * .75), (w * (lx - .014), w * .75)], 20), ('#0f0d12', '#26222b', '#47414e'), .5, seed, width=1.6)
    rng = np.random.default_rng(seed)
    wool = ('#8d8272', '#c0b5a2', '#e6decd', '#fbf6ea', '#ffffff')
    for _ in range(70):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 1) ** .5
        px, py, s = w * (.49 + np.cos(a) * r * .29), w * (.37 + np.sin(a) * r * .17), w * rng.uniform(.055, .085)
        light = .62 - .3 * np.cos(a) * r - .42 * np.sin(a) * r
        sheet.poly(oval(px, py, s, s * .92, 20), ramp(wool, light - .26))
        sheet.poly(oval(px - s * .14, py - s * .16, s * .8, s * .72, 20), ramp(wool, light + rng.normal(0, .05)))
    head = closed([(w * .74, w * .20), (w * .86, w * .19), (w * .945, w * .33), (w * .93, w * .42), (w * .84, w * .43), (w * .75, w * .35)], 50)
    block(sheet, head, ('#1a1513', '#352b27', '#5a4b43', '#84725f'), .55, seed, width=2)
    for ex, ey in ((.735, .235), (.80, .185)):
        block(sheet, closed([(w * ex, w * ey), (w * (ex - .085), w * (ey + .01)), (w * (ex - .10), w * (ey + .055)), (w * (ex - .02), w * (ey + .05))], 30), ('#1a1513', '#352b27', '#5a4b43'), .5, seed, width=1.6)
    sheet.poly(oval(w * .845, w * .275, w * .016, w * .018, 14), hexa('#ffffff'))
    sheet.poly(oval(w * .849, w * .277, w * .010, w * .012, 12), hexa('#100b09'))
    for px, py in ((.76, .175), (.80, .155), (.725, .20)):
        sheet.poly(oval(w * px, w * py, w * .045, w * .038, 18), ramp(wool, .82))
    return sheet.picture(), (w * .5, w * .735)


def dragonfly(width=170):
    w = width
    sheet = Sheet(w, w * .7)
    for lean, light in ((-.9, .5), (-.45, .75), (.35, .55), (.75, .75)):
        tip = np.array([w * .56 + np.sin(lean) * w * .30, w * .36 - np.cos(lean) * w * .32])
        root = np.array([w * .56, w * .38])
        d = (tip - root) / np.hypot(*(tip - root))
        n = np.array([-d[1], d[0]]) * w * .055
        wing = closed([root, root + (tip - root) * .45 + n, tip + n * .5, tip - n * .4, root + (tip - root) * .45 - n], 40)
        sheet.lay(ramp(('#8fc7d8', '#c4e8ee', '#f2fdff'), light), sheet.mask(wing) * .78)
        outline(sheet, wing, '#4f8fa5', 1.3)
    body = curve([(w * .06, w * .55), (w * .3, w * .46), (w * .55, w * .40), (w * .66, w * .37)], 24)
    sheet.line(body, hexa('#123a48'), w * .035, w * .085)
    sheet.line(body, hexa('#2f8fa0'), w * .020, w * .06)
    sheet.poly(oval(w * .72, w * .35, w * .062, w * .058, 24), hexa('#123a48'))
    sheet.poly(oval(w * .735, w * .335, w * .036, w * .036, 20), hexa('#d8432f'))
    sheet.poly(oval(w * .747, w * .322, w * .011, w * .011, 10), hexa('#ffffff'))
    return sheet.picture(), (w * .5, w * .42)


def trunk(width=230, tall=1300, seed=14):
    """The trunk of a very old spruce."""
    sheet = Sheet(width, tall)
    w = width
    left = curve([(w * .30, 0), (w * .28, tall * .5), (w * .25, tall * .88), (w * .02, tall)], 40)
    right = curve([(w * .98, tall), (w * .77, tall * .88), (w * .72, tall * .5), (w * .70, 0)], 40)
    plank(sheet, np.vstack([left, right]), .46, seed, BARK, False, width=3)
    rng = np.random.default_rng(seed)
    for _ in range(420):
        t = rng.random()
        half = w * (.20 + .06 * t)
        q = rng.uniform(-.95, .95)
        px, py, r = w * .5 + q * half, tall * (.01 + .93 * t), rng.uniform(7, 17)
        sheet.poly(closed([(px - r * .6, py - r), (px + r * .5, py - r * .8), (px + r * .6, py + r), (px - r * .5, py + r * .9)], 16), ramp(BARK, .52 - .34 * q + rng.normal(0, .10)), False)
        sheet.line([(px - r * .5, py + r * .95), (px + r * .6, py + r * 1.02)], hexa(BARK[0]), 2, .8)
    return sheet.picture(), (w * .5, tall - 8)


def water(width=1000, tall=250):
    """Clear water of a mountain stream."""
    y, x = np.mgrid[0:tall, 0:width].astype(np.float32)
    line = 14 + 4 * np.sin(x / width * 2 * np.pi * 9) + 3 * np.sin(x / width * 2 * np.pi * 5 + 1)
    deep = np.clip((y - line) / tall, 0, 1)
    out = np.zeros((tall, width, 4), np.float32)
    ripple = noise(tall, width + 160, 26, 4, 6, 3)
    blend = np.linspace(0, 1, 160)[None, :]
    ripple[:, :160] = ripple[:, :160] * blend + ripple[:, width:] * (1 - blend)
    ripple = ripple[:, :width]
    out[..., :3] = mix(hexa('#7fd0d6'), hexa('#1d5f78'), smooth(0, .75, deep + ripple * .10)[..., None])
    out[..., :3] = mix(out[..., :3], hexa('#e9fbf6'), (smooth(.7, 1.3, ripple) * .55 * (1 - deep))[..., None])
    foam = smooth(9, 3, np.abs(y - line - 5))
    out[..., :3] = mix(out[..., :3], hexa('#f4fffb'), foam[..., None])
    out[..., 3] = smooth(-1, 1, y - line) * np.maximum(.86 + .12 * deep, foam)
    return np.clip(out, 0, 1), (0, 14)


def front(kind, seed=1):
    """Dark, blurred shapes very near to the eye."""
    import cv2
    if kind == 'grass':
        picture, anchor = tuft(420, seed)
    elif kind == 'boughs':
        rng = np.random.default_rng(seed)
        sheet = Sheet(620, 330, 1)
        for _ in range(9):
            sx, long, lean = rng.uniform(40, 580), rng.uniform(170, 290), rng.uniform(-90, 90)
            spine = curve([(sx, -10), (sx + lean * .5, long * .5), (sx + lean, long)], 30)
            sheet.line(spine, hexa('#ffffff'), 9, 2)
            for k in range(2, 30):
                for side in (-1, 1):
                    size = 52 * (1 - k / 34)
                    sheet.line([spine[k], spine[k] + (side * size, size * .55)], hexa('#ffffff'), 8, 1)
        picture, anchor = sheet.picture(), (310, 0)
    else:
        picture, anchor = trunk(300, 1000, seed)
    pad = 26
    wide = np.pad(picture, ((0 if kind == 'boughs' else pad, pad if kind == 'boughs' else 0), (pad, pad), (0, 0)))
    wide[..., :3] = hexa('#0c1a17')
    wide[..., 3] = cv2.GaussianBlur(wide[..., 3], (0, 0), 6)
    if kind == 'boughs':
        wide[..., 3] *= smooth(-1, 8, np.arange(wide.shape[0]) + 9)[:, None]
    return wide, (anchor[0] + pad, 0 if kind == 'boughs' else wide.shape[0])


# ---- other seasons ------------------------------------------------------------------------------

SNOW = ('#6f86ab', '#9db3cf', '#cbd9e8', '#eef4f9', '#ffffff')
SNOWY_FIR = ('#132b2c', '#2b4d4b', '#648884', '#cfe0e7', '#ffffff')
GOLDEN = ('#5e3a10', '#9c6418', '#d3962a', '#f1c64c', '#fdeaa0')
RUSTY = ('#4d1a10', '#8a3019', '#c75328', '#ec8a43', '#fbc684')
YELLOW = ('#6a5010', '#a8841c', '#dcbb35', '#f5df69', '#fdf5b8')
FRESH = ('#2a5a1c', '#4b862c', '#83b93e', '#b9dc62', '#eaf6ab')
BLOOM = ('#8f5268', '#cd8aa2', '#f0bccb', '#fce3e8', '#ffffff')
LILAC = ('#43306e', '#6f55a3', '#a68ad2', '#d5c0ee', '#f8effd')
DRY = ('#5d4a26', '#8f763f', '#c3a663', '#e6d197', '#f9eec9')


def bare(tall, seed, trunk=BARK, snow=True):
    """A tree without leaves, snow on its boughs."""
    rng = np.random.default_rng(seed)
    w = tall * .84
    sheet = Sheet(w, tall)
    cx = w / 2
    lines = []

    def grow(p, angle, long, thick, depth):
        q = p + np.array([np.cos(angle), np.sin(angle)]) * long
        middle = (p + q) / 2 + rng.normal(0, long * .07, 2)
        lines.append((curve([p, middle, q], 10), thick, thick * .68, depth))
        if depth == 0:
            return
        for side in (-1, 1) if depth > 1 else (-1, 0, 1):
            grow(q, angle + side * rng.uniform(.28, .62) + rng.normal(0, .08) - .06 * np.cos(angle), long * rng.uniform(.68, .84), thick * .64, depth - 1)
        if depth > 2 and rng.random() < .8:
            grow(middle, angle + rng.choice([-1, 1]) * rng.uniform(.7, 1.0), long * .6, thick * .4, depth - 2)
    grow(np.array([cx, tall * .74]), -np.pi / 2, tall * .20, tall * .052, 6)
    foot = curve([(cx - tall * .055, tall), (cx - tall * .030, tall * .88), (cx - tall * .026, tall * .72)], 20)
    side = curve([(cx + tall * .026, tall * .72), (cx + tall * .032, tall * .88), (cx + tall * .062, tall)], 20)
    plank(sheet, np.vstack([foot, side]), .5, seed, trunk, False)
    for line, a, b, depth in sorted(lines, key=lambda one: one[3]):
        sheet.line(line, hexa(INK), a + 2.4, b + 2)
        sheet.line(line, ramp(trunk, .40 + .02 * depth), a, b)
        sheet.line(line - (a * .16, a * .10), ramp(trunk, .60), a * .30, b * .3)
    for line, a, b, depth in lines if snow else ():
        lie = np.abs(line[-1, 0] - line[0, 0]) / (np.hypot(*(line[-1] - line[0])) + 1e-6)
        if lie > .34:
            sheet.line(line - (0, a * .40), ramp(SNOW, .92), a * .62 + 1.6, b * .6 + 1.2)
    return sheet.picture(), (cx, tall - 4)


def drift(tall=330, seed=5):
    """A heap of new snow, soft enough to jump on."""
    w = tall * 1.06
    sheet = Sheet(w, tall)
    cx = w / 2
    shape = closed([(cx, tall * .08), (cx + w * .16, tall * .13), (cx + w * .29, tall * .34), (cx + w * .40, tall * .58), (cx + w * .47, tall * .86), (cx + w * .42, tall * .985), (cx, tall * .995),
                    (cx - w * .42, tall * .985), (cx - w * .47, tall * .86), (cx - w * .38, tall * .60), (cx - w * .27, tall * .36), (cx - w * .14, tall * .13)], 120)
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(shape), .84 - .42 * (x - cx) / (w * .5) - .34 * (y / tall - .3), SNOW, seed, .12, .02, 60)
    rng = np.random.default_rng(seed)
    for _ in range(60):
        py = tall * rng.uniform(.14, .9)
        px = cx + rng.uniform(-1, 1) * w * .40 * min(1, .25 + py / tall)
        sheet.poly(oval(px, py, 2, 2, 8), hexa('#ffffff'))
    outline(sheet, shape, '#7f95b8', 2)
    return sheet.picture(), (cx, tall - 6)


def moss(tall=330, seed=6):
    """A hummock of moss with spring flowers."""
    w = tall * 1.06
    sheet = Sheet(w, tall)
    cx = w / 2
    rng = np.random.default_rng(seed)
    shape = closed([(cx, tall * .10), (cx + w * .20, tall * .16), (cx + w * .35, tall * .38), (cx + w * .43, tall * .66), (cx + w * .46, tall * .90), (cx + w * .40, tall * .985), (cx, tall * .995),
                    (cx - w * .40, tall * .985), (cx - w * .46, tall * .90), (cx - w * .43, tall * .66), (cx - w * .34, tall * .36), (cx - w * .19, tall * .15)], 120)
    x, y = sheet.grid()
    inside = sheet.mask(shape)
    shaded(sheet, inside, .66 - .36 * (x - cx) / (w * .5) - .32 * (y / tall - .3), FRESH, seed, .16)
    outline(sheet, shape, INK, 2)
    tufts = Sheet(w, tall)
    for _ in range(3200):
        px, py = rng.uniform(4, w - 4), rng.uniform(tall * .10, tall * .98)
        light = .66 - .36 * (px - cx) / (w * .5) - .32 * (py / tall - .3) + rng.normal(0, .16)
        a = rng.normal(-1.57 + (px - cx) / w * 1.6, .5)
        tufts.line([(px, py), (px + np.cos(a) * 9, py + np.sin(a) * 9)], ramp(FRESH, light), 3.4, .8)
    sheet.lay(tufts.rgb, tufts.alpha * inside)
    for _ in range(26):
        t = rng.uniform(.16, .9)
        px, py = cx + rng.uniform(-1, 1) * w * .40 * min(1, .35 + t), tall * t
        color = rng.choice(['#ffffff', '#ffe04f', '#a98be0', '#f7b6d0'])
        for a in np.linspace(0, 6.28, 6)[:-1]:
            sheet.poly(oval(px + np.cos(a) * 5, py + np.sin(a) * 4.4, 4, 3.6, 10), hexa(color))
        sheet.poly(oval(px, py, 2.6, 2.4, 8), hexa('#f2b92c' if color != '#ffe04f' else '#d8801f'))
    return sheet.picture(), (cx, tall - 6)


def stook(tall=330, seed=7):
    """Sheaves of maize stalks tied together, with pumpkins at their foot."""
    w = tall * 1.06
    sheet = Sheet(w, tall)
    cx = w / 2
    rng = np.random.default_rng(seed)
    for k in range(240):
        foot = cx + (k / 239 - .5) * w * .80 * rng.uniform(.9, 1.05)
        head = cx + (cx - foot) * .16 + rng.normal(0, w * .05)
        light = .60 - .40 * (foot - cx) / (w * .4) + rng.normal(0, .15)
        sheet.line(curve([(foot, tall * .975), (mix(foot, cx, .55), tall * .40), (head, tall * rng.uniform(.02, .14))], 14), ramp(DRY, light), 6, 2)
        if k % 3 == 0:
            t = rng.uniform(.2, .8)
            px, py = mix(foot, cx, .75 * t), tall * (.97 - .75 * t)
            side = np.sign(foot - cx) or 1
            sheet.line(curve([(px, py), (px + side * 16, py - 8), (px + side * 34, py + 16)], 10), ramp(DRY, light + .1), 8, 1)
    for d in (0, 7, 14):
        sheet.line(curve([(cx - w * .165, tall * .36 + d), (cx, tall * .39 + d), (cx + w * .165, tall * .36 + d)], 20), hexa('#7d2a1c'), 6)
        sheet.line(curve([(cx - w * .165, tall * .357 + d), (cx, tall * .387 + d), (cx + w * .165, tall * .357 + d)], 20), hexa('#d0563a'), 2.6)
    for px, r in ((-.28, .105), (.30, .12), (.10, .085)):
        pumpkin_at(sheet, cx + px * w, tall * .985 - r * w * .8, r * w, seed + int(r * 100))
    return sheet.picture(), (cx, tall - 6)


def pumpkin_at(sheet, cx, cy, r, seed):
    tones = ('#6e2a0c', '#b34e14', '#e7812a', '#f9b356', '#ffe0a0')
    for dx, wide in ((-.62, .42), (.62, .42), (-.34, .46), (.34, .46), (0, .46)):
        block(sheet, oval(cx + dx * r, cy, wide * r, r * .80, 40), tones, .60 - .18 * dx, seed, (-.4, -.4), .06, '#5a220b', 1.8)
    sheet.line(curve([(cx, cy - r * .70), (cx + r * .04, cy - r * .95), (cx + r * .22, cy - r * 1.08)], 10), hexa('#4d5a24'), r * .22, r * .13)


def pumpkins(width=300, seed=3):
    sheet = Sheet(width, width * .5)
    low = width * .5 - 4
    for px, r in ((.24, .15), (.76, .14), (.50, .19)):
        pumpkin_at(sheet, px * width, low - r * width * .78, r * width, seed)
    return sheet.picture(), (width / 2, low)


def floe(width=250, seed=10):
    """A raft of ice."""
    tall = width * .34
    sheet = Sheet(width, tall)
    body = closed([(width * .03, tall * .20), (width * .3, tall * .10), (width * .7, tall * .12), (width * .97, tall * .20), (width * .90, tall * .62), (width * .62, tall * .90), (width * .30, tall * .86), (width * .08, tall * .60)], 80)
    block(sheet, body, ('#3f7a9c', '#6fa9c4', '#a9d3e2', '#e2f3f8', '#ffffff'), .50, seed, (-.2, -.9), .14, '#4d82a0', 2)
    top = closed([(width * .03, tall * .20), (width * .3, tall * .10), (width * .7, tall * .12), (width * .97, tall * .20), (width * .7, tall * .36), (width * .3, tall * .36)], 70)
    block(sheet, top, SNOW, .86, seed + 1, (-.2, -.2), .08, None)
    return sheet.picture(), (width / 2, tall * .16)


def leaf(tones, seed=1, size=44):
    sheet = Sheet(size, size)
    c = size / 2
    points = [(c, size * .04), (size * .60, size * .24), (size * .84, size * .20), (size * .78, size * .44), (size * .95, size * .60), (size * .68, size * .68), (c + 2, size * .80), (size * .32, size * .68), (size * .05, size * .60), (size * .22, size * .44), (size * .16, size * .20), (size * .40, size * .24)]
    block(sheet, points, tones, .6, seed, (-.4, -.4), .1, tones[0], 1.2)
    sheet.line([(c, size * .96), (c, size * .2)], hexa(tones[0]), 2, 1)
    return sheet.picture(), (c, c)


def petal(size=26):
    sheet = Sheet(size, size)
    block(sheet, closed([(size * .5, size * .08), (size * .84, size * .40), (size * .62, size * .90), (size * .36, size * .90), (size * .16, size * .40)], 30), BLOOM, .78, 2, (-.3, -.3), .06, None)
    return sheet.picture(), (size / 2, size / 2)


def snowdrops(width=190, seed=4):
    rng = np.random.default_rng(seed)
    tall = width * .7
    sheet = Sheet(width, tall)
    for k in range(9):
        sx = width * (.16 + .085 * k) + rng.normal(0, 4)
        long, lean = tall * rng.uniform(.55, .82), rng.uniform(-14, 18)
        for d in (-7, 8):
            sheet.line(curve([(sx + d, tall), (sx + d * 1.8, tall - long * .45), (sx + d * 3, tall - long * .7)], 10), ramp(FRESH, rng.uniform(.2, .6)), 6, 1.4)
        top = np.array([sx + lean, tall - long])
        sheet.line(curve([(sx, tall), (sx + lean * .4, tall - long * .7), top, top + (9, 7)], 14), ramp(FRESH, .35), 3.4, 2.2)
        c = top + (10, 10)
        for dx in (-6, 6, 0):
            block(sheet, closed([c + (dx * .2, 0), c + (dx + 5, 11), c + (dx, 23), c + (dx - 5, 11)], 24), ('#a9bccb', '#dbe6ee', '#ffffff', '#ffffff'), .75, seed, width=1.2, ink='#7f95a8')
        sheet.poly(oval(c[0], c[1] + 1, 4, 4, 12), hexa('#5f9a3a'))
    return sheet.picture(), (width / 2, tall - 4)

"""Pictures of the two of them together: one drawing, so that hands and faces meet as they should."""
import cv2
import numpy as np

from brush import curve, hexa, mix, oval
from figure import SKIN, Figure, Stage, turned
from poses import STILL, run, walk
from shade import block, closed
from wardrobe import CORAL, CREAM, WHO


def someone(stage, who, outfit, pose, x=0, face=1, y=0, **more):
    look, clothes = WHO[who]
    return Figure(stage, look, clothes[outfit], dict(pose, **more), (x, y), face, 7)


def alone(who, outfit, pose, size=1.0, **more):
    stage = Stage(-190, -450, 260, 40, size)
    someone(stage, who, outfit, pose, **more).all()
    return stage.picture()


def frames(who, outfit, size=1.0, count=8):
    """All the pictures of one of them, by name."""
    out = {'walk%d' % k: alone(who, outfit, run(k / count), size) for k in range(count)}
    out['blink'] = alone(who, outfit, dict(STILL['stand'], eyes='closed'), size)
    out.update({name: alone(who, outfit, pose, size) for name, pose in STILL.items()})
    return out


# ---- two together ---------------------------------------------------------------------------------
# She stands on the left and looks to the right, he stands on the right and looks to the left.

LEGS = {'near leg': (-3, 2), 'far leg': (5, 3)}


def weave(stage, order):
    """Paints parts of several figures in one order: [(figure, 'part part'), ...]."""
    for one, parts in order:
        for part in parts.split(', '):
            one.paint(part)


def touch(one, spot, goal):
    """Brings a point of somebody's face to a point of the stage. The whole body steps nearer; the neck only gives a little."""
    one.at[0] += (goal - one.outside(one.skull([spot]))[0])[0]
    one.bones()
    rest = goal - one.outside(one.skull([spot]))[0]
    one.joints['head'] = one.joints['head'] + (rest[0] * one.face, np.clip(rest[1], -7, 12))


def meet(a, b, spot_a, spot_b):
    """The same for two faces, each going half of the way."""
    half = (a.outside(a.skull([spot_a]))[0] + b.outside(b.skull([spot_b]))[0]) / 2
    touch(a, spot_a, half)
    touch(b, spot_b, half)


def hands(outfit, size=1.0, eyes='open'):
    """They stand side by side and hold hands."""
    stage = Stage(-190, -430, 190, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -58, 1, **{'near arm': (-8, 14), 'far arm': ('to', -4, -164, 1), 'far hand': 'hold', 'eyes': eyes, 'gaze': (.06, -.03)})
    he = someone(stage, 'he', outfit, LEGS, 62, -1, **{'near arm': (-8, 14), 'far arm': ('to', 4, -168, 1), 'far hand': 'hold', 'eyes': eyes, 'gaze': (.06, .04)})
    weave(stage, [(she, 'hair, far leg, near leg'), (he, 'hair, far leg, near leg'), (she, 'far arm'), (he, 'far arm'), (she, 'body, head, near arm'), (he, 'body, head, near arm')])
    return stage.picture()


def strolling(outfit, k, size=1.0, count=8):
    """Hand in hand, both walking to the right. He gives his right hand and she her left one: the arms between them. They swing as one."""
    stage = Stage(-200, -430, 200, 24, size)
    t = k / count
    him, her = walk(t + .5), walk(t)
    swing = np.sin(2 * np.pi * t)
    clasp = 8 + 13 * swing, -160 - 7 * swing * swing
    him.update({'near arm': ('to', *clasp, 1), 'near hand': 'hold'})
    her.update({'far arm': ('to', clasp[0] - 3, clasp[1] - 2, 1), 'far hand': 'hold', 'near arm': (-15 + 9 * swing, 14)})
    he = someone(stage, 'he', outfit, him, 54, view='front')
    she = someone(stage, 'she', outfit, her, -54, gaze=(.05, -.04))
    weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head'), (he, 'near arm'), (she, 'hair, far arm, far leg, near leg, body, head, near arm')])
    return stage.picture()


TOES = {'near leg': (-6, 4), 'far leg': (3, 5), 'near toe': 26, 'far toe': 26}


def flower(outfit, size=1.0):
    """He gives her a red rose and she reaches for it; her hand stays below the leaves and off his, so that each of them is seen."""
    stage = Stage(-190, -430, 190, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -70, 1, mouth='laugh', gaze=(.05, .02), **{'near arm': (-8, 14), 'far arm': ('to', -18, -200, 1), 'far hand': 'flat'})
    he = someone(stage, 'he', outfit, LEGS, 78, -1, gaze=(.06, .03), lean=5, **{'near arm': (-22, 12), 'far arm': ('to', 20, -192, 1), 'far hand': 'hold'})
    weave(stage, [(she, 'hair, far leg, near leg, far arm, body, head, near arm'), (he, 'hair, far leg, near leg')])
    bloom(stage, 16, -192)
    weave(stage, [(he, 'far arm, body, head, near arm')])
    return stage.picture()


def bloom(stage, x, y, tall=66, lean=-6, count=1):
    """Red roses with long stalks, held at x, y: one, or a small bunch."""
    for k in range(count):
        side = k - (count - 1) / 2
        rose(stage, x + side * 3, y, tall - abs(side) * 9, lean + side * 21)


def rose(stage, x, y, tall, lean):
    s, sheet = stage.size, stage.sheet
    cx, cy = x + lean, y - tall + 14
    sheet.line(stage(curve([(x + 2 - lean * .2, y + 20), (x, y - 12), (cx, cy + 8)], 16)), hexa('#1f4a24'), 4.6 * s)
    sheet.line(stage(curve([(x + 2 - lean * .2, y + 20), (x, y - 12), (cx, cy + 8)], 16)), hexa('#4b8a3a'), 2.8 * s)
    for side, up in ((-1, 14), (1, 22)):
        bx, by = mix(x, cx, up / tall), y - up
        leaf = stage(curve([(bx, by), (bx + side * 8, by - 11), (bx + side * 18, by - 10), (bx + side * 10, by - 1), (bx, by)], 20))
        block(sheet, leaf, ('#1f4a24', '#3c7a31', '#6aa84a'), .6, 3, width=1.4 * s)
    red = ('#5a0a14', '#a01522', '#d42a34', '#f0585a')
    for side in (-1, 1):                # the green cup under the flower
        sheet.poly(stage([(cx, cy + 12), (cx + side * 13, cy + 3), (cx + side * 4, cy + 4)]), hexa('#3c7a31'))
    block(sheet, stage(closed([(cx - 15, cy - 5), (cx - 9, cy - 14), (cx, cy - 16), (cx + 9, cy - 14), (cx + 15, cy - 5), (cx + 10, cy + 8), (cx, cy + 12), (cx - 10, cy + 8)], 40)), red, .52, 5, ink='#4a0810', width=1.8 * s)
    for side in (-1, 1):                # two petals open outwards
        block(sheet, stage(closed([(cx + side * 1, cy + 10), (cx + side * 5, cy - 3), (cx + side * 14, cy - 9), (cx + side * 17, cy - 2), (cx + side * 11, cy + 8)], 30)), red, .66, 6, ink='#4a0810', width=1.5 * s)
    block(sheet, stage(oval(cx, cy - 7, 9.5, 7, 30)), red, .40, 7, ink='#4a0810', width=1.4 * s)
    sheet.line(stage(curve([(cx - 6, cy - 7), (cx, cy - 11.5), (cx + 5.5, cy - 7.5), (cx + 1, cy - 4), (cx - 2.5, cy - 7), (cx + 1, cy - 8.5)], 24)), hexa('#f7898a'), 2 * s)


def hug(outfit, size=1.0):
    """Her cheek on his chest, his arms around her."""
    stage = Stage(-170, -430, 170, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -27, 1, eyes='closed', lean=8, tilt=12, **{'near arm': ('to', 60, -208, 1), 'near hand': 'flat', 'far arm': ('to', 40, -220, 1)})
    he = someone(stage, 'he', outfit, LEGS, 36, -1, view='side', eyes='closed', lean=5, tilt=14, **{'near arm': ('to', -44, -196, 1), 'near hand': 'flat', 'far arm': ('to', -50, -232, 1), 'far hand': 'flat'})
    she.joints['head'] = she.joints['head'] + (-5, 36)
    he.joints['head'] = he.joints['head'] + (7, -8)
    weave(stage, [(he, 'hair, far leg, near leg'), (she, 'hair, far leg, near leg'), (he, 'body, head'), (she, 'body, near arm, head'), (he, 'near arm')])
    return stage.picture()


def cheek(outfit, size=1.0):
    """She stands on her toes and kisses his cheek; he smiles with closed eyes."""
    stage = Stage(-170, -430, 170, 24, size)
    she = someone(stage, 'she', outfit, TOES, -34, 1, -12, view='side', eyes='closed', mouth='kiss', lean=9, tilt=-12, **{'near arm': ('to', 14, -286, 1), 'near hand': 'flat', 'near wrist': 20, 'far arm': ('to', 22, -250, 1)})
    he = someone(stage, 'he', outfit, LEGS, 36, -1, eyes='happy', lean=6, tilt=8, shift=(4, 8), **{'near arm': (-5, 16), 'far arm': ('to', -40, -206, 1), 'far hand': 'flat'})
    touch(she, (.93, .50), he.outside(he.skull([(.74, .34)]))[0])
    weave(stage, [(he, 'hair, far leg, near leg, body, head'), (she, 'hair, far leg, near leg, body, head, near arm'), (he, 'near arm')])
    return stage.picture()


def kiss(outfit, size=1.0):
    stage = Stage(-170, -430, 170, 24, size)
    she = someone(stage, 'she', outfit, TOES, -36, 1, -12, view='side', eyes='closed', mouth='kiss', lean=8, tilt=-14, **{'near arm': ('to', 40, -296, 1), 'near hand': 'flat', 'near wrist': -6, 'far arm': ('to', 30, -262, 1)})
    he = someone(stage, 'he', outfit, LEGS, 38, -1, view='side', eyes='closed', mouth='kiss', lean=9, tilt=15, **{'near arm': ('to', -48, -204, 1), 'near hand': 'flat', 'far arm': ('to', -40, -222, 1), 'far hand': 'flat'})
    meet(she, he, (.90, .50), (.90, .50))
    weave(stage, [(he, 'hair, far leg, near leg'), (she, 'hair, far leg, near leg'), (he, 'body, head'), (she, 'body, head'), (he, 'near arm'), (she, 'near arm')])
    return stage.picture()


def caress(outfit, size=1.0):
    """His hand on her cheek; they look at each other."""
    stage = Stage(-170, -430, 170, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -52, 1, gaze=(.06, -.04), lean=3, tilt=2, **{'near arm': ('to', 10, -214, 1), 'near hand': 'flat', 'far arm': (-4, 10)})
    x, y = she.outside(she.skull([(.10, 1.02)]))[0]
    he = someone(stage, 'he', outfit, LEGS, 56, -1, gaze=(.06, .05), lean=6, tilt=8, **{'near arm': ('to', x, y, 1), 'near hand': 'flat', 'near wrist': -34, 'far arm': ('to', -8, -196, 1), 'far hand': 'soft'})
    weave(stage, [(he, 'hair, far leg, near leg, far arm'), (she, 'hair, far arm, far leg, near leg'), (he, 'body, head'), (she, 'body, head, near arm'), (he, 'near arm')])
    return stage.picture()


def dance(outfit, k=0, size=1.0):
    """Two moments of a turn, both hands held."""
    stage = Stage(-220, -430, 220, 24, size)
    step = ({'near leg': (-20, 40), 'far leg': (4, 3)}, {'near leg': (-2, 3), 'far leg': (34, 40)})
    high = (-246, -262)[k]
    she = someone(stage, 'she', outfit, step[k], -84, 1, eyes='happy', mouth='laugh', lean=-7, tilt=4, flow=.16, blow=-10, **{'far arm': ('to', -2, high - 12, 1), 'far hand': 'hold', 'near arm': ('to', -2, high + 14, 1), 'near hand': 'hold'})
    he = someone(stage, 'he', outfit, step[1 - k], 90, -1, gaze=(.06, .05), mouth='laugh', lean=-7, tilt=4, **{'far arm': ('to', 4, high - 12, 1), 'far hand': 'hold', 'near arm': ('to', 4, high + 14, 1), 'near hand': 'hold'})
    weave(stage, [(she, 'hair, far arm'), (he, 'hair, far arm, far leg, near leg, body, head'), (she, 'far leg, near leg, body, head'), (he, 'near arm'), (she, 'near arm')])
    return stage.picture()


def baby(stage, x, y, turn=0, blanket=CORAL):
    """A sleeping child in a blanket, its head to the left."""
    place = lambda points: stage(turned(points, turn) + (x, y))
    s = stage.size
    block(stage.sheet, place(closed([(-34, -12), (-14, -20), (14, -16), (40, -4), (44, 8), (22, 17), (-8, 18), (-32, 12)], 60)), blanket, .66, 71, width=2 * s, cell=22)
    block(stage.sheet, place(oval(-22, -4, 16.5, 16, 40)), SKIN, .76, 72, rough=.04, ink='#6b3a22', width=1.6 * s)
    block(stage.sheet, place(closed([(-38, -2), (-37, -16), (-22, -24), (-7, -17), (-5, -4), (-12, -13), (-22, -16), (-32, -12)], 40)), CREAM, .74, 73, width=1.6 * s)
    for ex in (-27, -17):
        stage.sheet.line(place(curve([(ex - 3, -2), (ex, 0), (ex + 3, -2)], 8)), hexa('#2a1710'), 1.7 * s)
    stage.sheet.line(place(curve([(-25, 5), (-22, 7), (-19, 5)], 8)), hexa('#b5503f'), 1.6 * s)
    block(stage.sheet, place(closed([(-10, 0), (6, -14), (30, -8), (43, 4), (22, 17), (-8, 18), (-16, 12)], 50)), blanket, .74, 74, width=1.6 * s, cell=22)
    for t in (.25, .5, .75):
        stage.sheet.line(place(curve([(-10 + 46 * t, -10 + 6 * t), (-6 + 44 * t, 3), (-12 + 44 * t, 16)], 10)), hexa(blanket[4]), 1.6 * s)


def forehead(outfit, size=1.0):
    """She holds the child; he kisses her on the forehead."""
    stage = Stage(-170, -430, 170, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -32, 1, eyes='closed', tilt=14, lean=4, shift=(3, 13), **{'near arm': (12, 78), 'near hand': 'flat', 'far arm': (30, 60), 'far hand': 'flat'})
    he = someone(stage, 'he', outfit, LEGS, 40, -1, view='side', eyes='closed', mouth='kiss', lean=8, tilt=14, **{'near arm': ('to', 16, -200, 1), 'near hand': 'flat', 'far arm': ('to', -40, -250, 1)})
    touch(he, (.92, .50), she.outside(she.skull([(.74, -.46)]))[0])
    weave(stage, [(he, 'hair, far leg, near leg'), (she, 'hair, far leg, near leg'), (he, 'body'), (she, 'body, head'), (he, 'head')])
    she.paint('near arm')
    baby(stage, 0, -226, -8)
    he.paint('near arm')
    return stage.picture()


def lift(outfit, size=1.0):
    """He makes a step of his hands and she climbs."""
    stage = Stage(-190, -600, 190, 24, size)
    he = someone(stage, 'he', outfit, {'near leg': (48, 84), 'far leg': (-20, 58), 'far toe': 30}, -66, 1, lean=16, tilt=-16, gaze=(.05, -.05), **{'near arm': ('to', 44, -110, 1), 'far arm': ('to', 50, -112, 1), 'near hand': 'flat', 'far hand': 'flat'})
    she = someone(stage, 'she', outfit, {'stands': False, 'hip': (0, 0), 'near leg': (34, 48), 'far leg': (4, 6), 'near toe': 0, 'far toe': 18}, 46, 1, -284, view='side', lean=4, tilt=-14, **{'near arm': (104, 34), 'far arm': (118, 30), 'near hand': 'open', 'far hand': 'open'})
    weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head'), (she, 'hair, far arm, far leg, near leg, body, head, near arm'), (he, 'near arm')])
    return stage.picture()


def sledding(outfit, sled, size=1.0):
    """Both on the sled, she in front and his arms around her; `sled` is a picture with its anchor, a pixel of it is a unit of theirs."""
    stage = Stage(-210, -400, 210, 24, size)
    seat = -100
    sits = {'stands': False, 'hip': (0, 0), 'near leg': (82, 34), 'far leg': (74, 26), 'near toe': -20, 'far toe': -20}
    he = someone(stage, 'he', outfit, sits, -88, 1, seat, mouth='laugh', lean=1, shift=(-6, -8), flow=.25, blow=-10, **{'near arm': ('to', 22, seat - 50, 1), 'far arm': ('to', 22, seat - 58, 1), 'near hand': 'flat', 'far hand': 'flat'})
    she = someone(stage, 'she', outfit, sits, 6, 1, seat - 3, mouth='laugh', eyes='happy', lean=-3, flow=.34, blow=-14, **{'near arm': (34, 30), 'far arm': (44, 26), 'near hand': 'hold', 'far hand': 'hold'})
    weave(stage, [(he, 'hair, far arm, far leg, body, head'), (she, 'hair, far arm, far leg')])
    lay(stage, *sled)
    weave(stage, [(he, 'near leg'), (she, 'body, near leg, head, near arm'), (he, 'near arm')])
    return stage.picture()


def lay(stage, picture, anchor, x=0, y=0):
    """A finished picture between the parts of the figures."""
    k = stage.size * stage.sheet.fine
    px, py = stage([(x, y)])[0] * stage.sheet.fine
    h, w = stage.sheet.alpha.shape
    ready = np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]]).astype(np.float32)
    part = cv2.warpAffine(ready, np.float32([[k, 0, px - anchor[0] * k], [0, k, py - anchor[1] * k]]), (w, h), flags=cv2.INTER_LINEAR if k > .6 else cv2.INTER_AREA)
    cover = part[..., 3]
    stage.sheet.lay(np.where(cover[..., None] > 1e-3, part[..., :3] / np.maximum(cover[..., None], 1e-3), 0), cover)


def sitting(outfit, bench, size=1.0):
    """Side by side on a bench in front of the fire, her head on his shoulder."""
    stage = Stage(-190, -400, 190, 24, size)
    seat = -90
    sits = {'stands': False, 'hip': (0, 0), 'near leg': (80, 80), 'far leg': (72, 74), 'near toe': 0, 'far toe': 0}
    he = someone(stage, 'he', outfit, sits, 48, 1, seat, tilt=-4, gaze=(.05, .02), **{'near arm': (20, 50), 'far arm': (26, 52)})
    she = someone(stage, 'she', outfit, sits, -34, 1, seat, eyes='closed', lean=9, tilt=20, **{'near arm': (26, 58), 'far arm': ('to', 34, seat - 60, 1)})
    she.joints['head'] = she.joints['head'] + (8, 16)
    lay(stage, *bench)
    weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head, near arm'), (she, 'hair, far arm, far leg, near leg, body, head, near arm')])
    return stage.picture()


def umbrella(stage, x, y, r=128, tilt=0, handle=120):
    """A red umbrella over x, y, where its stick begins; `handle` is how long the stick is."""
    s, sheet = stage.size, stage.sheet
    place = lambda points: stage(turned(points, tilt) + (x, y))
    sheet.line(place([(0, -handle - 10), (0, 0)]), hexa('#2b1d20'), 7 * s)
    sheet.line(place([(0, -handle - 10), (0, 0)]), hexa('#9b6a3a'), 4 * s)
    low, top = -handle, -handle - r * .74
    edge = lambda a: (np.sin(a) * r, low - (np.cos(a) - np.cos(1.5)) * r * .10)
    ribs = np.linspace(-1.5, 1.5, 6)
    for k, (a, b) in enumerate(zip(ribs, ribs[1:])):
        pa, pb = edge(a), edge(b)
        mid = ((pa[0] + pb[0]) / 2, low - 9)
        out = lambda p, t: (p[0] * (np.sin(t * np.pi / 2)), top + (p[1] - top) * (1 - np.cos(t * np.pi / 2)))
        left, right = [out(pa, t) for t in np.linspace(0, 1, 12)], [out(pb, t) for t in np.linspace(1, 0, 12)]
        block(sheet, place(np.vstack([left, curve([pa, mid, pb], 10), right])), (('#5a0f16', '#a52430', '#d8443f', '#f58a72'), ('#a08c70', '#dcc8a4', '#f7ecd2', '#fffdf4'))[k % 2], .66 - .10 * k, 60 + k, width=2 * s)
    sheet.line(place([(0, top + 2), (0, top - 13)]), hexa('#2b1d20'), 5 * s)


def sheltered(outfit, k, size=1.0, count=8):
    """Under one umbrella, walking to the right: he holds it, she holds his arm."""
    stage = Stage(-200, -520, 200, 24, size)
    t = k / count
    him, her = walk(t + .5), walk(t)
    him.update({'near arm': ('to', 2, -226, 1), 'near hand': 'hold'})
    her.update({'far arm': ('to', 22, -200, 1), 'far hand': 'flat'})
    he = someone(stage, 'he', outfit, him, 34, view='front')
    she = someone(stage, 'she', outfit, her, -34, gaze=(.05, -.04))
    weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head'), (she, 'hair')])
    umbrella(stage, 4, -214, 150, 3, 176)
    weave(stage, [(he, 'near arm'), (she, 'far arm, far leg, near leg, body, head, near arm')])
    return stage.picture()


def gliding(outfit, size=1.0):
    """The wind carries them: both hold on to the umbrella."""
    stage = Stage(-220, -600, 220, 40, size)
    flies = {'stands': False, 'hip': (0, 0)}
    he = someone(stage, 'he', outfit, dict(flies, **{'near leg': (22, 42), 'far leg': (-12, 26)}), 34, 1, -190, mouth='laugh', lean=-3, flow=.2, blow=-10, **{'near arm': ('to', 6, -362, 1), 'near hand': 'hold', 'far arm': (78, 20), 'far hand': 'open'})
    she = someone(stage, 'she', outfit, dict(flies, **{'near leg': (30, 52), 'far leg': (0, 34)}), -40, 1, -184, mouth='laugh', eyes='happy', lean=5, flow=.32, blow=-14, **{'far arm': ('to', 2, -338, 1), 'far hand': 'hold', 'near arm': (-40, 26), 'near hand': 'open'})
    weave(stage, [(he, 'hair, far arm, far leg, near leg, body')])
    umbrella(stage, 4, -330, 158, 5, 150)
    weave(stage, [(he, 'near arm, head'), (she, 'hair'), (she, 'far arm, far leg, near leg, body, head, near arm')])
    return stage.picture()


def stars(outfit, size=1.0):
    """On a blanket on the grass, looking up at the stars."""
    stage = Stage(-230, -330, 230, 70, size)
    s = stage.size
    block(stage.sheet, stage(closed([(-200, -2), (-150, -16), (150, -16), (205, -2), (170, 14), (-170, 14)], 50)), CORAL, .5, 81, width=2 * s, cell=24)
    for k in range(7):
        stage.sheet.line(stage([(-160 + k * 50, -13), (-178 + k * 58, 11)]), hexa(CREAM[3]), 3 * s)
    seat = -22
    sits = {'stands': False, 'hip': (0, 0), 'near leg': (104, 78), 'far leg': (96, 62), 'near toe': 0, 'far toe': 0}
    he = someone(stage, 'he', outfit, sits, 30, 1, seat, tilt=-26, lean=-14, gaze=(.05, -.07), **{'near arm': (-34, 8), 'far arm': (40, 40)})
    she = someone(stage, 'she', outfit, sits, -52, 1, seat, tilt=-14, lean=-4, gaze=(.05, -.07), **{'near arm': (30, 50), 'far arm': (20, 40)})
    she.joints['head'] = she.joints['head'] + (10, 6)
    weave(stage, [(he, 'hair, far arm, far leg, near leg, near arm, body, head'), (she, 'hair, far arm, far leg, near leg, body, head, near arm')])
    return stage.picture()


def family(outfit, size=1.0):
    """All four in one embrace."""
    stage = Stage(-190, -430, 190, 24, size)
    she = someone(stage, 'she', outfit, LEGS, -84, 1, eyes='happy', lean=10, tilt=8, **{'near arm': ('to', -64, -142, 1), 'near hand': 'flat', 'far arm': ('to', 26, -264, 1), 'far hand': 'flat'})
    he = someone(stage, 'he', outfit, LEGS, 88, -1, eyes='closed', lean=11, tilt=12, **{'near arm': ('to', 74, -128, 1), 'near hand': 'flat', 'far arm': ('to', -46, -256, 1), 'far hand': 'flat'})
    girl = someone(stage, 'girl', outfit, LEGS, -44, 1, eyes='happy', mouth='laugh', tilt=-4, **{'near arm': (-12, 20), 'far arm': ('to', 20, -100, 1), 'far hand': 'flat'})
    boy = someone(stage, 'boy', outfit, LEGS, 46, -1, eyes='happy', tilt=-4, **{'near arm': (-10, 20), 'far arm': (6, 14)})
    weave(stage, [(she, 'hair, far leg, near leg'), (he, 'hair, far leg, near leg, body'), (she, 'far arm'), (he, 'head'), (she, 'body, head'),
                  (girl, 'hair, far leg, near leg, body, head, near arm'), (boy, 'hair, far leg, near leg, far arm, body, head, near arm'), (she, 'near arm'), (he, 'near arm')])
    return stage.picture()

"""The two of them in the years to come: the ring, a child carried in a wrap, all four together, and the guests of the wedding."""
import cv2
import numpy as np

import cast
import gestures as g
import tomorrow
from brush import curve, hexa, oval
from figure import SKIN, Figure, Stage
from poses import STILL, walk
from shade import block, closed
from wardrobe import CORAL, CREAM, DARK, FELT, LEATHER, OCHRE, RED, SKY, TEAL, WHITE

LEGS = g.LEGS
BLANKET = {'girl': CORAL, 'boy': SKY}


def propose(outfit, size=1.0):
    """He kneels with a small ring; she holds the roses and puts her hand to her heart."""
    stage = Stage(-200, -430, 200, 24, size)
    she = g.someone(stage, 'she', outfit, LEGS, -74, 1, gaze=(.06, .05), tilt=9, eyes='happy', mouth='laugh', **{'near arm': (4, 128), 'near hand': 'flat', 'far arm': ('to', -28, -196, 1), 'far hand': 'hold'})
    he = g.someone(stage, 'he', outfit, {'stands': False, 'hip': (0, -92), 'near leg': (4, 88), 'far leg': (88, 88), 'near toe': 62, 'far toe': 0}, 84, -1, gaze=(.05, -.05), tilt=-16, lean=3, **{'near arm': ('to', 22, -196, 1), 'near hand': 'flat', 'far arm': (-6, 20)})
    g.weave(stage, [(she, 'hair, far leg, near leg'), (he, 'hair, far arm, far leg, near leg, body, head'), (she, 'body, head')])
    g.bloom(stage, -28, -196, 66, -4, 3)
    g.weave(stage, [(she, 'far arm, near arm'), (he, 'near arm')])
    ring(stage, 14, -214)
    return stage.picture()


def ring(stage, x, y):
    s, sheet = stage.size, stage.sheet
    sheet.ring(stage(oval(x, y, 8, 8.5, 30)), hexa('#5a3208'), 6 * s)
    sheet.ring(stage(oval(x, y, 8, 8.5, 30)), hexa('#f6cf5a'), 3.4 * s)
    block(sheet, stage([(x, y - 9), (x + 7, y - 16), (x + 4, y - 22), (x - 4, y - 22), (x - 7, y - 16)]), ('#5b8fc0', '#a9d4f2', '#e6f6ff', '#ffffff'), .8, 3, width=1.4 * s)
    for a in range(0, 360, 45):
        p = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
        sheet.line(stage([(x, y - 17) + p * 13, (x, y - 17) + p * 20]), hexa('#fff3b8'), 2.4 * s)


# ---- a child in a wrap ------------------------------------------------------------------------------

def wrap(one, tones, look):
    """The child on somebody's chest: a cloth over the shoulder, and a sleeping face."""
    j, wide, face = one.joints, one.look['wide'], one.face
    s, stage = one.stage.size, one.stage
    place = lambda points: stage(one.outside(np.asarray(points, np.float64)))
    centre = one.trunk([(.22, .52)])[0]
    sling = one.trunk([(-.34, .98), (-.16, 1.02), (.42, .40), (.36, .10), (.10, .14)])
    block(stage.sheet, place(closed(sling, 40)), tones, .50, 61, width=1.8 * s)
    lump = np.asarray([(-24, -14), (-6, -30), (18, -24), (27, 0), (20, 24), (-4, 32), (-23, 18)], np.float64) + centre
    block(stage.sheet, place(closed(lump, 50)), tones, .68, 62, width=2 * s, cell=20)
    hx, hy = centre + (5, -27)
    block(stage.sheet, place(oval(hx, hy, 17, 16.5, 40)), SKIN, .76, 63, rough=.04, ink='#6b3a22', width=1.5 * s)
    cap = [(hx - 18, hy + 3), (hx - 17, hy - 12), (hx - 2, hy - 20), (hx + 13, hy - 14), (hx + 17, hy - 4), (hx + 6, hy - 9), (hx - 6, hy - 6), (hx - 11, hy + 8)]
    block(stage.sheet, place(closed(cap, 40)), look, .74, 64, width=1.5 * s)
    for ex in (hx - 1, hx + 9):
        stage.sheet.line(place(curve([(ex - 3, hy + 1), (ex, hy + 3), (ex + 3, hy + 1)], 8)), hexa('#2a1710'), 1.7 * s)
    stage.sheet.line(place(curve([(hx + 1, hy + 8), (hx + 4, hy + 10), (hx + 7, hy + 8)], 8)), hexa('#b5503f'), 1.5 * s)
    fold = np.asarray([(-22, 6), (4, -8), (26, 4), (20, 24), (-4, 32), (-21, 18)], np.float64) + centre
    block(stage.sheet, place(closed(fold, 40)), tones, .74, 65, width=1.6 * s, cell=20)


def dressed(one, child, parts='hair, far arm, far leg, near leg, body, head, near arm'):
    """Paints somebody with a child in the wrap; `parts` in the usual order."""
    for part in parts.split(', '):
        one.paint(part)
        if part == 'body' and child:
            wrap(one, BLANKET[child], CREAM)


def bearing(who, outfit, child, size=1.0, count=8):
    """All pictures of somebody who carries the child. They have the usual names."""
    out = {}
    poses = {'walk%d' % k: walk(k / count, 1.1, 1.1) for k in range(count)}
    poses.update(STILL, blink=dict(STILL['stand'], eyes='closed'))
    for name, pose in poses.items():
        pose = dict(pose)
        if name.startswith('walk') or name in ('stand', 'blink'):
            pose.update({'near arm': (14 + (3 * np.sin(2 * np.pi * int(name[-1]) / count) if name.startswith('walk') else 0), 104), 'near hand': 'flat'})
        stage = Stage(-190, -450, 260, 40, size)
        dressed(g.someone(stage, who, outfit, pose), child)
        out[name] = stage.picture()
    return out


def strolling(outfit, k, bearer, child, size=1.0, count=8):
    """Hand in hand, with the child on the chest of one of them."""
    stage = Stage(-200, -430, 200, 24, size)
    t = k / count
    him, her = walk(t + .5), walk(t)
    beat = np.sin(2 * np.pi * t)
    clasp = 8 + 13 * beat, -160 - 7 * beat * beat
    him.update({'near arm': ('to', *clasp, 1), 'near hand': 'hold'})
    her.update({'far arm': ('to', clasp[0] - 3, clasp[1] - 2, 1), 'far hand': 'hold', 'near arm': (-15 + 9 * beat, 14)})
    if bearer == 'she':
        her.update({'near arm': (16, 104), 'near hand': 'flat'})
    he = g.someone(stage, 'he', outfit, him, 54)
    she = g.someone(stage, 'she', outfit, her, -54, gaze=(.05, -.04))
    dressed(he, bearer == 'he' and child)
    dressed(she, bearer == 'she' and child)
    return stage.picture()


def three(outfit, k, bearer, child, size=1.0, count=8):
    """Hand in hand with the girl between them; the smaller child is on the chest of one of them."""
    stage = Stage(-230, -430, 230, 24, size)
    t = k / count
    beat = np.sin(2 * np.pi * t)
    left, right = (-47 + 5 * beat, -148 - 4 * beat * beat), (60 + 5 * beat, -156 - 4 * beat * beat)      # as high as a small hand and as low as a large one can reach
    her, him, one = walk(t), walk(t + .5), walk(t + .25, 1.1)
    her.update({'far arm': ('to', *left, 1), 'far hand': 'hold', 'near arm': (-15 + 9 * beat, 14)})
    one.update({'near arm': ('to', left[0], left[1] + 2, 1), 'far arm': ('to', *right, 1), 'near hand': 'hold', 'far hand': 'hold', 'mouth': 'laugh'})
    him.update({'near arm': ('to', *right, 1), 'near hand': 'hold'})
    if bearer == 'she':
        her.update({'near arm': (16, 104), 'near hand': 'flat'})
    he = g.someone(stage, 'he', outfit, him, 104, gaze=(.05, .03))
    she = g.someone(stage, 'she', outfit, her, -96, gaze=(.05, .05))
    girl = g.someone(stage, 'girl', outfit, one, 0, eyes='happy')
    dressed(he, bearer == 'he' and child, 'hair, far arm, far leg, near leg, body, head')
    g.weave(stage, [(girl, 'hair, far leg, near leg, body, head, far arm'), (he, 'near arm'), (she, 'hair, far arm'), (girl, 'near arm')])
    dressed(she, bearer == 'she' and child, 'far leg, near leg, body, head, near arm')
    return stage.picture()


def swinging(outfit, k=0, size=1.0):
    """The girl between them, lifted by both hands; he has the boy in the wrap."""
    stage = Stage(-230, -430, 230, 24, size)
    high = (-88, -112)[k]
    she = g.someone(stage, 'she', outfit, LEGS, -112, 1, eyes='happy', mouth='laugh', tilt=8, lean=2, **{'near arm': (-8, 14), 'far arm': ('to', -52, high - 118, 1), 'far hand': 'hold'})
    he = g.someone(stage, 'he', outfit, LEGS, 116, -1, mouth='laugh', gaze=(.05, .06), tilt=8, lean=2, **{'near arm': (-6, 14), 'far arm': ('to', 52, high - 118, 1), 'far hand': 'hold'})
    girl = g.someone(stage, 'girl', outfit, {'stands': False, 'hip': (0, 0), 'near leg': (58, 26), 'far leg': (44, 22)}, 0, 1, high, eyes='happy', mouth='laugh', lean=-6, flow=.3, blow=-8, **{'near arm': ('to', -52, high - 116, 1), 'far arm': ('to', 52, high - 116, -1), 'near hand': 'hold', 'far hand': 'hold'})
    g.weave(stage, [(she, 'hair, far leg, near leg'), (he, 'hair, far leg, near leg')])
    g.weave(stage, [(she, 'far arm'), (he, 'far arm'), (girl, 'near arm, far arm, hair, far leg, near leg, body, head'), (she, 'body, head, near arm')])
    dressed(he, 'boy', 'body, head, near arm')
    return stage.picture()


def blessing(outfit, size=1.0):
    """A kiss on her forehead, now that the children walk by themselves."""
    stage = Stage(-170, -430, 170, 24, size)
    she = g.someone(stage, 'she', outfit, LEGS, -32, 1, eyes='closed', tilt=14, lean=4, shift=(3, 13), **{'near arm': ('to', 34, -210, 1), 'near hand': 'flat', 'far arm': ('to', 40, -226, 1)})
    he = g.someone(stage, 'he', outfit, LEGS, 40, -1, view='side', eyes='closed', mouth='kiss', lean=8, tilt=14, **{'near arm': ('to', -44, -196, 1), 'near hand': 'flat', 'far arm': ('to', -44, -230, 1)})
    g.touch(he, (.92, .50), she.outside(she.skull([(.74, -.46)]))[0])
    g.weave(stage, [(he, 'hair, far leg, near leg'), (she, 'hair, far leg, near leg'), (he, 'body'), (she, 'body, head'), (he, 'head'), (she, 'near arm'), (he, 'near arm')])
    return stage.picture()


def forehead(outfit, child, size=1.0):
    """The kiss on her forehead, she with the child in her arms."""
    return tinted(g.forehead, BLANKET[child], outfit, size)


def tinted(painter, tones, *more):
    kept, g.baby.__defaults__ = g.baby.__defaults__, (0, tones)
    try:
        return painter(*more)
    finally:
        g.baby.__defaults__ = kept


# ---- all four ----------------------------------------------------------------------------------------

def four(outfit, k, size=1.0, count=8):
    """Four in a row, hand in hand: she, the girl, the boy, he."""
    stage = Stage(-260, -430, 260, 24, size)
    t = k / count
    beat = np.sin(2 * np.pi * t)
    left, middle, right = (-82 + 6 * beat, -124), (4 + 5 * beat, -76), (89 + 5 * beat, -146 - 4 * beat * beat)
    her, him, one, two = walk(t), walk(t + .5), walk(t + .25, 1.1), walk(t + .75, 1.1)
    her.update({'far arm': ('to', *left, 1), 'far hand': 'hold', 'near arm': (-15 + 9 * beat, 14)})
    one.update({'near arm': ('to', left[0], left[1] + 2, 1), 'far arm': ('to', *middle, 1), 'near hand': 'hold', 'far hand': 'hold', 'mouth': 'laugh'})
    two.update({'near arm': ('to', *middle, 1), 'far arm': ('to', *right, 1), 'near hand': 'hold', 'far hand': 'hold'})
    him.update({'near arm': ('to', *right, 1), 'near hand': 'hold'})
    he = g.someone(stage, 'he', outfit, him, 127)
    she = g.someone(stage, 'she', outfit, her, -140, gaze=(.05, .05))
    girl, boy = g.someone(stage, 'girl', outfit, one, -44, eyes='happy'), g.someone(stage, 'boy', outfit, two, 46)
    g.weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head'), (boy, 'hair, far leg, near leg, body, head, far arm'), (he, 'near arm'), (boy, 'near arm'), (girl, 'hair, far arm, far leg, near leg, body, head'), (she, 'hair, far arm'), (girl, 'near arm'), (she, 'far leg, near leg, body, head, near arm')])
    return stage.picture()


def evening(outfit, bench, size=1.0):
    """All four on the bench by the stove, a child in each lap."""
    stage = Stage(-240, -400, 260, 24, size)
    seat = -90
    sits = {'stands': False, 'hip': (0, 0), 'near leg': (80, 80), 'far leg': (72, 74), 'near toe': 0, 'far toe': 0}
    small = {'stands': False, 'hip': (0, 0), 'near leg': (74, 70), 'far leg': (66, 64)}
    he = g.someone(stage, 'he', outfit, sits, 66, 1, seat, tilt=-2, gaze=(-.04, .02), **{'near arm': (34, 52), 'far arm': (40, 48), 'near hand': 'flat'})
    she = g.someone(stage, 'she', outfit, sits, -112, 1, seat, eyes='closed', lean=5, tilt=16, **{'near arm': (36, 46), 'far arm': ('to', -54, seat - 60, 1), 'near hand': 'flat'})
    she.joints['head'] = she.joints['head'] + (6, 8)
    boy = g.someone(stage, 'boy', outfit, small, 116, 1, seat - 24, eyes='happy', **{'near arm': (20, 50), 'far arm': (30, 40)})
    girl = g.someone(stage, 'girl', outfit, small, -62, 1, seat - 24, eyes='happy', mouth='laugh', **{'near arm': (20, 40), 'far arm': (40, 30)})
    g.lay(stage, *bench)
    g.weave(stage, [(he, 'hair, far arm, far leg, near leg, body, head'), (boy, 'hair, far arm, far leg, near leg, body, head, near arm'), (he, 'near arm'), (she, 'hair, far arm, far leg, near leg, body, head'), (girl, 'hair, far arm, far leg, near leg, body, head, near arm'), (she, 'near arm')])
    return stage.picture()


YOUNG = ('walk', 'stand', 'blink', 'jump', 'fall', 'wave')


def small(who, outfit, size=1.0):
    """The pictures of a child that follows its parents."""
    out = {}
    for k in range(8):
        out['walk%d' % k] = g.alone(who, outfit, dict(walk(k / 8, 1.25, 1.2), mouth='laugh' if who == 'girl' else 'smile'), size)
    out['blink'] = g.alone(who, outfit, dict(STILL['stand'], eyes='closed'), size)
    for name in ('stand', 'jump', 'fall', 'wave'):
        pose = dict(STILL[name])
        if 'hip' in pose:
            pose['hip'] = (0, -96)
        out[name] = g.alone(who, outfit, pose, size)
    return out


# ---- the guests ---------------------------------------------------------------------------------------

BLACK = ('#0e0b0b', '#221a18', '#3a2c27', '#5d4a42', '#8f7a70')
GUESTS = (
    (dict(cast.OLD, hair=cast.FAIR, style='long', waist=.68, thigh=76, shin=78, back=100), dict(top=WHITE, stitch=('#1d3454', '#b3222a'), sleeve=1.25, wrist=SKY, skirt=DARK, long=1.6, pad=26, belt=SKY, legs=WHITE, shoes=DARK, hems=((.95, '#5b94cb', 3.4), (.89, '#f3c961', 2)))),
    (dict(cast.MAN, hair=BLACK), dict(top=WHITE, coat=.50, pad=12, stitch=('#1d3454', '#b3222a'), belt=OCHRE, vest=LEATHER, legs=WHITE, trousers=True, boots=DARK, boot=50)),
    (dict(cast.OLD, hair=BLACK, style='long', waist=.70, thigh=74, shin=76, back=98), dict(top=WHITE, stitch=('#b3222a', '#2b1d20'), sleeve=1.25, wrist=RED, skirt=RED, long=1.6, pad=26, belt=DARK, legs=WHITE, shoes=DARK, hems=((.95, '#f3c961', 3.4), (.89, '#fff6e2', 2)))),
    (dict(cast.MAN, hair=cast.FAIR, thigh=78, shin=80), dict(top=WHITE, coat=.50, pad=12, stitch=('#b3222a', '#2b1d20'), belt=TEAL, vest=FELT, legs=WHITE, trousers=True, boots=DARK, boot=50, hat='wool', felt=DARK)),
)


def hora(k=0, size=1.0):
    """Four guests in a row dance with their hands joined; `k` is one of two steps."""
    stage = Stage(-330, -430, 330, 24, size)
    ones = []
    for i, (look, wear) in enumerate(GUESTS):
        x = (i - 1.5) * 142
        up = (i + k) % 2
        pose = {'near leg': (-4, 3) if up else (30, 52), 'far leg': (14, 18) if up else (-6, 6), 'mouth': 'laugh', 'eyes': 'happy' if i % 2 else 'open', 'near hand': 'hold', 'far hand': 'hold',
                'near arm': ('to', x - 71, -196 - 8 * k, -1), 'far arm': ('to', x + 71, -196 - 8 * k, 1), 'lean': 2}
        ones.append(Figure(stage, look, wear, pose, (x, 0), 1, 20 + i))
    for one in ones:
        for part in ('hair', 'far leg', 'near leg', 'body', 'head'):
            one.paint(part)
    for one in ones:
        one.paint('far arm')
        one.paint('near arm')
    return stage.picture()


def player(size=1.0):
    """The old fiddler; the fiddle under his chin."""
    stage = Stage(-170, -430, 170, 24, size)
    look, wear = dict(cast.MAN), dict(top=WHITE, coat=.50, pad=12, stitch=('#b3222a', '#2b1d20'), belt=RED, vest=LEATHER, legs=WHITE, trousers=True, boots=DARK, boot=50, hat='wool', felt=DARK)
    one = Figure(stage, look, wear, {'near leg': (-3, 2), 'far leg': (8, 6), 'near arm': ('to', -62, -238, 1), 'far arm': ('to', -100, -262, 1), 'near hand': 'hold', 'far hand': 'hold', 'eyes': 'happy', 'tilt': 10}, (0, 0), -1, 9)
    for part in ('hair', 'far leg', 'near leg', 'body', 'head'):
        one.paint(part)
    one.paint('far arm')
    fiddle, spot = tomorrow.fiddle()
    laid = cv2.rotate(fiddle, cv2.ROTATE_90_COUNTERCLOCKWISE)
    g.lay(stage, laid, (laid.shape[1] - 30, 40), -14, -262)
    one.paint('near arm')
    return stage.picture()

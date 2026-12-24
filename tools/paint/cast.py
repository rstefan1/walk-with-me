"""The people met on the way. They are drawn as the two of them are, so that all look like one family of pictures."""
from brush import curve, hexa
from figure import Figure, Stage
from gestures import weave
from shade import block, box, plank
from things import GOLD, RED, star
from wardrobe import BOY, BROWN, CREAM, DARK, FELT, FUR, GIRL, HERS_YOUNG, HIS_YOUNG, LEATHER, LINEN, NAVY, OCHRE, SKY, TEAL, WHITE
from nature import WOOD

FAIR = ('#7a4a16', '#b27a2c', '#dca94e', '#f3d083', '#fff0bf')
SINGS = {'near leg': (-3, 2), 'far leg': (5, 3), 'mouth': 'sing', 'brows': .04}
SHEEPSKIN = dict(coat=.52, pad=12, fur=FUR, belt=RED, trousers=True, boots=LEATHER, boot=26)


def child(stage, x, look, outfit, pose, face=1, seed=3):
    return Figure(stage, look, outfit, dict(SINGS, **pose), (x, 0), face, seed)


def carollers(size=1.0):
    """Three children; the one in the middle holds the pole of the star, which is a picture of its own."""
    stage = Stage(-230, -330, 230, 24, size)
    tall = dict(GIRL, thigh=50, shin=50, back=78, hair=FAIR)
    left = child(stage, -112, tall, dict(HERS_YOUNG['winter'], top=SKY, felt=CREAM, scarf=RED, gloves=RED), {'near arm': (22, 74), 'far arm': (30, 66), 'near hand': 'hold', 'far hand': 'hold', 'eyes': 'happy'})
    middle = child(stage, 0, dict(BOY, thigh=48, shin=48, back=76), dict(SHEEPSKIN, top=CREAM, legs=WHITE, hat='wool', felt=FELT, gloves=LEATHER), {'near arm': ('to', 34, -132, 1), 'far arm': ('to', 36, -164, 1), 'near hand': 'hold', 'far hand': 'hold'}, seed=4)
    right = child(stage, 120, BOY, dict(HIS_YOUNG['winter'], top=TEAL, felt=RED, ball=CREAM, scarf=OCHRE), {'near arm': (20, 72), 'far arm': (-6, 14), 'near hand': 'hold'}, -1, 5)
    for one in (left, right, middle):
        one.all()
    return stage.picture()


def star_on_pole(size=1.0):
    """The carollers' star; its anchor is where the hands hold the pole."""
    from brush import Sheet
    sheet = Sheet(210 * size, 400 * size)
    s = size
    plank(sheet, box(99 * s, 120 * s, 109 * s, 396 * s), .55, 4, WOOD, False)
    star(sheet, 104 * s, 104 * s, 96 * s)
    return sheet.picture(), (104 * s, 320 * s)


def grandmother(size=1.0):
    """She waits at her gate with a basket of knot-shaped breads."""
    stage = Stage(-150, -400, 150, 24, size)
    old = dict(thigh=68, shin=70, back=96, wide=64, waist=.84, arm=50, fore=48, limb=20, leg=25, palm=.80, neck=8, head=42, sole=.95, style='short', hair=('#7a7670', '#a9a59d', '#d3d0c8', '#efede8', '#ffffff'), lashes=True, lips='#b0584a', iris='#4a3a2c')
    wear = dict(top=BROWN, coat=1.06, pad=22, fur=None, belt=DARK, legs=DARK, boots=DARK, boot=34, hat='wool', felt=RED, scarf=LINEN, gloves=None, buttons='#e9d6a8')
    one = Figure(stage, old, wear, {'near leg': (-3, 2), 'far leg': (5, 3), 'near arm': (24, 66), 'far arm': (32, 60), 'near hand': 'hold', 'far hand': 'hold', 'eyes': 'happy', 'lean': 5}, (0, 0), -1, 6)
    weave(stage, [(one, 'hair, far arm, far leg, near leg, body, head')])
    basket(stage, -44, -168)
    one.paint('near arm')
    return stage.picture()


def basket(stage, x, y):
    s = stage.size
    for k, dx in enumerate((-24, 0, 24)):
        ring = stage(curve([(x + dx - 13, y - 20), (x + dx - 9, y - 37), (x + dx + 9, y - 37), (x + dx + 13, y - 20)], 16))
        stage.sheet.line(ring, hexa('#6b3a12'), 13 * s)
        stage.sheet.line(ring, hexa(('#d99a3e', '#e6ad52', '#cf8d34')[k]), 9 * s)
    block(stage.sheet, stage([(x - 46, y - 22), (x + 46, y - 22), (x + 36, y + 20), (x - 36, y + 20)]), GOLD, .42, 9, width=2 * s)
    for k in range(4):
        stage.sheet.line(stage([(x - 43 + k * 2.4, y - 13 + k * 9), (x + 43 - k * 2.4, y - 13 + k * 9)]), hexa('#8a5a1c'), 1.8 * s)


def helper(look, wear, pose, size=1.0, face=-1, seed=6):
    stage = Stage(-160, -430, 160, 24, size)
    Figure(stage, look, wear, dict({'near leg': (-3, 2), 'far leg': (5, 3), 'eyes': 'open'}, **pose), (0, 0), face, seed).all()
    return stage.picture()


GREY = ('#5f5b56', '#8d8881', '#bab5ac', '#dedad2', '#ffffff')
MAN = dict(thigh=82, shin=84, back=110, wide=78, waist=.96, arm=58, fore=54, limb=24, leg=29, palm=.94, neck=11, head=44, sole=1.06, style='short', hair=GREY, lips='#a8543f', iris='#4a3a2c')
OLD = dict(thigh=68, shin=70, back=96, wide=64, waist=.84, arm=50, fore=48, limb=20, leg=25, palm=.80, neck=8, head=42, sole=.95, style='short', hair=('#7a7670', '#a9a59d', '#d3d0c8', '#efede8', '#ffffff'), lashes=True, lips='#b0584a', iris='#4a3a2c')


def shepherd(size=1.0):
    return helper(MAN, dict(SHEEPSKIN, top=WHITE, legs=WHITE, boot=40, hat='wool', felt=FELT, coat=.60), {'near arm': (18, 60), 'far arm': (128, 22), 'far hand': 'open', 'near hand': 'soft', 'mouth': 'laugh'}, size, seed=8)


def miller(size=1.0):
    return helper(dict(MAN, hair=('#5a3a1c', '#8a5a2c', '#b98446', '#e0b478', '#fbe0b4')), dict(top=CREAM, vest=FELT, legs=LINEN, trousers=True, belt=RED, boots=LEATHER, boot=30, hat='wool', felt=CREAM), {'near arm': (-24, 62), 'far arm': (30, 70), 'near hand': 'hold'}, size, seed=9)


def granny(size=1.0):
    """The grandmother without her winter coat."""
    return helper(OLD, dict(top=WHITE, stitch=('#b3222a', '#2b1d20'), sleeve=1.2, wrist=RED, skirt=FELT, long=1.75, pad=26, belt=RED, vest=BROWN, legs=DARK, shoes=DARK, hat='wool', felt=RED, scarf=RED, hems=((.95, '#b3222a', 3), (.90, '#f3c961', 2))), {'near arm': (24, 66), 'far arm': (40, 60), 'near hand': 'hold', 'far hand': 'hold', 'eyes': 'happy', 'lean': 4}, size)


def lad(size=1.0):
    """A boy of the village in summer clothes."""
    return helper(dict(BOY, thigh=48, shin=48, back=76, hair=FAIR), dict(HIS_YOUNG['light'], top=WHITE, legs=NAVY), {'near arm': (-9, 16), 'far arm': (120, 24), 'far hand': 'open', 'mouth': 'laugh'}, size, seed=5)

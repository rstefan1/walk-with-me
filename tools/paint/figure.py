"""A jointed figure, seen from the side and a little from the front: one skeleton for every pose, outfit and age.

Lengths are in units of the game; a figure stands at `at`, with y growing downwards, and looks to the side `face`.
The parts are painted one by one (`paint(part)`), so that two figures can be woven together in an embrace: the arm
of one goes behind the back of the other.
"""
import cv2
import numpy as np

from brush import Sheet, curve, hexa, mix, noise, oval, smooth
from shade import INK, block, closed, local, outline, ramp, tint

SKIN = ('#8a4f30', '#c07f55', '#e6ae83', '#f7d0a9', '#fde8cd')
SKIN_INK = '#6b3a22'
PARTS = ('hair', 'far arm', 'far leg', 'near leg', 'body', 'head', 'near arm')


class Stage:
    """A sheet with units on it: `x0`, `y0` is its upper left corner and `size` the pixels of one unit."""

    def __init__(self, x0, y0, x1, y1, size=1.0):
        self.x0, self.y0, self.size = x0, y0, size
        self.sheet = Sheet(round((x1 - x0) * size), round((y1 - y0) * size))

    def __call__(self, points):
        return (np.asarray(points, np.float64) - (self.x0, self.y0)) * self.size

    def picture(self):
        """The picture and where the point 0, 0 of the ground is on it."""
        return self.sheet.picture(), (-self.x0 * self.size, -self.y0 * self.size)


def turned(points, angle, about=(0, 0)):
    """Turned by `angle` degrees; more than zero tips it forwards, to the side it looks at."""
    a = np.radians(angle)
    return (np.asarray(points, np.float64) - about) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + about


def swing(angle, length):
    """From a joint, a bone that hangs down for 0 and points forwards for 90."""
    a = np.radians(angle)
    return np.array([np.sin(a) * length, np.cos(a) * length])


def together(shapes, fine=5):
    """The outline of shapes laid over each other: a shape is a polygon, or (path, widths) for a rounded limb."""
    ready = []
    for shape in shapes:
        if isinstance(shape, tuple):
            path, widths = np.asarray(shape[0], np.float64), np.asarray(shape[1], np.float64)
            path = curve(path, 36) if len(path) > 2 else np.linspace(path[0], path[-1], 24)
            ready.append((path, np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(widths)), widths) / 2))
        else:
            ready.append((np.asarray(shape, np.float64), None))
    low = np.min([(p if w is None else p - w[:, None]).min(0) for p, w in ready], 0) - 2
    high = np.max([(p if w is None else p + w[:, None]).max(0) for p, w in ready], 0) + 2
    page = np.zeros(np.ceil((high - low) * fine).astype(int)[::-1], np.uint8)
    for path, half in ready:
        at = np.round((path - low) * fine * 16).astype(np.int32)
        if half is None:
            cv2.fillPoly(page, [at], 255, cv2.LINE_8, 4)
            continue
        for k in range(len(path)):
            cv2.circle(page, at[k].tolist(), int(half[k] * fine * 16), 255, -1, cv2.LINE_8, 4)
        for k in range(len(path) - 1):
            along = path[k + 1] - path[k]
            across = np.array([-along[1], along[0]]) / max(np.hypot(*along), 1e-6)
            quad = np.stack([path[k] + across * half[k], path[k + 1] + across * half[k + 1], path[k + 1] - across * half[k + 1], path[k] - across * half[k]])
            cv2.fillConvexPoly(page, np.round((quad - low) * fine * 16).astype(np.int32), 255, cv2.LINE_8, 4)
    edges, _ = cv2.findContours(page, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    edge = max(edges, key=len)[:, 0].astype(np.float64)
    soft = np.ones(9) / 9
    edge = np.stack([np.convolve(np.concatenate([line[-4:], line, line[:4]]), soft, 'valid') for line in edge.T], 1)
    return (edge[::2] + .5) / fine + low


class Figure:
    """`look` says who it is (sizes, hair), `outfit` what it wears, `pose` how the joints are turned."""

    def __init__(self, stage, look, outfit, pose, at=(0, 0), face=1, seed=1):
        self.stage, self.look, self.wear, self.pose = stage, look, outfit, dict(pose)
        self.at, self.face, self.seed = np.array(at, np.float64), face, seed
        self.bones()

    # ---- the skeleton ---------------------------------------------------------------------------

    def bones(self):
        look, pose = self.look, self.pose
        hip = np.array(pose.get('hip', (0, 0)), np.float64)
        lean = pose.get('lean', 0)
        self.lean = lean
        joints = {'hip': hip}
        for side in ('far', 'near'):
            thigh, knee = pose.get(side + ' leg', (0, 0))
            root = hip + ((.11 * look['wide'], -1) if side == 'far' else (-.11 * look['wide'], 1))
            bend = root + swing(thigh, look['thigh'])
            foot = bend + swing(thigh - knee, look['shin'])
            joints.update({side + ' root': root, side + ' knee': bend, side + ' foot': foot})
        # The lowest foot stands on the ground.
        if pose.get('stands', True):
            drop = -11 * look.get('sole', 1) - max(joints['far foot'][1], joints['near foot'][1])
            for name in joints:
                joints[name] = joints[name] + (0, drop)
        hip = joints['hip']
        up = turned([(0, -look['back'])], lean)[0]
        joints['neck'] = hip + up
        for side in ('far', 'near'):
            shift = turned([(look['wide'] * (.36 if side == 'far' else -.30), 12)], lean)[0]
            shoulder = joints['neck'] + shift
            arm = pose.get(side + ' arm', (0, 8))
            joints[side + ' shoulder'] = shoulder
            if arm[0] == 'to':
                elbow, hand = self.reach(shoulder, self.inside(arm[1:3]), arm[3] if len(arm) > 3 else 1)
            else:
                elbow = shoulder + swing(arm[0] + lean, look['arm'])
                hand = elbow + swing(arm[0] + lean + arm[1], look['fore'])
            joints[side + ' elbow'], joints[side + ' hand'] = elbow, hand
        self.tilt = pose.get('tilt', 0) + lean * .4
        joints['head'] = joints['neck'] + turned([(3, -look['neck'] - look['head'] * .94)], lean * .7 + pose.get('nod', 0))[0] + pose.get('shift', (0, 0))
        self.joints = joints

    def inside(self, point):
        """A point of the stage, as seen by the figure."""
        point = np.asarray(point, np.float64) - self.at
        return point * (self.face, 1)

    def outside(self, points):
        return np.asarray(points, np.float64) * (self.face, 1) + self.at

    def reach(self, shoulder, target, bend):
        """The elbow and the hand of an arm that reaches for a point; `bend` 1 keeps the elbow low."""
        a, b = self.look['arm'], self.look['fore']
        way = target - shoulder
        far = np.clip(np.hypot(*way), abs(a - b) + 1, a + b - .5)
        way = way / max(np.hypot(*way), 1e-6)
        along = (a * a - b * b + far * far) / (2 * far)
        side = np.sqrt(max(a * a - along * along, 0))
        across = np.array([-way[1], way[0]]) * bend
        return shoulder + way * along + across * side, shoulder + way * far

    # ---- painting -------------------------------------------------------------------------------

    def put(self, points):
        return self.stage(self.outside(points))

    def shape(self, points, tones, light=.6, seed=0, ink=INK, width=2.0, slope=(-.22, -.22), rough=.09):
        block(self.stage.sheet, self.put(points), tones, light, self.seed + seed, slope, rough, ink, width * self.stage.size, cell=26)

    def stroke(self, points, color, start, end=None):
        size = self.stage.size
        self.stage.sheet.line(self.put(points), hexa(color) if isinstance(color, str) else color, start * size, None if end is None else end * size)

    def dot(self, x, y, rx, ry, color):
        self.stage.sheet.poly(self.put(oval(x, y, rx, ry, 24)), hexa(color))

    def soft(self, x, y, rx, ry, color, strength):
        """Colour that fades out, like the blush of a cheek."""
        cx, cy = self.put([(x, y)])[0]
        sheet, size = self.stage.sheet, self.stage.size
        r = int(max(rx, ry) * size * sheet.fine) + 2
        px, py = int(cx * sheet.fine), int(cy * sheet.fine)
        area = np.s_[max(0, py - r):py + r, max(0, px - r):px + r]
        v, u = np.mgrid[area[0].start:min(py + r, sheet.alpha.shape[0]), area[1].start:min(px + r, sheet.alpha.shape[1])].astype(np.float32)
        far = np.hypot((u / sheet.fine - cx) / (rx * size), (v / sheet.fine - cy) / (ry * size))
        old = sheet.alpha[area].copy()
        sheet.lay(hexa(color), smooth(1, .1, far) * strength * (old > .5), area)

    def cloth(self, points, tones, light, seed, folds=5, ink=INK):
        """Cloth that falls in folds from the top of the shape to its hem."""
        shape = self.put(points)
        area, mask = local(self.stage.sheet, shape)
        h, w = mask.shape
        v, u = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = u / w, v / h
        waves = np.cos((u - .5) * (1.25 - .35 * v) * np.pi * 2 * folds + 1.2 + v * 1.5) * (.02 + .10 * smooth(.05, 1, v))
        tint(self.stage.sheet, area, mask, light - .24 * (u - .4) + waves - .10 * v, tones, self.seed + seed, .06, cell=26)
        outline(self.stage.sheet, shape, ink, 2.0 * self.stage.size)

    def paint(self, part):
        side, _, what = part.partition(' ')
        if what == 'arm':
            self.arm(side)
        elif what == 'leg':
            self.leg(side)
        else:
            getattr(self, {'body': 'body', 'hair': 'hair_behind', 'head': 'head'}[part])()

    def all(self, skip=()):
        for part in PARTS:
            if part not in skip:
                self.paint(part)
        return self

    # ---- legs -----------------------------------------------------------------------------------

    def leg(self, side):
        j, wear, look = self.joints, self.wear, self.look
        root, knee, foot = (j[side + ' ' + name] for name in ('root', 'knee', 'foot'))
        thick, dim = look['leg'], -.13 if side == 'far' else 0
        tones, wide = wear['legs'], 1.0
        if wear.get('trousers'):
            wide = 1.16
        path = [root, mix(root, knee, .5), knee, mix(knee, foot, .5), foot]
        pelvis = [closed(self.trunk([(-.40, .10), (0, .12), (.40, .10), (.42, -.06), (.24, -.20), (-.10, -.24), (-.42, -.12)]), 40)] if side == 'near' and wear.get('trousers') else []
        shape = together(pelvis + [(path, [thick * 1.12 * wide, thick * wide, thick * .86 * wide, thick * .82 * wide, thick * (.78 if wear.get('trousers') else .56)])])
        self.shape(shape, tones, .60 + dim, 1, SKIN_INK if tones is SKIN else INK)
        # The shoe turns with the shin, but stays flat when the foot is on the ground.
        shin = np.degrees(np.arctan2(*(foot - knee)))
        flat = foot[1] > -13 * look.get('sole', 1) and self.pose.get('stands', True)
        turn = self.pose.get(side + ' toe', 0 if flat else -shin * .8)
        s = look.get('sole', 1)
        if wear.get('boots'):
            up = np.array(wear['boots']) if isinstance(wear['boots'], (tuple, list)) else None
            high = wear.get('boot', 30) * s
            top = foot + (knee - foot) / max(np.hypot(*(knee - foot)), 1) * high
            shaft = together([([foot - (0, 4), mix(foot, top, .5), top], [thick * .92, thick * .96, thick * 1.06])])
            self.shape(shaft, up, .56 + dim, 2)
            tones = up
            if wear.get('cuff'):
                across = turned([(1, 0)], -shin)[0]
                self.shape(together([([top - across * thick * .5, top + across * thick * .5], [9 * s, 9 * s])]), wear['cuff'], .72 + dim, 3)
        else:
            tones = wear['shoes']
        sole = closed([(-11, -6), (-9, -13), (2, -15), (12, -8), (25, -3), (28, 5), (24, 10), (-9, 10), (-13, 4)], 50)
        sole = turned(np.asarray(sole) * s, turn) + foot + (0, 1)
        self.shape(sole, tones, .56 + dim, 4)
        self.stroke(turned(np.array([(-11, 8), (6, 9), (26, 7)]) * s, turn) + foot + (0, 1), tones[0], 3 * s)

    # ---- the body -------------------------------------------------------------------------------

    def trunk(self, points):
        """Points of the body: x forwards from its middle, y from the hip (0) up to the neck (1)."""
        points = np.asarray(points, np.float64)
        return turned(points * (self.look['wide'], -self.look['back']), self.lean) + self.joints['hip']

    def hem(self, low, pad, bottom=None):
        """Left and right end of a skirt or coat that reaches down to `low` of the leg (1: knee, 2: foot)."""
        j, ends = self.joints, []
        for side in ('far', 'near'):
            a, b, c = j[side + ' root'], j[side + ' knee'], j[side + ' foot']
            end = mix(a, b, low) if low <= 1 else mix(b, c, low - 1)
            # A long skirt does not follow the feet all the way.
            ends.append(np.array([mix(j['hip'][0], end[0], .5 if low > 1.6 else 1), end[1]]))
        ends.sort(key=lambda p: p[0])
        left, right = ends[0] + (-pad, 0), ends[1] + (pad, 0)
        # Never narrower than the hips.
        half, middle = self.look['wide'] * .56 + pad * .35, (left[0] + right[0]) / 2
        return np.array([min(left[0], middle - half), left[1]]), np.array([max(right[0], middle + half), right[1]])

    def body(self):
        wear, look = self.wear, self.look
        female = look.get('waist', .8)
        if wear.get('skirt') is not None and not wear.get('coat'):
            self.skirt(wear['skirt'], wear.get('long', 1.35), wear.get('pad', 17), wear.get('hems', ()))
        neck, head = self.joints['neck'], self.joints['head']
        top = wear['top']
        low = -.05
        self.shape(together([([neck + (1, 20), neck, mix(neck, head, .5)], [look['head'] * .62, look['head'] * .54, look['head'] * .50])]), SKIN, .52, 13, SKIN_INK, 1.6)
        shape = np.concatenate([curve(self.trunk([(-.22, 1.02), (-.42, .95), (-.54, .80), (-.52, .58), (-female * .52, .30), (-.42, low)]), 40),
                                curve(self.trunk([(-.42, low), (0, low - .04), (.42, low)]), 14)[1:],
                                curve(self.trunk([(.42, low), (female * .54, .30), (.53, .60), (.52, .82), (.42, .94), (.28, 1.01)]), 40)[1:],
                                curve(self.trunk([(.28, 1.01), (.20, .90), (.08, .86), (-.08, .91), (-.22, 1.02)]), 16)[1:-1]])
        if wear.get('coat'):
            self.skirt(top, wear['coat'], wear.get('pad', 10), (), wear.get('fur'))
        self.cloth(shape, top, .66, 10, 2.5)
        if wear.get('coat'):                                # one piece: hide the seam at the waist
            self.shape(closed(self.trunk([(-female * .5, .24), (0, .22), (female * .5, .24), (female * .52, .10), (0, .07), (-female * .52, .10)]), 40), wear.get('belt') or top, .52, 11, width=1.6)
        elif wear.get('belt'):
            self.shape(closed(self.trunk([(-.425, .06), (0, .03), (.425, .06), (.43, -.05), (0, -.08), (-.43, -.05)]), 40), wear['belt'], .56, 11, width=1.6)
        if wear.get('vest'):
            self.vest(wear['vest'])
        if wear.get('open'):                                # an open jacket: what is worn under it
            self.shape(closed(self.trunk([(.02, .98), (.22, .96), (.25, .60), (.24, .30), (.22, -.06), (.10, -.06), (.08, .40)]), 50), wear['open'], .72, 12, width=1.6)
        if wear.get('stitch'):
            for k, y in enumerate(np.linspace(.84, .42, 5)):
                self.rhomb(self.trunk([(.20, y)])[0], 4.2, wear['stitch'][k % len(wear['stitch'])])
        if wear.get('buttons'):
            for y in (.74, .54, .34):
                point = self.trunk([(.20, y)])[0]
                self.dot(*point, 3.0, 3.0, wear['buttons'])
        if wear.get('collar'):
            self.shape(closed(self.trunk([(-.27, 1.0), (-.20, 1.07), (-.05, .95), (.08, .90), (.22, .97), (.32, 1.06), (.37, .97), (.25, .83), (.09, .83), (-.10, .86)]), 40), wear['collar'], .74, 14, width=1.6)
        if wear.get('beads'):
            for t in np.linspace(0, 1, 10):
                x, y = self.trunk([(-.22 + .50 * t, 1.02 - .20 * np.sin(t * np.pi))])[0]
                self.dot(x, y, 2.9, 2.9, wear['beads'])
        self.scarf()

    def vest(self, tones):
        for side in ([(-.44, .85), (-.24, .97), (-.02, .99), (.02, .62), (.05, .08), (-.46, .06), (-.42, .34), (-.47, .6)], [(.25, .97), (.40, .92), (.49, .64), (.44, .34), (.47, .07), (.31, .08), (.33, .62)]):
            self.shape(closed(self.trunk(side), 60), tones, .52, 15, width=1.8)
        for k, y in enumerate((.76, .56, .36, .17)):
            for x in (-.26, .40):
                self.rhomb(self.trunk([(x, y)])[0], 4.4 if x < 0 else 3.2, ('#d8432f', '#f3c961')[k % 2])

    def rhomb(self, c, r, color):
        self.stage.sheet.poly(self.put([(c[0], c[1] - r * 1.15), (c[0] + r, c[1]), (c[0], c[1] + r * 1.15), (c[0] - r, c[1])]), hexa(color))

    def skirt(self, tones, low, pad, hems, fur=None):
        left, right = self.hem(low, pad)
        blow = self.pose.get('blow', 0)
        a, b = self.trunk([(-.40, .12), (.40, .12)])
        c, d = self.trunk([(-.52, -.16), (.51, -.16)])
        left, right = left + (blow, abs(blow) * -.25), right + (blow * .5, 0)
        front = [b, d, mix(d, right, .55) + (1, 0), right]
        if low > 1:
            front, right = self.lap(front, d, right, low, pad)
        middle = mix(left, right, .5) + (0, 6)
        shape = np.concatenate([curve(front, 30), curve([right, mix(right, middle, .5) + (0, 2), middle, mix(middle, left, .5) + (0, 2), left], 30)[1:], curve([left, mix(c, left, .55) - (1, 0), c, a], 30)[1:]])
        self.cloth(shape, tones, .60, 9, 4.5)
        inside = lambda k: [mix(c, left, k) + (1, 0), mix(mix(c, left, k), mix(d, right, k), .25) + (0, 4 * k), mix(mix(c, left, k), mix(d, right, k), .5) + (0, 6 * k), mix(mix(c, left, k), mix(d, right, k), .75) + (0, 4 * k), mix(d, right, k) - (1, 0)]
        for k, color, wide in hems:
            self.stroke(curve(inside(k), 30), color, wide)
        if fur is not None:
            self.shape(together([(inside(.99), [11, 12, 12, 12, 11])]), fur, .74, 8, rough=.2)

    def lap(self, front, d, right, low, pad):
        """A knee that is lifted lifts the skirt too: the cloth lies over the thigh and hangs down from the knee."""
        j, half = self.joints, self.look['leg'] * .56
        side = max(('far', 'near'), key=lambda one: j[one + ' knee'][0])
        root, knee, foot = (j[side + ' ' + name] for name in ('root', 'knee', 'foot'))
        along = (knee - root) / max(np.hypot(*(knee - root)), 1)
        over = np.array([along[1], -along[0]])
        # How far the knee comes out of the skirt as it would hang by itself.
        t = np.clip((knee[1] - d[1]) / max(right[1] - d[1], 1), 0, 1)
        out = knee[0] + half - mix(d, right, t)[0]
        k = np.clip(out / 16, 0, 1)
        if k <= 0:
            return front, right
        end = np.array([max(right[0], knee[0] + half + 5), max(right[1], knee[1] + half + 8 + (low - 1) * abs(np.hypot(*(foot - knee))) * .45)])
        points = [front[0], mix(d, root + over * (half + 4) + along * 8, .5 * k), mix(front[2], mix(root, knee, .62) + over * (half + 5), k), mix(mix(front[2], right, .5), knee + along * (half + 3) + over * (half * .45), k), mix(right, end, k)]
        return points, points[-1]

    # ---- arms and hands -------------------------------------------------------------------------

    def arm(self, side):
        j, wear, look = self.joints, self.wear, self.look
        shoulder, elbow, hand = (j[side + ' ' + name] for name in ('shoulder', 'elbow', 'hand'))
        thick, dim = look['limb'], -.12 if side == 'far' else 0
        along = hand - elbow
        turn = np.degrees(np.arctan2(along[1], along[0])) + self.pose.get(side + ' wrist', 0)
        kind = self.pose.get(side + ' hand', 'soft')
        rolled = wear.get('rolled')
        bare = [([elbow, mix(elbow, hand, .5), hand], [thick * .80, thick * .74, thick * .54])] if rolled else []
        self.hand(hand, turn, kind, dim, look['palm'], self.pose.get(side + ' thumb', -1), bare)
        end = mix(elbow, hand, rolled) if rolled else mix(elbow, hand, .97)
        full = wear.get('sleeve', 1.0)
        path = [shoulder + (0, 3), mix(shoulder, elbow, .5), elbow, mix(elbow, end, .5), end] if (rolled or 1) > .3 else [shoulder + (0, 3), mix(shoulder, elbow, .5), elbow]
        shape = together([(path, [thick * 1.12, thick * 1.16 * full, thick * 1.08 * full, thick * 1.06 * full, thick * (.98 if full > 1.1 else .90)])])
        self.shape(shape, wear.get('arms') or wear['top'], .70 + dim, 21)
        if wear.get('stitch') and look.get('waist', .8) < .8:
            for t in np.linspace(.22, .88, 5):
                self.rhomb(mix(shoulder, elbow, t), 3.8, wear['stitch'][int(t * 10) % len(wear['stitch'])])
            for t in np.linspace(.15, .75, 4):
                self.rhomb(mix(elbow, end, t), 3.4, wear['stitch'][int(t * 10) % len(wear['stitch'])])
        if wear.get('cuff') or wear.get('wrist'):
            across = turned([(0, 1)], np.degrees(np.arctan2((end - elbow)[1], (end - elbow)[0])))[0]
            self.shape(together([([end - across * thick * .42, end + across * thick * .42], [8, 8])]), wear.get('cuff') or wear['wrist'], .74 + dim, 22, width=1.6)

    def hand(self, at, turn, kind, dim, size, thumb, bare):
        """A hand at the end of an arm that points along x: four fingers and a thumb on the side `thumb`; one piece with the `bare` forearm."""
        t = thumb
        fingers = {
            'soft': [[(9, -4), (17, -3.4), (22, 1)], [(9, -1), (19, 0), (24, 4)], [(9, 2), (18, 3.4), (22, 7)], [(8, 5), (14, 6.4), (17, 9)]],
            'open': [[(8, -5), (17, -10), (24, -14)], [(9, -2), (20, -4), (28, -6)], [(9, 1), (20, 2), (28, 3)], [(8, 4), (16, 8), (22, 11)]],
            'flat': [[(8, -5), (18, -5.4), (25, -4.6)], [(8, -1.8), (20, -1.8), (28, -1.2)], [(8, 1.5), (19, 1.8), (27, 2.2)], [(8, 4.8), (16, 5.4), (22, 5.6)]],
            'hold': [[(8, -5), (14, -5), (13, 0)], [(8, -2), (16, -1), (14, 3)], [(8, 2), (15, 3), (12, 6)], [(7, 5), (12, 6), (9, 8)]],
        }[kind]
        palm = ([(-3, 0), (4, 0), (10, 0)], [10, 13.5, 13])
        point = {'soft': [(3, 5), (10, 9), (15, 9)], 'open': [(2, 5), (7, 12), (12, 17)], 'flat': [(2, 5), (8, 10), (14, 11.5)], 'hold': [(3, 5), (10, 8), (14, 4)]}[kind]
        glove = self.wear.get('gloves')
        place = lambda points: turned(np.asarray(points, np.float64) * (1, -t) * size, turn) + at
        shapes = bare + [(place(palm[0]), np.array(palm[1]) * size)]
        for path in fingers:
            shapes.append((place(np.array(path) * (1, 1)), np.array([5.2, 4.9, 4.2]) * size * (1.15 if glove else 1)))
        # The thumb is on the other side than the smallest finger.
        shapes.append((place(np.array(point) * (1, -1)), np.array([6, 5.2, 4.4]) * size * (1.15 if glove else 1)))
        self.shape(together(shapes, 8), glove or SKIN, .70 + dim, 23, INK if glove else SKIN_INK, 1.5)
        if kind in ('soft', 'flat', 'hold') and not glove:
            for a, b in zip(fingers, fingers[1:]):
                line = [mix(p, q, .5) for p, q in zip(a, b)]
                self.stroke(place(np.array(line[0:3])), '#b0744e', .9 * size, .7 * size)

    # ---- the head -------------------------------------------------------------------------------

    def skull(self, points):
        """Points of the head, in parts of its height; x grows to where it looks."""
        return turned(np.asarray(points, np.float64) * self.look['head'], self.tilt) + self.joints['head']

    def strands(self, paths, tones, seed, strong=1.0):
        """Shine and shadow along the hair."""
        rng = np.random.default_rng(self.seed + seed)
        r = self.look['head']
        for a, b in zip(paths, paths[1:]):
            for t in np.linspace(0, 1, 5)[:-1]:
                line = curve(self.skull(mix(np.asarray(a), np.asarray(b), t + rng.uniform(-.05, .05))), 26)
                cut = slice(int(rng.integers(0, 5)), 26 - int(rng.integers(0, 6)))
                self.stroke(line[cut], ramp(tones, rng.choice([.16, .30, .62, .74]) * strong), r * .045, r * .012)

    def hair_behind(self):
        style, tones, r = self.look['style'], self.look['hair'], self.look['head']
        side = self.pose.get('view', 'front') == 'side'
        flow = self.pose.get('flow', 0)
        if self.wear.get('veil') is not None:
            self.cloth(closed(self.skull([(-.2, -1.05), (-.95, -.7), (-1.25, .3), (-1.5 - flow, 2.0), (-1.9 - flow, 4.0), (-1.0 - flow, 4.4), (-.3, 3.6), (-.2, 1.5), (0, .2)]), 90), self.wear['veil'], .72, 30, 3, '#8b8fa6')
        if style == 'long':
            if side:
                shape = [(-.1, -1.16), (-.85, -.88), (-1.14, -.1), (-1.18 - flow * .4, .8), (-1.22 - flow, 1.72), (-.85 - flow, 1.98), (-.30 - flow * .5, 1.90), (-.02, 1.35), (.06, .3)]
            else:
                shape = [(-.1, -1.18), (-.82, -.92), (-1.10, -.2), (-1.14 - flow * .4, .8), (-1.20 - flow, 1.72), (-.80 - flow, 2.0), (-.25 - flow * .5, 1.90), (.30, 1.62), (.74 - flow * .3, 1.66), (.96, 1.3), (1.02, .5), (1.0, -.1), (.86, -.7), (.4, -1.16)]
            self.shape(closed(self.skull(shape), 110), tones, .34, 31, width=2)
            self.strands([[(-.9, -.4), (-1.0, .5), (-1.08 - flow, 1.75)], [(-.4, -.4), (-.7, .6), (-.55 - flow * .8, 1.85)], [(-.1, .2), (-.2, 1.0), (-.12 - flow * .4, 1.75)]], tones, 32, .8)
        if style == 'tails':
            for x in ((-.98,) if side else (-.98, .92)):
                d = np.sign(x)
                self.shape(closed(self.skull([(x * .8, -.1), (x + d * .28, .05), (x + d * .42 - flow, .7), (x + d * .22 - flow, 1.35), (x - d * .06 - flow, 1.1), (x - d * .1, .5)]), 50), tones, .46, 33, width=1.8)
                self.dot(*self.skull([(x * .93, .02)])[0], r * .14, r * .14, '#d8432f')

    def head(self):
        if self.pose.get('view', 'front') == 'side':
            self.head_side()
        else:
            self.head_front()
        self.hat()

    def brow(self, x, y, wide, lift=0):
        r = self.look['head']
        self.stroke(curve(self.skull([(x - wide, y + .03 + lift), (x, y - .035), (x + wide, y + .03 - lift)]), 12), self.look['hair'][1], r * .085, r * .05)

    def eye(self, x, y, size=1.0, narrow=1.0):
        r, how = self.look['head'], self.pose.get('eyes', 'open')
        lash = self.look.get('lashes')
        if how in ('closed', 'happy'):
            d = .09 if how == 'closed' else -.10
            self.stroke(curve(self.skull([(x - .16 * narrow, y), (x, y + d), (x + .16 * narrow, y)]), 14), '#2a1710', r * .065, r * .05)
            if lash and how == 'closed':
                for k in (-.13, -.02, .10):
                    self.stroke(self.skull([(x + k * narrow, y + .07 - abs(k) * .3), (x + k * 1.35 * narrow + .02, y + .17 - abs(k) * .2)]), '#2a1710', r * .035, r * .015)
            return
        white = closed(self.skull([(x - .16 * narrow, y + .02), (x - .08 * narrow, y - .14 * size), (x + .06 * narrow, y - .15 * size), (x + .16 * narrow, y - .01), (x + .08 * narrow, y + .14 * size), (x - .08 * narrow, y + .14 * size)]), 26)
        self.stage.sheet.poly(self.put(white), hexa('#fffaf2'))
        gaze = self.pose.get('gaze', (.03, 0))
        cx, cy = self.skull([(x + gaze[0], y + gaze[1])])[0]
        self.dot(cx, cy, r * .098 * narrow, r * .128 * size, self.look.get('iris', '#4a2814'))
        self.dot(cx, cy, r * .058 * narrow, r * .080 * size, '#180c07')
        shine = self.skull([(x + gaze[0] + .035, y + gaze[1] - .055)])[0]
        self.dot(*shine, r * .034, r * .038, '#ffffff')
        lid = [(x - .18 * narrow, y - .01), (x - .06 * narrow, y - .16 * size), (x + .08 * narrow, y - .165 * size), (x + .18 * narrow, y - .03)]
        self.stroke(curve(self.skull(lid), 14), '#2a1710', r * .05, r * .065)
        if lash:
            self.stroke(self.skull([(x - .15 * narrow, y - .06), (x - .24 * narrow, y - .13)]), '#2a1710', r * .045, r * .015)
            self.stroke(self.skull([(x - .10 * narrow, y - .12), (x - .17 * narrow, y - .21)]), '#2a1710', r * .04, r * .015)

    def head_front(self):
        """Turned three quarters: both eyes are seen."""
        look, r = self.look, self.look['head']
        style, tones, child, flow = look['style'], look['hair'], look.get('child', 0), self.pose.get('flow', 0)
        skull = [(-.78, -.25), (-.50, -.92), (.35, -.98), (.80, -.45), (.815, .05), (.72, .42 + child * .05), (.42, .86 - child * .04), (.18, .97 - child * .07), (-.08, .90 - child * .06), (-.50, .60 + child * .06), (-.74, .22)]
        if style != 'long':
            self.shape(closed(self.skull(oval(-.70, .10, .14, .20, 20)), 30), SKIN, .56, 40, SKIN_INK, 1.5)
        self.shape(closed(self.skull(skull), 90), SKIN, .74, 41, SKIN_INK, 1.8, rough=.04)
        self.soft(*self.skull([(.00, .36)])[0], r * .24, r * .17, '#ee6f5e', .5)
        self.soft(*self.skull([(.66, .34)])[0], r * .15, r * .15, '#ee6f5e', .42)
        self.eye(.06, .02, 1.05 + child * .12)
        self.eye(.58, .02, 1.05 + child * .12, .82)
        lift = self.pose.get('brows', 0) + .035
        self.brow(.05, -.28 - abs(lift) * .5, .17, lift)
        self.brow(.59, -.28 - abs(lift) * .5, .13, -lift)
        self.stroke(curve(self.skull([(.40, .12), (.47, .27), (.37, .31)]), 12), '#b0693f', r * .045, r * .04)
        self.mouth(.33, .56)
        # The hair over the forehead.
        if style == 'long':
            hair = [(.42, -1.17), (-.35, -1.22), (-.92, -.80), (-1.10, -.05), (-1.12, .9), (-1.16 - flow * .6, 1.60), (-.92 - flow * .7, 1.98), (-.60 - flow * .5, 1.78), (-.50 - flow * .2, 1.10), (-.60, .50), (-.56, .05), (-.42, -.34), (-.05, -.62), (.32, -.78), (.62, -.56), (.86, -.20), (.90, -.60), (.72, -1.0)]
            self.shape(closed(self.skull(hair), 120), tones, .46, 42, width=1.8)
            self.strands([[(.30, -1.08), (-.62, -.72), (-.88, .1), (-1.0 - flow * .5, 1.7)], [(.36, -1.0), (-.36, -.66), (-.66, .0), (-.62 - flow * .4, 1.65)]], tones, 43)
            self.strands([[(.40, -1.10), (.0, -.92), (-.42, -.50)], [(.42, -1.0), (.12, -.82), (-.2, -.56)]], tones, 44)
        elif style == 'short':
            hair = [(-.72, .28), (-.92, .10), (-1.02, -.40), (-.80, -.96), (-.40, -1.28), (-.12, -1.22), (.16, -1.44), (.40, -1.26), (.80, -1.22), (.98, -.82), (.92, -.40), (.78, -.52), (.58, -.44), (.40, -.60), (.14, -.42), (-.08, -.58), (-.34, -.38), (-.54, -.06), (-.62, .02)]
            self.shape(closed(self.skull(hair), 120), tones, .52, 42, width=1.8)
            self.strands([[(-.62, -.85), (-.05, -1.10), (.56, -.86)], [(-.60, -.55), (-.02, -.86), (.50, -.66)]], tones, 43)
            self.strands([[(-.80, -.70), (-.92, -.30), (-.78, .10)], [(-.50, -.80), (-.70, -.30), (-.62, -.05)]], tones, 44)
        elif style == 'tails':
            hair = [(.36, -1.16), (-.35, -1.18), (-.90, -.72), (-1.0, -.10), (-.86, .10), (-.66, -.05), (-.40, -.42), (.0, -.58), (.36, -.50), (.70, -.52), (.88, -.10), (.94, -.45), (.76, -.94)]
            self.shape(closed(self.skull(hair), 110), tones, .50, 42, width=1.8)
            self.strands([[(.20, -1.05), (-.50, -.75), (-.86, -.10)], [(.30, -.95), (-.20, -.72), (-.55, -.32)]], tones, 43)
        elif style == 'mop':
            hair = [(-.68, .22), (-.92, .02), (-1.0, -.45), (-.74, -1.0), (-.25, -1.22), (.10, -1.36), (.30, -1.20), (.72, -1.02), (.96, -.55), (.88, -.22), (.70, -.44), (.50, -.34), (.28, -.50), (.02, -.36), (-.20, -.50), (-.44, -.28), (-.56, .0)]
            self.shape(closed(self.skull(hair), 120), tones, .52, 42, width=1.8)
            self.strands([[(-.55, -.80), (.0, -1.05), (.55, -.70)], [(-.50, -.50), (.02, -.80), (.45, -.50)]], tones, 43)

    def mouth(self, x, y):
        r, how, lips = self.look['head'], self.pose.get('mouth', 'smile'), self.look.get('lips', '#b5503f')
        if how == 'smile':
            self.stroke(curve(self.skull([(x - .22, y - .05), (x - .02, y + .08), (x + .20, y - .05)]), 16), lips, r * .07, r * .055)
        elif how in ('laugh', 'sing'):
            wide, deep = (.22, .24) if how == 'laugh' else (.12, .22)
            shape = [(x - wide, y - .08), (x, y - .03), (x + wide, y - .08), (x + wide * .7, y + deep * .55), (x, y + deep * .8), (x - wide * .7, y + deep * .55)]
            self.shape(closed(self.skull(shape), 40), ('#5a1a18', '#7c2623', '#a03a34'), .5, 45, '#5a1a18', 1.4)
            self.dot(*self.skull([(x, y + deep * .5)])[0], r * wide * .5, r * .07, '#ef8f86')
            self.stroke(curve(self.skull([(x - wide * .8, y - .045), (x, y + .0), (x + wide * .8, y - .045)]), 12), '#ffffff', r * .07)
        elif how == 'small':
            self.stroke(curve(self.skull([(x - .11, y), (x, y + .03), (x + .10, y)]), 10), lips, r * .06, r * .05)
        elif how == 'kiss':
            self.shape(closed(self.skull(oval(x + .04, y, .085, .075, 16)), 24), ('#8c342c', lips, '#e8877a'), .6, 45, '#8c342c', 1.0)

    def head_side(self):
        """Seen from the side, for a kiss."""
        look, r = self.look, self.look['head']
        style, tones = look['style'], look['hair']
        child = look.get('child', 0)
        skull = [(.0, -1.02), (.48, -.88), (.76, -.52), (.80, -.24), (.78, -.10), (.88, .06), (1.0, .17), (.96, .26), (.83, .29), (.855, .37), (.93, .43), (.90, .50), (.845, .515), (.90, .56), (.89, .64), (.79, .70), (.80, .82), (.70, .96), (.46, 1.0), (.05, .80), (-.36, .55), (-.80, .20), (-.95, -.30), (-.62, -.86)]
        if self.pose.get('mouth') != 'kiss':
            skull[10:15] = [(.89, .44), (.88, .49), (.83, .515), (.87, .56), (.86, .63)]
        self.shape(closed(self.skull(skull), 170), SKIN, .74, 41, SKIN_INK, 1.8, rough=.04)
        self.soft(*self.skull([(.42, .34)])[0], r * .26, r * .19, '#ee6f5e', .55)
        self.eye(.52, .0, 1.0, .74)
        self.brow(.56, -.28, .15, .03 + self.pose.get('brows', 0))
        lips = look.get('lips', '#b5503f')
        if self.pose.get('mouth') == 'kiss':
            self.shape(closed(self.skull([(.80, .40), (.93, .42), (.90, .50), (.93, .57), (.88, .63), (.79, .60), (.74, .515)]), 40), ('#8c342c', lips, '#e8877a'), .6, 45, None)
            self.stroke(self.skull([(.90, .505), (.70, .51)]), '#8c342c', r * .035, r * .02)
        elif self.pose.get('mouth') == 'laugh':
            self.shape(closed(self.skull([(.86, .46), (.60, .42), (.58, .52), (.70, .68), (.84, .64)]), 40), ('#5a1a18', '#7c2623', '#a03a34'), .5, 45, '#5a1a18', 1.2)
        else:
            self.stroke(curve(self.skull([(.86, .515), (.70, .54), (.56, .45)]), 14), lips, r * .06, r * .035)
        if style != 'long':
            self.shape(closed(self.skull(oval(-.12, .08, .15, .21, 20)), 30), SKIN, .64, 46, SKIN_INK, 1.5)
            self.stroke(curve(self.skull([(-.16, -.02), (-.05, .04), (-.12, .16)]), 10), '#b0693f', r * .04, r * .02)
        if style == 'long':
            hair = [(.46, -1.10), (-.10, -1.24), (-.78, -.94), (-1.12, -.25), (-1.18, .8), (-1.16, 1.70), (-.80, 1.96), (-.40, 1.60), (-.20, .80), (-.06, .30), (.10, -.12), (.40, -.46), (.70, -.52), (.80, -.62), (.70, -.94)]
            self.shape(closed(self.skull(hair), 120), tones, .46, 42, width=1.8)
            self.strands([[(.44, -.98), (-.40, -.84), (-.84, .0), (-.92, 1.5)], [(.52, -.84), (-.10, -.62), (-.44, .2), (-.64, 1.5)], [(.60, -.72), (.10, -.42), (-.22, .24), (-.40, 1.25)]], tones, 43)
        elif style == 'short':
            hair = [(.74, -.52), (.96, -.86), (.76, -1.22), (.42, -1.24), (.16, -1.42), (-.10, -1.24), (-.46, -1.26), (-.90, -.80), (-1.08, -.20), (-.94, .30), (-.62, .52), (-.44, .34), (-.30, .02), (-.22, -.18), (-.04, -.22), (.04, .06), (.14, -.02), (.16, -.38), (.44, -.58)]
            self.shape(closed(self.skull(hair), 120), tones, .52, 42, width=1.8)
            self.strands([[(.70, -.84), (.0, -1.08), (-.66, -.66), (-.86, .10)], [(.56, -.68), (-.02, -.78), (-.50, -.36), (-.62, .30)]], tones, 43)
        else:
            hair = [(.72, -.44), (.90, -.66), (.66, -1.04), (.10, -1.24), (-.50, -1.12), (-.94, -.66), (-1.04, -.10), (-.80, .30), (-.46, .24), (-.30, -.06), (-.06, -.20), (.18, -.30), (.46, -.42)]
            self.shape(closed(self.skull(hair), 120), tones, .52, 42, width=1.8)
            self.strands([[(.60, -.76), (.0, -1.0), (-.62, -.60), (-.84, .08)], [(.50, -.56), (.0, -.70), (-.44, -.30), (-.56, .10)]], tones, 43)

    def hat(self):
        wear, r = self.wear, self.look['head']
        side = self.pose.get('view', 'front') == 'side'
        kind = wear.get('hat')
        if kind == 'wool':
            tones = wear['felt']
            front = (.86, -.48) if not side else (.82, -.50)
            self.shape(closed(self.skull([(-1.06, -.18), (-1.04, -.80), (-.55, -1.36), (.12, -1.50), (.66, -1.24), (.94, -.66), front, (0, -.62)]), 90), tones, .62, 50, rough=.12)
            for t in np.linspace(-.8, .72, 8):
                self.stroke(curve(self.skull([(t * 1.08, -.56 - .1 * (1 - abs(t))), (t * 1.0, -1.0), (t * .5, -1.38)]), 14), ramp(tones, .34), r * .035, r * .015)
            self.shape(together([(self.skull([(-1.08, -.20), (-.55, -.50), (.05, -.62), (.55, -.62), (.93, -.50)]), np.array([.30, .32, .32, .31, .28]) * r)]), tones, .74, 51, rough=.12)
            for t in np.linspace(0, 1, 15)[1:-1]:
                p = curve([(-1.08, -.20), (-.55, -.50), (.05, -.62), (.55, -.62), (.93, -.50)], 15)[int(t * 14)]
                self.stroke(self.skull([p + (0, -.12), p + (0, .12)]), ramp(tones, .40), r * .03)
            if wear.get('ball') is not None:
                self.shape(closed(self.skull(oval(.02, -1.62, .30, .28, 16)), 40), wear['ball'], .70, 52, rough=.25)
        if kind == 'wreath':
            for k, t in enumerate(np.linspace(0, 1, 9)):
                p = curve([(-.96, -.42), (-.60, -.86), (.0, -1.05), (.52, -.92), (.86, -.58)], 9)[k]
                x, y = self.skull([p])[0]
                for a in np.linspace(0, 6.283, 6)[:-1]:
                    self.dot(x + np.cos(a) * r * .10, y + np.sin(a) * r * .10, r * .085, r * .085, ('#fffaf0', '#e96a4c', '#ffe08a')[k % 3])
                self.dot(x, y, r * .06, r * .06, ('#e8b53a', '#8c1f22', '#c9822a')[k % 3])
                if k < 8:
                    self.stroke(self.skull([p + (.08, .05), p + (.17, .12)]), '#4f8d33', r * .10, r * .02)

    def scarf(self):
        """Wound round the neck, under the chin and the hair."""
        tones = self.wear.get('scarf')
        if tones is None:
            return
        r = self.look['head']
        flow = self.pose.get('flow', 0) * r
        back = self.trunk([(-.20, .95)])[0]
        self.shape(together([([back, back + (-10 - flow * .6, 22), back + (-12 - flow * 1.3, 48)], [15, 16, 17])]), tones, .50, 60, width=1.7)
        wrap = self.trunk([(-.32, .98), (-.02, .92), (.30, .97)])
        self.shape(together([(wrap, [17, 20, 17])]), tones, .66, 61, width=1.7)
        self.shape(together([(wrap + (1, -9), [14, 16, 14])]), tones, .74, 62, width=1.7)

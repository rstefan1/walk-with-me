"""How they stand, walk, jump and climb. Angles are in degrees: 0 hangs down, more is forwards."""
import numpy as np


def walk(t, long=1.0, high=1.0):
    """One moment of a step, `t` from 0 to 1 for both feet; the arms swing against the legs."""
    out = {}
    for side, shift in (('near', 0), ('far', .5)):
        a = 2 * np.pi * (t + shift)
        thigh = 25 * np.sin(a) * long + 3
        knee = (10 + 46 * max(0, np.cos(a + .15)) ** 1.6 + 5 * max(0, np.sin(a))) * high
        out[side + ' leg'] = (thigh, knee)
        out[side + ' arm'] = (-20 * np.sin(a) * long + 2, 22 + 10 * np.sin(-a))
    out['lean'] = 4
    out['flow'] = .10 + .04 * np.sin(4 * np.pi * t)
    out['blow'] = -5
    return out


def run(t):
    """How they get on when nobody holds their hand: a light run, more than a walk."""
    out = walk(t, 1.22, 1.25)
    out.update({'lean': 9, 'flow': .20 + .05 * np.sin(4 * np.pi * t), 'blow': -9})
    return out


STILL = {
    'stand': {'near leg': (-3, 2), 'far leg': (5, 3), 'near arm': (-7, 16), 'far arm': (6, 16)},
    'wave': {'near leg': (-3, 2), 'far leg': (5, 3), 'far arm': (128, 26), 'far hand': 'open', 'near arm': (-9, 16), 'mouth': 'laugh', 'brows': .04, 'lean': -2},
    'jump': {'stands': False, 'hip': (0, -195), 'near leg': (52, 82), 'far leg': (-14, 40), 'near arm': (-38, 34), 'far arm': (104, 26), 'far hand': 'open', 'lean': 8, 'flow': .28, 'blow': -12, 'mouth': 'laugh', 'brows': .04},
    'fall': {'stands': False, 'hip': (0, -190), 'near leg': (24, 42), 'far leg': (-8, 24), 'near arm': (-96, 14), 'far arm': (100, 18), 'near hand': 'open', 'far hand': 'open', 'lean': 2, 'flow': -.05, 'blow': 3, 'mouth': 'small', 'brows': .06},
    'climb0': {'stands': False, 'hip': (0, -185), 'near leg': (66, 92), 'far leg': (12, 26), 'near arm': (118, 40), 'far arm': (152, 14), 'near hand': 'hold', 'far hand': 'hold', 'lean': 6, 'view': 'side', 'gaze': (.05, -.05)},
    'climb1': {'stands': False, 'hip': (0, -185), 'near leg': (16, 28), 'far leg': (68, 94), 'near arm': (150, 14), 'far arm': (116, 42), 'near hand': 'hold', 'far hand': 'hold', 'lean': 6, 'view': 'side', 'gaze': (.05, -.05)},
    'push0': {'near leg': (-34, 8), 'far leg': (34, 44), 'near arm': (74, 14), 'far arm': (70, 18), 'near hand': 'flat', 'far hand': 'flat', 'near wrist': -72, 'far wrist': -72, 'lean': 24, 'nod': -8, 'mouth': 'small', 'brows': -.05, 'flow': .1},
    'push1': {'near leg': (30, 42), 'far leg': (-32, 10), 'near arm': (74, 14), 'far arm': (70, 18), 'near hand': 'flat', 'far hand': 'flat', 'near wrist': -72, 'far wrist': -72, 'lean': 24, 'nod': -8, 'mouth': 'small', 'brows': -.05, 'flow': .1},
    'carry': {'near leg': (-3, 2), 'far leg': (5, 3), 'near arm': (26, 72), 'far arm': (34, 62), 'near hand': 'hold', 'far hand': 'hold', 'lean': -3},
    # One helps the other over a wall: his hands are a step, her arm is a rope.
    'step': {'near leg': (48, 84), 'far leg': (-20, 58), 'far toe': 30, 'lean': 16, 'tilt': -16, 'gaze': (.05, -.05), 'near arm': ('to', 44, -110, 1), 'far arm': ('to', 50, -112, 1), 'near hand': 'flat', 'far hand': 'flat'},
    'reach': {'stands': False, 'hip': (0, -78), 'near leg': (62, 128), 'far leg': (-4, 84), 'near toe': 0, 'far toe': 60, 'lean': 42, 'tilt': 2, 'nod': 8, 'near arm': (22, 6), 'far arm': (30, 4), 'near hand': 'open', 'far hand': 'open', 'mouth': 'laugh', 'gaze': (.05, .06)},
    'hang': {'stands': False, 'hip': (0, -175), 'near leg': (40, 62), 'far leg': (4, 24), 'near arm': (152, 8), 'far arm': (166, 6), 'near hand': 'hold', 'far hand': 'hold', 'lean': 5, 'view': 'side', 'mouth': 'smile'},
    'turn0': {'near leg': (-8, 6), 'far leg': (16, 12), 'near arm': (78, 20), 'far arm': (58, 30), 'near hand': 'hold', 'far hand': 'hold', 'lean': 9},
    'turn1': {'near leg': (-8, 10), 'far leg': (16, 16), 'near arm': (42, 34), 'far arm': (92, 12), 'near hand': 'hold', 'far hand': 'hold', 'lean': 13},
}

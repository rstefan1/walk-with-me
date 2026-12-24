"""The pictures between two boards, one for every chapter: the country in its season, and the two of them as they are in it.
They are put together from what is already painted, so they come after everything else."""
import json
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDE, TALL, GROUND = 1400, 875, 742           # where their feet are
DAY, DUSK, NIGHT = (1, 1, 1), (1.0, .90, .86), (.50, .58, .86)

# season, sky, light, the two of them [(sheet, picture, x, scale)], what stands around them [(sheet, picture, x, y, scale, flip)]
CHAPTERS = {
    1: ('spring', None, DAY, [('he-spring', 'he-wave', 610, 1.06), ('she-spring', 'she-wave', 800, .66, True, -132)], [('houses', 'home1', 190, 700, .78), ('trees', 'blossom', 1240, 716, .9)]),
    2: ('summer', None, DAY, [('pair-summer', 'rose', 700, 1.1)], [('trees', 'tree1', 150, 716, .95), ('things', 'hay', 1140, 734, .92), ('things', 'hay', 1340, 716, .7)]),
    3: ('autumn', 'evening', DUSK, [('pair-autumn', 'stroll0', 700, 1.1)], [('houses', 'mill', 230, 714, .8), ('trees', 'appletree', 1180, 722, .92)]),
    4: ('winter', None, DAY, [('pair-winter', 'hug', 700, 1.1)], [('trees', 'fir1', 180, 724, .9), ('trees', 'fir2', 370, 712, .8), ('houses', 'cabin', 1160, 712, .72)]),
    5: ('spring', None, DAY, [('pair-spring', 'cheek', 700, 1.1)], [('trees', 'blossom', 220, 720, 1.05), ('trees', 'lilac', 440, 730, .9), ('trees', 'blossom', 1190, 716, .95), ('trees', 'birch1', 1370, 712, .8)]),
    6: ('summer', 'night', NIGHT, [('pair-summer', 'kiss', 700, 1.1)], [('trees', 'birch1', 190, 716, .95), ('trees', 'tree2', 1230, 716, .95)]),
    7: ('autumn', None, DAY, [('pair-wedding', 'dance0', 700, 1.1)], [('houses', 'church', 210, 712, .74), ('trees', 'tree1', 1230, 716, .9)]),
    8: ('winter', 'evening', DUSK, [('pair-winter', 'caress', 700, 1.1)], [('houses', 'home2', 220, 708, .74), ('trees', 'fir1', 1220, 724, .9)]),
    9: ('spring', 'evening', DUSK, [('pair-wrap-she-spring', 'stroll0', 700, 1.1)], [('houses', 'home2', 210, 706, .74), ('trees', 'blossom', 1200, 718, .95)]),
    10: ('summer', None, DAY, [('pair-wrap-he-summer', 'three0', 700, 1.08)], [('trees', 'tree1', 170, 716, .95), ('trees', 'bush1', 420, 730, .9), ('houses', 'home1', 1230, 704, .7)]),
    11: ('autumn', 'evening', DUSK, [('pair-four-autumn', 'four0', 700, 1.02)], [('trees', 'tree1', 160, 718, .95), ('trees', 'tree2', 1250, 718, .95)]),
    12: ('winter', 'night', NIGHT, [('pair-four-winter', 'four0', 700, 1.02)], [('houses', 'home2', 210, 706, .76), ('trees', 'fir1', 1200, 724, .95), ('trees', 'fir2', 1360, 714, .8)]),
}


class Shelf:
    """The painted sheets, cut into their pictures."""

    def __init__(self, assets):
        self.assets = assets
        self.places = json.loads(re.findall(r'= (\{.*?\n\});', open(os.path.join(assets, 'places.js')).read(), re.S)[1])

    def sheet(self, name):
        path = os.path.join(self.assets, 'full', name)
        return Image.open(path + ('.webp' if os.path.exists(path + '.webp') else '.jpg')).convert('RGBA')

    def cut(self, sheet, name, scale, flip=False):
        x, y, w, h, ax, ay, unit = self.places[sheet][name]
        art, k = self.sheet(sheet).crop((x, y, x + w, y + h)), scale * unit
        art = art.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
        if flip:
            art, ax = art.transpose(Image.FLIP_LEFT_RIGHT), w - ax
        return art, ax * k, ay * k


def lit(art, light):
    page = np.asarray(art).astype(np.float32)
    page[..., :3] *= light
    return Image.fromarray(np.clip(page, 0, 255).astype(np.uint8), 'RGBA')


def strip(page, art, y, wide, shift, light):
    art = lit(art.resize((wide, round(art.height * wide / art.width)), Image.LANCZOS), light)
    for x in range(-shift, WIDE, wide):
        page.alpha_composite(art, (max(0, x), y), (max(0, -x), 0))


def glow(page, x, y, r, color, strong):
    v, u = np.mgrid[0:TALL, 0:WIDE]
    near = np.clip(1 - np.hypot(u - x, v - y) / r, 0, 1)[..., None] ** 2.2 * strong
    art = np.asarray(page).astype(np.float32)
    art[..., :3] = 255 - (255 - art[..., :3]) * (1 - near * np.array(color))
    return Image.fromarray(np.clip(art, 0, 255).astype(np.uint8), 'RGBA')


def falling(page, season, shelf, seed, light):
    """Petals, leaves or snow in the air."""
    rng = np.random.default_rng(seed)
    if season == 'autumn':
        for k in range(26):
            art = shelf.cut('things-autumn', 'leaf%d' % (k % 3), rng.uniform(.3, .62))[0].rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC)
            page.alpha_composite(lit(art, light), (int(rng.uniform(0, WIDE - 60)), int(rng.uniform(0, TALL - 60))))
        return page
    tone, count = {'winter': ((255, 255, 255), 210), 'spring': ((250, 206, 220), 60), 'summer': ((255, 244, 190), 34)}[season]
    layer = Image.new('RGBA', (WIDE * 2, TALL * 2), tone + (0,))
    pen = ImageDraw.Draw(layer)
    for _ in range(count):
        x, y, r = rng.uniform(0, WIDE * 2), rng.uniform(0, TALL * 2), rng.uniform(3, 9 if season == 'winter' else 7)
        pen.ellipse((x - r, y - r * (1 if season != 'spring' else .6), x + r, y + r * (1 if season != 'spring' else .6)), fill=tone + (int(rng.uniform(120, 235)),))
    page.alpha_composite(layer.resize((WIDE, TALL), Image.LANCZOS))
    return page


def river(page, shelf, light, y=628, low=716):
    """Between the two of them, in the first chapter."""
    x, top, w, h, ax, ay, _ = shelf.places['things']['water']
    art = lit(shelf.sheet('things').crop((int(x + ax), top, int(x + w - ax), top + low - y + ay)).resize((640, low - y + ay)), light)
    for at in range(-90, WIDE, 640):
        page.alpha_composite(art, (max(0, at), y), (max(0, -at), 0))
    return page


def card(number, shelf):
    season, sky, light, people, things = CHAPTERS[number]
    light = np.array(light, np.float32)
    far = light * .6 + .4 * np.array((.86, .90, 1)) * light.mean()
    page = Image.new('RGBA', (WIDE, TALL))
    art = shelf.sheet('common/' + sky if sky else season + '/sky')
    page.alpha_composite(art.resize((WIDE, round(art.height * WIDE / art.width)), Image.LANCZOS).crop((0, 0, WIDE, TALL)))
    shift = number * 173
    strip(page, shelf.sheet(season + '/mountains'), 230, 1600, shift % 1600, far)
    strip(page, shelf.sheet(season + '/hills'), 330, 1700, shift * 2 % 1700, far)
    strip(page, shelf.sheet(season + '/meadow'), 556, 1600, shift % 1600, light)
    for one in people:
        if len(one) > 4:
            river(page, shelf, light)
    for sheet, name, x, y, scale, *flip in things:
        art, ax, ay = shelf.cut(sheet + '-' + season, name, scale, bool(flip))
        page = over(page, lit(art, light), x - ax, y - ay)
    if light.mean() < .95:
        for sheet, name, x, y, scale, *_ in things:
            if name in ('home1', 'home2', 'mill', 'cabin'):
                page = glow(page, x + 60 * scale, y - 150 * scale, 330, (1, .72, .34), .55)
    back = [one for one in people if len(one) > 4]
    for sheet, name, x, scale, flip, up in back:
        art, ax, ay = shelf.cut(sheet, name, scale, flip)
        page = over(page, lit(art, light * .6 + .4), x - ax, 628 + 8 - ay)
    land = shelf.sheet(season + '/land')
    strip(page, land, GROUND - 58, 2048, shift % 2048, light)
    page = glow(page, WIDE / 2, GROUND - 170, 420, (1, .86, .55), .20 if light.mean() > .95 else .34)
    for one in people:
        if len(one) == 4:
            sheet, name, x, scale = one
            art, ax, ay = shelf.cut(sheet, name, scale)
            shade = Image.new('RGBA', (WIDE, TALL))
            ImageDraw.Draw(shade).ellipse((x - art.width * .42, GROUND - 6, x + art.width * .42, GROUND + 18), fill=(20, 20, 30, 90))
            page.alpha_composite(shade.filter(ImageFilter.GaussianBlur(6)))
            page = over(page, lit(art, light * .5 + .5), x - art.width / 2 if sheet.startswith('pair') else x - ax, GROUND + 6 - ay)
    return falling(page, season, shelf, number, light).convert('RGB')


def over(page, art, x, y):
    layer = Image.new('RGBA', page.size)
    layer.paste(art, (round(x), round(y)))
    page.alpha_composite(layer)
    return page


def write(assets, numbers=CHAPTERS):
    folder, shelf = os.path.join(assets, 'cards'), Shelf(assets)
    os.makedirs(folder, exist_ok=True)
    for number in numbers:
        path = os.path.join(folder, '%d.jpg' % number)
        card(number, shelf).save(path, quality=80, optimize=True, progressive=True)
        print('cards/%-16d %4d %4d %4d KB' % (number, WIDE, TALL, os.path.getsize(path) / 1024), flush=True)

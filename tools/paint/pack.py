"""Puts pictures together on sheets and keeps them in three sets, with the places of the pictures in a module.

full: for most devices. half: half as wide and tall, a quarter of the memory, for weak ones. old: the same small pictures
as .png, for browsers that cannot open .webp (iOS 12). The game always counts in pixels of the full set.
"""
import json
import os

import cv2
import numpy as np
from PIL import Image

EDGE = 4


def trim(picture, anchor):
    rows, columns = np.flatnonzero(picture[..., 3].max(1) > .01), np.flatnonzero(picture[..., 3].max(0) > .01)
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, columns[0], columns[-1] + 1
    return picture[y0:y1, x0:x1], (anchor[0] - x0, anchor[1] - y0)


def bleed(picture):
    """Colours under the empty places, so that the edges stay clean when the picture is made smaller."""
    color, cover = picture[..., :3] * picture[..., 3:], picture[..., 3:]
    wide, weight = cv2.blur(color, (9, 9)), cv2.blur(cover, (9, 9))[..., None]
    out = picture.copy()
    out[..., :3] = np.where(cover > .02, picture[..., :3], wide / np.maximum(weight, 1e-3))
    return out


def resized(picture, width, height):
    """Smaller or larger, without dark edges around what is painted."""
    how = cv2.INTER_AREA if width < picture.shape[1] else cv2.INTER_LINEAR
    if picture.shape[2] == 3:
        return cv2.resize(picture, (width, height), interpolation=how)
    ready = cv2.resize(np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]]), (width, height), interpolation=how)
    ready[..., :3] = np.where(ready[..., 3:] > 1e-3, ready[..., :3] / np.maximum(ready[..., 3:], 1e-3), 0)
    return ready


def sheet(items, width):
    """`items` is {name: (picture, anchor, units for one pixel)}; returns the sheet and the places."""
    ready = {name: (*trim(picture, anchor), unit) for name, (picture, anchor, unit) in items.items()}
    x = y = row = 0
    places = {}
    for name in sorted(ready, key=lambda key: -ready[key][0].shape[0]):
        picture, anchor, unit = ready[name]
        h, w = picture.shape[:2]
        if x + w + EDGE > width:
            x, y, row = 0, y + row + EDGE, 0
        places[name] = [x, y, w, h, round(float(anchor[0]), 1), round(float(anchor[1]), 1), round(unit, 4)]
        x, row = x + w + EDGE, max(row, h)
    page = np.zeros((y + row, width, 4), np.float32)
    for name, (picture, _, _) in ready.items():
        px, py, w, h = places[name][:4]
        page[py:py + h, px:px + w] = picture
    return page[:, :max(place[0] + place[2] for place in places.values())], places


def write(folder, name, page, quality=84):
    """Writes the three sets; returns their sizes in KB."""
    height, width = page.shape[:2]
    small = resized(page, max(1, width // 2), max(1, height // 2))
    sizes = []
    for kind, picture in (('full', page), ('half', small), ('old', small)):
        clear = picture.shape[2] == 4
        if clear and kind != 'old':
            picture = bleed(picture)
        image = Image.fromarray((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA' if clear else 'RGB')
        path = os.path.join(folder, kind, name + ('.jpg' if not clear else '.png' if kind == 'old' else '.webp'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not clear:
            image.save(path, quality=quality, optimize=True, progressive=True)
        elif kind == 'old':
            image.save(path, optimize=True)
        else:
            image.save(path, quality=quality, alpha_quality=90, method=5)
        sizes.append(os.path.getsize(path) // 1024)
    return sizes


def places_module(path, files, sheets):
    dump = lambda value: json.dumps(value, separators=(',', ':'))
    with open(path, 'w') as file:
        file.write('// Made by tools/paint/build.py.\n// Every picture of the full set: [width, height, 1 if it has holes, and for the strips of the land the row from which on there are none].\n')
        file.write('export const FILES = {\n' + ',\n'.join('%s: %s' % (dump(name), dump(size)) for name, size in sorted(files.items())) + '\n};\n')
        file.write('// For each sheet, picture: [x, y, width, height, anchor x, anchor y, units for one pixel].\n')
        file.write('export const SHEETS = {\n' + ',\n'.join('%s: %s' % (dump(name), dump(spots)) for name, spots in sorted(sheets.items())) + '\n};\n')

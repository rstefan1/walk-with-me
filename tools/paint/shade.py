"""Shading with a ramp of colours, and the shapes that everything else is built from."""
import cv2
import numpy as np

from brush import Sheet, curve, grain, hexa, mix, noise, oval, smooth

INK = '#2a1a14'


def shaded(sheet, mask, light, tones, seed, rough=.10, tooth=.03, cell=34):
    """Paint a mask with a ramp of colours: brush marks break the borders between them."""
    rows, columns = np.flatnonzero(mask.max(1) > 0), np.flatnonzero(mask.max(0) > 0)
    if not len(rows):
        return
    area = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
    mask, light = mask[area], np.broadcast_to(light, mask.shape)[area]
    h, w = mask.shape
    value = np.clip(light + noise(h, w, cell, seed, 2.2, 4) * rough, 0, .9999)
    stops = np.stack([hexa(tone) for tone in tones])
    place = value * (len(stops) - 1)
    low = place.astype(int)
    part = smooth(.12, .88, place - low)[..., None]
    color = stops[low] * (1 - part) + stops[np.minimum(low + 1, len(stops) - 1)] * part
    sheet.lay(np.clip(color + grain(h, w, seed + 7, tooth), 0, 1), mask, area)


def ramp(tones, value):
    stops = np.stack([hexa(tone) for tone in tones])
    place = float(np.clip(value, 0, .9999)) * (len(stops) - 1)
    low = int(place)
    return mix(stops[low], stops[min(low + 1, len(stops) - 1)], place - low)


def outline(sheet, points, color=INK, width=2.5):
    points = np.asarray(points, np.float64)
    sheet.line(np.vstack([points, points[:1]]), hexa(color) if isinstance(color, str) else color, width)


def box(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float64)


def closed(points, count=90):
    points = np.asarray(points, np.float64)
    return curve(np.vstack([points, points[:1]]), count)


def local(sheet, points):
    """The part of the sheet around a shape, and the shape's mask there: small things on a large sheet stay quick."""
    points = np.asarray(points, np.float64)
    low = np.maximum(np.floor(points.min(0) * sheet.fine).astype(int) - 1, 0)
    high = np.minimum(np.ceil(points.max(0) * sheet.fine).astype(int) + 2, sheet.alpha.shape[::-1])
    w, h = np.maximum(high - low, 1)
    image = np.zeros((h, w), np.uint8)
    cv2.fillPoly(image, [np.round((points * sheet.fine - low) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return np.s_[low[1]:low[1] + h, low[0]:low[0] + w], image.astype(np.float32) / 255


def tint(sheet, area, mask, light, tones, seed, rough=.10, tooth=.03, cell=34):
    part = Part(sheet, area)
    shaded(part, mask, light, tones, seed, rough, tooth, cell)


class Part:
    """A window on a sheet, which can be painted as a sheet."""

    def __init__(self, sheet, area):
        self.rgb, self.alpha = sheet.rgb[area], sheet.alpha[area]

    lay = Sheet.lay


def block(sheet, points, tones, light=.6, seed=1, slope=(-.25, -.25), rough=.12, ink=INK, width=2.5, cell=34):
    """A shape lit from the upper left, with a dark edge."""
    points = np.asarray(points, np.float64)
    area, mask = local(sheet, points)
    if mask.any():
        h, w = mask.shape
        v, u = np.mgrid[0:h, 0:w].astype(np.float32)
        tint(sheet, area, mask, light + slope[0] * (u / w - .5) + slope[1] * (v / h - .5), tones, seed, rough, cell=cell)
    if ink:
        outline(sheet, points, ink, width)


def plank(sheet, points, light, seed, tones, along=True, ink=INK, width=2):
    points = np.asarray(points, np.float64)
    area, mask = local(sheet, points)
    if mask.any():
        h, w = mask.shape
        veins = noise(h, w, 9, seed, 14, 3) if along else noise(w, h, 9, seed, 14, 3).T
        tint(sheet, area, mask, light + veins * .12, tones, seed + 1, .08, .02)
    outline(sheet, points, ink, width)

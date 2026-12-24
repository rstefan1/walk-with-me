#!/usr/bin/env python3
"""Paints all pictures of the game into assets/: python3 build.py [part of a name ...]

Needs numpy, opencv-python and Pillow. Without names everything is painted, on two processors.
"""
import json
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

import brook
import buttons
import cards
import cast
import country as c
import gestures as g
import household as h
import land
import nature as n
import pack
import things as t
import tomorrow as w
import village as v

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
FIGURE, TALL = .70, .80        # pixels and units of the game for one unit of a figure
UNIT = TALL / FIGURE


def figures(items):
    return {name: (picture, anchor, UNIT) for name, (picture, anchor) in items.items()}


def alone(who, outfit):
    return figures({who + '-' + name: art for name, art in g.frames(who, outfit, FIGURE).items()})


def pair(outfit):
    out = {'stroll%d' % k: g.strolling(outfit, k, FIGURE) for k in range(8)}
    out.update({'hug': g.hug(outfit, FIGURE), 'hands': g.hands(outfit, FIGURE)})
    if outfit == 'winter':
        out.update({'sledding': g.sledding(outfit, t.sled(), FIGURE), 'sitting': g.sitting(outfit, t.bench(300), FIGURE), 'caress': g.caress(outfit, FIGURE)})
    if outfit == 'spring':
        out.update({'cheek': g.cheek(outfit, FIGURE), 'gliding': g.gliding(outfit, FIGURE), **{'shelter%d' % k: g.sheltered(outfit, k, FIGURE, 4) for k in range(4)}})
    if outfit == 'light':
        out.update({'rose': g.flower(outfit, FIGURE), 'kiss': g.kiss(outfit, FIGURE), 'stars': g.stars(outfit, FIGURE)})
    return figures(out)


def bearing(who, outfit, child):
    """One of them with the child in a wrap; the pictures have the same names as without it."""
    return figures({who + '-' + name: art for name, art in h.bearing(who, outfit, child, FIGURE).items()})


def pair_bearing(who, outfit, child):
    # In summer the girl walks by herself, so she is between them.
    out = {'three%d' % k: h.three(outfit, k, who, child, FIGURE) for k in range(8)} if child == 'boy' else {'stroll%d' % k: h.strolling(outfit, k, who, child, FIGURE) for k in range(8)}
    out['forehead'] = h.forehead(outfit, child, FIGURE)
    if child == 'boy':
        out.update({'swing%d' % k: h.swinging(outfit, k, FIGURE) for k in range(2)})
    return figures(out)


def dancing(outfit):
    return {'dance%d' % k: g.dance(outfit, k, FIGURE) for k in range(2)}


def wedding():
    out = {'stroll%d' % k: g.strolling('wedding', k, FIGURE) for k in range(8)}
    return figures({**out, **dancing('wedding'), 'hands': g.hands('wedding', FIGURE)})


def four(outfit):
    return figures({**{'four%d' % k: h.four(outfit, k, FIGURE) for k in range(8)}, 'family': g.family(outfit, FIGURE)})


def finale():
    """Everything they have learned to do for each other, once more."""
    return figures({'rose': g.flower('winter', FIGURE), 'hands': g.hands('winter', FIGURE), 'hug': g.hug('winter', FIGURE), 'cheek': g.cheek('winter', FIGURE), 'kiss': g.kiss('winter', FIGURE), **dancing('winter'),
                    'caress': g.caress('winter', FIGURE), 'forehead': h.blessing('winter', FIGURE), 'evening': h.evening('autumn', t.bench(430), FIGURE)})


def small(who, outfit):
    return figures({who + '-' + name: art for name, art in h.small(who, outfit, FIGURE).items()})


def one(art, unit=1.0):
    return (*art, unit)


def common():
    return {
        'heart-red': one(t.heart(t.RED)), 'heart-plum': one(t.heart(t.PLUM)), 'heart-gold': one(t.heart(t.GOLD)), 'note': one(t.note()), 'frame': one(t.frame()),
        'leg': one(t.leg()), 'log': one(t.log()), 'post': one(t.post()), 'wheel': one(t.wheel()), 'firewood': one(t.firewood()), 'fire': one(t.fire()), 'bench': one(t.bench(300), .9), 'marker': one(t.marker()),
        'water': one(brook.water()), 'bridge': one(brook.bridge()), 'rope': one(brook.rope()), 'pillar': one(brook.pillar()), 'slat0': one(brook.slat(0)), 'slat1': one(brook.slat(1))}


def winter():
    land.use('winter')
    return {
        'ledge': one(t.ledge()), 'woodpile': one(t.woodpile()), 'ice': one(t.ice()), 'snowball': one(t.snowball()), 'heap': one(t.heap()), 'floe': one(n.floe()), 'drift': one(n.drift(400), 1.15), 'lantern': one(t.lantern()), 'lantern-dark': one(t.lantern(False)),
        'sled': one(t.sled(), TALL), 'snowman': one(t.snowman()), 'gate': one(t.gate()), 'gate-open': one(t.gate(True)), 'bell': one(t.handbell(), .8), 'drum': one(t.drum(), .8), 'star': one(t.star_alone(), .9),
        'carollers': one(cast.carollers(FIGURE), UNIT), 'star-pole': one(cast.star_on_pole(FIGURE), UNIT), 'grandmother': one(cast.grandmother(FIGURE), UNIT)}


def road(season):
    """What stands on the way in every season but winter."""
    land.use(season)
    return {'ledge': one(t.ledge()), 'boulder': one(c.boulder()), 'raft': one(c.raft()), 'gate': one(t.gate()), 'gate-open': one(t.gate(True)), 'granny': one(cast.granny(FIGURE), UNIT)}


def spring():
    return {**road('spring'), 'river-bridge': one(t.river_bridge()), 'river-bridge-mended': one(t.river_bridge(True)), 'bell-post': one(bell_post()), 'basket': one(c.basket_of('eggs'), 1.2), 'egg-red': one(c.egg(t.RED, 'rhombs')), 'egg-blue': one(c.egg(t.BLUE, 'star')), 'egg-gold': one(c.egg(t.GOLD, 'zig')),
            'bough': one(c.bough(True)), 'twig': one(c.bough(False)), 'lad': one(cast.lad(FIGURE), UNIT), 'sheep': one(n.sheep())}


def summer():
    return {**road('summer'), 'hay': one(n.haystack(352)), 'sheaf': one(c.sheaf()), 'wagon': one(c.wagon()), 'sheep': one(n.sheep()), 'lamb': one(n.sheep(150, 5)), 'fold': one(c.fold()), 'shepherd': one(cast.shepherd(FIGURE), UNIT),
            'brambles': one(c.brambles()), 'arbour': one(c.arbour()), 'rosebush': one(c.rosebush()), 'rosebush-dry': one(c.rosebush(False)), 'bucket': one(c.bucket()), 'lantern': one(t.lantern()), 'lantern-dark': one(t.lantern(False)),
            'yellow': one(c.yellow_flowers()), 'wreath': one(c.wreath())}


def autumn():
    return {**road('autumn'), 'hay': one(n.stook(430), 1.0), 'apples': one(c.basket_of('apples')), 'wagon': one(c.wagon()), 'pumpkin': one(c.pumpkin()), 'pumpkins': one(n.pumpkins()), 'sack': one(c.sack()), 'board': one(c.board()), 'miller': one(cast.miller(FIGURE), UNIT),
            'lantern': one(t.lantern()), 'lantern-dark': one(t.lantern(False)), **{'leaf%d' % k: one(n.leaf((n.RUSTY, n.GOLDEN, n.YELLOW)[k], k + 1)) for k in range(3)}}


def feast():
    """The proposal, the days before the wedding, and the wedding."""
    land.use('autumn')
    return {'arbour': one(c.arbour()), 'roses': one(w.roses(), .9), 'bread': one(w.bread(), .9), 'cake': one(w.cake(), .85), 'table': one(w.table(), 1.1), 'ribbon': one(w.ribbon(), 1.15), 'ribbon-open': one(w.ribbon(True), 1.15), 'fiddle': one(w.fiddle(), .9), 'flute': one(w.flute(), .9), 'drum': one(t.drum(), .8),
            **{'hora%d' % k: one(h.hora(k, FIGURE), UNIT) for k in range(2)}, 'player': one(h.player(FIGURE), UNIT)}


def house():
    land.use('winter')
    return {'old-home': one(w.old_home(), 1.6), 'new-home': one(w.new_home(), 1.6), 'pane': one(w.pane(), .9), 'tools': one(w.tools(), .9), 'board': one(c.board())}


def cradle():
    land.use('winter')
    return {'room': one(w.room(), 1.6), 'cradle': one(w.cradle(), .8), 'board': one(c.board()), 'blanket': one(w.blanket(), .9), 'horse': one(w.horse(), .9)}


def rain():
    land.use('spring')
    return {'shelter': one(w.shelter(), 1.05), 'rainbow': one(w.rainbow(), 1.25)}


def nursery():
    land.use('spring')
    return {'cradle': one(w.cradle(), .8), 'cradle-full': one(w.cradle(child=w.CORAL), .8), 'blanket': one(w.blanket(), .9), 'rattle': one(w.rattle(), .8), 'bear': one(w.bear(), .7), 'swing-frame': one(w.swing()), 'swing-seat': one(w.seat()), 'lantern': one(t.lantern()), 'lantern-dark': one(t.lantern(False))}


def meadow():
    land.use('summer')
    return {'berries': one(w.berries()), 'boat': one(w.boat()), 'dandelions': one(w.dandelions(), 1.1), 'dandelions-blown': one(w.dandelions(True), 1.1), 'pram': one(w.pram(), .8), 'pram-old': one(w.pram(False), .8), 'pram-wheel': one(w.small_wheel()), 'pram-hood': one(w.hood(), .9), 'blanket': one(w.blanket(tones=w.SKY), .9)}


def hill():
    land.use('autumn')
    return {'kite': one(w.kite()), 'spool': one(w.spool()), 'tail': one(w.tail()), 'basket': one(c.basket_of('leaves'), 1.2), 'cloth': one(w.cloth(), 1.1)}


def home():
    land.use('winter')
    return {'room': one(w.room(), 1.6), 'fir': one(w.fir_tree(), 1.2), 'fir-dressed': one(w.fir_tree(True), 1.2), 'bauble': one(w.bauble()), 'garland': one(w.garland()), 'roses': one(w.roses(), .9)}


def bell_post():
    """A bell under a small roof."""
    from brush import Sheet
    from shade import block, box, plank
    sheet = Sheet(190, 300)
    for x in (30, 160):
        plank(sheet, box(x - 9, 60, x + 9, 296), .5, x, n.WOOD, False)
    plank(sheet, box(18, 66, 172, 82), .6, 3, n.WOOD)
    block(sheet, [(2, 66), (40, 18), (150, 18), (188, 66)], ('#2c2422', '#4a3d38', '#6c5b52', '#937f71'), .5, 22)
    bell, spot = t.bell(120)
    h, w = bell.shape[:2]
    over = np.zeros((300, 190, 4), np.float32)
    over[80:80 + h, 95 - w // 2:95 - w // 2 + w] = bell[:220]
    return c.laid(sheet.picture(), over), (95, 294)


LEAVES = {'spring': (n.FRESH, n.LEAF, n.BIRCH, n.FRESH), 'summer': (n.LEAF, n.LEAF, n.BIRCH, n.LEAF), 'autumn': (n.GOLDEN, n.RUSTY, n.YELLOW, n.RUSTY)}


def trees(season):
    land.use(season)
    if season == 'winter':
        out = {'fir1': one(n.fir(760, 1, n.SNOWY_FIR), 1.4), 'fir2': one(n.fir(620, 7, n.SNOWY_FIR), 1.4), 'tree1': one(n.bare(640, 2), 1.25), 'tree2': one(n.bare(560, 9), 1.2), 'bush1': one(n.bush(280, 3, n.SNOWY_FIR), 1.1), 'bush2': one(n.bush(220, 6, n.SNOWY_FIR), 1.1)}
        out['reeds'] = one(brook.reeds(n.DRY, snow=True))
        out.update({'grass%d' % (k + 1): one(n.tuft(wide, seed, n.DRY)) for k, (wide, seed) in enumerate(((160, 3), (160, 4), (170, 5)))})
        return out
    a, b, light, bush = LEAVES[season]
    out = {'fir1': one(n.fir(700, 1), 1.4), 'tree1': one(n.tree(560, 2, a), 1.35), 'tree2': one(n.tree(500, 9, b), 1.35), 'birch1': one(n.birch(540, 3, light), 1.35), 'bush1': one(n.bush(300, 3, bush), 1.1), 'bush2': one(n.bush(230, 6, b), 1.1)}
    if season == 'spring':
        out.update({'blossom': one(n.tree(500, 5, n.BLOOM), 1.3), 'lilac': one(n.bush(300, 9, n.LILAC), 1.1)})
    if season == 'autumn':
        out['appletree'] = one(c.apple_tree(500), 1.3)
    flowers = [(), land.LOOK['flowers'][:3], land.LOOK['flowers'][2:5]]
    tones = (n.DRY,) if season == 'autumn' else (land.LOOK['grass'],)
    out['reeds'] = one(brook.reeds({'spring': n.FRESH, 'summer': n.LEAF, 'autumn': n.YELLOW}[season]))
    out.update({'grass%d' % (k + 1): one(n.tuft(wide, seed, tones[0], flowers=flowers[k])) for k, (wide, seed) in enumerate(((160, 3), (160, 4), (170, 5)))})
    return out


def houses(season):
    land.use(season)
    out = {'home1': one(v.home(), 1.6), 'home2': one(v.home(v.SKY, 'flowers', t.RED, 8, season == 'winter'), 1.6), 'church': one(v.church(), 1.6), 'well': one(v.well(), 1.1), 'yard': one(v.yard(), 1.2)}
    if season in ('winter', 'summer'):
        out['cabin'] = one(v.cabin(), 1.6)
    if season == 'winter':
        out['cabin-light'] = one(v.cabin('light'), 1.6)
    if season == 'autumn':
        out.update({'mill': one(c.mill(), 1.6), 'mill-wheel': one(c.mill_wheel(), 1.25)})
    return out


def front():
    return {'front-grass': one(n.front('grass', 3), 1.6), 'front-boughs': one(n.front('boughs', 5), 1.7)}


OUTFITS = {'spring': 'spring', 'summer': 'light', 'autumn': 'autumn'}
SHEETS = {
    'she-winter': (1300, lambda: alone('she', 'winter')), 'he-winter': (1300, lambda: alone('he', 'winter')), 'pair-winter': (1400, lambda: pair('winter')),
    **{who + '-' + season: (1300, lambda who=who, outfit=outfit: alone(who, outfit)) for season, outfit in OUTFITS.items() for who in ('she', 'he')},
    **{'pair-' + season: (1400, lambda outfit=outfit: pair(outfit)) for season, outfit in OUTFITS.items()},
    **{'trees-' + season: (1500, lambda season=season: trees(season)) for season in OUTFITS}, **{'houses-' + season: (1600, lambda season=season: houses(season)) for season in OUTFITS},
    'she-wedding': (1300, lambda: alone('she', 'wedding')), 'he-wedding': (1300, lambda: alone('he', 'wedding')), 'pair-wedding': (1400, wedding),
    'pair-ring': (900, lambda: figures({'propose': h.propose('autumn', FIGURE), **dancing('autumn')})),
    **{who + '-wrap-' + season: (1300, lambda who=who, outfit=outfit, child=child: bearing(who, outfit, child)) for season, outfit, child in (('spring', 'spring', 'girl'), ('summer', 'light', 'boy')) for who in ('she', 'he')},
    **{'pair-wrap-' + who + '-' + season: (1400, lambda who=who, outfit=outfit, child=child: pair_bearing(who, outfit, child)) for season, outfit, child in (('spring', 'spring', 'girl'), ('summer', 'light', 'boy')) for who in ('she', 'he')},
    **{'pair-four-' + season: (1400, lambda season=season: four(season)) for season in ('autumn', 'winter')}, 'pair-final': (1400, finale),
    **{'%s-%s' % (who, season): (900, lambda who=who, outfit=outfit: small(who, outfit)) for who, season, outfit in (('girl', 'summer', 'light'), ('girl', 'autumn', 'autumn'), ('girl', 'winter', 'winter'), ('boy', 'autumn', 'autumn'), ('boy', 'winter', 'winter'))},
    'things-feast': (1100, feast), 'things-rain': (1060, rain), 'things-house': (1000, house), 'things-cradle': (1000, cradle), 'things-nursery': (800, nursery), 'things-meadow': (900, meadow), 'things-hill': (800, hill), 'things-home': (1300, home),
    'things-spring': (1300, spring), 'things-summer': (1500, summer), 'things-autumn': (1500, autumn),
    'things': (1000, common), 'things-winter': (1400, winter), 'trees-winter': (1500, lambda: trees('winter')), 'houses-winter': (1600, lambda: houses('winter')), 'front': (1200, front),
}
# How wide each layer is kept: far things need fewer pixels.
LAYERS = {'mountains': 1600, 'hills': 1700, 'meadow': 1600, 'land': 2048, 'sky': 1100, 'evening': 1100, 'night': 1100}


def joined(page, reach=260):
    """The two ends of a strip meet: the slow difference of colour between them is spread over their neighbourhood."""
    page = page.copy()
    ends = [page[:, side, :3].mean(axis=1) for side in (slice(-10, None), slice(0, 10))]
    gap = cv2.GaussianBlur((ends[1] - ends[0]).astype(np.float32), (1, 41), 14)
    fade = np.linspace(0, 0.5, reach)[None, :, None]
    page[:, -reach:, :3] += gap[:, None] * fade
    page[:, :reach, :3] -= gap[:, None] * fade[:, ::-1]
    return np.clip(page, 0, 1)


def paint(job):
    kind, name = job
    cv2.setNumThreads(1)
    start = time.time()
    if kind == 'sheet':
        width, items = SHEETS[name]
        page, spots = pack.sheet(items(), width)
    else:
        season, layer = name.split('/')
        land.use('winter' if season == 'common' else season)
        page, spots = {'sky': land.day}.get(layer, getattr(land, layer, None))(), None
        wide = LAYERS[layer]
        page = pack.resized(page, wide, round(page.shape[0] * wide / page.shape[1]))
        # The ground is painted with its ends already one in the other (land.looped).
        if layer in ('mountains', 'hills', 'meadow'):
            page = joined(page)
    sizes, size = pack.write(ASSETS, name, page), [page.shape[1], page.shape[0], int(page.shape[2] == 4)]
    if kind == 'layer' and layer in ('mountains', 'hills', 'meadow'):
        size.append(int(np.flatnonzero(page[..., 3].min(1) < .98)[-1]) + 2)
    print('%-22s %4d %4d %4d KB  %5.1f MB  %4.1f s' % (name, *sizes, page.shape[0] * page.shape[1] * 4 / 1e6, time.time() - start), flush=True)
    return name, size, spots


if __name__ == '__main__':
    jobs = [('sheet', name) for name in SHEETS] + [('layer', season + '/' + name) for season in land.SEASONS for name in ('sky', 'mountains', 'hills', 'meadow', 'land')] + [('layer', 'common/evening'), ('layer', 'common/night')]
    if sys.argv[1:]:
        jobs = [job for job in jobs if any(word in job[1] for word in sys.argv[1:])]
    if not sys.argv[1:] or 'ui' in sys.argv[1:]:
        buttons.write(os.path.join(ASSETS, 'ui'))
    path = os.path.join(ASSETS, 'places.js')
    files, spots = {}, {}
    if os.path.exists(path):
        files, spots = (json.loads(found) for found in re.findall(r'= (\{.*?\n\});', open(path).read(), re.S))
    with ProcessPoolExecutor(2) as pool:
        for name, size, found in pool.map(paint, jobs):
            files[name] = size
            if found:
                spots[name] = found
    pack.places_module(path, files, spots)
    if not sys.argv[1:] or 'cards' in sys.argv[1:]:
        cards.write(ASSETS)

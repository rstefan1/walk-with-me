"""Do words ever lie over the two of them, or over each other? The robot plays with the words on: python3 tests/covers.py [1280x720 ...] [board ...]
Once it runs on while they speak, as an impatient player does, and once it waits for the words."""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

LOOK = '''async ([patient, touch]) => {
  const { drive, reached } = await import('./tests/robot.js');
  const { world, board, view, words } = walk, T = 1 / 60, found = {}, rest = { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };
  const units = view.scale / (view.wide / innerWidth);
  let frame = 0, seen = 0;
  const arrows = [0, 0];
  const box = id => { const one = document.getElementById(id); if (one.hidden || one.style.visibility === 'hidden') return null; const r = one.getBoundingClientRect(); if (!r.width) return null; return [r.left, r.top, r.right, r.bottom]; };
  const meet = (a, b, slack) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > slack && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > slack;
  const look = () => {
    view.left = view.x - view.width / 2; view.top = view.y - view.height / 2;
    words.show(view, true, touch, innerHeight < 520 ? 8 : 70);
    const texts = {};
    for (const id of ['bubble', 'prompt', 'tip']) { const one = box(id); if (one) texts[id] = one; }
    if (texts.bubble || texts.prompt) seen++;
    const note = (what, id) => { const key = what + ' | ' + document.getElementById(id).textContent.slice(0, 60) + ' | ' + (world.scene ? world.scene.kind : world.sled && world.sled.rides ? 'sled' : world.gesture ? 'gesture' : world.me.on ? 'stands' : 'air'); found[key] = (found[key] || 0) + 1; };
    for (const one of [world.me, world.you]) {
      const pair = world.scene && ['sitting', 'stars', 'evening'].indexOf(world.scene.pair) >= 0, x = pair ? world.scene.x + (one.who === 'she' ? -34 : 40) : one.x;
      const [y, k] = view.feet(one), [l, t] = view.spot(x - 34 * k, y - (pair ? (world.scene.pair === 'evening' ? 255 : 170) : one.who === 'she' ? 276 : 312) * k), [r, b] = view.spot(x + 34 * k, y);
      for (const id of Object.keys(texts)) if (meet(texts[id], [l, t, r, b], 3)) note(id + ' over ' + one.who, id);
      if (one === world.me && view.signed()) { const [hl, ht] = view.spot(x - 24, y - 385), [hr, hb] = view.spot(x + 24, y - 322); for (const id of Object.keys(texts)) if (meet(texts[id], [hl, ht, hr, hb], 2)) note(id + ' over the sign', id); }
    }
    // The arrow over the next place is covered as seldom as can be.
    const hangs = words.arrow;
    for (const id of Object.keys(texts)) for (const fixed of ['counter', 'sound']) if (meet(texts[id], box(fixed), 2)) note(id + ' over the ' + fixed, id);
    if (hangs && texts.bubble && hangs[0] > 0 && hangs[2] < innerWidth) { arrows[1]++; if (meet(texts.bubble, hangs, 8)) arrows[0]++; }
    // What a mission needs to be seen.
    for (const task of world.tasks) { const area = !world.flags[task.flag] && task.area(); if (area) for (const id of Object.keys(texts)) if (meet(texts[id], view.spot(area[0], area[1]).concat(view.spot(area[2], area[3])), 3)) note(id + ' over the mission', id); }
    for (const [a, b] of [['bubble', 'prompt'], ['bubble', 'tip'], ['prompt', 'tip']]) if (texts[a] && texts[b] && meet(texts[a], texts[b], 2)) note(a + ' over ' + b, a);
    for (const id of Object.keys(texts)) if (texts[id][0] < 0 || texts[id][1] < 0 || texts[id][2] > innerWidth + 1 || texts[id][3] > innerHeight + 1) note(id + ' leaves the screen', id);
    if (touch) for (const button of ['pad', 'jump', 'act', 'love']) for (const id of Object.keys(texts)) if (meet(texts[id], box(button), 2)) note(id + ' over button ' + button, id);
  };
  const step = ask => { view.time += T; world.step(T, ask); view.follow(T); if (walk.mode === 'read') walk.fold(); if (frame++ % 6 === 0) look(); };
  for (const goal of board.route) {
    const memory = {};
    let time = 0, heard = false;
    while (!reached(world, goal, memory) && time < (goal.task ? 100 : 45)) {
      let quiet = 0;
      while (patient && (words.talk || (world.voice && !heard && quiet < 6)) && world.me.on && !world.scene && !world.gesture && !(world.sled && world.sled.rides) && quiet < 20) { step(rest); quiet += T; }
      heard = heard || quiet > 0;
      const had = Boolean(world.scene);
      step(drive(world, goal, memory));
      if (had && !world.scene) memory.boosted = true;
      time += T;
    }
  }
  for (let k = 0; k < 600 && world.scene; k++) step(rest);
  return [found, seen, arrows];
}'''

if __name__ == '__main__':
    failed = False
    with sync_playwright() as play:
        browser = chromium(play)
        for size in [word for word in sys.argv[1:] if 'x' in word] or ['1280x720', '844x390', '390x844']:
            wide, high = map(int, size.split('x'))
            touch = min(wide, high) < 500 or size == '820x1180'
            for board in [int(word) for word in sys.argv[1:] if 'x' not in word] or range(36):
                for patient in (False, True):
                    page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch=touch, is_mobile=touch).new_page()
                    page.on('pageerror', lambda error: print('ERROR', error))
                    page.goto(serve() + '?board=%d&set=half' % board)
                    page.wait_for_function('window.walk', timeout=60000)
                    page.evaluate('walk.hold = true; walk.play()')
                    found, seen, arrows = page.evaluate(LOOK, [patient, touch])
                    print(size, 'board', board, 'waits' if patient else 'runs on', '- %d looks with words, %d faults, arrow covered %d of %d' % (seen, sum(found.values()), *arrows))
                    for key in sorted(found, key=found.get, reverse=True)[:9]:
                        failed = True
                        print('   %4d  %s' % (found[key], key))
                    page.context.close()
        browser.close()
    sys.exit(failed)

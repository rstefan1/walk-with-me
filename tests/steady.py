"""Do words stay where they are? The robot plays as a person does, stopping and turning around, and every sudden move of the bubble, of the
prompt and of the arrow that is taken back within a second counts: python3 tests/steady.py [1280x720 ...] [board ...]"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

LOOK = '''async touch => {
  const { drive, reached } = await import('./tests/robot.js');
  const { world, board, view, words } = walk, T = 1 / 60, rest = { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };
  const last = {}, moves = {}, faults = {}, where = {}, SUDDEN = 24;
  const place = id => { const one = document.getElementById(id); if (one.hidden || one.style.visibility === 'hidden') return null; const m = /translate\\((-?\\d+)px, ?(-?\\d+)px\\)/.exec(one.style.transform); return m && [+m[1], +m[2]]; };
  const corner = id => { const r = document.getElementById(id).getBoundingClientRect(); return r.width ? [r.left, r.bottom] : null; };
  // `at` without the move of what it belongs to: only what the words do by themselves is counted.
  const note = (id, key, at, base) => {
    const old = last[id];
    last[id] = at && { key, at, base };
    if (!at || !old || old.key !== key) return;
    const dx = at[0] - old.at[0] - (base[0] - old.base[0]), dy = at[1] - old.at[1] - (base[1] - old.base[1]);
    if (Math.hypot(dx, dy) < SUDDEN) return;
    const list = moves[id] = (moves[id] || []).filter(one => world.time - one.time < 1);
    if (list.some(one => one.key === key && one.dx * dx + one.dy * dy < 0)) { faults[id] = (faults[id] || 0) + 1; (where[id] = where[id] || {})[key.slice(0, 40) + ' @' + Math.round(world.me.x / 100) * 100] = (where[id][key.slice(0, 40) + ' @' + Math.round(world.me.x / 100) * 100] || 0) + 1; }
    list.push({ time: world.time, dx, dy, key });
  };
  let tipped = null;
  const flips = { tip: [] };
  const flip = (id, now) => { flips[id] = flips[id].filter(one => world.time - one.time < 1); if (flips[id].some(one => one.now === now)) { faults[id] = (faults[id] || 0) + 1; (where[id] = where[id] || {})[now + ' @' + Math.round(world.me.x / 100) * 100] = 1; } flips[id].push({ time: world.time, now }); };
  const step = ask => {
    world.step(T, ask); view.draw(T);
    if (walk.mode === 'read') walk.fold();
    words.show(view, true, touch, innerHeight < 520 ? 8 : 70);
    const said = document.getElementById('bubble'), now = words.now(view), [px, py] = now ? view.spot(now.x, now.y) : [0, 0];
    note('bubble', said.textContent, now && place('bubble'), [px, py]);
    note('prompt', document.getElementById('prompt').textContent, corner('prompt'), [0, 0]);
    note('arrow', 'arrow ' + (words.arrow ? '' : '-'), words.arrow && [0, view.sinks * view.scale], [0, 0]);
    const tip = document.getElementById('tip'), shown = tip.hidden ? null : tip.style.visibility + tip.textContent.slice(0, 30);
    if (shown !== tipped) { flip('tip', shown || 'none'); tipped = shown; }
  };
  let seed = board.index * 31 + 7, seconds = 0;
  const any = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const wander = () => {
    if (world.lost || world.scene || world.gesture || !world.me.on || world.me.on !== 'ground' || (world.sled && world.sled.rides)) return;
    // Looks around, takes some steps to and fro, waits for the words.
    const home = world.me.x;
    for (const [way, long] of [[0, 1 + any() * 2], [any() < 0.5 ? -1 : 1, 0.15 + any() * 0.5], [0, 0.5 + any()], [0.5 - any() > 0 ? 1 : -1, 0.1 + any() * 0.3], [0, 0.6]]) for (let t = 0; t < long; t += T) {
      const x = world.me.x + way * 90, wet = board.waters.some(one => x > one.x0 - 60 && x < one.x1 + 60);
      step(Object.assign({}, rest, { way: wet || Math.abs(x - home) > 260 ? 0 : way })); seconds += T;
    }
  };
  let next = 2;
  for (const goal of board.route) {
    const memory = {};
    let time = 0;
    while (!reached(world, goal, memory) && time < (goal.task ? 100 : 45)) {
      const had = Boolean(world.scene);
      step(drive(world, goal, memory));
      if (had && !world.scene) memory.boosted = true;
      time += T; seconds += T;
      if (!goal.task && !goal.hold && !goal.hug && (next -= T) < 0) { next = 1.5 + any() * 3; wander(); }
    }
  }
  return [faults, where, Math.round(seconds)];
}'''

if __name__ == '__main__':
    failed = False
    with sync_playwright() as play:
        browser = chromium(play)
        for size in [word for word in sys.argv[1:] if 'x' in word] or ['1280x720', '844x390', '390x844']:
            wide, high = map(int, size.split('x'))
            touch, total = min(wide, high) < 500 or size == '820x1180', {}
            for board in [int(word) for word in sys.argv[1:] if 'x' not in word] or range(36):
                page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch=touch, is_mobile=touch).new_page()
                page.on('pageerror', lambda error: print('ERROR', error))
                page.goto(serve() + '?board=%d&set=half' % board)
                page.wait_for_function('window.walk', timeout=60000)
                # Nothing is painted: only the places of the words matter here.
                page.evaluate('walk.hold = true; walk.play(); walk.gfx.draw = walk.gfx.fill = walk.gfx.glow = () => {}')
                faults, where, seconds = page.evaluate(LOOK, touch)
                print(size, 'board', board, seconds, 's', faults or 'steady', flush=True)
                for one in faults:
                    # Now and then there is really no other way than back; more than twice on a board, or once in a minute, it is a fault.
                    failed = failed or faults[one] > max(2, seconds / 60)
                    total[one] = total.get(one, 0) + faults[one]
                    print('     ', one, sorted(where[one].items(), key=lambda pair: -pair[1])[:4])
                page.context.close()
            print(size, 'in all:', total)
        browser.close()
    sys.exit(failed)

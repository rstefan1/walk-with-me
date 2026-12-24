"""The picture gets lighter when the game stays slow, and sharp again when it is fast: python3 tests/pace.py"""
import json
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

# The page gets its own clock, so the test decides how fast the pictures come; it runs ahead of the real one and nothing is painted.
CLOCK = """(() => {
  let clock = 1000, waiting = [];
  window.frameTime = 16;
  performance.now = () => clock;
  window.requestAnimationFrame = act => waiting.push(act);
  setInterval(() => { clock += window.frameTime; const now = waiting; waiting = []; now.forEach(act => act(clock)); }, 4);
  // This machine must not count as a weak one here, whatever it is.
  Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => window.cores || 8 });
  Object.defineProperty(navigator, 'deviceMemory', { get: () => 8 });
})()"""

RULES = """async () => {
  const { Pace } = await import('./js/core/pace.js');
  const play = (worst, parts) => {
    const pace = new Pace(worst), seen = [0];
    for (const [rate, seconds] of parts) for (let k = 0; k < rate * seconds; k++) if (pace.measure(1 / rate)) seen.push(pace.level);
    return seen.join('');
  };
  const heavy = new Pace(1);
  let changes = 0;
  for (let time = 0; time < 600;) { const step = heavy.level ? 1 / 60 : 1 / 20; time += step; changes += heavy.measure(step); }
  return { hiccup: play(1, [[60, 9], [10, 1], [60, 9]]), slow: play(1, [[24, 60]]), steady: play(1, [[30, 60]]), back: play(1, [[12, 20], [40, 90]]), changes };
}"""

NOW = """() => ({ width: document.getElementById('game').width, level: walk.pace.level, low: walk.view.low, near: walk.view.near.length, set: walk.library.set, board: walk.board.index })"""

if __name__ == '__main__':
    bad = []

    def check(name, right, seen):
        print('ok ' if right else 'BAD', name, seen)
        if not right:
            bad.append(name)

    with sync_playwright() as play:
        browser = chromium(play)
        base = serve()

        def opened(query, size=(1366, 768), touch=False, kept=None, cores=8):
            page = browser.new_context(viewport={'width': size[0], 'height': size[1]}, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1).new_page()
            page.on('pageerror', lambda error: bad.append(str(error)))
            page.add_init_script(CLOCK + ';window.cores = %d;' % cores)
            if kept:
                page.add_init_script('if (!sessionStorage.once) { sessionStorage.once = 1; localStorage.setItem("walk-with-me", %s); }' % json.dumps(json.dumps(kept)))
            page.goto(base + query)
            page.wait_for_function('window.walk && walk.mode === "title"', timeout=60000, polling=50)
            page.evaluate('walk.gfx.draw = walk.gfx.fill = walk.gfx.glow = () => {}')
            return page

        def level(page, speed, want):
            page.evaluate('time => { frameTime = time; }', speed)
            page.wait_for_function('want => walk.pace.level === want', arg=want, timeout=30000, polling=50)
            page.evaluate('frameTime = 16')
            return page.evaluate(NOW)

        # A hard moment on a laptop, with a save from an older version that says it was slow once.
        page = opened('', kept={'kind': 2, 'board': 1, 'reached': 1, 'hearts': {'0': [1, 2]}, 'notes': [], 'memories': {}, 'seen': {}, 'set': 'half', 'done': False})
        rules = page.evaluate(RULES)
        check('the rules', rules['hiccup'] == rules['steady'] == '0' and rules['slow'] == '01' and rules['back'] == '010' and rules['changes'] <= 11, rules)
        state = page.evaluate('walk.state')
        check('an old save: the way is kept, the small pictures are not', state['board'] == 1 and state['hearts'] and 'set' not in state and page.evaluate('walk.library.set') == 'full', state)
        page.click('#start')
        page.wait_for_function('walk.mode === "play"', polling=50)
        full = page.evaluate(NOW)
        light = level(page, 80, 1)
        height = page.evaluate('document.getElementById("game").height')
        check('lighter', light['width'] < full['width'] and light['low'] and not full['low'] and light['width'] * height >= 636000, [full, light, height])
        back = level(page, 25, 0)
        check('as before, at 40 pictures a second', back['width'] == full['width'] and not back['low'] and back['near'] == full['near'] > 0, back)
        # Still slow at the end of a board: the next one has smaller pictures, the one after it the full ones.
        level(page, 80, 1)
        page.evaluate('() => { walk.state.board = 2; return walk.pass(2); }')
        half = page.evaluate(NOW)
        check('the next board has small pictures', half['set'] == 'half' and half['near'] == half['near'] and half['low'], half)
        page.evaluate('walk.play()')
        level(page, 25, 0)
        page.evaluate('() => { walk.state.board = 3; return walk.pass(3); }')
        again = page.evaluate(NOW)
        check('and then the full ones', again['set'] == 'full' and not again['low'] and again['width'] == full['width'], again)
        kept = page.evaluate('() => { dispatchEvent(new Event("pagehide")); return JSON.stringify(Object.assign({}, localStorage)); }')
        check('nothing of it in the save', 'half' not in kept and '\\"set\\"' not in kept and '\\"board\\":3' in kept, kept[:300])
        page.context.close()

        # A phone may go down to 70%.
        page = opened('?board=6', (844, 390), True)
        page.evaluate('walk.play()')
        full = page.evaluate(NOW)
        light = level(page, 80, 1)
        check('a phone', abs(light['width'] / full['width'] - .7) < .01, [full['width'], light['width']])
        page.context.close()

        # What is asked for, and a weak device: as before, also after it was fast.
        page = opened('?board=6&set=half')
        check('asked for in the address', page.evaluate('walk.library.set') == 'half', page.evaluate(NOW))
        page.context.close()
        page = opened('?board=6', cores=2)
        page.evaluate('walk.play()')
        first = page.evaluate(NOW)
        level(page, 80, 1)
        back = level(page, 25, 0)
        check('a weak device stays light', first['set'] == 'half' and first['low'] and back['low'] and not back['near'] and back['width'] == first['width'], [first, back])
        browser.close()
    print('faults:', bad)
    sys.exit(bool(bad))

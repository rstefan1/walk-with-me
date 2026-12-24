"""How heavy the boards are: time for one picture, calls, textures and downloads. python3 tests/speed.py [query] ...
The browser here draws in software, so only the time of the script is measured; `slow` is the same with a processor 6 times slower."""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

MEASURE = '''() => {
  walk.hold = true;
  const { view, world, gfx, library } = walk, T = 1 / 60, ask = { way: 1, jump: false, pressed: false, act: false, acted: false, love: false };
  let calls = 0, bytes = 0;
  const draw = gfx.draw;
  let slowest = 0, sum = 0, count = 0, most = 0;
  for (let x = 400; x < world.board.right - 400; x += 450) {
    Object.assign(world.me, { x, y: world.height(x), on: 'ground', vx: 0, vy: 0 }); Object.assign(world.you, { x: x - 100, y: world.height(x - 100), on: 'ground' });
    world.trail.length = 0; world.lost = world.scene = null; world.safe = x;
    for (let k = 0; k < 12; k++) view.follow(0.2);
    const begin = performance.now();
    for (let k = 0; k < 4; k++) { world.step(T, ask); view.draw(T); }
    const time = (performance.now() - begin) / 4;
    gfx.draw = function () { calls++; return draw.apply(this, arguments); };
    calls = 0; view.draw(T); most = Math.max(most, calls);
    delete gfx.draw;
    slowest = Math.max(slowest, time); sum += time; count++;
  }
  for (const name of Object.keys(library.textures)) { const t = library.textures[name]; if (t.source) bytes += t.source.width * t.source.height * 4 / 1e6; }
  return { usual: +(sum / count).toFixed(2), slowest: +slowest.toFixed(2), calls: most, set: library.set, kind: gfx.kind, megabytes: Math.round(bytes) };
}'''

if __name__ == '__main__':
    with sync_playwright() as play:
        browser = chromium(play)
        for query in [word for word in sys.argv[1:] if '=' in word or word == 'plain'] or ['set=full', 'set=half', 'set=old']:
            for board in [int(word) for word in sys.argv[1:] if word.isdigit()] or range(0, 36, 5):
                page = browser.new_page(viewport={'width': 1366, 'height': 768})
                got = []
                page.on('response', lambda reply: got.append(int(reply.headers.get('content-length', 0))))
                page.goto(serve() + '?board=%d&%s' % (board, query))
                page.wait_for_function('window.walk', timeout=60000)
                page.evaluate('walk.play()')
                page.context.new_cdp_session(page).send('Emulation.setCPUThrottlingRate', {'rate': 6})
                print(query, board, page.evaluate(MEASURE), '%.1f MB downloaded' % (sum(got) / 1e6))
                page.close()
        browser.close()

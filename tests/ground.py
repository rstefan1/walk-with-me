"""Is the ground whole everywhere? Behind it everything is painted magenta, and no magenta may be seen through it; and no slice of it may
reach past the edge of its picture. Both ways of drawing are looked at. python3 tests/ground.py [plain|webgl] [board ...]"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

LOOK = '''async index => {
  const { build } = await import('/js/boards/index.js'), { World } = await import('/js/board/world.js'), { view, gfx } = walk, board = build(index), world = new World(board, () => {});
  const page = document.createElement('canvas'), wide = page.width = gfx.canvas.width, high = page.height = gfx.canvas.height, pen = page.getContext('2d', { willReadFrequently: true });
  const holes = [], over = {}, draw = gfx.draw;
  gfx.draw = function (texture, sx, sy, sw) {
    if (texture === view.art.floor && (sx < -0.01 || sx + sw > texture.width + 0.01)) over[Math.round(arguments[9] + 0)] = true;
    return draw.apply(this, arguments);
  };
  Object.assign(view, { world, board, light: [1, 1, 1] });
  for (let x = board.left + view.width / 2; x < board.right; x += view.width * 0.9) {
    view.x = x; view.y = world.height(x) + 60;
    view.left = Math.round((view.x - view.width / 2) * view.scale) / view.scale;
    view.top = Math.round((view.y - view.height / 2) * view.scale) / view.scale;
    gfx.begin(view.left, view.top, view.scale);
    gfx.fill(view.width + 20, view.height + 20, 1, 0, 0, 1, view.left - 10, view.top - 10, 1, 1, 0, 1);
    view.ground();
    gfx.end();
    pen.drawImage(gfx.canvas, 0, 0);
    const data = pen.getImageData(0, 0, wide, high).data;
    for (let px = 0; px < wide; px++) {
      const at = view.left + (px + 0.5) / view.scale, from = Math.ceil((world.height(at) - view.top + 26) * view.scale);
      let seen = 0;
      for (let py = Math.max(0, from); py < high; py += 3) { const k = (py * wide + px) * 4; if (data[k] > data[k + 1] + 60 && data[k + 2] > data[k + 1] + 40) seen++; }
      if (seen > 1) holes.push(Math.round(at));
    }
  }
  gfx.draw = draw;
  return [holes, Object.keys(over)];
}'''

if __name__ == '__main__':
    failed = False
    kinds = [word for word in sys.argv[1:] if not word.isdigit()] or ['webgl', 'plain']
    with sync_playwright() as play:
        browser = chromium(play)
        for kind in kinds:
            page = browser.new_page(viewport={'width': 960, 'height': 540})
            page.on('pageerror', lambda error: print('ERROR', error))
            page.goto(serve() + '?board=30&set=half' + ('&plain' if kind == 'plain' else ''))
            page.wait_for_function('window.walk', timeout=60000)
            page.evaluate('walk.hold = true')
            count = 0
            for board in [int(word) for word in sys.argv[1:] if word.isdigit()] or range(36):
                holes, over = page.evaluate(LOOK, board)
                count += 1
                if holes or over:
                    failed = True
                    print(kind, 'board', board, 'holes at', holes[:8], len(holes), 'past the edge', over[:6], len(over))
            print(kind, page.evaluate('walk.gfx.kind'), count, 'boards looked at')
            page.close()
        browser.close()
    sys.exit(failed)

"""Pictures along the way, while the robot plays the real game: python3 tests/tour.py folder board [every] [--size 1280x720] [--touch] [--query set=half]"""
import os
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import option, serve

# The clock of the page stands still; the robot moves the board on and takes a picture after each step of the route and in each scene.
RUN = '''async ([index, every]) => {
  const { drive, reached } = await import('./tests/robot.js');
  const { world, board } = walk, T = 1 / 60;
  window.tour = tour;
  function* tour() {
    for (let k = 0; k < board.route.length; k++) {
      const goal = board.route[k], step = {};
      let time = 0, since = 0, scene = null, told = 0;
      while (!reached(world, goal, step) && time < (goal.task ? 100 : 45)) {
        const had = Boolean(world.scene);
        world.step(T, drive(world, goal, step));
        if (had && !world.scene) step.boosted = true;
        time += T; since += T;
        const now = world.scene ? world.scene.kind + world.scene.at : world.gesture ? 'gesture' + Boolean(world.gesture.meet) + Boolean(world.gesture.free) : null;
        if (now !== scene) { scene = now; told = time; }
        if ((scene && time - told > 0.2 && time - told < 0.2 + T) || since > every) { since = 0; yield k + '-' + (scene || 'way'); }
      }
      yield k + '-there';
    }
  }
  window.steps = tour();
}'''

if __name__ == '__main__':
    folder, index = sys.argv[1], int(sys.argv[2])
    every = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 4
    first, last = (int(word) for word in option('--part', '0-999').split('-'))
    os.makedirs(folder, exist_ok=True)
    wide, high = map(int, option('--size', '1280x720').split('x'))
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch='--touch' in sys.argv, is_mobile='--touch' in sys.argv).new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.goto(serve() + '?board=%d&%s' % (index, option('--query', '')))
        page.wait_for_function('window.walk', timeout=60000)
        page.evaluate('walk.play(); walk.hold = true')
        page.evaluate(RUN, [index, every])
        for number in range(400):
            name = page.evaluate('steps.next().value')
            if name is None:
                break
            if number < first or number > last:
                continue
            page.evaluate('walk.fold(); walk.show()')
            page.screenshot(path=os.path.join(folder, '%03d-%s.jpg' % (number, name)), type='jpeg', quality=80)
        browser.close()
        print(number, 'pictures')

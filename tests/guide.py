"""Does the arrow always know the next place? Every mission is gone through goal by goal, with empty and with full hands, and each
step has to have its place. python3 tests/guide.py [board ...]"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

LOOK = '''async index => {
  const { build } = await import('/js/boards/index.js'), { World } = await import('/js/board/world.js'), { aim } = await import('/js/board/aim.js');
  const board = build(index), world = new World(board, () => {}), out = [];
  if (!board.mission) return out;
  world.mission.state = 'work';
  const note = what => { const next = aim(world); out.push([what, next && Math.round(next.x)]); return next; };
  for (let k = 0; k < 40 && world.goal(); k++) {
    const goal = world.goal(), target = world.targets.find(one => one.flag === goal.flag);
    if (target) for (const item of world.items.filter(one => target.takes.indexOf(one.kind) >= 0)) {
      note(goal.flag);
      world.carry = item;
      const back = note(goal.flag + ', hands full');
      if (!back || back.x !== target.x) out.push(['the way back', null]);
      world.carry = null;
      item.used = true;
      target.got++;
    } else note(goal.flag);
    world.solve(goal);
  }
  return out;
}'''

if __name__ == '__main__':
    boards, bad = [int(one) for one in sys.argv[1:]] or range(36), []
    with sync_playwright() as play:
        page = chromium(play).new_page()
        page.goto(serve() + 'tests/robot.html')
        page.wait_for_function('window.robot')
        for index in boards:
            steps = page.evaluate(LOOK, index)
            wrong = [step for step in steps if step[1] is None]
            bad += [(index, step) for step in wrong]
            print('BAD' if wrong else 'ok ', index, ' | '.join('%s @%s' % tuple(step) for step in steps) or 'no mission')
    print('steps without a place:', bad)
    sys.exit(bool(bad))

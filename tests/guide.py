"""Does the arrow always know the next place? Every mission is gone through goal by goal, with empty and with full hands, and each
step has to have its place. And does an arrow hang over every wheel, sled and last place, before it and after it, without leading back?
python3 tests/guide.py [board ...]"""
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

SIGNS = '''async index => {
  const { build } = await import('/js/boards/index.js'), { World } = await import('/js/board/world.js'), { aim, sign } = await import('/js/board/aim.js');
  const board = build(index), out = [], things = board.levers.filter(one => !board.goals.some(goal => goal.flag === one.flag)).map(one => [one.kind, one]).concat(board.seats.map(one => ['seat', one]), board.ride ? [['ride', { x: board.ride.x0 }]] : []);
  for (const [what, thing] of things) {
    const world = new World(board, () => {}), { me } = world, bad = [];
    if (thing.needs) world.flags[thing.needs] = 1;
    const look = dx => { me.x = thing.x + dx; me.y = world.height(me.x); return sign(world, me.x - 500, me.x + 500); };
    for (const dx of [-400, 400]) { const hangs = look(dx); if (!hangs || hangs[0] !== thing.x) bad.push('no arrow from ' + dx); }
    if (look(0) !== false) bad.push('an arrow beside it');
    const back = look(900);
    if (back && back[0] === thing.x) bad.push('an arrow out of sight');
    world.trying = 9;
    const next = aim(world);
    if (next && next.x === thing.x) bad.push('leads back');
    if (thing.flag) world.flags[thing.flag] = 1; else world.sled.over = true;
    const done = look(-400);
    if (done && done[0] === thing.x) bad.push('an arrow after it is done');
    out.push([what, Math.round(thing.x), bad]);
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
            for what, x, faults in page.evaluate(SIGNS, index):
                bad += [(index, what, x, fault) for fault in faults]
                print('    BAD' if faults else '    ok ', what, '@%d' % x, ', '.join(faults))
    print('steps without a place, and arrows that are wrong:', bad)
    sys.exit(bool(bad))

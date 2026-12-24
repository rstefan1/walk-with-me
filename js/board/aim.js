// Where to now? While a mission goes on there is always one next place to go to: the thing that is still missing, or, with
// hands full, the place where it belongs. Who pushes on for a while and gets no farther is shown what opens the way.
const at = (thing, high) => ({ x: thing.x, y: thing.y, high });

/** What unties or turns something: a wheel, a bell, a lantern, or a gesture of the two. */
const opener = (world, flag) => world.levers.concat(world.knots).find(one => one.flag === flag);

function wanted(world, goal) {
  const task = world.tasks.find(one => one.flag === goal.flag);
  if (task) return task.aim();
  const target = world.targets.find(one => one.flag === goal.flag), { carry, me } = world;
  if (target) {
    const fits = item => target.takes.indexOf(item.kind) >= 0;
    if (carry && fits(carry)) return at(target, 330);
    const item = world.items.filter(one => !one.used && one !== carry && fits(one) && world.has(one)).sort((a, b) => Math.abs(a.x - me.x) - Math.abs(b.x - me.x))[0];
    if (item) return at(item, 150);
  }
  return at(opener(world, goal.flag) || goal, 330);
}

/** {x, y, high}: the next place, and how high its arrow hangs. Null when there is nothing to show. */
export function aim(world) {
  if (world.sled && world.sled.rides) return null;
  const goal = world.goal();
  if (goal) return wanted(world, goal);
  if (world.trying < 5) return null;
  const { me, flags } = world, thing = world.levers.concat(world.knots).filter(one => !flags[one.flag] && world.has(one) && Math.abs(one.x - me.x) < 1100).sort((a, b) => Math.abs(a.x - me.x) - Math.abs(b.x - me.x))[0];
  // What is worked by hand has a sign of its own.
  return thing && world.levers.indexOf(thing) < 0 ? at(thing, 330) : null;
}

/** What nobody should run past, since it does not look like something to stop at: the wheels of bridges and gates, lanterns by the road,
 *  the sled and the umbrella, and the place where the chapter ends. `reach` is how near the action button knows it. */
export function signs(world) {
  const { flags, sled, board } = world, sign = (thing, reach) => ({ x: thing.x, y: thing.y === undefined ? world.height(thing.x) : thing.y, high: 330, reach });
  const list = world.levers.filter(one => !flags[one.flag] && world.has(one) && !board.goals.some(goal => goal.flag === one.flag)).map(one => sign(one, 80));
  if (sled && !sled.over) list.push(sign(sled, 170));
  return list.concat(board.seats.filter(one => !flags[one.flag] && world.has(one)).map(one => sign(one, 130)));
}

/** The arrow over the nearest of them between x0 and x1. It hangs there and leads nobody back: who has run past has to look for it.
 *  Null when there is none; false where the button already says what to do. */
export function sign(world, x0, x1) {
  const { me } = world, far = one => Math.abs(one.x - me.x), near = signs(world).filter(one => one.x > x0 && one.x < x1).sort((a, b) => far(a) - far(b))[0];
  if (!near) return null;
  return !world.scene && !world.gesture && far(near) > near.reach && [near.x, near.y - near.high - 18];
}

/** Where the arrow over the next place hangs, or null: beside it no arrow is needed. */
export function arrow(world, next) {
  if (!next || world.scene || world.gesture || Math.abs(next.x - world.me.x) <= 130) return null;
  return [next.x, (next.y === undefined ? world.height(next.x) : next.y) - next.high - 18];
}

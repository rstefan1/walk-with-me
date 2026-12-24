// A robot that plays the boards without pictures, much faster than a person, by the route that the builder leaves behind.
// It finds what cannot be reached, watches that the other one always comes along, and measures how long the way is.
import { World } from '../js/board/world.js';
import { build, BOARDS } from '../js/boards/index.js';
import { sheets, files } from '../js/board/art.js';
import { SHEETS } from '../assets/places.js';

const T = 1 / 60;

/** How each of the missions of tasks.js is played. `go(x, act)` walks to x and does something there. */
const TASKS = {
  herd(task, world, go, ask) {
    const one = task.sheep.find(sheep => sheep.sleeps), free = task.sheep.filter(sheep => !sheep.home), last = Math.max(...free.map(sheep => sheep.x));
    if (one) return go(one.x, 'press');
    if (task.turned || world.me.x > Math.min(last + 90, task.x1 - 10)) { task.turned = world.me.x > last - 60; ask.way = -1; } else ask.way = 1;
    if (!task.turned) ask.way = 1;
  },
  sluice(task, world, go, ask) { if (Math.abs(world.me.x - task.x) > 40) return go(task.x); ask.act = !task.sack.falls && task.sack.d + task.sack.v / 1.9 < 312 && !(task.sack.d > 262 && task.sack.v < 60); },
  rain(task, world, go, ask) { const x = world.me.x, dry = task.clock < 1.1; if (!task.roof(x) || x < task.huts[0]) ask.way = 1; else if (dry && !task.gusts()) ask.way = 1; else { const hut = task.huts.find(one => Math.abs(one - x) < 165); go(hut); } },
  cake(task, world, go, ask) { if (world.carry !== task.item) return go(task.x, 'press'); if (task.sway > 0.72) task.stops = true; if (task.sway < 0.1) task.stops = false; if (!task.stops) go(task.x1, 'press'); },
  dance(task, world, go, ask) {
    if (!task.on) return go(task.x, 'press');
    const note = task.notes.find(one => !one.hit && Math.abs(one.at - task.clock) < 0.05);
    if (note && note.way) ask.way = note.way; else if (note) ask.pressed = ask.jump = true;
  },
  catch(task, world, go, ask) { if (!task.up()) return go(task.x - 240, 'hop'); if (task.flying) go(task.flying.to); },
  race(task, world, go, ask) { if (!task.boat.gone) return go(task.x, 'press'); const gate = task.gates.find(one => !one.open); if (gate) go(gate.crank, 'hold'); },
  hide(task, world, go, ask) { if (!task.seeks) return task.round ? go(world.me.x, 'press') : go(task.x, 'press'); go(task.places[task.hidden()[0].away].x, 'press'); },
};

function plays(world, task, memory, ask) {
  const b = world.me, go = (x, act) => {
    const far = x - b.x, way = Math.sign(far), stone = world.blocks.some(one => world.solid(one) && Math.abs(one.x + -way * one.half - b.x) < 130 && (one.x - b.x) * way > 0 && b.y > one.top + 20);
    if (Math.abs(far) > 24) ask.way = way;
    if (b.on && ((stone && ask.way) || (act === 'hop' && Math.abs(far) < 260))) { ask.pressed = ask.jump = true; } else if (!b.on) ask.jump = b.vy < 0;
    if (Math.abs(far) > 60 || !b.on) return;
    if (act === 'hold') ask.act = true;
    if (act === 'press') { const chance = world.chance(); if (chance && chance.what === 'task') { ask.acted = ask.act = !memory.pressed; memory.pressed = !memory.pressed; } }
  };
  TASKS[task.kind](task, world, go, ask);
  return ask;
}

export function drive(world, goal, memory) {
  const b = world.me, ask = { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };
  const task = goal.task && world.tasks.find(one => one.flag === goal.task);
  if (world.lost || (world.scene && world.scene.kind !== 'hora')) return ask;
  if (task) return plays(world, task, memory, ask);
  const up = way => { if (!memory.held) ask.pressed = true; ask.jump = memory.held = true; ask.way = way; };
  if (world.sled && world.sled.rides) {
    const near = world.bumps.some(heap => !heap.hit && heap.x > world.sled.x && heap.x - world.sled.x < world.sled.vx * 0.36);
    if (world.board.ride.kind === 'umbrella') { const heart = world.hearts.find(one => !one.taken && one.x > world.sled.x + 60); ask.jump = world.sled.y + (world.sled.vy || 0) * 0.35 > (heart ? heart.y + 150 : world.sled.y); return ask; }
    if (near && !world.sled.air) up(0); else memory.held = false;
    return ask;
  }
  const y = goal.y === undefined ? world.height(goal.x) : goal.y, dx = goal.x - b.x, way = Math.sign(dx), high = b.y - y;
  const here = Math.abs(dx) < 26 && b.on && Math.abs(high) < 50;
  if (goal.hug || goal.hold) { if (Math.abs(dx) < 40 && b.on && Math.abs(high) < 60 || memory.works) { memory.works = true; if (goal.hug) ask.love = true; else ask.act = true; return ask; } }
  if (goal.hands && b.on) { const span = world.spots.find(one => one.kind === 'span' && Math.abs(b.x - one.x) < one.half + 150); ask.love = Boolean(span); if (span && !world.stroll && !world.close(170)) return ask; }
  if (goal.push) { ask.way = 1; return ask; }
  const chance = world.chance();
  if (chance && here && ((goal.act && chance.what === goal.act) || (goal.take && chance.what === 'take') || (goal.give && chance.what === 'put'))) { ask.acted = ask.act = !memory.pressed; memory.pressed = !memory.pressed; return ask; }
  if (b.on) {
    if (here) { memory.held = false; return ask; }
    ask.way = Math.abs(dx) > 14 ? way : 0;
    const spot = b.on !== 'ground' && !world.flat(b.on) ? b.on : null, edge = spot && Math.abs(b.x + way * 34 - spot.x) > spot.half;
    const pit = world.board.waters.some(one => (way > 0 ? b.x < one.x0 && b.x + 62 > one.x0 : b.x > one.x1 && b.x - 62 < one.x1)) && !world.over(b.x + way * 60);
    const step = high > 40 && Math.abs(dx) < 265;
    const stone = b.on === 'ground' && world.blocks.some(one => one.high < 200 && !one.push && world.solid(one) && (one.x - b.x) * way > 0 && Math.abs(one.x - b.x) - one.half < 130 && Math.abs(dx) > Math.abs(one.x - b.x));
    if (stone || (pit && !spot) || (step && goal.hop) || (edge && high > -30 && Math.abs(dx) > 40)) up(way); else memory.held = false;
    return ask;
  }
  const floats = goal.y !== undefined && goal.hop, slack = floats ? 40 : 14;
  if (Math.abs(dx - b.vx * 0.10) > slack) ask.way = Math.sign(dx - b.vx * 0.10);
  ask.jump = memory.held = b.vy < 0;
  return ask;
}

export function reached(world, goal, memory) {
  const b = world.me, flag = goal.hug || goal.hold || goal.until || goal.push || goal.task;
  if (goal.act === 'ride') return world.sled.rides;
  if (goal.act === 'boost') return memory.boosted && !world.scene;
  if (goal.act === 'sit') return Boolean(world.scene && world.scene.kind === 'sit' && world.scene.at > 0);
  if (goal.take) return Boolean(world.carry && world.carry.kind === goal.take);
  if (goal.give) return !world.carry && world.targets.some(one => one.got >= goal.give);
  if (goal.wait) return world.finds.some(find => find.got && find.told !== false && Math.abs(find.x - goal.x) < 200 && !world.scene);
  if (flag) return Boolean(world.flags[flag]) && !world.scene && !world.gesture && !(world.sled && world.sled.rides);
  const y = goal.y === undefined ? world.height(b.x) : goal.y;
  return Boolean(b.on) && Math.abs(b.x - goal.x) < 34 && Math.abs(b.y - y) < 60;
}

const REST = { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };

/** `pause`: how long it stands still at every place, as somebody who looks around. */
export function play(index, pause = 0) {
  const board = build(index), count = {}, bad = [], memory = { far: 0, alone: 0 };
  let step = null;
  const world = new World(board, what => { count[what] = (count[what] || 0) + 1; if (what === 'boost' && step) step.boosted = true; if (what === 'helped') bad.push('it had to be helped at ' + Math.round(world.me.x)); });
  let total = 0, worst = 0, spell = 0;
  const hidden = { time: 0, longest: 0, where: [] };
  // One of them right behind the other: only while they do not hold each other or work together.
  const watch = () => {
    const { me, you } = world, covered = !world.scene && !world.gesture && !world.stroll && !world.lost && !world.held && !(world.sled && world.sled.rides) && Math.abs(me.x - you.x) < 62 && Math.abs(me.y - you.y) < 200;
    if (covered) { spell += T; hidden.time += T; if (spell > hidden.longest) hidden.longest = spell; if (spell > 0.4 && spell - T <= 0.4) hidden.where.push(Math.round(me.x)); } else spell = 0;
  };
  for (let k = 0; k < board.route.length; k++) {
    const goal = board.route[k], fell = count.splash || 0;
    let time = 0;
    step = {};
    while (!reached(world, goal, step) && time < (goal.task ? 100 : 45)) {
      world.step(T, drive(world, goal, step));
      watch();
      time += T;
      const { me, you } = world, apart = Math.hypot(me.x - you.x, me.y - you.y);
      if (Number.isNaN(you.x + you.y + me.x + me.y)) { bad.push('lost in numbers at step ' + k); return { id: board.id, bad }; }
      if (!world.waits && !world.held && !world.scene) worst = Math.max(worst, apart);
      memory.alone = apart > 700 && !world.waits && !world.held ? memory.alone + T : 0;
      if (memory.alone > 3) { bad.push('the other one stays behind at ' + Math.round(you.x) + ', ' + Math.round(you.y) + ' while the first is at ' + Math.round(me.x) + ', ' + Math.round(me.y)); memory.alone = -99; }
      for (const kid of world.kids ? world.kids.list.filter(one => one.away === undefined) : []) {
        const gone = Math.hypot(kid.x - me.x, kid.y - me.y), wet = kid.on === 'ground' && board.waters.some(one => kid.x > one.x0 + 30 && kid.x < one.x1 - 30) && !world.over(kid.x);
        memory.kids = Math.max(memory.kids || 0, gone);
        if (wet && !world.lost) memory.wet = (memory.wet || 0) + 1;
        if (Number.isNaN(kid.x + kid.y)) { bad.push('a child lost in numbers at step ' + k); return { id: board.id, bad }; }
      }
      if (you.on === 'ground' && Math.abs(you.y - world.height(you.x)) > 3 && !world.scene && !(world.sled && world.sled.rides)) memory.sunk = (memory.sunk || 0) + 1;
    }
    total += time;
    for (let t = 0; t < pause && !world.scene; t += T) { world.step(T, REST); watch(); }
    if ((count.splash || 0) > fell) bad.push('fell at step ' + k + ', x ' + Math.round(goal.x));
    if (time >= (goal.task ? 100 : 45)) {
      const b = world.me;
      bad.push('step ' + k + ' of ' + board.route.length + ' not reached: ' + JSON.stringify(goal) + '; at ' + Math.round(b.x) + ', ' + Math.round(b.y) + ' on ' + (b.on ? b.on.kind || b.on : 'air') + ' carry ' + (world.carry ? world.carry.kind : '-') + ', the other at ' + Math.round(world.you.x) + ', ' + Math.round(world.you.y) + (world.scene ? ' scene ' + world.scene.kind : '') + (world.gesture ? ' gesture ' + JSON.stringify(world.gesture) : '') + ' flags ' + Object.keys(world.flags).join());
      for (const flag of [goal.hug, goal.hold, goal.until, goal.push, goal.task]) if (flag) world.set(flag);
      Object.assign(world.me, { x: goal.x, y: world.height(goal.x), on: 'ground', vx: 0, vy: 0 });
      Object.assign(world.you, { x: goal.x - 90, y: world.height(goal.x - 90), on: 'ground' });
      world.scene = world.gesture = null;
      world.trail.length = 0;
      if (bad.length > 6) break;
    }
  }
  for (const one of world.tasks) if (count.soaked || count.slip || one.missed || one.misses) memory.tries = [count.soaked || 0, count.slip || 0, one.missed || 0, one.misses || 0].join('/');
  if (memory.wet) bad.push('a child walked in the water ' + memory.wet + ' times');
  if (memory.kids > 900) bad.push('a child was ' + Math.round(memory.kids) + ' away');
  if (memory.sunk) bad.push('the other one was not on the ground ' + memory.sunk + ' times');
  if (board.mission && !world.flags[board.mission.id]) bad.push('mission not done');
  return { id: board.id, seconds: Math.round(total), long: Math.round(board.right), hearts: world.count + ' of ' + world.hearts.length, apart: Math.round(worst), kids: Math.round(memory.kids || 0), tries: memory.tries || '-', hugs: count.gesture || 0, boosts: count.boost || 0, bumps: count.bump || 0, hidden: hidden.time.toFixed(1) + ' s, longest ' + hidden.longest.toFixed(1) + ' at ' + hidden.where.slice(0, 12).join(), bad };
}

/** Pictures that a board asks for and that are nowhere. */
export function missing(index) {
  const board = build(index), have = {}, asked = [];
  for (const sheet of sheets(board)) for (const name of Object.keys(SHEETS[sheet] || {})) have[name] = true;
  for (const one of board.scenery) asked.push(one.name);
  for (const one of board.spots.concat(board.blocks, board.people, board.items)) asked.push(one.dances ? one.kind + '0' : one.kind, one.after);
  for (const one of board.targets) for (const [kind] of one.shows || []) asked.push(kind);
  // What the missions show.
  for (const one of board.tasks) asked.push(one.picture, ...({ sluice: ['post', 'wheel', 'leg'], cake: ['cake', 'bench', 'table'], catch: ['board'], race: ['boat', 'post', 'wheel', 'bush1'], hide: one.kinds, dance: ['dance1'], rain: ['shelter', 'rainbow'] }[one.kind] || []));
  // The pictures of the two: every gesture, the seat at the end and the walk.
  const pair = name => asked.push(name === 'dance' || name === 'swing' ? name + '1' : name);
  for (const one of board.knots) if (one.gesture !== 'wave') pair(one.gesture);
  for (const one of board.seats) if (!board.apart) pair(one.pair || 'sitting');
  for (const one of board.finds) if (one.pair) pair(one.pair);
  if (!board.apart) pair(board.shows || 'hands');
  if (board.holds) asked.push(['stroll7', 'three7', 'four7'][board.kids.length]);
  for (const kid of board.kids) asked.push(kid + '-walk7', kid + '-jump', kid + '-wave');
  return asked.filter((name, k) => name && ['mist', 'whirl', 'span', 'stars'].indexOf(name) < 0 && !have[name] && asked.indexOf(name) === k);
}

window.robot = { play, missing, files: index => files(build(index)), count: BOARDS.length };

/** Walks into every hollow without jumping, from both sides: it must always end with both of them on safe ground. */
window.robot.pits = index => {
  const board = build(index), bad = [];
  for (const one of board.waters.filter(pit => !board.spots.some(spot => spot.kind === 'span' && Math.abs(spot.x - (pit.x0 + pit.x1) / 2) < 9))) for (const way of [1, -1]) {
    let lost = 0;
    const world = new World(board, what => { if (what === 'splash') lost++; }), x = way > 0 ? one.x0 - 200 : one.x1 + 200;
    for (const block of world.blocks) if (block.opens) world.set(block.opens);
    Object.assign(world.me, { x, y: world.height(x) });
    Object.assign(world.you, { x: x - 60 * way, y: world.height(x - 60 * way) });
    world.safe = x;
    for (let k = 0; k < 240 && !lost; k++) world.step(T, { way, jump: false, pressed: false, act: false, acted: false, love: false });
    for (let k = 0; k < 90; k++) world.step(T, { way: 0, jump: false, pressed: false, act: false, acted: false, love: false });
    if (!lost || world.me.on !== 'ground' || world.you.on !== 'ground') bad.push('hollow at ' + Math.round(one.x0) + ' from ' + way + ': lost ' + lost + ', at ' + Math.round(world.me.x) + ', ' + Math.round(world.me.y) + ' ' + (world.me.on && (world.me.on.kind || world.me.on)));
  }
  return bad;
};

/** Houses, carts and other big things that stand over water or over a gap. */
window.robot.drowned = index => {
  const board = build(index), places = {}, found = [];
  for (const sheet of sheets(board)) Object.assign(places, SHEETS[sheet]);
  for (const thing of board.scenery) {
    const place = places[thing.name], size = place && place[6] * (thing.scale || 1);
    if (!place || thing.y !== undefined || place[2] * size < 200) continue;
    // A tree may hold its branches over the water, but not its trunk.
    const tree = /tree|blossom|birch|fir|lilac/.test(thing.name), x0 = tree ? thing.x - 70 : thing.x - place[4] * size, x1 = tree ? thing.x + 70 : x0 + place[2] * size;
    for (const water of board.waters) { const over = Math.min(x1, water.x1) - Math.max(x0, water.x0); if (over > 60) found.push('over water: ' + thing.name + ' at ' + Math.round(thing.x) + ' by ' + Math.round(over)); }
  }
  return found;
};

/** The missions of tasks.js with somebody who does nothing from the second `idle` on, or who half of the time presses anything: they must end all the same,
 *  and the way must go on after them. */
window.robot.stumble = (index, idle, seed = 1) => {
  const board = build(index), count = {}, bad = [];
  const world = new World(board, what => { count[what] = (count[what] || 0) + 1; });
  let next = seed * 7919, spent = 0;
  const any = () => (next = (next * 16807) % 2147483647) / 2147483647, wild = { until: 0, ask: REST };
  for (const goal of board.route) {
    const memory = {};
    let time = 0;
    if (goal.task && world.tasks[0].kind === 'herd') world.mission.state = 'work';
    while (!reached(world, goal, memory) && time < (goal.task ? 260 : 45)) {
      let ask = drive(world, goal, memory);
      if (goal.task && idle !== null && time >= idle && world.mission.state === 'work') ask = Object.assign({}, REST);
      else if (goal.task && idle === null && !world.lost) {
        if (time > wild.until) { wild.on = any() < 0.5; wild.until = time + 0.4 + any() * 0.9; wild.ask = { way: Math.floor(any() * 3) - 1, jump: any() < 0.4, act: any() < 0.4, love: any() < 0.3 }; wild.fresh = true; }
        if (wild.on) { ask = Object.assign({ pressed: wild.fresh && wild.ask.jump, acted: wild.fresh && wild.ask.act }, wild.ask); memory.pressed = false; }
        wild.fresh = false;
      }
      world.step(T, ask);
      time += T;
      if (Number.isNaN(world.me.x + world.you.x + world.me.y + world.you.y)) { bad.push('lost in numbers'); return { id: board.id, bad }; }
    }
    if (goal.task) spent = Math.round(time);
    if (time >= (goal.task ? 260 : 45)) {
      bad.push((goal.task ? 'the mission does not end' : 'the way does not go on: ' + JSON.stringify(goal)) + ', at ' + Math.round(world.me.x) + ', ' + Math.round(world.me.y) + ', the other at ' + Math.round(world.you.x) + ', ' + Math.round(world.you.y) + (world.scene ? ', scene ' + world.scene.kind : '') + (world.held ? ', held' : ''));
      break;
    }
  }
  if (world.held || world.busy) bad.push('a task has not let go');
  if (world.kids && world.kids.list.some(kid => kid.away !== undefined)) bad.push('a child is still hidden');
  return { id: board.id, spent, helped: count.helped || 0, hints: count.hint || 0, soaked: count.soaked || 0, slips: count.slip || 0, bad };
};

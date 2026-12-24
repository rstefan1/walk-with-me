// Puts a board together from left to right: every piece moves the pen farther and leaves behind ground, things to stand
// on, hearts, and `route`: the way through it, for the robot that tests the boards and for who gets stuck.
//
// Sizes that matter: they are about 300 units tall, jump 220 high and 330 far.
import { random } from '../core/random.js';

const COLORS = ['red', 'plum', 'gold'];

export class Builder {
  constructor(season, seed) {
    this.season = season;
    this.kinds = { winter: ['floe', 'woodpile', 'snowball', 'drift'], spring: ['raft', 'boulder'], summer: ['raft', 'hay'], autumn: ['raft', 'boulder', 'pumpkin', 'hay'] }[season];
    this.next = random(seed);
    this.x = 700;
    this.y = 0;
    this.tone = seed % 3;
    Object.assign(this, { spots: [], blocks: [], waters: [], items: [], targets: [], levers: [], knots: [], finds: [], bumps: [], seats: [], zones: [], tasks: [], people: [], hearts: [], scenery: [], goals: [], over: [], route: [],
      talks: [], tips: [], storms: [], camera: [[0, 1080]], skies: [], light: [], forest: [], bare: [[-700, 500]], clear: [], mission: null, ride: null, apart: null, high: null, start: 260 });
    this.ground = [[-1600, -60], [-500, -10], [0, 0], [700, 0]];
  }

  /** The ground goes on by `dx`, up (minus) or down by `dy`. */
  to(dx, dy = 0) {
    this.x += dx;
    this.y += dy;
    this.ground.push([this.x, this.y]);
    return this;
  }

  /** The pen stands here: a point of the ground, so that what comes next is level. */
  pin() {
    if (this.ground[this.ground.length - 1][0] < this.x) this.ground.push([this.x, this.y]);
    return this;
  }

  go(x, more) { this.route.push(Object.assign({ x }, more)); return this; }
  put(name, dx, more) { this.scenery.push(Object.assign({ name, x: this.x + dx }, more)); return this; }
  passed() { this.over.push(this.x); return this.go(this.x); }
  gather(dx, high, count, wide, rise = 0, level) { this.hearts.push([this.x + dx, high, count, wide, rise, COLORS[this.tone++ % 3], level]); return this; }

  /** What they tell each other when they come by: [who, words], ... */
  say(dx, ...lines) { this.talks.push({ x: this.x + dx, lines }); return this; }
  /** How something is done, shown between two places until it was read. */
  tip(dx0, dx1, text, more) { this.tips.push(Object.assign({ x0: this.x + dx0, x1: this.x + dx1, text }, more)); return this; }

  // ---- pieces of road -----------------------------------------------------------------------

  walk(long = 900) {
    const up = this.y < -140 ? 55 : this.y > 60 ? -80 : -25 - this.next() * 50, half = long / 2;
    this.gather(half * 0.7, 110, 3, 220).to(half, up).gather(half * 0.7, this.next() < 0.5 ? 250 : 110, 3, 220, 20).to(half, -up * 0.6);
    return this.passed();
  }

  /** A hollow with steep sides and a round bottom. */
  basin(wide, deep) { return this.to(26, deep * 0.6).to(34, deep * 0.4).to(wide - 120, 0).to(34, -deep * 0.4).to(26, -deep * 0.6); }

  /** The road ends here, at water: a row of hearts that follows the road and reaches past its edge is drawn in, so that all of them hang over the road. */
  shore() {
    const end = this.pin().x - 80;
    for (const row of this.hearts) {
      const [x, , , wide, , , level] = row, from = x - wide / 2;
      if (level === undefined && from < end && x + wide / 2 > end) { row[0] = (from + end) / 2; row[3] = end - from; }
    }
    return this;
  }

  /** Deep, soft snow between two edges; a brook where there is no snow. */
  gap(wide = 230) {
    const x0 = this.shore().x, y = this.y, snow = this.season === 'winter';
    this.waters.push({ x0: x0 + 24, x1: x0 + wide - 24, y: y + 62, snow });
    this.gather(wide / 2, 260, 3, 190, 30, y);
    this.basin(wide, snow ? 170 : 320);
    this.bare.push([x0 - 60, x0 + wide + 60]);
    this.clear.push([x0 - 120, x0 + wide + 120]);
    this.go(x0 + wide + 80, { hop: true });
    return this.to(200, 0).passed();
  }

  /** Boards that go up as steps; gives the x of the highest one. */
  ledges(count = 2, dx = 330) {
    const x = this.pin().x, y = this.y;
    for (let k = 0; k < count; k++) {
      this.spots.push({ kind: 'ledge', x: x + dx + k * 300, y: y - 165 * (k + 1), half: 128 });
      this.gather(dx + k * 300, 165 * (k + 1) + 120, 2, 110, 0, y);
      this.go(x + dx + k * 300, { y: y - 165 * (k + 1), hop: true });
    }
    this.high = { x: x + dx + (count - 1) * 300, y: y - 165 * count };
    return this;
  }

  /** Water crossed from floe to floe. */
  floes(count = 3) {
    const wide = 190 + count * 265, x0 = this.shore().x, y = this.y;
    this.waters.push({ x0: x0 + 16, x1: x0 + wide - 16, y: y + 58 });
    for (let k = 0; k < count; k++) {
      this.spots.push({ kind: this.kinds[0], x: x0 + 225 + k * 265, y: y + 30, half: 104, floats: true, scale: 1 });
      this.gather(225 + k * 265, 150, 2, 90, 0, y).go(x0 + 225 + k * 265, { y: y + 30, hop: true });
    }
    this.go(x0 + wide + 80, { y, hop: true });
    this.basin(wide, 320);
    this.bare.push([x0 - 60, x0 + wide + 60]);
    this.clear.push([x0 - 120, x0 + wide + 120]);
    return this.to(200, 0).passed();
  }

  /** A pile of wood too high for one alone. */
  pile() {
    const x = this.pin().x + 420;
    this.blocks.push({ kind: this.kinds[1], x, half: 126, high: 330, boost: true });
    this.gather(420, 470, 3, 170, 30, this.y).gather(800, 200, 3, 200, 40);
    this.go(x - 175, { act: 'boost' }).go(x, { y: this.y - 330 });
    return this.to(1000, 0).passed();
  }

  /** A great snowball, pushed uphill by both; then it rolls down and breaks the drift that closes the way. */
  ball() {
    const x = this.pin().x + 330, high = 200;
    this.to(480, 0).to(560, -90).to(120, -6);
    this.blocks.push({ kind: this.kinds[2], x, half: 96, high, push: true, mark: this.x - 20, crash: this.x + 900, sets: 'drift' + x });
    this.go(this.x - 60, { push: 'drift' + x });
    this.to(560, 230).to(200, 0);
    this.blocks.push({ kind: this.kinds[3], x: this.x + 170, half: 150, high: 430, opens: 'drift' + x });
    this.clear.push([x - 200, this.x + 400]);
    this.bare.push([x - 200, this.x + 400]);
    return this.to(520, 0).passed();
  }

  /** A brook under a bridge that stays up unless somebody holds the crank. */
  draw() {
    const x0 = this.pin().x + 260, wide = 540, y = this.y, flag = 'bridge' + x0;
    this.levers.push({ kind: 'wheel', x: x0 - 150, flag, time: 1.3, crew: true, x2: x0 + wide + 110, over: [x0, x0 + wide], ask: 'ține apăsat' });
    this.spots.push({ kind: 'bridge', x: x0 + wide / 2, y, half: wide / 2 + 8, needs: flag });
    this.waters.push({ x0: x0 + 16, x1: x0 + wide - 16, y: y + 84 });
    this.gather(260 + wide / 2, 130, 4, 330, 0, y);
    this.x = x0;
    this.pin().basin(wide, 320);
    this.bare.push([x0 - 260, x0 + wide + 160]);
    this.clear.push([x0 - 260, x0 + wide + 160]);
    this.go(x0 - 150, { hold: flag }).go(x0 + wide + 100, { until: flag });
    return this.to(300, 0).passed();
  }

  /** Ice over the way: only the warmth of the two of them melts it. */
  ice(flag, more) {
    const x = this.pin().x + 420;
    this.blocks.push(Object.assign({ kind: 'ice', x, half: 105, high: 450, opens: flag }, more));
    this.knots.push({ x: x - 170, gesture: 'hug', flag, time: 2.4, tip: 'hug' });
    this.bare.push([x - 420, x + 300]);
    this.go(x - 230, { hug: flag });
    return this.to(800, 0).passed();
  }

  // ---- only the two of them together ----------------------------------------------------------

  /** A gate that opens when something is done. */
  shut(flag) {
    this.blocks.push({ kind: 'gate', after: 'gate-open', x: this.pin().x + 160, half: 60, high: 470, opens: flag });
    return this.go(this.x + 20, { until: flag }).to(420, 0).passed();
  }

  /** A lantern by the road, lit with the action held. The first of a group closes nothing: `quest` waits for all of them. */
  lamp(dx, group, ask, text, y) {
    const flag = group + this.levers.length;
    this.levers.push({ kind: 'lantern', group, x: this.x + dx, y, flag, time: 0.6, ask: 'ține: ' + ask });
    this.goals.push({ flag, x: this.x + dx, y, text });
    return this.go(this.x + dx - 30, { y, hop: y !== undefined, hold: flag });
  }

  /** Something that has to be rocked for a while. */
  rock(kind, dx, flag, ask, text) {
    this.levers.push({ kind, x: this.x + dx, flag, time: 2, ask: 'ține: ' + ask });
    this.goals.push({ flag, x: this.x + dx, text });
    this.bare.push([this.x + dx - 320, this.x + dx + 320]);
    return this.go(this.x + dx - 40, { hold: flag }).to(dx + 460, 0).passed();
  }

  /** A lantern that only a gesture can light. */
  glow(dx, gesture, flag, ask, text) {
    const x = this.x + dx;
    this.knots.push({ x, gesture, flag, time: 1.5, ask: 'ține: ' + ask });
    this.goals.push({ flag, x, text });
    this.scenery.push({ name: 'lantern-dark', x: x + 130, gone: flag }, { name: 'lantern', x: x + 130, needs: flag, shines: true, glows: [[18, -164, 460, 0.75]] });
    return this.go(x - 60, { hug: flag }).to(dx + 330, 0).passed();
  }

  /** Two boards up to the hidden letter of the chapter, and down again. */
  letter(id, text) {
    this.ledges(2);
    this.finds.push({ kind: 'note', id, x: this.high.x, y: this.high.y, text });
    return this.go(this.high.x, { y: this.high.y, wait: 'note' }).to(1050, 0).passed();
  }

  /** The picture of the board, on the way. */
  photo(dx, id, text, more) {
    this.memory(dx, id, text, more);
    return this.go(this.x + dx, { wait: 'memory' }).to(dx + 200, 0).passed();
  }

  /** Something in the way that opens for one gesture; the tip of that gesture says what it does. */
  charm(kind, gesture, flag, more) {
    const x = this.pin().x + 420;
    this.blocks.push(Object.assign({ kind, x, half: 105, high: 450, opens: flag }, more));
    this.knots.push({ x: x - 170, gesture, flag, time: 2.2, tip: gesture, needs: more && more.asks });
    this.bare.push([x - 420, x + 300]);
    this.go(x - 230, { hug: flag });
    return this.to(800, 0).passed();
  }

  /** A hanging bridge, crossed hand in hand. */
  span(wide = 900, needs) {
    this.to(110, 0);
    const x0 = this.pin().x, y = this.y;
    this.spots.push({ kind: 'span', x: x0 + wide / 2, y, half: wide / 2 + 10, needs, tip: 'hands' });
    this.waters.push({ x0: x0 + 20, x1: x0 + wide - 20, y: y + 150 });
    this.gather(wide / 2, 130, 5, wide * 0.7, 0, y);
    this.basin(wide, 420);
    this.bare.push([x0 - 160, x0 + wide + 160]);
    this.clear.push([x0 - 160, x0 + wide + 160]);
    this.go(x0 - 50).go(x0 + wide + 90, { hands: true });
    return this.to(260, 0).passed();
  }

  /** A cliff with a bare tree before it: a kiss on the cheek, and its branches bloom and carry them. */
  boughs(flag) {
    const x = this.pin().x + 260, y = this.y;
    this.knots.push({ x: x - 20, gesture: 'cheek', flag, time: 2.2, tip: 'cheek' });
    for (let k = 0; k < 3; k++) {
      this.spots.push({ kind: 'bough', x: x + 170 + k * 190, y: y - 158 * (k + 1), half: 136, needs: flag, late: 0.3 + k * 0.45, flip: k % 2 === 1 });
      this.gather(260 + 170 + k * 190, 158 * (k + 1) + 120, 2, 110, 0, y);
    }
    this.scenery.push({ name: 'blossom', x: x + 420, deep: 0.97, scale: 1.35, needs: flag, shines: false }, { name: 'tree2', x: x + 1250, deep: 0.95 });
    this.go(x - 40, { hug: flag });
    for (let k = 0; k < 3; k++) this.go(x + 170 + k * 190, { y: y - 158 * (k + 1), hop: true });
    this.bare.push([x - 300, x + 1000]);
    this.clear.push([x - 300, x + 1000]);
    this.to(900, 0).to(46, -520).to(260, -6);
    this.go(this.x - 40, { y: this.y, hop: true }).passed();
    return this.to(700, 210).to(300, 60).passed();
  }

  /** A chasm that nothing crosses, until the stars come down. */
  chasm(flag, needs) {
    const x0 = this.pin().x + 420, wide = 1500, y = this.y;
    this.knots.push({ x: x0 - 190, gesture: 'kiss', flag, time: 2.6, needs, tip: 'kiss' });
    this.spots.push({ kind: 'stars', x: x0 + wide / 2, y, half: wide / 2 + 12, needs: flag });
    this.waters.push({ x0: x0 + 24, x1: x0 + wide - 24, y: y + 240 });
    this.x = x0;
    this.gather(wide / 2, 130, 7, wide * 0.8, 0, y);
    this.pin().basin(wide, 640);
    this.bare.push([x0 - 400, x0 + wide + 260]);
    this.clear.push([x0 - 400, x0 + wide + 260]);
    this.go(x0 - 200, { hug: flag }).go(x0 + wide + 100);
    return this.to(300, 0).passed();
  }

  /** The wind lifts them with their umbrella and carries them over a wide valley. */
  flight(sets, wide = 5200) {
    const x0 = this.pin().x + 260, y = this.y;
    this.to(460, 0);
    const from = this.x;
    for (let k = 0; k < 9; k++) this.hearts.push([from + 380 + k * (wide - 700) / 8, 250 + 190 * Math.sin(k * 1.35), 4, 300, 40, COLORS[this.tone++ % 3], y]);
    this.waters.push({ x0: from + 24, x1: from + wide - 24, y: y + 260 });
    this.basin(wide, 620);
    this.to(800, 0);
    this.ride = { kind: 'umbrella', x0, x1: this.x - 260, top: y - 640, low: y + 120, sets };
    this.bare.push([x0 - 200, this.x]);
    this.clear.push([x0 - 200, this.x]);
    this.go(x0 - 60, { act: 'ride' }).go(this.x - 60, { until: sets, slides: true });
    return this.to(200, 0).passed();
  }

  // ---- the river between them -------------------------------------------------------------------

  /** Each opens the way of the other: a crank here for a gate over there, and what is there opens the way here. */
  trade(kind = 'bell') {
    const x = this.pin().x, a = 'mine' + x, b = 'yours' + x;
    this.levers.push({ kind: 'wheel', x: x + 260, flag: a, time: 1.1, ask: 'ține: deschide-i poarta' });
    this.apart.gates.push({ kind: 'gate', after: 'gate-open', x: x + 640, opens: a });
    this.apart.levers.push({ kind, x: x + 900, flag: b, needs: a });
    this.blocks.push({ kind: 'gate', after: 'gate-open', x: x + 1000, half: 60, high: 470, opens: b });
    this.gather(620, 110, 4, 300);
    this.bare.push([x, x + 1300]);
    this.go(x + 240, { hold: a }).go(x + 860, { until: b });
    return this.to(1400, 0).passed();
  }

  // ---- errands ----------------------------------------------------------------------------------

  /** Somebody, or something, waits for things that lie farther along the road.
   *  places: how each of them is reached ('ground', 'ledges', 'pile', 'brook'). The last one may close the road. */
  errand({ person, lines, done, flag, ask, shows, things, text, dx = 420, show }) {
    const home = this.pin().x + dx, y = this.y, kinds = things.map(one => one.kind);
    if (person) this.people.push({ kind: person, x: home, flag, lines, done });
    if (show) this.scenery.push(Object.assign({ x: home }, show));
    this.targets.push({ takes: kinds.filter((one, k) => kinds.indexOf(one) === k), count: things.length, x: home, flag, ask, shows });
    this.goals.push({ flag, x: home, text });
    this.x = home + 300;
    this.pin();
    const start = home - 40;
    things.forEach((thing, k) => {
      const x = this.x, item = Object.assign({ goal: flag, ask: thing.ask }, thing);
      delete item.how;
      if (thing.how === 'ground') { this.to(400, 0); item.x = x + 220; this.go(item.x, { y, take: item.kind }); }
      if (thing.how === 'ledges') {
        for (let i = 0; i < 2; i++) { this.spots.push({ kind: 'ledge', x: x + 200 + i * 300, y: y - 165 * (i + 1), half: 128 }); this.gather(200 + i * 300, 165 * (i + 1) + 120, 2, 110, 0, y); this.go(x + 200 + i * 300, { y: y - 165 * (i + 1), hop: true }); }
        Object.assign(item, { x: x + 515, y: y - 330 });
        this.go(item.x, { y: y - 330, take: item.kind });
        this.to(780, 0);
      }
      if (thing.how === 'pile') {
        this.blocks.push({ kind: this.kinds[1], x: x + 330, half: 126, high: 330, boost: true });
        this.gather(330, 470, 3, 170, 30, y);
        Object.assign(item, { x: x + 330, y: y - 330 });
        this.go(x + 155, { y, act: 'boost' }).go(x + 330, { y: y - 330, take: item.kind });
        this.to(700, 0);
      }
      if (thing.how === 'brook') {
        this.gap(220);
        item.x = this.x + 120;
        this.to(320, 0);
        this.go(item.x, { y, take: item.kind });
      }
      this.items.push(item);
      const back = thing.how === 'brook' ? [[x - 60, {}], [start, { give: k + 1, off: true }]] : [[start, { give: k + 1, off: true }]];
      if (thing.how === 'brook') this.go(x + 260, { y }).go(x - 60, { y, hop: true });
      this.go(back[back.length - 1][0], Object.assign({ y }, back[back.length - 1][1]));
    });
    this.bare.push([home - 500, this.x]);
    this.clear.push([home - 400, this.x]);
    // The way past what they went to and fro over.
    things.forEach((thing, k) => { if (thing.how === 'pile') this.go(this.items[this.items.length - things.length + k].x - 175, { y, act: 'boost' }); if (thing.how === 'brook') { const x = this.items[this.items.length - things.length + k].x; this.go(x - 600, { y }).go(x, { y, hop: true }); } });
    this.go(this.x - 60, { y });
    return this.passed();
  }

  // ---- missions with rules of their own: see tasks.js ---------------------------------------------

  /** Puts such a mission at x. `more` is what it has to know. */
  task(kind, flag, x, text, more) {
    const goal = { flag, x, text };
    this.goals.push(goal);
    this.tasks.push(Object.assign({ kind, flag, goal, x, y: this.y }, more));
    return this.go(x, { task: flag });
  }

  /** The place around a mission: nothing grows in the way. */
  around(x0, x1) { this.bare.push([x0, x1]); this.clear.push([x0, x1]); return this; }

  /** Sheep on a wide meadow; their fold is at its beginning. */
  herd(flag, text, more) {
    const home = this.pin().x + 520;
    this.gather(1150, 250, 3, 220).gather(1700, 110, 3, 220).gather(2350, 250, 3, 220);
    this.x = home;
    this.pin().to(600, -46).to(700, 40).to(700, -30).to(460, 36);
    this.task('herd', flag, home, text, Object.assign({ x1: this.x - 160, sheep: [620, 1010, 1490, 1900].map(dx => home + dx), sleeper: 2 }, more));
    return this.around(home - 500, this.x).go(this.x - 60).passed();
  }

  /** A trough over the road that carries sacks to the left, to the mill. */
  sluice(flag, text, more) {
    const from = this.pin().x, x = from + 1300;
    this.gather(1080, 110, 3, 200).gather(1820, 250, 3, 220);
    this.to(2120, 0).task('sluice', flag, x, text, Object.assign({ way: -1, count: 3 }, more));
    return this.around(from, this.x).go(this.x - 60).passed();
  }

  /** Roofs along the road, and rain in gusts between them. */
  roofs(flag, text, count = 4) {
    const from = this.pin().x, huts = [];
    for (let k = 0; k < count; k++) {
      this.to(k ? 620 : 420, 0);
      if (k) { this.gather(0, 110, 3, 220).to(560, 0); }
      huts.push(this.x);
      this.scenery.push({ name: 'shelter', x: this.x });
    }
    this.to(500, 0).task('rain', flag, huts[0], text, { huts, x0: huts[0] - 300 });
    return this.around(from, this.x).go(this.x - 60).passed();
  }

  /** A cake to be carried over the hills to the table. */
  cakewalk(flag, text) {
    const from = this.pin().x, x = from + 460, y = this.y;
    this.to(760, 0).gather(200, 110, 3, 220).to(420, -110).gather(200, 110, 3, 200).to(380, 90).to(360, -80).gather(240, 110, 3, 220).to(420, 120).to(360, -60);
    this.to(300, 40).to(420, 0);
    const x1 = this.x - 120;
    this.scenery.push({ name: 'table', x: x1, deep: 0.99 });
    this.to(420, 0).task('cake', flag, x, text, { x1, y });
    return this.around(from, this.x).go(this.x - 60).passed();
  }

  /** The round dance, on a level place. */
  dance(flag, text, need = 14) {
    const from = this.pin().x;
    this.to(1300, 0).task('dance', flag, from + 700, text, { need });
    return this.around(from, this.x).go(this.x - 60).passed();
  }

  /** A scaffold: one runs along it, the other one throws from the ground. */
  scaffold(flag, text, more) {
    const from = this.pin().x, x = from + 900, half = 360, y = this.y - 168;
    for (const dx of [-240, 0, 240]) { this.spots.push({ kind: 'ledge', x: x + dx, y, half: 128, deck: flag }); this.gather(900 + dx, 168 + 120, 1, 0, 0, this.y); }
    this.to(1700, 0).task('catch', flag, x, text, Object.assign({ y, half, from: x - half - 190, count: 6 }, more));
    this.goals[this.goals.length - 1].y = y;
    return this.around(from, this.x);
  }

  /** A stream beside the road, with gates that have to be opened before the boat comes. */
  stream(flag, text, count = 3) {
    const from = this.pin().x, x = from + 520, gates = [];
    for (let k = 0; k < count; k++) {
      const at = x + 1050 * (k + 1), stone = at - 560;
      gates.push(at);
      this.blocks.push({ kind: this.kinds[1], x: stone, half: 56, high: 138, scale: 0.42 });
      this.gather(stone - from, 270, 3, 200, 30, this.y).gather(at - from + 180, 110, 3, 220, 0, this.y);
    }
    this.to(520 + 1050 * count + 800, 0).task('race', flag, x, text, { gates, x1: x + 1050 * count + 420 });
    return this.around(from, this.x);
  }

  /** Bushes to hide behind. `rounds`: where the girl and the boy are each time. */
  bushes(flag, text, rounds) {
    const from = this.pin().x, x = from + 420, places = [];
    for (let k = 0; k < 6; k++) { places.push(x + 420 + k * 370); if (k % 2) this.gather(places[k] - from - 185, 110, 3, 200, 0, this.y); }
    this.to(420 + 420 + 6 * 370 + 200, 0).task('hide', flag, x, text, { places, rounds, kinds: ['bush1', 'hay', 'bush1'] });
    return this.around(from, this.x);
  }

  /** Said only after something has happened. */
  after(flag, dx, ...lines) { this.talks.push({ x: this.x + dx, lines, needs: flag }); return this; }

  /** The mission of the board: it waits from x0 on. */
  quest(id, x0) { this.mission = { id, x0, at: undefined }; return this; }

  /** Where the board ends for good: they stop here together. */
  rest(dx, pair, ask, lines, needs) {
    const x = this.pin().x + dx;
    this.seats.push({ x, y: this.y, pair, ask, lines, needs, flag: 'home' });
    this.bare.push([x - 500, x + 500]);
    this.go(x - 30, { act: 'sit' });
    return this.to(dx + 500, 0);
  }

  /** A slope for the sled. `path` is a list of [dx, dy, what]: what is 'heap' for something to jump over. */
  sledge(path, sets) {
    const x0 = this.pin().x + 260;
    this.to(520, 0);
    for (const [dx, dy, what] of path) {
      const from = this.x;
      this.to(dx, dy);
      if (what === 'heap') { this.bumps.push({ x: from + dx / 2 }); this.hearts.push([from + dx / 2, 330, 3, 200, 30, COLORS[this.tone++ % 3], undefined]); }
      else if (what === 'hearts') this.hearts.push([from + dx / 2, 120, 4, 380, 0, COLORS[this.tone++ % 3], undefined]);
    }
    this.to(700, 0);
    this.ride = { x0, x1: this.x - 200, sets };
    this.go(x0 - 60, { act: 'ride' }).go(this.x - 60, { until: sets, slides: true });
    return this.to(200, 0).passed();
  }

  /** From here on the woods are thick, for `long`. */
  woods(long) { this.forest.push([this.x, this.x + long]); return this; }
  sky(name, color) { this.skies.push([this.x, name]); this.light.push([this.x, color || { day: [1, 1, 1], evening: [0.98, 0.86, 0.84], night: [0.50, 0.58, 0.84] }[name]]); return this; }
  memory(dx, id, text, more) { this.finds.push(Object.assign({ kind: 'memory', id, x: this.x + dx, text }, more)); return this; }

  finish(more) {
    const right = this.pin().x + 300;
    this.ground.push([right + 200, this.y], [right + 1700, this.y - 60]);
    if (!more.last) this.go(right - 100);
    const out = Object.assign({}, this, { left: -300, right }, more);
    delete out.next;
    delete out.high;
    return out;
  }
}

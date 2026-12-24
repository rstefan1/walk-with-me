// Shows a World: sky, mountains, hills, places, trees, the ground, the two of them, and what is very near.
// Nothing here changes the game.
import { FILES } from '../../assets/places.js';
import { clamp, ease, mix, random } from '../core/random.js';
import { aim, arrow, sign } from './aim.js';
import { behind, before, eyes, patches } from './tasks-view.js';

const GOLD = [1, 0.8, 0.36], WARM = [1, 0.76, 0.46], ROSE = [1, 0.55, 0.5], WHITE = [1, 1, 1], ICE = [0.7, 0.92, 1];
const COLORS = { red: [1, 0.42, 0.36], plum: [0.86, 0.5, 1], gold: GOLD };
const ZOOM = 1080, HOME = -254;          // units from the top to the bottom, and the usual height of the middle
const SKIRT = 46;                        // how much of the strip of ground is above its line
const LAYERS = { mountains: [3520, -850, 0.14], hills: [3360, -580, 0.34], meadow: [2500, -160, 0.8] };   // units until it repeats, top, depth
const DUST = { winter: [1, 1, 1], spring: [0.55, 0.62, 0.30], summer: [0.62, 0.58, 0.32], autumn: [0.66, 0.46, 0.22] }, DROP = [0.75, 0.9, 1], PETAL = [1, 0.72, 0.82], BOW = [1, 0.97, 0.84];
const MOVES = { dance: 2, swing: 2 };     // pictures of the two that are more than one drawing
const FAR = 0.6;                         // how large somebody on the far bank is
/** How wide things stand on the ground, to the left and to the right of their middle. What is not here is narrow. */
const FEET = { church: 414, home1: 606, home2: 606, 'old-home': 606, 'new-home': 606, room: 566, cabin: 379, mill: 288, yard: 248, well: 180, hay: 189, wagon: 159, table: 246, cloth: 218, shelter: 200, fold: 220, pumpkins: 122, gate: 179, 'gate-open': 179 };
const foot = (name, scale) => (FEET[name] || 40) * (scale || 1);
const GROUND = 3200, WALK = 35;          // units until the ground repeats; units for one picture of a step
const WOODS = {
  spring: { deep: ['tree1', 'tree2', 'fir1'], near: ['tree1', 'birch1', 'tree2'], open: ['tree1', 'blossom', 'birch1', 'bush1', 'lilac', 'blossom', 'bush2'], grass: ['grass1', 'grass2', 'grass3'] },
  summer: { deep: ['fir1', 'tree1', 'fir1'], near: ['fir1', 'tree1', 'tree2'], open: ['tree1', 'tree2', 'birch1', 'bush1', 'bush2', 'fir1'], grass: ['grass1', 'grass2', 'grass3'] },
  autumn: { deep: ['tree1', 'tree2', 'fir1'], near: ['tree1', 'tree2', 'birch1'], open: ['tree1', 'tree2', 'appletree', 'birch1', 'bush1', 'bush2'], grass: ['grass1', 'grass2', 'grass3'] },
  winter: { deep: ['fir1', 'fir2', 'fir1'], near: ['fir1', 'fir2', 'tree1'], open: ['fir2', 'tree1', 'tree2', 'bush1', 'fir1', 'bush2'], grass: ['grass1', 'grass2', 'grass3'] } };

/** A value of a list [x, value...] at x, mixed between its points; numbers and colours. `out` is filled when it is a colour. */
function along(points, x, out) {
  let k = 0;
  while (k < points.length - 1 && x > points[k + 1][0]) k++;
  const a = points[k], b = points[Math.min(k + 1, points.length - 1)], t = b === a ? 0 : clamp((x - a[0]) / (b[0] - a[0]), 0, 1), s = t * t * (3 - 2 * t);
  if (!out) return mix(a[1], b[1], s);
  for (let i = 0; i < 3; i++) out[i] = mix(a[1][i], b[1][i], s);
  return out;
}

export class View {
  constructor(gfx, world, art, weak) {
    this.gfx = gfx;
    this.world = world;
    this.board = world.board;
    this.art = art;
    this.weak = weak;                    // a weak device: fewer trees, nothing blurred in front
    this.low = weak;                     // now it has to be light: less snow, fewer sparks
    this.x = world.me.x + 200;
    this.y = HOME;
    this.zoom = ZOOM;
    this.snowy = this.board.season === 'winter';
    this.dust = DUST[this.board.season];
    this.time = this.jolly = this.warm = 0;
    this.feast = false;                  // the game is over: small lights rise
    this.gone = 0;                       // seconds since the last picture
    this.sinks = 0;                      // how much lower the arrow hangs, because of words over it: see words.js
    this.blinks = { she: 2, he: 3, girl: 1.6, boy: 2.5 };
    this.effects = [];
    this.flakes = [];
    this.light = [1, 1, 1];
    this.far = [1, 1, 1];
    this.skin = [1, 1, 1];
    this.camera = this.board.camera.slice().sort((a, b) => a[0] - b[0]);
    this.lights = this.fade(this.board.light);
    this.trend = [];
    // The ground without its small hills: what is far away goes down with the road, but does not nod at every bump.
    for (let x = -1800; x < this.board.right + 1800; x += 200) { let sum = 0; for (let k = -5; k <= 5; k++) sum += world.height(x + k * 180); this.trend.push(sum / 11); }
    this.options = { flip: false, tint: null, alpha: 1, turn: 0, tall: 1, lean: 0 };
    this.grow();
  }

  base(x) {
    const k = clamp((x + 1800) / 200, 0, this.trend.length - 1.001), i = Math.floor(k);
    return mix(this.trend[i], this.trend[i + 1], k - i);
  }

  /** Lights change over a stretch before their place, not all the way from the one before. */
  fade(keys) {
    const out = [[-9999, keys.length && keys[0][0] < 900 ? keys[0][1] : WHITE]];
    for (const [x, value] of keys) if (x >= 900) out.push([x - 500, out[out.length - 1][1]], [x + 500, value]);
    return out;
  }

  resize(width, height) {
    this.wide = width;
    this.high = height;
    this.frameSize();
    this.follow(0, true);
  }

  frameSize() {
    const small = Math.min(this.wide, this.high) / this.wide * innerWidth < 480 ? 0.80 : 1;
    this.scale = Math.min(this.high / (this.zoom * small), this.wide / (720 * this.zoom / ZOOM));
    this.width = this.wide / this.scale;
    this.height = this.high / this.scale;
  }

  follow(time, now) {
    const world = this.world, b = world.me, soft = speed => now ? 1 : 1 - Math.exp(-time * speed), rides = world.sled && world.sled.rides;
    let zoom = along(this.camera, b.x);
    if (world.gesture) zoom *= 0.86;
    if (world.scene && world.scene.pair) zoom *= 0.84;
    if (rides) zoom *= 1.1;
    this.zoom += (zoom - this.zoom) * soft(1.7);
    this.frameSize();
    const tall = this.height > this.width, middle = world.scene || world.gesture ? (b.x + world.you.x) / 2 : b.x;
    let x = middle + (world.scene || world.gesture ? 0 : clamp(b.vx * 0.4, -200, rides ? 330 : 200) + b.look * (tall ? 30 : 90));
    // By the fire the lit cabin belongs in the picture too.
    if (world.scene && world.scene.kind === 'sit') x -= tall ? 120 : 330;
    for (const one of world.tasks) {
      const span = world.flags[one.flag] ? null : one.span();
      if (!span) continue;
      const [x0, x1] = span, half = this.width / 2;
      x = clamp(x1 - x0 > this.width ? (x0 + x1) / 2 : clamp(x, x1 - half, x0 + half), b.x - half + 70, b.x + half - 70);
    }
    x = clamp(x, this.board.left - 60 + this.width / 2, this.board.right + 60 - this.width / 2);
    let y = Math.min(b.y, world.height(b.x)) - this.height * (tall ? 0.13 : 0.255);
    if (!b.on && b.y > this.y - this.height * 0.1 && b.vy < 0) y = Math.max(y, this.y - 50);
    this.x += (x - this.x) * soft(rides ? 5 : 3.2);
    this.y += (y - this.y) * soft(rides ? 6 : 2.8);
    if (!now) this.y = clamp(this.y, b.y - this.height * 0.42, b.y + this.height * 0.3);
  }

  // ---- what never changes -------------------------------------------------------------------

  inside(list, x, edge = 0) { return list.some(([x0, x1]) => x > x0 - edge && x < x1 + edge); }

  /** The lowest ground under something wide: there it stands, so that no end of it hangs in the air. */
  lowest(x, half) {
    const { world, board } = this;
    let low = world.height(x);
    for (let d = -half; d <= half; d += 12) if (!this.inside(board.waters.map(one => [one.x0, one.x1]), x + d, 30)) low = Math.max(low, world.height(x + d));
    return low;
  }

  /** The far bank is level under everything wide that stands on it. */
  level() {
    this.pads = [];
    if (!this.board.apart) return;
    const { gates, levers, things } = this.board.apart, SLOPE = 220;
    const all = (things || []).map(one => [one.x, foot(one.name, one.scale || FAR)]).concat(gates.map(one => [one.x, foot('gate', FAR)]), levers.map(one => [one.x, 50])).map(([x, half]) => [x - half, x + half]).sort((a, b) => a[0] - b[0]);
    for (const [x0, x1] of all) {
      const last = this.pads[this.pads.length - 1];
      if (last && x0 < last.x1 + SLOPE * 2) last.x1 = Math.max(last.x1, x1); else this.pads.push({ x0, x1 });
    }
    for (const one of this.pads) { one.slope = SLOPE; one.y = this.base((one.x0 + one.x1) / 2); }
  }

  /** The edge of the far bank. */
  shore(x) {
    let y = this.base(x);
    for (const one of this.pads) {
      const near = clamp(1 - Math.max(one.x0 - x, x - one.x1) / one.slope, 0, 1);
      if (near > 0) y = mix(y, one.y, near * near * (3 - 2 * near));
    }
    return y - 128;
  }

  /** Trees, bushes and stalks, planted once. */
  grow() {
    this.level();
    const board = this.board, next = random(Math.round(board.right) + 7), pick = list => list[Math.floor(next() * list.length)], kinds = WOODS[board.season], ground = x => this.world.height(x);
    this.back = [];
    this.front = [];
    const plant = (name, x, deep, scale, tint, sink) => this.back.push({ name, x, y: ground(x) - 240 * (1 - deep) + sink, deep, scale, tint, flip: next() < 0.5, foot: deep < 0.9 });
    const wet = x => this.inside(board.waters.map(one => [one.x0, one.x1]), x, 120);
    for (const [f0, f1] of board.forest) {
      for (let x = f0 - 700; x < f1 + 600; x += (this.weak ? 190 : 110) + next() * 120) if (!wet(x)) plant(pick(kinds.deep), x, 0.62, 0.9 + next() * 0.4, [0.50, 0.70, 0.80], 70);
      for (let x = f0 - 320; x < f1 + 260; x += 190 + next() * 190) if (!wet(x)) plant(pick(kinds.near), x, 0.78, 1 + next() * 0.4, [0.72, 0.84, 0.90], 50);
      for (let x = f0 - 60; x < f1 + 60; x += 320 + next() * 320) if (!this.inside(board.bare, x, 60)) plant(pick(kinds.near), x, 0.92, 1.05 + next() * 0.3, [0.95, 1, 1], 30);
    }
    for (let x = -420; x < board.right + 400; x += 200 + next() * 480) if (!this.inside(board.bare, x, 90) && !this.inside(board.forest, x)) plant(pick(kinds.open), x, 0.93, 0.85 + next() * 0.3, WHITE, 26);
    for (const thing of board.scenery) {
      const deep = thing.deep === undefined ? 1 : thing.deep, one = Object.assign({ scale: 1, tint: WHITE }, thing, { deep, middle: deep < 1 ? thing.x : undefined });
      one.y = (thing.y === undefined ? this.lowest(thing.x, foot(thing.name, thing.scale)) : thing.y) + (thing.sink || 0) + (deep < 1 ? -170 * (1 - deep) + 8 : thing.y === undefined ? 14 : 0);
      this.back.push(one);
    }
    this.back.sort((a, b) => a.deep - b.deep);
    for (let x = -500; x < board.right + 300; x += 150 + next() * 380) {
      if (wet(x) || this.inside(board.clear, x)) continue;
      this.front.push({ name: pick(kinds.grass), x, y: ground(x) + 66 + next() * 16, scale: 0.55 + next() * 0.35, phase: next() * 6 });
    }
    this.near = [];
    if (this.weak) return;
    for (let x = -300; x < board.right; x += 1100 + next() * 1300) if (!this.inside(board.clear, x, 300)) this.near.push({ name: 'front-grass', x, sink: 200 + next() * 80 });
    for (const [f0, f1] of board.forest) for (let x = f0 + 150; x < f1; x += 620 + next() * 330) this.near.push({ name: 'front-boughs', x, hang: true });
  }

  // ---- what happens -------------------------------------------------------------------------

  happen(what, thing, more) {
    const b = this.world.me, spread = wide => (Math.random() - 0.5) * wide;
    if (what === 'heart') this.burst(thing.x, thing.y, 8, COLORS[thing.color], 190, 13);
    if (what === 'found') { this.jolly = 1; this.burst(thing.x, thing.y - 150, 20, GOLD, 260, 15); }
    if (what === 'hora') this.burst(thing.x, thing.y - 420, 7, thing.k % 2 ? ROSE : GOLD, 200, 14);
    if (what === 'finish') { this.jolly = 2; this.burst(thing.x, thing.y - 170, 26, GOLD, 330, 17); }
    if (what === 'land' && more > 600) for (let k = 0; k < 5; k++) this.spark(b.x + spread(70), b.y, spread(220), -50, this.dust, 11, 0.35);
    if (what === 'splash' || what === 'soaked') for (let k = 0; k < 18; k++) this.spark(b.x + spread(110), b.y - 20, spread(420), -250 - Math.random() * 330, this.snowy ? WHITE : DROP, 18, 0.8);
    if (what === 'take' || what === 'put' || what === 'pulled') this.burst(thing.x, thing.y - 110, 12, GOLD, 220, 14);
    if (what === 'note' || what === 'memory') { this.jolly = 1; this.burst(thing.x, thing.y - 170, 18, GOLD, 280, 15); }
    if (what === 'gesture') this.burst(thing.x, thing.y - 230, 7, ROSE, 120, 13);
    if (what === 'melt') for (let k = 0; k < 40; k++) this.spark(thing.x + spread(220), this.world.height(thing.x) - Math.random() * 420, spread(200), -120 * Math.random(), thing.gesture === 'hug' ? ICE : thing.gesture === 'rose' ? ROSE : thing.gesture === 'cheek' ? PETAL : thing.gesture === 'kiss' || thing.gesture === 'dance' || thing.gesture === 'family' ? GOLD : thing.gesture === 'propose' ? ROSE : WHITE, 15, 1.1);
    if (what === 'crash') for (let k = 0; k < 60; k++) this.spark(thing.x + spread(260), thing.low - Math.random() * 380, 150 + spread(700), -420 * Math.random(), this.snowy ? WHITE : GOLD, 24, 1.2);
    if (what === 'bump') for (let k = 0; k < 16; k++) this.spark(thing.x + spread(180), thing.y - 20, 160 + spread(420), -330 * Math.random(), WHITE, 20, 0.8);
    if (what === 'slide' && Math.random() < 0.35 && !thing.air) this.spark(thing.x - 130, thing.y, 60 + spread(80), -130 * Math.random(), WHITE, 13, 0.5);
    if (what === 'push' && Math.random() < 0.08) this.spark(thing.x - 40 + spread(120), thing.low, spread(60), -60, this.dust, 12, 0.4);
  }

  spark(x, y, vx, vy, color, size, long) {
    if (this.effects.length < (this.low ? 60 : 160)) this.effects.push({ x, y, vx, vy, age: 0, long: long || 0.8, color, size, fall: 420 });
  }

  burst(x, y, count, color, speed, size) {
    for (let k = 0; k < count; k++) {
      const a = Math.random() * 6.28, v = speed * (0.35 + Math.random() * 0.8);
      this.spark(x, y, Math.cos(a) * v, Math.sin(a) * v - 80, color, size * (0.6 + Math.random() * 0.8), 0.5 + Math.random() * 0.6);
    }
  }

  // ---- drawing helpers ----------------------------------------------------------------------

  /** The options of the next picture; the same object every time, so nothing is thrown away. */
  how(flip, tint, turn, tall, alpha, lean) {
    const o = this.options;
    o.flip = Boolean(flip);
    o.tint = tint || this.light;
    o.turn = turn || 0;
    o.tall = tall || 1;
    o.alpha = alpha === undefined ? 1 : alpha;
    o.lean = lean || 0;
    return o;
  }

  sprite(name, x, y, scale, o = this.how()) {
    const place = this.art.places[name];
    if (!place) { if (!this.missing) this.missing = {}; if (!this.missing[name]) { this.missing[name] = true; console.error('no picture: ' + name); } return; }
    const s = scale * place[6], v = s * o.tall, cos = Math.cos(o.turn), sin = Math.sin(o.turn), m = o.flip ? -1 : 1;
    const ax = cos * s * m, ay = sin * s * m, bx = -sin * v - o.lean * v, by = cos * v, reach = Math.max(place[2], place[3]) * s * Math.max(1, o.tall);
    if (o.alpha <= 0 || x + reach < this.left || x - reach > this.left + this.width || y + reach < this.top || y - reach > this.top + this.height) return;
    this.gfx.draw(this.art.sheets[place[7]], place[0], place[1], place[2], place[3], ax, ay, bx, by, x - ax * place[4] - bx * place[5], y - ay * place[4] - by * place[5], o.alpha, false, o.tint[0], o.tint[1], o.tint[2]);
  }

  /** A straight stroke, for ropes. */
  stroke(x0, y0, x1, y1, thick, r, g, b) {
    const long = Math.hypot(x1 - x0, y1 - y0) || 1, ux = (x1 - x0) / long, uy = (y1 - y0) / long;
    this.gfx.fill(long, thick, ux, uy, -uy, ux, x0 + uy * thick / 2, y0 - ux * thick / 2, 1, r, g, b);
  }

  /** Where something at a depth is seen: 1 is the way, less is farther, more is nearer. */
  at(x, deep) { return x + (this.x - x) * (1 - deep); }

  /** From here down a strip of the land hides everything behind it. Without a name, or with nothing in front, that is nowhere. */
  solid(name) {
    if (!name) return Infinity;
    const [wide, top, deep] = LAYERS[name], file = FILES[this.board.season + '/' + name];
    return top + this.low0 + this.lift * (1 - deep) + file[3] * wide / file[0];
  }

  /** `next` is the strip in front of it: what that one hides is not drawn. */
  strip(name, tint, next) {
    const texture = this.art.strips[name], [wide, top, deep] = LAYERS[name], unit = wide / texture.width, y = top + this.low0 + this.lift * (1 - deep), shift = this.x * (1 - deep), tall = texture.height * unit;
    const rows = Math.min(texture.height, Math.ceil((this.solid(next) - y) / unit) + 2);
    if (rows <= 0) return;
    for (let k = Math.floor((this.left - shift) / wide); shift + k * wide < this.left + this.width; k++) {
      this.gfx.draw(texture, 0, 0, texture.width, rows, unit, 0, 0, unit, shift + k * wide, y, 1, false, tint[0], tint[1], tint[2]);
      // Down in a valley the picture ends too early: it goes on mirrored.
      if (deep > 0.5 && rows === texture.height && y + tall < this.top + this.height) this.gfx.draw(texture, 0, 0, texture.width, texture.height, unit, 0, 0, -unit, shift + k * wide, y + tall * 2 - 2, 1, false, tint[0], tint[1], tint[2]);
    }
  }

  // ---- one picture --------------------------------------------------------------------------

  draw(time) {
    const gfx = this.gfx, world = this.world;
    this.time += time;
    this.gone = time;
    this.follow(time);
    this.left = Math.round((this.x - this.width / 2) * this.scale) / this.scale;
    this.top = Math.round((this.y - this.height / 2) * this.scale) / this.scale;
    along(this.lights, this.x, this.light);
    this.low0 = this.base(this.x);
    this.lift = this.y - HOME - this.low0;
    const light = this.light, storm = this.storm = world.storm(this.x, 'snow'), rain = this.rain = world.storm(this.x, 'rain'), mist = world.storm(this.x, 'mist'), gloom = Math.max(storm, rain * 0.8);
    // In a storm everything loses its colour.
    for (let k = 0; k < 3; k++) { light[k] *= 1 - 0.16 * gloom; this.far[k] = mix(light[k], [0.92, 0.94, 1][k] * (0.4 + 0.6 * light[k]), 0.4); this.skin[k] = mix(light[k], 1, 0.5); }
    gfx.begin(this.left, this.top, this.scale);
    this.sky();
    if (this.board.moon) this.moon(world.flags[this.board.moon] ? clamp((world.time - world.flags[this.board.moon]) / 3, 0, 1) : 0);
    this.strip('mountains', this.far, 'hills');
    if (this.board.rainbow && world.flags[this.board.rainbow]) this.rainbow(clamp((world.time - world.flags[this.board.rainbow]) / 4, 0, 1));
    this.strip('hills', this.far, 'meadow');
    if (gloom + mist > 0.02) this.fog(Math.min(0.8, gloom * 0.62 + mist * 0.75));
    this.strip('meadow', light);
    for (const thing of this.back) if (thing.deep < 1) this.thing(thing);
    if (this.board.apart) this.bank(time);
    if (gloom + mist > 0.02) this.fog(Math.min(0.7, gloom * 0.28 + mist * 0.5));
    this.water();
    this.ground();
    for (const thing of this.back) if (thing.deep >= 1 && !thing.over) this.thing(thing);
    // The plain canvas cannot tint pictures: at night it lays a shadow over them.
    if (gfx.kind === '2d' && light[0] < 0.95) gfx.fill(this.width + 20, this.height + 20, 1, 0, 0, 1, this.left - 10, this.top - 10, (1 - light[0]) * 0.8, 0.06, 0.09, 0.24);
    for (const one of world.tasks) behind(this, one);
    this.things();
    this.both(time);
    if (world.kids) this.kids(time);
    for (const one of world.tasks) before(this, one);
    for (const thing of this.back) if (thing.over) this.thing(thing);
    for (const tuft of this.front) if (tuft.x > this.left - 200 && tuft.x < this.left + this.width + 200) this.sprite(tuft.name, tuft.x, tuft.y, tuft.scale, this.how(false, null, 0, 1, 1, Math.sin(this.time * (1.3 + storm * 4) + tuft.phase) * (0.05 + storm * 0.1) - storm * 0.25));
    if (this.feast && Math.random() < time * 5) this.effects.push({ x: this.left + Math.random() * this.width, y: this.top + this.height * (0.45 + 0.5 * Math.random()), vx: (Math.random() - 0.5) * 40, vy: -80, age: 0, long: 3, color: Math.random() < 0.5 ? ROSE : GOLD, size: 26, fall: -10 });
    this.particles(time);
    if (!this.low) for (const shape of this.near) this.sprite(shape.name, this.at(shape.x, 1.35), shape.hang ? this.top : this.top + this.height + (shape.sink || 6), 1, this.how(false, WHITE, 0, 1, 0.85, Math.sin(this.time + shape.x) * 0.02));
    this.weather(time, storm);
    if (mist > 0.02) this.fog(mist * 0.18);
    eyes(this);
    if (world.lost) { const k = world.lost.t; this.fog(k < 0.45 ? k / 0.45 : clamp((0.95 - k) / 0.5, 0, 1), true); }
    gfx.end();
  }

  /** A white breath over everything that is drawn so far. */
  fog(strong, full) {
    const [r, g, b] = full ? WHITE : [0.80 * this.light[0] + 0.06, 0.86 * this.light[1] + 0.05, 0.95 * this.light[2] + 0.02];
    this.gfx.fill(this.width + 20, this.height + 20, 1, 0, 0, 1, this.left - 10, this.top - 10, strong, r, g, b);
  }

  /** The sky, and its stars at night. */
  sky() {
    let now = 'day', after = null, share = 0;
    for (const [x, name] of this.board.skies) {
      if (x < 900 || this.x > x + 500) { now = name; after = null; } else if (this.x > x - 500) { after = name; share = (this.x - x + 500) / 1000; }
    }
    this.cover(now, 1);
    if (after) this.cover(after, share);
    const stars = (now === 'night' ? 1 - (after ? share : 0) : after === 'night' ? share : 0) * (1 - this.storm);
    if (stars > 0) for (let k = 0; k < 40; k++) this.gfx.glow(this.left + (k * 0.5698 % 1) * this.width, this.top + (k * 0.7549 % 1) * 0.5 * this.height, 7 + (k % 3) * 4, WHITE, stars * (0.5 + 0.5 * Math.sin(this.time * 1.4 + k * 2.1)));
  }

  cover(name, alpha) {
    const texture = this.art.skies[name], k = Math.max((this.width + 160) / texture.width, (this.height + 60) / texture.height), t = clamp((this.x - this.board.left) / (this.board.right - this.board.left), 0, 1), rows = Math.min(texture.height, Math.ceil((this.solid('mountains') - this.top) / k) + 2);
    if (rows > 0) this.gfx.draw(texture, 0, 0, texture.width, rows, k, 0, 0, k, this.left - (texture.width * k - this.width) * t, this.top, alpha, false);
  }

  /** One thing of the scenery. */
  thing(thing) {
    const world = this.world, t = this.time, deep = thing.deep;
    if (!world.has(thing)) return;
    const x = deep === 1 ? thing.x : thing.middle !== undefined ? thing.x + (this.x - thing.middle) * (1 - deep) : this.at(thing.x, deep), y = deep === 1 ? thing.y : thing.y + this.base(x) - this.base(thing.x) + this.lift * (1 - deep);
    if (Math.abs(x - this.x) > this.width / 2 + 900) return;
    let tint = this.light, alpha = 1;
    if (thing.tint !== WHITE) { tint = thing.dye = thing.dye || [1, 1, 1]; for (let k = 0; k < 3; k++) tint[k] = thing.tint[k] * this.light[k]; }
    if (thing.shines) { tint = WHITE; if (thing.needs) alpha = clamp((world.time - world.flags[thing.needs]) / 1.5, 0, 1); }
    this.sprite(thing.name, x, y, thing.scale, this.how(thing.flip, tint, thing.sway ? Math.sin(t * 1.6 + thing.x) * thing.sway : 0, 1, alpha));
    if (thing.patch) patches(this, world.tasks.find(one => one.flag === thing.patch), x, y, alpha);
    // The foot of a tree stands in snow.
    if (thing.foot) this.sprite(this.snowy ? 'heap' : 'grass1', x, y + (this.snowy ? 18 : 24), this.snowy ? 0.44 : 0.7, this.how(thing.flip, this.far));
    if (thing.spins) this.sprite(thing.spins, x + thing.at[0], y + thing.at[1], 1, this.how(false, tint, world.flags[thing.when] || !thing.when ? t * 0.5 : 0));
    for (const [dx, dy, size, strong] of thing.glows || []) this.gfx.glow(x + dx, y + dy, size * (0.96 + 0.04 * Math.sin(t * 5 + thing.x)), WARM, strong * alpha);
    if (thing.smokes && Math.random() < this.gone * 3.6) this.effects.push({ x: x + thing.smokes[0], y: y + thing.smokes[1], vx: 14, vy: -46, age: 0, long: 3.2, color: [0.30, 0.32, 0.38], size: 50, fall: -8 });
    if (thing.burns) this.flames(x, y, alpha);
    // A kite on its string.
    if (thing.flies) { const kx = x + 210 + Math.sin(t * 0.8) * 60, ky = y - 560 + Math.sin(t * 1.3) * 40; this.stroke(x + 40, y - 150, kx, ky, 2.5, 0.95, 0.93, 0.86); this.sprite(thing.flies, kx, ky, 1, this.how(false, WHITE, 0.5 + Math.sin(t * 1.7) * 0.12)); this.sprite('tail', kx - 60, ky + 86, 0.9, this.how(false, WHITE, 0.6 + Math.sin(t * 2.3) * 0.2)); }
  }

  flames(x, y, alpha) {
    const t = this.time;
    this.gfx.glow(x + Math.sin(t * 9) * 8, y - 62 + Math.sin(t * 13) * 6, 80, [1, 0.42, 0.1], 0.8 * alpha);
    this.gfx.glow(x + Math.sin(t * 9 + 2) * 8, y - 88, 56, [1, 0.66, 0.2], 0.8 * alpha);
    this.gfx.glow(x, y - 70, 620 + Math.sin(t * 7) * 24, WARM, 0.5 * alpha);
    if (Math.random() < this.gone * 6) this.spark(x + (Math.random() - 0.5) * 40, y - 80, (Math.random() - 0.5) * 60, -330, GOLD, 8, 1.1);
  }

  /** The strip of ground, bent along the line in slices: narrow ones where it is steep. After narrow ones the wide ones begin
   *  again only at a whole step, so that none of them reaches past the edge of the picture, where it repeats. */
  ground() {
    const { art, gfx, world } = this, [r, g, b] = this.light, x1 = this.left + this.width, bottom = this.top + this.height, texture = art.floor, unit = GROUND / texture.width, coarse = this.low ? 64 : 32;
    // On a plain canvas the slices reach one pixel into each other: else a thin line shows between them.
    const more = gfx.kind === '2d' ? 1 / this.scale : 0;
    for (let x = Math.floor(this.left / 64) * 64; x < x1;) {
      const wide = x % coarse !== 0 || Math.abs(world.height(x + coarse) - world.height(x)) > 20 ? 8 : coarse, k = (wide + more) / wide, y0 = world.height(x), y1 = world.height(x + wide), sx = ((x % GROUND) + GROUND) % GROUND / unit;
      gfx.draw(texture, sx, 0, wide / unit, texture.height, unit * k, (y1 - y0) / (wide / unit) * k, 0, unit, x, y0 - SKIRT, 1, false, r, g, b);
      const low = Math.min(y0, y1) - SKIRT + texture.height * unit - 8;
      if (low < bottom) gfx.fill(wide + more, bottom - low, 1, 0, 0, 1, x, low, 1, 0.165 * r, 0.098 * g, 0.067 * b);
      x += wide;
    }
  }

  /** Water and deep snow fill the hollows of the ground, up to their line. */
  water() {
    const [r, g, b] = this.light, t = this.time, gfx = this.gfx, step = this.low ? 24 : 12;
    for (const one of this.board.waters) {
      const { x0, x1, y, snow } = one;
      if (x0 > this.left + this.width || x1 < this.left) continue;
      if (snow) {
        const line = x => y - 26 + Math.sin(x * 0.045) * 7 + Math.sin(x * 0.11) * 4;
        // Only the pieces that are seen.
        for (let x = x0 - 24 + Math.max(0, Math.floor((this.left - x0 + 24) / step)) * step; x < Math.min(x1 + 24, this.left + this.width); x += step) {
          // Every piece leans as the line does, so that they join without steps.
          const top = line(x), lean = (line(x + step) - top) / step, deep = this.world.height(x + step / 2) + 20 - top, wide = step + 0.6, thin = gfx.kind === '2d' ? wide : step;     // clear colours must not lie over each other
          if (deep <= 0) continue;
          gfx.fill(wide, deep, 1, lean, 0, 1, x, top, 1, 0.80 * r, 0.87 * g, 0.95 * b);
          gfx.fill(thin, Math.min(deep, 26), 1, lean, 0, 1, x, top, 0.8, 0.95 * r, 0.98 * g, b);
          if (deep > 80) gfx.fill(thin, deep - 80, 1, lean, 0, 1, x, top + 80, 0.45, 0.60 * r, 0.71 * g, 0.86 * b);
        }
        continue;
      }
      // Two rows of waves that go against each other, and reeds between them where the banks are low.
      const line = x => y + Math.sin(t * 1.4 + x * 0.012) * 3, low = x => this.world.height(x) + 20;
      this.waves(x0 - 24, x1 + 24, 1, x => line(x) - 9, x => line(x) + 16, 320 - t * 13, 0.78);
      if (x1 - x0 > 380) for (const [x, scale, flip] of [[x0 + 30, 0.86, false], [x1 - 34, 0.74, true]]) this.sprite('reeds', x, y + 30, scale, this.how(flip, null, 0, 1, 1, Math.sin(t * 1.2 + x) * 0.05));
      this.waves(x0 - 24, x1 + 24, 1, line, low, t * 20);
      if (this.board.season === 'autumn') for (let k = 0; k < (x1 - x0) / 260; k++) { const x = x0 + 30 + (k * 211 + t * 20) % (x1 - x0 - 60); this.sprite('leaf' + k % 3, x, line(x) + 3, 0.5, this.how(k % 2 > 0, null, Math.sin(t * 1.1 + k) * 0.3, 0.6)); }
      for (let k = 0; k < (x1 - x0) / 180; k++) {
        const x = x0 + 40 + ((k * 137 + t * 20) % (x1 - x0 - 80)), shine = Math.sin(t * 2.3 + k * 1.9);
        if (shine > 0) gfx.glow(x, y + 24 + (k % 4) * 24, 24, [0.9, 1, 1], shine * 0.4 * r);
      }
    }
  }

  /** Painted waves from x0 to x1: their line is at `top`, they reach down to `low`, and go on by `drift`. */
  waves(x0, x1, scale, top, low, drift, dim = 1) {
    const place = this.art.places.water, texture = this.art.sheets[place[7]], turn = place[2] - 2 * place[4], step = this.low ? 64 : 32, light = this.light, { gfx } = this, more = gfx.kind === '2d' ? 1 / this.scale : 0;
    const first = Math.max(x0, this.left), last = Math.min(x1, this.left + this.width), floor = this.top + this.height;
    for (let x = first, wide; x < last; x += wide) {
      // A piece ends where the next step begins, or where the picture starts anew.
      const at = (((x - drift) / scale) % turn + turn) % turn;
      wide = Math.max(0.5, Math.min(last - x, step - ((x % step) + step) % step, (turn - at) * scale));
      const y = top(x), y1 = top(x + wide), lean = (y1 - y) / wide, foot = Math.min(floor, Math.max(low(x), low(x + wide))), up = Math.min(y, y1) - place[5] * scale;
      const rows = Math.min(place[3], Math.ceil((foot - up) / scale) + 1);
      if (rows <= 0 || up > floor) continue;
      gfx.draw(texture, place[0] + place[4] + at, place[1], (wide + more) / scale, rows, scale, lean * scale, 0, scale, x, y - place[5] * scale, 1, false, light[0] * dim, light[1] * dim, light[2] * dim);
      const rest = foot - (up + place[3] * scale) + 2;
      // Below it goes on with the colour in which the picture ends.
      if (rest > 0) gfx.draw(texture, place[0] + place[4] + at, place[1] + place[3] - 5, (wide + more) / scale, 3, scale, lean * scale, 0, rest / 3, x, y + (place[3] - place[5]) * scale - 2, 1, false, light[0] * dim, light[1] * dim, light[2] * dim);
    }
  }

  /** A rope from one point to another. */
  cord(x0, y0, x1, y1, size = 1) {
    const place = this.art.places.rope, texture = this.art.sheets[place[7]], long = Math.hypot(x1 - x0, y1 - y0) || 1, ux = (x1 - x0) / long, uy = (y1 - y0) / long, parts = Math.max(1, Math.round(long / place[2] / size)), k = long / parts / place[2], [r, g, b] = this.light;
    for (let n = 0; n < parts; n++) this.gfx.draw(texture, place[0], place[1], place[2], place[3], ux * k, uy * k, -uy * size, ux * size, x0 + ux * n * long / parts + uy * size * place[5], y0 + uy * n * long / parts - ux * size * place[5], 1, false, r, g, b);
  }

  // ---- what they use ------------------------------------------------------------------------

  things() {
    const world = this.world, t = this.time, off = x => x < this.left - 700 || x > this.left + this.width + 700, wink = 0.5 + 0.5 * Math.sin(t * 4), flags = world.flags;
    for (const block of world.blocks) if (!off(block.x) && world.has(block)) this.block(block);
    for (const spot of world.spots) {
      if (off(spot.x)) continue;
      if (spot.kind === 'bridge') { this.bridge(spot); continue; }
      if (spot.kind === 'span') { this.span(spot); continue; }
      if (spot.kind === 'stars') { this.stars(spot); continue; }
      if (spot.kind === 'bough') { const k = world.has(spot) ? clamp((world.time - flags[spot.needs] - spot.late) / 0.6, 0, 1) : 0; if (k < 1) this.sprite('twig', spot.x, spot.y, 1, this.how(spot.flip, null, 0, 1, 1 - k)); if (k) this.sprite('bough', spot.x, world.top(spot, spot.x), 0.5 + 0.5 * k, this.how(spot.flip, null, 0, 1, k)); continue; }
      if (!world.has(spot)) continue;
      if (spot.kind === 'ledge') this.sprite('leg', spot.x, spot.y + 30, 1, this.how(false, null, 0, Math.max(0.1, (world.height(spot.x) - spot.y - 14) / 400)));
      this.sprite(spot.kind, spot.x, world.top(spot, spot.x) + (spot.floats ? Math.sin(t * 1.7 + spot.x) * 2 : 0), spot.scale || 1, this.how(spot.flip, null, spot.floats ? Math.sin(t * 1.3 + spot.x) * 0.02 : 0));
    }
    for (const heap of world.bumps) if (!off(heap.x)) this.sprite('heap', heap.x, heap.y + 14, 0.72, this.how(false, null, 0, heap.hit ? mix(0.35, 1, clamp(1 - (world.time - heap.hit) * 5, 0, 1)) : 1));
    for (const target of world.targets) {
      if (off(target.x) || !world.has(target)) continue;
      if (!flags[target.flag] && world.carry && target.takes.indexOf(world.carry.kind) >= 0) this.gfx.glow(target.x, target.y - 90, 190, GOLD, 0.35 + 0.25 * wink);
      const count = {};
      for (const [kind, dx, dy, scale] of target.shows || []) if (flags[target.flag] || target.holds.filter(one => one === kind).length > (count[kind] = count[kind] === undefined ? 0 : count[kind] + 1)) this.sprite(kind, target.x + dx, target.y + dy, scale || 1);
        // What is still missing is seen as a shadow in its place.
        else this.sprite(kind, target.x + dx, target.y + dy, scale || 1, this.how(false, null, 0, 1, 0.34 + 0.12 * wink));
    }
    for (const lever of world.levers) {
      if (off(lever.x) || !world.has(lever)) continue;
      const lit = Boolean(flags[lever.flag]);
      if (!lit) this.gfx.glow(lever.x, lever.y - 110, 120, GOLD, 0.20 + 0.14 * wink);
      if (lever.kind === 'wheel') { this.sprite('post', lever.x, lever.y + 12, 1.25); this.sprite('wheel', lever.x, lever.y - 122, 1, this.how(false, null, (lit ? 1 : lever.done) * 7)); }
      if (lever.kind === 'bell') { const swings = b => b ? Math.sin(t * 9) * 0.16 * b : 0; this.sprite('bell-post', lever.x, lever.y + 14, 1, this.how(false, null, 0, 1, 1, swings(lit ? clamp(1 - (world.time - flags[lever.flag]) / 3, 0, 1) : lever.done ? 0.6 : 0))); }
      if (lever.kind === 'swing') {
        const turn = Math.sin(t * 2.1) * (lit ? 0.26 : 0.04 + 0.26 * lever.done);
        this.sprite('swing-frame', lever.x + 10, lever.y + 14, 1);
        this.sprite('swing-seat', lever.x + 10, lever.y - 382, 1, this.how(false, null, turn));
        this.sprite('bear', lever.x + 10 - Math.sin(turn) * 296, lever.y - 382 + Math.cos(turn) * 296, 1, this.how(false, null, turn));
      }
      if (lever.kind === 'cradle') this.sprite('cradle', lever.x, lever.y + 14, 1, this.how(false, null, Math.sin(t * 2.4) * (lit ? 0.03 : 0.02 + 0.08 * lever.done)));
      if (lever.kind === 'lantern') {
        const k = lit ? clamp((world.time - flags[lever.flag]) / 0.7, 0, 1) : lever.done * 0.3;
        if (k) this.gfx.glow(lever.x + 18, lever.y - 150, 460 * k + Math.sin(t * 5 + lever.x) * 10, WARM, 0.8 * k);
        this.sprite(lit ? 'lantern' : 'lantern-dark', lever.x, lever.y + 14, 1, this.how(false, lit ? WHITE : null));
      }
    }
    for (const find of world.finds) {
      if (off(find.x) || !world.has(find) || (find.got && (find.kind === 'note' || world.time - find.got > 0.4))) continue;
      const y = find.y - (find.kind === 'note' ? 96 : 330) + Math.sin(t * 2.2 + find.x) * 7;
      this.gfx.glow(find.x, y, 150, GOLD, 0.4 + 0.2 * wink);
      this.sprite(find.kind === 'note' ? 'note' : 'frame', find.x, y, find.kind === 'note' ? 1 : 0.8, this.how(false, WHITE, Math.sin(t * 1.7) * 0.06));
    }
    for (const person of world.people) if (!off(person.x) && world.has(person)) this.sprite(person.dances ? person.kind + Math.floor(t * 1.7) % 2 : person.kind, person.x, person.y + 16, person.scale || 1, this.how(person.flip, this.skin, 0, 1 + Math.sin(t * 1.8 + person.x) * 0.006));
    for (const item of world.items) {
      if (item.used || item === world.carry || off(item.x) || !world.has(item)) continue;
      this.gfx.glow(item.x, item.y - 50, 130, GOLD, 0.35 + 0.15 * wink);
      this.sprite(item.kind, item.x, item.y + 12, item.scale || 1);
    }
    for (const heart of world.hearts) {
      if (heart.taken || heart.x < this.left - 60 || heart.x > this.left + this.width + 60) continue;
      const y = heart.y + Math.sin(t * 2.4 + heart.x * 0.01) * 6;
      this.gfx.glow(heart.x, y, 66, COLORS[heart.color], 0.30);
      this.sprite('heart-' + heart.color, heart.x, y, 0.78, this.how(false, WHITE, Math.sin(t * 1.6 + heart.x) * 0.16));
    }
    if (world.sled && this.board.ride.kind === 'umbrella') { if (!world.sled.over && !world.sled.rides) this.gfx.glow(world.sled.x, world.height(world.sled.x) - 150, 200, WHITE, 0.3 + 0.2 * wink); }
    else if (world.sled && !world.sled.rides) this.sprite('sled', world.sled.x, world.height(world.sled.x) + 14, 1, this.how(false, null, world.sled.tilt || 0));
    const hangs = this.leads(), goal = world.mission && world.mission.hints ? world.goal() : null;
    if (hangs) {
      const [x, y, turn] = hangs, hop = Math.abs(Math.sin(t * 3.4)) * -26, low = y + this.sinks;
      this.gfx.glow(x, low, 110, GOLD, 0.35);
      this.sprite('marker', x - Math.sin(turn) * hop, low + Math.cos(turn) * hop, 1, this.how(false, WHITE, turn));
    } else if (goal) {
      const y = goal.y === undefined ? world.height(goal.x) : goal.y;
      this.gfx.glow(goal.x, y - 130, 260 + 40 * wink, GOLD, 0.5);
      this.sprite('heart-gold', goal.x, y - 330 + Math.sin(t * 5) * 22, 1.2, this.how(false, WHITE));
    }
  }

  /** [x, y, turn] of the arrow that shows where to go: over the next place, or at the edge of the picture, turned to where that place is.
   *  Over a wheel, a sled or the last place of a chapter it only hangs while that is in the picture. */
  leads() {
    const { world } = this, fixed = sign(world, this.left - 40, this.left + this.width + 40);
    if (fixed !== null) return fixed && [fixed[0], fixed[1], 0];
    const hangs = arrow(world, aim(world));
    if (!hangs) return null;
    const [x, y] = hangs, edge = clamp(x, this.left + 70, this.left + this.width - 70), k = clamp(Math.abs(x - edge) / 160, 0, 1);
    // On a narrow screen words are as wide as the screen: there it waits below them. On a wide one the buttons are lower.
    return [edge, clamp(mix(y, world.me.y - (this.height > this.width ? 230 : 400), k), this.top + 130, this.top + this.height - 130), Math.sign(edge - x) * k * Math.PI / 2];
  }

  block(block) {
    const world = this.world, open = block.opens && world.flags[block.opens] ? clamp((world.time - world.flags[block.opens]) / 1.4, 0, 1) : 0;
    if (block.push) {
      if (!block.broken) this.sprite(block.kind, block.x, block.low - block.high / 2 + 12, block.high / 214, this.how(false, null, block.turn || 0));
      return;
    }
    if (block.kind === 'ice') {
      const knot = world.knots.find(one => one.flag === block.opens), done = knot ? knot.done : open;
      if (open === 1) return;
      this.gfx.glow(block.x, block.low - 200, 420, done > 0 ? WARM : ICE, 0.25 + 0.5 * done);
      this.sprite('ice', block.x, block.low + 16, block.scale || 1, this.how(false, null, 0, (1 - 0.18 * done) * (1 - 0.85 * ease(open)), 1 - open * open));
      if (done > 0 && Math.random() < this.gone * 18) this.spark(block.x + (Math.random() - 0.5) * 200, block.low - 120 - Math.random() * 240, 0, 60, ICE, 12, 0.7);
      return;
    }
    if (block.kind === 'mist') {
      const knot = world.knots.find(one => one.flag === block.opens), left = 1 - Math.max(open, knot && !open ? knot.done * 0.4 : 0);
      if (left > 0) for (let k = 0; k < 14; k++) this.gfx.glow(block.x + Math.sin(this.time * 0.3 + k * 2.1) * 150 + (k % 3 - 1) * 90 + open * (k % 2 ? 500 : -500), block.low - 40 - (k * 47 % 420), 210 + (k % 4) * 40, [0.86, 0.92, 1], 0.15 * left * this.light[0]);
      return;
    }
    if (block.kind === 'whirl') {
      const knot = world.knots.find(one => one.flag === block.opens), left = 1 - open, wide = 1 + open * 2.4 - (knot && !open ? knot.done * 0.25 : 0);
      if (left > 0) for (let k = 0; k < 34; k++) {
        const a = this.time * (2.6 - k % 5 * 0.25) + k * 2.4, high = (k * 53 + this.time * 60) % 420;
        this.sprite('leaf' + k % 3, block.x + Math.cos(a) * (70 + high * 0.28) * wide, block.low - 20 - high + Math.sin(a) * 26, 0.7 + k % 3 * 0.16, this.how(false, null, a, 1, left * Math.min(1, (430 - high) / 80)));
      }
      return;
    }
    if (block.after) { this.sprite(block.kind, block.x, block.low + 16, block.scale || 1, this.how(false, null, 0, 1, 1 - open)); if (open > 0) this.sprite(block.after, block.x, block.low + 16, block.scale || 1, this.how(false, null, 0, 1, open)); return; }
    if (open < 0.3) this.sprite(block.kind, block.x, block.low + 16, block.scale || 1, this.how(false, null, 0, 1, 1 - open / 0.3));
  }

  /** The drawbridge: up until somebody turns the crank. */
  bridge(spot) {
    const lever = this.world.levers.find(one => one.flag === spot.needs), k = this.world.flags[spot.needs] ? 1 : lever.done, turn = 1.22 * (1 - ease(k)), long = spot.half * 2 - 6, hinge = spot.x + spot.half;
    this.cord(lever.x + 8, lever.y - 116, hinge - Math.cos(turn) * long, spot.y - Math.sin(turn) * long, 0.75);
    this.sprite('bridge', hinge, spot.y, spot.half * 2 / 556, this.how(false, null, turn));
  }

  // ---- the two of them ----------------------------------------------------------------------

  both(time) {
    const world = this.world, { me, you, scene, gesture } = world, dark = 1 - this.light[0];
    this.jolly = Math.max(0, this.jolly - time);
    if (dark > 0.08) this.gfx.glow((me.x + you.x) / 2, me.y - 150, 420, WARM, Math.min(0.5, dark * 0.75));
    if (world.sled && world.sled.rides) {
      this.sprite(this.board.ride.kind === 'umbrella' ? 'gliding' : 'sledding', world.sled.x, world.sled.y + 14, 1, this.how(false, this.skin, world.sled.tilt || 0));
      return;
    }
    if (scene && scene.pair) {
      const y = me.on ? world.top(me.on, clamp(scene.x, me.x - 40, me.x + 40)) : world.height(scene.x);
      this.shadow(scene.x, y, 1.6);
      this.sprite(this.moving(scene.pair), scene.x, y + 16, 1, this.how(false, this.skin, 0, 1 + Math.sin(this.time * 2) * 0.004));
      return;
    }
    if (gesture && gesture.meet && gesture.kind !== 'wave') {
      this.warm = Math.min(1, this.warm + time * 0.8);
      this.gfx.glow(gesture.x, me.y - 170, 430 + 40 * Math.sin(this.time * 3), WARM, 0.55 * this.warm);
      this.shadow(gesture.x, me.y, 1.3);
      if (world.carry) this.load(gesture.x - 175, me.y + 14, 0.8);
      this.sprite(this.moving(gesture.kind), gesture.x, me.y + 16, 1, this.how(gesture.face < 0, this.skin, 0, 1 + Math.sin(this.time * 2.2) * 0.005));
      if (Math.random() < time * 3) this.effects.push({ x: gesture.x + (Math.random() - 0.5) * 120, y: me.y - 280, vx: (Math.random() - 0.5) * 40, vy: -70, age: 0, long: 1.6, color: ROSE, size: 15, fall: -10 });
      return;
    }
    this.warm = Math.max(0, this.warm - time);
    if (this.joined()) {
      const x = (me.x + you.x) / 2, y = world.top(me.on || 'ground', x), wet = this.rain > 0.15;
      this.shadow(x, y, 1.6);
      this.sprite(wet ? 'shelter' + Math.floor(me.steps / 54) % 4 : ['stroll', 'three', 'four'][this.board.kids.length] + Math.floor(me.steps / 27) % 8, x, y + 16, 1, this.how(me.look < 0, this.skin));
      if (world.carry) this.load(x + (me.x - you.x) * 1.15, y - 62, 0.5);
      return;
    }
    if (!this.board.apart) this.one(you, time, -7);
    this.one(me, time, 0);
    // Between two hands that are not yet one in the other.
    if (world.offers && world.giving) {
      const x = (me.x + you.x) / 2, y = Math.min(me.y, you.y) - 172, beat = 1 + 0.16 * Math.sin(this.time * 6);
      this.gfx.glow(x, y, 130 * beat, ROSE, 0.7);
      this.sprite('heart-red', x, y + 18, 0.75 * beat, this.how(false, WHITE));
    }
    // For a moment, a sign above the one who is led now.
    if (this.signed()) this.sprite('heart-' + (me.who === 'she' ? 'plum' : 'gold'), me.x, me.y - 350 + Math.sin(this.time * 5) * 10, 1, this.how(false, WHITE, 0, 1, clamp(5 - this.time, 0, 1)));
  }

  /** The name of a picture of the two: a dance has more than one. */
  moving(name) {
    // In the round dance they turn with every step that was right.
    const { scene, tasks } = this.world;
    if (scene && scene.kind === 'hora') return name + tasks.find(one => one.kind === 'dance').got % 2;
    return MOVES[name] ? name + Math.floor(this.time * 1.7) % MOVES[name] : name;
  }

  /** Are they drawn hand in hand now? */
  joined() {
    const world = this.world, { me, you } = world;
    return world.stroll && Math.abs(you.x - me.x - world.side() * world.space() * me.look) < 16 && world.flat(you.on || 'x') && (!world.kids || world.kids.ready());
  }

  /** The children, in front of their parents; not where a picture of the two has them already. */
  kids(time) {
    const world = this.world, { gesture, scene } = world, drawn = (gesture && gesture.meet) || (scene && scene.pair) || this.joined();
    for (const kid of world.kids.list) if (kid.away === undefined && (!drawn || !world.kids.joins(kid))) this.one(kid, time, 5);
  }

  /** Is the sign above the one who is led still there? Words stay clear of it. */
  signed() { return this.time < 5 && !this.world.scene; }

  shadow(x, y, wide) { this.gfx.draw(this.art.shade, 0, 0, 64, 32, 1.7 * wide, 0, 0, 0.8, x - 54.4 * wide, y - 2, 0.55); }

  /** What is carried, somewhere else than in the arms. */
  load(x, y, scale) { this.sprite(this.world.carry.kind, x, y, scale * (this.world.carry.scale || 1), this.how(false, this.skin, this.world.carry.lean)); }

  /** One of them; `far` is where and how large, on the other bank. */
  one(b, time, back, far) {
    const world = this.world, who = b.who, moves = Math.abs(b.vx) > 30;
    this.blinks[who] -= time;
    if (this.blinks[who] < -0.13) this.blinks[who] = 2 + Math.random() * 3;
    let name = 'stand', turn = 0, tall = 1 + b.squash * 0.5;
    if (b.pose) name = b.pose;
    else if (b.turning) name = 'turn' + Math.floor(this.time * 4) % 2;
    else if (!b.on) name = b.vy < 80 ? 'jump' : 'fall';
    else if (b.pushing) name = 'push' + Math.floor(b.steps / 40) % 2;
    else if (moves) {
      name = 'walk' + Math.floor(b.steps / WALK) % 8;
      if (b.on === 'ground') turn = clamp(Math.atan((world.height(b.x + 30) - world.height(b.x - 30)) / 60), -0.5, 0.5) * 0.3;
    } else if (this.jolly > 0 || (world.gesture && world.gesture.kind === 'wave')) name = 'wave';
    else if (world.carry && b === world.me) name = 'carry';
    else { if (this.blinks[who] < 0) name = 'blink'; tall *= 1 + Math.sin(this.time * 2.4 + (who === 'he' ? 1 : 0)) * 0.006; }
    if (far) { this.shadow(b.x, far.y - 9, far.scale); this.sprite(who + '-' + name, b.x, far.y, far.scale, this.how(b.look < 0, this.skin, 0, tall)); return; }
    const y = b.y + back + (b.on === 'ground' || b.pose ? 16 : 9);
    if (b.on) this.shadow(b.x, y - 14, 1);
    this.sprite(who + '-' + name, b.x, y, 1, this.how(b.look < 0, this.skin, turn, tall));
    if (world.carry && b === world.me) {
      this.gfx.glow(b.x + b.look * 34, y - 160, 90, GOLD, 0.35);
      this.sprite(world.carry.kind, b.x + b.look * 40, y - 120, 0.62 * (world.carry.scale || 1), this.how(false, this.skin, world.carry.lean === undefined ? Math.sin(b.steps * 0.03) * 0.08 : world.carry.lean));
    }
  }

  /** Where the feet of one of them are on the board, and how large they are drawn. */
  feet(b) { return this.board.apart && b === this.world.you ? [this.shore(b.x) + 6, FAR] : [b.y, 1]; }

  /** The far bank: the river, what stands beyond it, and the one who walks there. */
  bank(time) {
    const world = this.world, { gates, levers, things } = this.board.apart, { you } = world, gfx = this.gfx, [r, g, b] = this.light, t = this.time, wide = this.width + 40, left = this.left - 20;
    const shore = x => this.shore(x), step = 40;
    for (let x = Math.floor(left / step) * step, y = shore(x); x < left + wide; x += step) {
      const next = shore(x + step), slope = (next - y) / step;
      gfx.fill(step + 1, 22, 1, slope, 0, 1, x, y - 1, 1, 0.52 * r, 0.40 * g, 0.24 * b);
      gfx.fill(step + 1, 7, 1, slope, 0, 1, x, y - 3, 1, 0.36 * r, 0.50 * g, 0.18 * b);
      y = next;
    }
    for (let k = Math.floor(left / 700); k * 700 < left + wide; k++) { const x = k * 700 + (k * 271 % 300 + 300) % 300; if (!this.pads.some(one => x > one.x0 - 60 && x < one.x1 + 60)) this.sprite('reeds', x, shore(x) + 26, 0.5, this.how(k % 2 !== 0, null, 0, 1, 1, Math.sin(t * 1.2 + x) * 0.05)); }
    this.waves(left, left + wide, 0.7, x => shore(x) + 19 + Math.sin(t * 1.3 + x * 0.012) * 2, x => world.height(x) + 20, t * 16);
    for (const one of things || []) if (Math.abs(one.x - this.x) < wide) this.sprite(one.name, one.x, shore(one.x) + 6, one.scale || FAR, this.how(one.flip));
    for (const gate of gates) {
      const open = world.flags[gate.opens] ? clamp((world.time - world.flags[gate.opens]) / 1, 0, 1) : 0;
      if (open < 1) this.sprite(gate.kind, gate.x, shore(gate.x) + 10, FAR, this.how(false, null, 0, 1, 1 - open));
      if (open && gate.after) this.sprite(gate.after, gate.x, shore(gate.x) + 10, FAR, this.how(false, null, 0, 1, open));
    }
    for (const lever of levers) {
      const lit = world.flags[lever.flag], y = shore(lever.x) + 9;
      if (!lit) gfx.glow(lever.x, y - 66, 80, GOLD, 0.25);
      if (lever.kind === 'bell') this.sprite('bell-post', lever.x, y, FAR, this.how(false, null, 0, 1, 1, (lit ? clamp(1 - (world.time - lit) / 3, 0, 1) : lever.done || 0) * 0.16 * Math.sin(t * 9)));
      else { this.sprite('post', lever.x, y, 1.25 * FAR); this.sprite('wheel', lever.x, y - 78, FAR, this.how(false, null, (lit ? 1 : lever.done || 0) * 7)); }
    }
    this.one(you, time, 0, { y: shore(you.x) + 6, scale: FAR });
  }

  /** A bridge that hangs on ropes, low in the middle. */
  span(spot) {
    const world = this.world, ready = world.has(spot), x0 = spot.x - spot.half, x1 = spot.x + spot.half, parts = Math.round(spot.half * 2 / 46), t = this.time;
    const sway = k => Math.sin(k / parts * Math.PI) * (9 + 2 * Math.sin(t * 1.6 + k * 0.5)), high = k => spot.y + sway(k) * 2.6 - 88;
    // Its beginning shines as long as they have not taken hands.
    if (world.offers === spot) this.gfx.glow(x0, spot.y - 90, 210 + 14 * Math.sin(t * 4), GOLD, 0.6);
    for (let k = 0; k < parts; k++) {
      const xa = mix(x0, x1, k / parts), xb = mix(x0, x1, (k + 1) / parts), ya = spot.y + sway(k), yb = spot.y + sway(k + 1);
      if (xb < this.left - 20 || xa > this.left + this.width + 20) continue;
      if (k && k % 2 === 0) this.cord(xa, high(k), xa, ya + 4, 0.6);
      this.cord(xa, ya + 9, xb, yb + 9, 0.7);
      if (ready || k % 4 === 0) this.sprite('slat' + k % 2, (xa + xb) / 2, (ya + yb) / 2 + 7, (xb - xa) / 50, this.how(false, null, Math.atan2(yb - ya, xb - xa)));
      this.cord(xa, high(k), xb, high(k + 1), 0.85);
    }
    for (const x of [x0 - 6, x1 + 6]) this.sprite('pillar', x, spot.y + 14, 1);
  }

  /** The bridge of stars: they come down one after the other. */
  stars(spot) {
    const world = this.world, since = world.has(spot) ? world.time - world.flags[spot.needs] : 0, t = this.time;
    for (let k = 0; k < 46; k++) {
      const x = mix(spot.x - spot.half, spot.x + spot.half, (k + 0.5) / 46), y = spot.y + 10 + Math.sin(k * 2.4) * 9;
      if (!since) { if (k % 5 === 0) this.gfx.glow(x, spot.y - 560 - (k * 71 % 160), 26, WHITE, 0.6 + 0.4 * Math.sin(t * 3 + k)); continue; }
      const come = clamp((since - k * 0.03) / 1, 0, 1), from = spot.y - 620 - (k * 71 % 160), at = mix(from, y, ease(come));
      this.gfx.glow(x, at, 44 + 10 * Math.sin(t * 4 + k * 1.3), k % 3 ? GOLD : WHITE, 0.75);
      this.gfx.glow(x, at, 15, WHITE, 1);
    }
  }

  moon(share) {
    if (!share) return;
    const x = this.left + this.width * 0.72, y = this.top + this.height * (0.42 - 0.22 * ease(share)), gfx = this.gfx;
    gfx.glow(x, y, 420, [0.62, 0.72, 1], 0.5 * share);
    for (let k = 0; k < 5; k++) gfx.glow(x, y, 88 - k * 8, [1, 0.97, 0.84], share);
  }

  rainbow(alpha) {
    // Its ends stand behind the hills; on a narrow screen it is smaller, so that both of them are seen.
    const size = Math.min(1, this.width / 1240), x = this.left + this.width * (size < 1 ? 0.5 : 0.56), y = this.low0 + this.lift * 0.75 - 412 + 255 * size;
    this.sprite('rainbow', x, y, size, this.how(false, this.light, 0, 1, alpha));
    if (this.low) return;
    for (let k = 0; k < 7; k++) {
      const shine = Math.sin(this.time * 1.1 + k * 2.4), a = Math.PI * (1.22 + 0.093 * k + 0.01 * Math.sin(this.time * 0.3 + k)), r = (548 - (k * 37 % 80)) * size;
      if (shine > 0) this.gfx.glow(x + Math.cos(a) * r, y + Math.sin(a) * r, 17 * size, BOW, shine * 0.8 * alpha);
    }
  }

  /** What the season lets fall: petals, floating seeds, leaves, fireflies at night. Rain where it rains. */
  drifts(time) {
    const { season } = this.board, night = this.light[0] < 0.7, count = this.low ? 12 : 26, flakes = this.flakes, t = this.time, gfx = this.gfx;
    while (flakes.length < count) flakes.push({ x: Math.random(), y: Math.random(), s: 0.5 + Math.random(), p: Math.random() * 7 });
    const drift = (this.x - (this.was === undefined ? this.x : this.was)) / this.width, sink = this.was === undefined ? 0 : (this.y - this.wasY) / this.height;
    this.was = this.x;
    this.wasY = this.y;
    for (let k = 0; k < count; k++) {
      const one = flakes[k], falls = night ? 0 : season === 'autumn' ? 0.075 : season === 'spring' ? 0.05 : -0.008;
      one.x = (one.x - drift * (0.8 + one.s * 0.4) + time * (0.02 * Math.sin(t * 0.8 + one.p) + (night ? 0 : 0.012)) + 4) % 1;
      one.y = (one.y - sink * 0.8 + time * (falls * one.s + 0.012 * Math.sin(t * 0.9 + one.p * 2)) + 4) % 1;
      const x = this.left + one.x * this.width, y = this.top + one.y * this.height;
      if (night) { const glow = 0.5 + 0.5 * Math.sin(t * 2.2 + one.p * 3); if (season === 'summer' && glow > 0.1) { gfx.glow(x, y, 34, [0.86, 1, 0.42], 0.7 * glow); gfx.glow(x, y, 9, [1, 1, 0.8], glow); } }
      else if (season === 'autumn') this.sprite('leaf' + k % 3, x, y, 0.42 + 0.26 * one.s, this.how(false, null, t * (0.5 + one.s * 0.6) + one.p, 0.55 + 0.45 * Math.sin(t * 2 + one.p)));
      else if (season === 'spring') gfx.fill(11 * one.s, 7 * one.s, Math.cos(t + one.p), Math.sin(t + one.p), -Math.sin(t + one.p), Math.cos(t + one.p), x, y, 0.85, 0.99, 0.80, 0.87);
      else gfx.glow(x, y, 8 + 4 * one.s, WHITE, 0.5);
    }
    if (this.rain > 0.02) {
      const drops = Math.round((this.low ? 40 : 80) * this.rain);
      for (let k = 0; k < drops; k++) {
        const speed = 1.5 + (k % 5) * 0.16, y = ((k * 0.618 + t * speed) % 1) * (this.height + 80) - 40, x = ((k * 0.3819 - this.x / this.width * 0.9 + (y / this.height) * -0.10) % 1 + 1) % 1 * this.width;
        gfx.fill(2.6, 46, 1, 0, -0.10, 1, this.left + x, this.top + y, 0.45, 0.80, 0.90, 1);
      }
    }
  }

  /** Snow in front of everything; in a storm it flies sideways. */
  weather(time, storm) {
    if (!this.snowy) return this.drifts(time);
    const count = Math.round((this.low ? 26 : 60) * (1 + storm * (this.low ? 1 : 1.6))), flakes = this.flakes;
    while (flakes.length < count) flakes.push({ x: Math.random(), y: Math.random(), s: 0.5 + Math.random(), p: Math.random() * 7 });
    const drift = (this.x - (this.was === undefined ? this.x : this.was)) / this.width, sink = this.was === undefined ? 0 : (this.y - this.wasY) / this.height;
    this.was = this.x;
    this.wasY = this.y;
    for (let k = 0; k < count; k++) {
      const flake = flakes[k];
      flake.y = (flake.y - sink * 0.8 + time * (0.09 + storm * 0.22) * flake.s + 2) % 1;
      flake.x = (flake.x - drift * (0.8 + flake.s * 0.4) + time * (0.02 * Math.sin(this.time + flake.p) - storm * 0.75 * flake.s) + 4) % 1;
      const x = this.left + flake.x * this.width, y = this.top + flake.y * this.height, size = 9 + 9 * flake.s;
      if (storm > 0.25) this.gfx.draw(this.gfx.light || this.art.dot, 0, 0, 128, 128, size * (1 + storm * 4) / 64, -size * storm / 64, 0, size / 64, x, y, 0.8, true, 1, 1, 1);
      else this.gfx.glow(x, y, size, WHITE, 0.85);
    }
  }

  particles(time) {
    let kept = 0;
    for (const spark of this.effects) {
      if ((spark.age += time) >= spark.long) continue;
      this.effects[kept++] = spark;
      spark.vy += spark.fall * time;
      spark.x += spark.vx * time;
      spark.y += spark.vy * time;
      const t = spark.age / spark.long;
      this.gfx.glow(spark.x, spark.y, spark.size * (1.6 - t), spark.color, 1 - t);
    }
    this.effects.length = kept;
  }

  /** Where a place of the board is on the page, in CSS pixels. */
  spot(x, y) {
    const k = this.scale / (this.wide / innerWidth);
    return [(x - this.left) * k, (y - this.top) * k];
  }
}

// The two of them: how the other one comes along, how they help each other and how they show that they care.
//
// `you` walks straight to `me` where the way between them is open. Where it is not, it does what `me` has just done:
// the way of `me` is written down in `trail`, jumps and all, and `you` goes along it a little later. So it can follow
// everywhere, and never has to be waited for or saved. It never stays right behind `me`, where it could not be seen.
import { clamp, ease, mix } from '../core/random.js';
import { Apart } from './apart.js';

const GAP = 130, HURRY = 520, GRID = 7;
const ROOM = 108;                     // nearer than this one of them hides the other
const HALF = 34;                      // half of the distance between them, when they stand side by side

export const BRIDGES = ['bridge', 'span', 'stars'];

export class Couple extends Apart {
  person(who, x) {
    return { who, x, y: this.height(x), vx: 0, vy: 0, on: 'ground', look: 1, air: 0, wish: 9, squash: 0, springs: 0, jumped: false, pushing: null, turning: null, rest: 0, steps: 0, pose: null };
  }

  /** From here on nothing old is followed. */
  meetEachOther() {
    this.gap = this.board.gap || GAP;
    this.trail = [];
    this.waits = false;
    this.stroll = false;
    this.gesture = this.scene = this.lost = null;
  }

  /** The cliffs of the board: steep ground that is not the side of a hollow. */
  steep() {
    const { ground, waters } = this.board, out = [];
    for (let k = 1; k < ground.length; k++) {
      const [x0, y0] = ground[k - 1], [x1, y1] = ground[k];
      if (Math.abs(y1 - y0) > 120 && Math.abs(y1 - y0) > 2 * (x1 - x0) && !waters.some(one => one.x0 < x1 + 60 && one.x1 > x0 - 60)) out.push([x0, x1]);
    }
    return out;
  }

  /** Is the way open on the ground between two places? */
  open(x0, x1) {
    if (x0 > x1) [x0, x1] = [x1, x0];
    for (const [from, to] of this.cliffs || (this.cliffs = this.steep())) if (from < x1 && to > x0) return false;
    for (const one of this.board.waters) if (one.x0 < x1 && one.x1 > x0 && !this.over((one.x0 + one.x1) / 2)) return false;
    for (const block of this.blocks) if (this.solid(block) && !block.locked && block.x + block.half > x0 && block.x - block.half < x1) return false;
    return true;
  }

  level() {
    const { me, you } = this;
    if (!me.on || !you.on) return false;
    return this.flat(me.on) && this.flat(you.on) ? this.open(me.x, you.x) : me.on === you.on;
  }

  /** The bridge at x, if there is one now. */
  over(x) { return this.spots.find(one => BRIDGES.indexOf(one.kind) >= 0 && Math.abs(x - one.x) < one.half && this.has(one)) || null; }
  /** Ground, and bridges that go on from it. */
  flat(on) { return on === 'ground' || BRIDGES.indexOf(on.kind) >= 0; }

  /** Near enough for a gesture. */
  close(reach = Math.max(300, this.gap + 130)) {
    return this.level() && Math.abs(this.me.x - this.you.x) < reach && Math.abs(this.me.y - this.you.y) < 60;
  }

  /** How far from each other they walk hand in hand: with children between them there is more room. */
  space() { return [HALF * 2, 160, 214][this.board.kids.length]; }

  // ---- coming along ---------------------------------------------------------------------------

  follow(t) {
    const { me, you } = this;
    you.pushing = null;
    if (this.held) return this.held.lead(t);
    if (this.waits) {
      // Also when the first one jumps over the end of the bridge and runs on.
      if (me.x > you.x - this.gap - 40) this.waits = false;
      you.vx = 0;
      you.look = Math.sign(me.x - you.x) || you.look;
      this.trail.length = 0;
      return;
    }
    // Too far behind to find the way: it comes out of the snow next to the first one.
    if (me.on === 'ground' && Math.abs(me.x - you.x) > 1300) { Object.assign(you, { x: me.x - GAP * me.look, y: this.height(me.x - GAP * me.look), on: 'ground', vx: 0, vy: 0 }); this.trail.length = 0; }
    if (this.level()) this.trail.length = 0;
    else {
      const last = this.trail[this.trail.length - 1];
      if (!last || Math.hypot(last.x - me.x, last.y - me.y) > GRID || last.on !== me.on) {
        this.trail.push({ x: me.x, y: me.y, on: me.on, speed: Math.hypot(me.vx, me.vy), s: last ? last.s + Math.hypot(last.x - me.x, last.y - me.y) : 0 });
      }
    }
    // A jump on open ground, or on a bridge, is not repeated: it walks on below.
    const below = !me.on && you.on && this.flat(you.on) && me.y > this.top(this.over(me.x) || 'ground', me.x) - 340 && this.open(me.x, you.x);
    if (this.trail.length && !below) this.trace(t);
    else this.near(t);
  }

  /** Can it stand there? */
  free(x, on) {
    if (on !== 'ground') return Math.abs(x - on.x) <= on.half + 8;
    if (x < this.board.left || x > this.board.right) return false;
    for (const one of this.board.waters) if (x > one.x0 - 30 && x < one.x1 + 30) return false;
    for (const block of this.blocks) if (this.solid(block) && Math.abs(block.x - x) < block.half + HALF) return false;
    return true;
  }

  /** A place next to `me`, on the side where x is if that can be, or null when there is none. */
  besides(x, on) {
    const { me } = this, side = Math.abs(x - me.x) > 12 ? Math.sign(x - me.x) : -me.look, reach = to => this.free(to, on) && (on !== 'ground' || this.open(x, to));
    if (reach(me.x + side * ROOM)) return me.x + side * ROOM;
    if (reach(me.x - side * ROOM)) return me.x - side * ROOM;
    if (on === 'ground') return null;
    return me.x > on.x ? on.x - on.half : on.x + on.half;
  }

  /** How fast it runs after the other one: faster when it is far behind. */
  hurry(far) { return HURRY + clamp(far - 300, 0, 400); }

  /** Straight to the other one; `gap` is how near. */
  near(t, gap = this.stroll ? 0 : this.me.pushing ? 84 : this.gap) {
    const { me, you } = this;
    let far = me.x - you.x;
    if (this.stroll) far = me.x + this.side() * this.space() * me.look - you.x;
    if (me.pushing) far = me.x - gap - you.x;
    const free = this.stroll || me.pushing ? 5 : gap;
    if (Math.abs(far) > free + (you.goes || this.stroll || me.pushing ? 0 : 45)) you.goes = true;
    if (Math.abs(far) <= free) you.goes = false;
    let goal = you.goes ? Math.sign(far) * clamp((Math.abs(far) - free) * 5 + 40, 0, Math.max(this.hurry(Math.abs(far)), Math.abs(me.vx) * 1.1)) : 0;
    // Hand in hand it walks exactly with the other one: behind by a step, the hands could not meet.
    // With children between them the way to its side is longer.
    const hurry = this.kids ? HURRY * 1.5 : HURRY;
    if (this.stroll) goal = me.vx + clamp(far * 9, -hurry, hurry);
    // It steps aside when it would be hidden; not while the other one only runs past.
    if (!you.goes && !this.stroll && !me.pushing && me.on && Math.abs(far) < ROOM - 6 && Math.abs(me.y - you.y) < 200 && Math.abs(me.vx) < 160) {
      const to = this.besides(you.x, you.on);
      if (to !== null && Math.abs(to - you.x) > 5) goal = Math.sign(to - you.x) * clamp(Math.abs(to - you.x) * 6 + 60, 0, 340);
    }
    you.vx += clamp(goal - you.vx, -3400 * t, 3400 * t);
    const flat = this.flat(you.on), { next } = flat ? this.stop(you, you.x + you.vx * t) : { next: you.x + you.vx * t };
    you.steps += Math.abs(next - you.x);
    you.x = next;
    if (flat) you.on = this.over(you.x) || 'ground';
    else you.x = clamp(you.x, you.on.x - you.on.half, you.on.x + you.on.half);
    you.y = this.top(you.on, you.x);
    if (me.pushing && Math.abs(far) < 30) you.pushing = me.pushing;
    if (you.goes) you.look = Math.sign(far); else if (Math.abs(me.x - you.x) > 20) you.look = this.stroll || me.pushing ? me.look : Math.sign(me.x - you.x);
  }

  /** The way of the other one, step by step. */
  trace(t) {
    const { me, you, trail } = this, last = trail[trail.length - 1];
    // It keeps its distance on the way too, wherever it can stand.
    if (you.on && last.s - trail[0].s + Math.hypot(trail[0].x - you.x, trail[0].y - you.y) < this.gap) { you.vx = 0; you.look = Math.sign(me.x - you.x) || you.look; return; }
    // It jumps after the other one has landed, not together with it.
    if (you.on && !trail[0].on && !me.on && last.s - trail[0].s < 620) { you.vx = 0; you.look = Math.sign(me.x - you.x) || you.look; return; }
    const hurry = this.hurry(last.s - trail[0].s);
    let left = (you.on && trail[0].on ? hurry : Math.max(300, trail[0].speed * 1.08) * hurry / HURRY) * t;
    const x = you.x, y = you.y;
    // `leap` moves the end of a jump, so that it lands next to the other one.
    if (you.leap) you.x -= you.leap.now;
    while (trail.length && left > 0) {
      // On its feet only the way along counts: what it stands on may be lower or higher now than it was for the other one.
      const next = trail[0];
      if (you.on && Math.abs(next.x - you.x) < 30 && Math.abs(next.y - you.y) > 60) you.on = null;
      const rise = you.on ? 0 : next.y - you.y, far = Math.hypot(next.x - you.x, rise);
      if (far > left) { you.x += (next.x - you.x) * left / far; you.y += rise * left / far; left = 0; break; }
      if (!you.on && next.on) { you.springs = 0; you.squash = -0.12; if (next.on.floats) next.on.dip += 10; }
      if (you.on && !next.on) { you.springs = 5; you.leap = this.leap(); }
      Object.assign(you, { x: next.x, y: next.y, on: next.on });
      left -= far;
      trail.shift();
    }
    if (you.leap) {
      const leap = you.leap;
      leap.now = you.on ? leap.far : leap.far * ease(clamp(1 - ((trail.length ? leap.s - trail[0].s : 0) / leap.long), 0, 1));
      you.x += leap.now;
      if (you.on) you.leap = null;
    }
    you.vx = (you.x - x) / t;
    you.vy = (you.y - y) / t;
    you.steps += Math.abs(you.x - x);
    if (Math.abs(you.x - x) > 0.2) you.look = Math.sign(you.x - x);
    if (you.on) you.y = this.top(you.on, you.x);
  }

  /** A jump begins: where does it end, and is somebody standing there? */
  leap() {
    const { me, trail } = this, end = trail.findIndex((one, k) => k > 0 && one.on);
    if (end < 0) return null;
    const land = trail[end], to = me.on === land.on && Math.abs(me.x - land.x) < ROOM - 6 ? this.besides(land.x, land.on) : null;
    return to === null ? null : { far: to - land.x, s: land.s, long: Math.max(1, land.s - trail[0].s), now: 0 };
  }

  // ---- lost in deep snow or water ------------------------------------------------------------

  /** Whoever falls in is pulled out: both of them stand on safe ground again. */
  lose(to, what) {
    this.lost = { t: 0, to: to === undefined ? this.safe : to };
    this.stroll = false;
    this.tell(what || (to === undefined ? 'splash' : 'helped'), this.me);
  }

  found(t) {
    const lost = this.lost, { me, you } = this;
    lost.t += t;
    if (lost.t > 0.45 && !lost.moved) {
      lost.moved = true;
      Object.assign(me, { x: lost.to, y: this.height(lost.to), vx: 0, vy: 0, on: 'ground', look: 1, jumped: false });
      Object.assign(you, { x: lost.to - ROOM, y: this.height(lost.to - ROOM), vx: 0, vy: 0, on: 'ground', look: 1 });
      you.leap = null;
      this.trail.length = 0;
      if (this.kids) this.kids.gather(lost.to);
      if (this.board.apart) you.x = lost.to + 240;
    }
    if (lost.t > 0.95) this.lost = null;
  }

  // ---- gestures -------------------------------------------------------------------------------

  /** On which side of `me` the other one belongs in the pictures of two: he is on the right when they look to the right. */
  side() { return this.me.who === 'she' ? 1 : -1; }

  /** Before a hanging bridge, and on it, the other one holds out a hand until it is taken. */
  offer() {
    const { me, you } = this, near = this.board.solo || this.board.apart ? null : this.heart(), quiet = near && near.what === 'hands' && this.close() && Math.abs(me.vx) < 60 && Math.abs(you.vx) < 60 && you.on && this.flat(you.on);
    this.offers = near && near.what === 'hands' ? near.thing : null;
    if (quiet) {
      this.giving = true;
      you.pose = 'turn0';
      you.look = Math.sign(me.x - you.x) || 1;
      // With the heart held and no way to go, both of them are ready and wait for the first step.
      me.pose = this.asks.love && !this.asks.way && !this.carry ? 'turn0' : null;
      if (me.pose) me.look = -you.look;
    } else if (this.giving) { this.giving = false; me.pose = you.pose = null; }
  }

  /** The heart held: walking they take hands, standing they do what this chapter has taught them. Arms that carry something put it down for that. */
  tender(ask) {
    const near = this.stroll ? null : this.heart(), knot = near && near.what === 'gesture' ? near.thing : null;
    if (this.board.apart) {
      if (!this.tired && this.me.on && !ask.way && Math.abs(this.me.vx) < 60) this.greet(knot);
      return;
    }
    if (this.tired || this.busy || !this.close() || !this.me.on || !this.flat(this.me.on)) { this.stroll = false; return; }
    if (ask.way && !knot) {
      if (!this.board.holds) { if (this.time - (this.early || -99) > 9) { this.early = this.time; this.tell('early', this.me); } return; }
      const ahead = this.me.x + ask.way * (this.board.kids.length ? this.space() + 110 : 150);
      if (!this.stroll) this.tell('hands', this.me);
      this.stroll = this.open(this.me.x, ahead) && !this.stop(this.me, ahead).hit;
      return;
    }
    this.stroll = false;
    if (Math.abs(this.me.vx) > 60 || (near && near.what === 'hands')) return;
    this.gesture = { kind: knot ? knot.gesture : this.board.gesture || 'hug', knot, t: 0, face: this.you.x >= this.me.x === (this.me.who === 'she') ? 1 : -1 };
    this.me.vx = this.you.vx = 0;
  }

  hold(t, ask) {
    if (this.gesture.kind === 'wave') return this.waving(t, ask);
    const g = this.gesture, { me, you } = this, goal = me.x + g.face * this.side() * HALF * 1.5;
    const far = goal - you.x;
    if (!g.meet && (Math.abs(far) > 6 || (this.kids && !this.kids.ready()))) {
      you.vx = Math.sign(far) * 330;
      you.look = Math.sign(far);
      you.x += clamp(far, -330 * t, 330 * t);
      you.steps += Math.min(Math.abs(far), 330 * t);
      you.y = this.top(this.over(you.x) || 'ground', you.x);
      if (Math.abs(far) <= 6) you.vx = 0;
      if (!ask.love) this.gesture = null;
      return;
    }
    if (!g.meet) { g.meet = true; you.vx = 0; me.look = Math.sign(you.x - me.x) || 1; you.look = -me.look; g.x = (me.x + you.x) / 2; this.tell('gesture', { x: g.x, y: me.y, kind: g.kind }); }
    g.t += t;
    me.wish = 9;
    if (g.knot && !this.flags[g.knot.flag]) {
      if (ask.love) g.knot.done = Math.min(1, g.knot.done + t / g.knot.time);
      if (g.knot.done === 1) { g.free = g.t + 1.5; this.tell('melt', g.knot); this.set(g.knot.flag, g.knot); }
    }
    if (g.free ? g.t > g.free : (!ask.love || ask.way) && g.t > (ask.way ? 0.25 : 0.8)) { this.gesture = null; this.tired = !ask.way; }
  }

  // ---- helping each other -----------------------------------------------------------------------

  /** A list of moments: [seconds, k => what happens, k from 0 to 1]. */
  begin(moments, more) {
    this.you.leap = null;
    this.stroll = false;
    this.me.vx = this.you.vx = 0;
    this.scene = Object.assign({ moments, at: 0, t: 0 }, more);
  }

  play(t) {
    const scene = this.scene;
    scene.t += t;
    const [long, run] = scene.moments[scene.at], k = long ? clamp(scene.t / long, 0, 1) : 1;
    run(k, t);
    if (k < 1 || (scene.wait && scene.wait())) return;
    scene.t = 0;
    scene.at++;
    if (this.scene !== scene || scene.at < scene.moments.length) return;
    this.scene = null;
    this.me.pose = this.you.pose = null;
    this.me.wish = 9;
  }

  /** Somebody walks to x; gives true when there. */
  stride(who, x, t, speed = 300) {
    const far = x - who.x;
    if (Math.abs(far) < 4) { who.vx = 0; return true; }
    who.look = Math.sign(far);
    who.vx = who.look * speed;
    who.x += clamp(far, -speed * t, speed * t);
    who.steps += Math.min(Math.abs(far), speed * t);
    who.y = this.top(who.on || 'ground', who.x);
    return false;
  }

  /** Two people walk to their places; the scene goes on when both are there. */
  places(list) {
    let ready = false;
    const scene = [2.5, (k, t) => { ready = list.map(([who, x]) => this.stride(who, x, t)).every(Boolean); if (ready || k === 1) this.scene.t = 9; }];
    return scene;
  }

  /** A wall too high for one: he makes a step of his hands, she goes up and pulls him after her. */
  boost(wall) {
    const { me, you } = this;
    if (!this.close()) return;
    const she = me.who === 'she' ? me : you, he = me.who === 'she' ? you : me;
    const side = Math.sign(wall.x - me.x) || 1, edge = wall.x - side * wall.half, low = this.height(edge - side * 60), top = wall.top;
    const foot = edge - side * 56, hands = foot + side * 36;
    const at = (who, x, y, pose, look = side) => Object.assign(who, { x, y, pose, look, on: null, vx: 0, vy: 0 });
    const climb = (k, steps) => 'climb' + (Math.floor(k * steps) % 2);
    this.begin([
      this.places([[he, foot], [she, foot - side * 78]]),
      [0.3, () => { at(he, foot, low, 'step'); she.look = side; }],
      [0.35, k => { const e = ease(k); at(she, mix(foot - side * 78, hands, e), low - 88 * e - Math.sin(k * 3.14) * 34, 'jump'); }],
      [0.75, k => at(she, mix(hands, edge - side * 8, k), mix(low - 88, top + 6, k), climb(k, 5))],
      [0.25, k => { he.pose = 'stand'; at(she, mix(edge - side * 8, edge + side * 62, ease(k)), top - Math.sin(k * 3.14) * 16, 'jump'); }],
      [0.35, () => at(she, edge + side * 66, top, 'reach', -side)],
      [0.7, k => at(he, edge - side * 16, mix(low, top + 40, ease(k)), 'hang')],
      [0.3, k => { at(he, mix(edge - side * 16, edge + side * 62, ease(k)), mix(top + 40, top, ease(k)), 'jump'); at(she, mix(edge + side * 66, edge + side * 168, k), top, null, side); she.vx = 200 * side; }],
      [0.1, () => { for (const who of [she, he]) Object.assign(who, { on: wall, y: top, pose: null, vx: 0, vy: 0, look: side }); this.trail.length = 0; this.trying = 0; }],
    ], { kind: 'boost' });
    this.tell('boost', wall);
  }

  /** One holds the crank, the other goes over and ties the bridge. */
  cross(lever) {
    const { me, you } = this;
    me.vx = 0;
    this.begin([
      [9, (k, t) => { me.turning = lever; you.on = 'ground'; const there = this.stride(you, lever.x2, t, RUNS); if (you.x > lever.over[0] && you.x < lever.over[1]) you.y = lever.y; if (there) this.scene.t = 9; }],
      [0.8, () => { me.turning = lever; you.turning = lever; you.look = 1; }],
      [0.2, () => { me.turning = you.turning = null; if (!this.flags[lever.flag]) { this.tell('pulled', lever); this.set(lever.flag, lever); this.waits = true; } }],
    ], { kind: 'cross' });
    this.tell('cross', lever);
  }

  board_(sled) {
    const { me, you } = this;
    if (!this.close(500)) return;
    this.begin([
      this.places([[me, sled.x - 30], [you, sled.x - 90]]),
      [0.1, () => { sled.rides = true; sled.vx = 240; this.tell('ride', sled); }],
    ], { kind: 'board' });
  }

  /** They stand hand in hand for the picture. */
  remember(find) {
    const { me, you } = this, she = me.who === 'she' ? me : you, he = she === me ? you : me;
    find.got = this.time;
    this.begin([
      ...(this.board.apart ? [] : [this.places([[she, find.x - 48], [he, find.x + 48]])]),
      [0.7, () => { she.look = 1; he.look = -1; if (this.board.apart) { me.pose = you.pose = 'wave'; me.look = you.look = 1; } else this.scene.pair = find.pair || this.board.shows || 'hands'; this.scene.x = find.x; }],
      [1.3, k => { if (k > 0.05 && !find.told) { find.told = true; this.tell('memory', find); } }],
    ], { kind: 'memory' });
  }

  sit(seat) {
    const { me, you } = this, she = me.who === 'she' ? me : you, he = she === me ? you : me;
    if (!this.board.apart && !this.close()) return;
    this.begin([
      this.board.apart ? [0.1, () => {}] : this.places([[she, seat.x - 30], [he, seat.x + 40]]),
      [1, () => { if (this.board.apart) { me.pose = you.pose = 'wave'; me.look = you.look = 1; } else this.scene.pair = seat.pair || 'sitting'; this.scene.x = seat.x; if (!seat.told) { seat.told = true; this.tell('sit', seat); this.set(seat.flag, seat); } }],
      [1e9, () => { this.scene.t = 0; }],
    ], { kind: 'sit' });
  }
}

const RUNS = 330;

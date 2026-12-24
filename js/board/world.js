// The life of a board: the ground, what stands on it, how the two of them move and what they do for each other.
// It knows nothing of pictures or sounds: it tells `listener` what happens. Boards are made in builder.js.
//
// The player moves `me`; `you` comes along by itself (see couple.js). Everything that can change is kept in `flags`:
// ice melts, a gate opens or a mission ends when a flag is set.
import { clamp, mix } from '../core/random.js';
import { Couple } from './couple.js';
import { Kids } from './kids.js';
import { task } from './tasks.js';

const GRAVITY = 2400, JUMP = 1030, PUSH = 175, FALL = 1150;
const LATE = 0.13, EARLY = 0.16;      // a jump asked for a bit too late or too early still counts
const EDGE = 24, STEP = 1 / 120;
const PATIENCE = 26;                  // seconds without progress until a hint; after four hints it is done for them
export const RUN = 430, BODY = 34;

export class World extends Couple {
  constructor(board, listener) {
    super();
    this.board = board;
    this.tell = listener;
    this.time = this.left = 0;
    this.flags = {};
    const copy = list => list.map(one => Object.assign({}, one)), stand = one => { if (one.y === undefined) one.y = this.height(one.x); return one; };
    this.spots = copy(board.spots).map(spot => Object.assign(spot, { y: spot.y === undefined ? this.height(spot.x) : spot.y, dip: 0 }));
    this.blocks = copy(board.blocks);
    for (const block of this.blocks) this.settle(block);
    this.hearts = [];
    for (const [x, high, count, wide, rise, color, level] of board.hearts) {
      for (let k = 0; k < count; k++) {
        const t = count > 1 ? k / (count - 1) : 0.5, px = x - wide / 2 + wide * t;
        this.hearts.push({ x: px, y: (level === undefined ? this.height(px) : level) - high - rise * 4 * t * (1 - t), color, taken: false });
      }
    }
    this.count = 0;
    this.people = copy(board.people).map(stand).map(person => Object.assign(person, { line: 0, age: 0, heard: false, told: person.lines }));
    this.items = copy(board.items).map(stand).map(item => Object.assign(item, { hx: item.x, hy: item.y, used: false }));
    this.targets = copy(board.targets).map(stand).map(target => Object.assign(target, { got: 0, holds: [] }));
    this.levers = copy(board.levers).map(stand).map(lever => Object.assign(lever, { done: 0 }));
    this.knots = copy(board.knots).map(stand).map(knot => Object.assign(knot, { done: 0 }));
    this.finds = copy(board.finds).map(stand);           // memories and notes
    this.bumps = copy(board.bumps).map(stand);
    this.mission = board.mission ? { state: 'wait', idle: 0, hints: 0 } : null;
    this.carry = null;
    this.voice = null;                // who speaks now
    this.safe = this.far = board.start;
    this.trying = 0;                  // how long they try to get farther
    this.me = this.person(board.lead, board.start);
    this.you = this.person(board.lead === 'she' ? 'he' : 'she', board.start + (board.apart ? 300 : -110));
    this.sled = board.ride ? { x: board.ride.x0, y: this.height(board.ride.x0), vx: 0, vy: 0, air: false, rides: false, over: false } : null;
    this.meetEachOther();
    this.kids = board.kids.length ? new Kids(this, board.kids) : null;
    this.asks = {};
    this.offers = null;               // the hanging bridge before which one of them holds out a hand
    this.held = this.busy = null;     // the task that moves the other one; the task that leaves no time for gestures
    this.tasks = board.tasks.map(plan => task(this, plan));
  }

  /** The ground: smooth steps between the points of the board. */
  height(x) {
    const points = this.board.ground;
    let low = 0, high = points.length - 1;
    while (high - low > 1) { const middle = (low + high) >> 1; if (points[middle][0] <= x) low = middle; else high = middle; }
    const a = points[low], b = points[high], t = clamp((x - a[0]) / (b[0] - a[0]), 0, 1);
    return mix(a[1], b[1], t * t * (3 - 2 * t));
  }

  settle(block) {
    block.low = this.height(block.x);
    block.top = block.low - block.high;
  }

  has(thing) { return (!thing.needs || Boolean(this.flags[thing.needs])) && !(thing.gone && this.flags[thing.gone]); }
  solid(block) { return this.has(block) && !block.broken && !(block.opens && this.flags[block.opens]); }

  set(flag, thing) {
    if (!flag || this.flags[flag]) return;
    this.flags[flag] = this.time + 0.001;
    this.trying = 0;
    this.tell('flag', thing || this.me, flag);
    const goals = this.board.goals;
    if (this.mission && goals.some(goal => goal.flag === flag)) { this.mission.idle = 0; this.mission.hints = 0; }
    for (const goal of goals) if (goal.all && !this.flags[goal.flag] && goal.all.every(one => this.flags[one])) this.set(goal.flag, thing);
    if (this.mission && this.mission.state !== 'done' && goals.every(goal => this.flags[goal.flag])) {
      this.mission.state = 'done';
      this.set(this.board.mission.id, thing);
      const at = this.board.mission.at;
      this.tell('finish', at === undefined ? this.me : { x: at, y: this.height(at) });
    }
  }

  top(on, x) {
    if (on === 'ground') return this.height(x);
    return on.high === undefined ? on.y + on.dip : on.top;
  }

  /** How hard it snows and blows at x, from 0 to 1. */
  storm(x, kind) {
    let strong = 0;
    for (const one of this.board.storms) {
      if (kind && (one.kind || 'snow') !== kind) continue;
      let left = 1;
      if (one.calm) left = 1 - (this.flags[one.calm] ? clamp((this.time - this.flags[one.calm]) / 2.5, 0, 1) : 0);
      if (one.by) left *= 1 - 0.8 * this.levers.filter(lever => lever.group === one.by && this.flags[lever.flag]).length / this.levers.filter(lever => lever.group === one.by).length;
      strong = Math.max(strong, left * (one.share || 1) * clamp((x - one.x0) / 700, 0, 1) * clamp((one.x1 - x) / 700, 0, 1));
    }
    for (const one of this.tasks) if (one.storm && !this.flags[one.flag]) strong = Math.max(strong, one.storm(x, kind));
    return strong;
  }

  step(time, ask) {
    let rest = Math.min(time, 0.1) + this.left;
    while (rest >= STEP) {
      this.time += STEP;
      this.move(STEP, ask);
      if (this.kids) this.kids.step(STEP);
      for (const one of this.tasks) if (!this.flags[one.flag]) one.step(STEP, ask);
      if (ask.pressed || ask.acted) ask = Object.assign({}, ask, { pressed: false, acted: false });
      rest -= STEP;
    }
    this.left = rest;
  }

  move(t, ask) {
    const b = this.me;
    this.squash(b, t);
    this.squash(this.you, t);
    for (const spot of this.spots) if (spot.floats) spot.dip += (((b.on === spot ? 14 : 0) + (this.you.on === spot ? 12 : 0)) - spot.dip) * (1 - Math.exp(-t * 5));
    this.roll(t);
    if (!ask.love) this.tired = false;
    this.asks = ask;
    this.offer();
    if (this.lost) return this.found(t);
    if (this.scene) { this.play(t); return this.gather(); }
    if (this.sled && this.sled.rides) { this.slide(t, ask); return this.gather(); }
    if (this.gesture) { this.hold(t, ask); return; }
    b.wish = ask.pressed ? 0 : b.wish + t;
    if (ask.acted) this.act();
    if (this.scene) return;
    this.turn(t, ask);
    if (ask.love && !b.turning) this.tender(ask);
    else this.stroll = false;
    this.walk(t, ask);
    this.fly(t, ask);
    (this.board.apart ? this.along(t) : this.follow(t));
    this.gather();
    this.meet(t, ask);
  }

  squash(b, t) {
    b.springs += (-b.squash * 420 - b.springs * 17) * t;
    b.squash += b.springs * t;
  }

  // ---- moving -------------------------------------------------------------------------------

  /** Cranks, lanterns and whatever else is worked by holding the action. */
  turn(t, ask) {
    const b = this.me;
    b.turning = null;
    for (const lever of this.levers) {
      if (this.flags[lever.flag] || !this.has(lever)) continue;
      if (!ask.act || !b.on || !this.beside(lever, 80)) { if (lever.crew) lever.done = Math.max(0, lever.done - t * 1.5); continue; }
      if (b.turning) continue;
      b.turning = lever;
      b.look = Math.sign(lever.x - b.x) || b.look;
      lever.done = Math.min(1, lever.done + t / lever.time);
      this.tell('turn', lever);
      if (lever.done < 1) continue;
      // The key that is still held does not begin a hug.
      this.tired = true;
      if (lever.crew) this.cross(lever);
      else { this.tell('pulled', lever); this.set(lever.flag, lever); }
    }
    if (!b.turning && b.on && ask.act) for (const one of this.tasks) if (!this.flags[one.flag] && !b.turning && (b.turning = one.turns(t))) b.look = Math.sign(b.turning.x - b.x) || b.look;
  }

  /** What stands in front of somebody at x who goes to `next`. */
  stop(b, next) {
    let hit = null;
    for (const block of this.blocks) {
      if (!this.solid(block)) continue;
      const wide = block.half + BODY - 6;
      if (Math.abs(block.x - next) >= wide || b.y <= block.top + 20 || b.y - 260 > block.low) continue;
      const side = Math.sign(block.x - b.x) || 1;
      if ((next - b.x) * side < 0) continue;
      next = side > 0 ? Math.min(next, Math.max(b.x, block.x - wide)) : Math.max(next, Math.min(b.x, block.x + wide));
      hit = block;
    }
    return { next, hit };
  }

  walk(t, ask) {
    const b = this.me;
    if (ask.way) b.look = ask.way;
    const wind = 1 - 0.28 * Math.max(this.storm(b.x, 'snow'), 0.4 * this.storm(b.x, 'rain')), goal = b.turning ? 0 : ask.way * (this.stroll ? 215 : RUN * wind);
    const pull = (b.on ? (ask.way ? 2900 : 3600) : ask.way ? 2000 : 900) * t;
    b.vx += clamp(goal - b.vx, -pull, pull);
    let { next, hit } = this.stop(b, b.x + b.vx * t);
    b.pushing = null;
    if (hit && hit.push && !hit.locked && b.on === 'ground' && ask.way === Math.sign(hit.x - b.x) && ask.way > 0) {
      // Too heavy for one: it moves when both of them push.
      b.pushing = hit;
      const both = this.you.on === 'ground' && Math.abs(this.you.x - b.x) < 125 && this.you.x < b.x;
      b.vx = both ? PUSH : 0;
      if (both) {
        hit.x += PUSH * t;
        hit.turn = (hit.turn || 0) + PUSH * t / (hit.high / 2);
        this.settle(hit);
        this.tell('push', hit);
        this.trying = 0;
        if (hit.x >= hit.mark) { hit.locked = true; hit.vx = PUSH; this.tell('rolls', hit); }
      }
      next = hit.x - hit.half - BODY + 6;
    } else if (hit) {
      b.vx = 0;
      if (ask.way) this.bump = { block: hit, at: this.time };
    }
    // The steep side of a hollow cannot be climbed.
    if (b.on === 'ground' && (this.height(next) - b.y) < -14 && Math.abs(next - b.x) < 12) { next = b.x; b.vx = 0; }
    // The hanging bridge sways: it is crossed only hand in hand.
    const span = this.spots.find(one => one.kind === 'span' && this.has(one) && Math.abs(next - one.x) < one.half);
    if (span && !this.stroll && b.on && !this.board.solo) {
      next = b.x;
      if (Math.abs(b.vx) > 40 && this.time - (this.swayed || -9) > 5) { this.swayed = this.time; this.tell('sway', span); }
      b.vx = 0;
    }
    if (next < this.board.left || next > this.board.right) { next = clamp(next, this.board.left, this.board.right); b.vx = 0; }
    b.steps += Math.abs(next - b.x);
    b.x = next;
  }

  /** The great snowball, when it rolls down by itself. */
  roll(t) {
    for (const ball of this.blocks) {
      if (!ball.push || !ball.locked || ball.broken) continue;
      const slope = (this.height(ball.x + 20) - this.height(ball.x - 20)) / 40;
      ball.vx = Math.max(260, ball.vx + slope * 1900 * t);
      ball.x += ball.vx * t;
      ball.turn += ball.vx * t / (ball.high / 2);
      this.settle(ball);
      if (ball.x > ball.crash) { ball.broken = true; this.tell('crash', ball); this.set(ball.sets, ball); }
    }
  }

  fly(t, ask) {
    const b = this.me;
    if (b.on) {
      b.air = 0;
      b.rest = Math.abs(b.vx) < 20 ? b.rest + t : 0;
      if (b.on === 'ground') { const over = this.over(b.x); if (over) b.on = over; }
      const on = b.on, y = this.top(on, b.x);
      if ((on !== 'ground' && (Math.abs(b.x - on.x) > on.half + EDGE || !this.holds(on))) || y - b.y > 22) { b.on = null; b.vy = 0; b.jumped = false; }
      else { b.y = y; if (on === 'ground') { this.sink(); if (this.lost) return; } }
    } else b.air += t;
    if (b.wish < EARLY && !b.turning && !b.pushing && (b.on || (b.air < LATE && !b.jumped))) {
      Object.assign(b, { on: null, vy: -JUMP, jumped: true, air: 0.15, wish: 9, springs: 6, rest: 0 });
      this.tell('jump', b);
    }
    if (b.on) return;
    if (b.jumped && !ask.jump && b.vy < -430) b.vy = -430;
    b.vy = Math.min(FALL, b.vy + GRAVITY * t);
    const before = b.y;
    b.y += b.vy * t;
    if (b.vy > 0) this.land(before);
    this.sink();
  }

  /** Whoever wades into deep snow or water is lost, as well as who falls in. */
  sink() {
    const b = this.me, deep = this.board.waters.find(one => b.x > one.x0 && b.x < one.x1);
    if (deep && b.y > deep.y + 40) this.lose();
  }

  /** Something that can be stood on now. */
  holds(on) { return on === 'ground' || (on.high === undefined ? this.has(on) : this.solid(on) && !on.push); }

  land(before) {
    const b = this.me;
    let best = null, height = Infinity;
    const look = on => {
      if (on !== 'ground' && (Math.abs(b.x - on.x) > on.half + EDGE || !this.holds(on))) return;
      const y = this.top(on, b.x);
      if ((before <= y + 8 || on === 'ground') && b.y >= y && y < height) { best = on; height = y; }
    };
    look('ground');
    this.blocks.forEach(look);
    this.spots.forEach(look);
    if (!best) return;
    const speed = b.vy;
    Object.assign(b, { y: height, vy: 0, on: best, jumped: false, squash: -clamp(speed / 2600, 0.03, 0.22), springs: 0 });
    if (best.floats) best.dip += 14;
    this.tell(best.floats ? 'dip' : 'land', b, speed);
  }

  // ---- the sled -----------------------------------------------------------------------------

  /** Carried by the wind under the umbrella: the jump held lifts them, let go they sink. */
  glide(t, ask) {
    const s = this.sled, ride = this.board.ride, land = s.x > ride.x1 - 420, floor = Math.min(this.height(s.x), ride.low === undefined ? Infinity : ride.low) - 60;
    s.vx += clamp((land ? 260 : 350) - s.vx, -300 * t, 300 * t);
    s.vy = clamp((s.vy || 0) + ((ask.jump && !land ? -900 : 520) - (s.vy || 0) * 1.6) * t, -330, land ? 420 : 260);
    s.x += s.vx * t;
    s.y += s.vy * t;
    if (s.y < ride.top) { s.y = ride.top; s.vy = Math.max(0, s.vy); }
    if (s.y > floor && !land) { s.vy = -300; if (this.time - (s.puff || -9) > 1) { s.puff = this.time; this.tell('gust', s); } }
    if (land && s.y > this.height(s.x)) { s.y = this.height(s.x); s.vx = Math.min(s.vx, 160); if (s.x > ride.x1 - 260) s.x = ride.x1; }
    s.tilt = mix(s.tilt || 0, s.vy * 0.0004, 1 - Math.exp(-t * 4));
    s.air = true;
    Object.assign(this.me, { x: s.x, y: s.y, vx: s.vx, vy: 0, on: null, look: 1 });
    Object.assign(this.you, { x: s.x, y: s.y });
    if (s.x >= ride.x1) this.alight(s, ride);
  }

  alight(s, ride) {
    s.rides = false;
    s.over = true;
    s.tilt = 0;
    Object.assign(this.me, { x: s.x + 165, y: this.height(s.x + 165), vx: 0, on: 'ground' });
    Object.assign(this.you, { x: s.x + 50, y: this.height(s.x + 50), vx: 0, on: 'ground', look: 1 });
    this.meetEachOther();
    this.set(ride.sets || 'rode', s);
  }

  slide(t, ask) {
    if (this.board.ride.kind === 'umbrella') return this.glide(t, ask);
    const s = this.sled, ride = this.board.ride, slope = (this.height(s.x + 24) - this.height(s.x - 24)) / 48;
    if (s.x < ride.x1 - 260) s.vx = clamp(s.vx + (s.air ? 0 : slope * 1500 + 170 - (s.vx > 760 ? (s.vx - 760) * 2 : 0)) * t, 240, 960);
    else s.vx = Math.max(60, s.vx - 1500 * t);
    s.wish = ask.pressed ? 0 : (s.wish === undefined ? 9 : s.wish) + t;
    const before = s.y;
    s.x = Math.min(ride.x1, s.x + s.vx * t);
    const floor = this.height(s.x);
    if (!s.air) {
      const falls = (floor - before) / t;
      if (s.wish < EARLY) { s.air = true; s.vy = Math.min(s.vy, 0) * 0.5 - 860; s.wish = 9; this.tell('jump', this.me); }
      else if (falls > s.vy + 60 && s.vx > 420) s.air = true;      // the ground falls away: they fly a little
      else { s.y = floor; s.vy = falls; }
    }
    if (s.air) {
      s.vy += GRAVITY * 0.85 * t;
      s.y += s.vy * t;
      if (s.y >= floor) { s.y = floor; s.air = false; this.tell('land', this.me, s.vy); s.vy = 0; }
    }
    for (const heap of this.bumps) {
      if (heap.hit || Math.abs(heap.x - s.x) > 70 || s.y < heap.y - 62) continue;
      heap.hit = this.time;
      s.vx = Math.max(240, s.vx * 0.4);
      this.tell('bump', heap);
    }
    s.tilt = mix(s.tilt || 0, Math.atan(s.air ? s.vy / s.vx * 0.5 : slope), 1 - Math.exp(-t * 9));
    Object.assign(this.me, { x: s.x, y: s.y, vx: s.vx, vy: 0, on: s.air ? null : 'ground', look: 1 });
    Object.assign(this.you, { x: s.x, y: s.y });
    this.tell('slide', s);
    if (s.x >= ride.x1) this.alight(s, ride);
  }

  // ---- what they meet -----------------------------------------------------------------------

  beside(thing, reach) {
    const b = this.me;
    return Math.abs(thing.x - b.x) < reach && Math.abs(thing.y - b.y) < 90;
  }

  gather() {
    const b = this.me, you = this.you, wide = this.sled && this.sled.rides ? 130 : 62;
    for (const heart of this.hearts) {
      if (heart.taken) continue;
      const mine = Math.abs(heart.x - b.x) < wide && Math.abs(heart.y - (b.y - 140)) < 175;
      if (!mine && !(!this.board.apart && Math.abs(heart.x - you.x) < 50 && Math.abs(heart.y - (you.y - 140)) < 165)) continue;
      heart.taken = true;
      this.count++;
      this.tell('heart', heart);
    }
  }

  meet(t, ask) {
    const b = this.me, board = this.board;
    if (b.on === 'ground' && !board.waters.some(one => b.x > one.x0 - 70 && b.x < one.x1 + 70)) this.safe = b.x;
    for (const find of this.finds) {
      if (find.got || !this.has(find) || !b.on || Math.abs(find.x - b.x) > 60 || Math.abs(find.y - b.y) > 90) continue;
      if (find.kind === 'memory') { if (this.board.apart || this.close()) this.remember(find); } else { find.got = this.time; this.tell('note', find); }
    }
    for (const zone of board.zones) if (!this.flags[zone.flag] && b.x > zone.x0 && b.x < zone.x1 && this.has(zone)) this.set(zone.flag, zone);
    // The nearest of those who have something to say.
    let near = null, best = 360;
    for (const who of this.people) {
      const far = Math.abs(who.x - b.x);
      if (this.has(who) && far < best && Math.abs(who.y - b.y) < 330) { near = who; best = far; }
    }
    if (near) {
      const words = near.done && this.flags[near.flag] ? near.done : near.lines;
      if (words !== near.told) Object.assign(near, { told: words, line: 0, age: 0, heard: false });
      if (!near.heard && near.line === 0 && near.age === 0) this.tell('talk', near);
      near.age += t;
      if (near.age > 1.8 + near.told[near.line].length * 0.055 && near.line < near.told.length - 1) this.next(near);
      // In a mission with its own rules nobody talks into the play: what was said once is over.
      const last = near.line === near.told.length - 1 && near.age > 2.4 + near.told[near.line].length * 0.055;
      if (last && this.tasks.some(one => one.flag === near.flag)) near = null;
    }
    this.voice = near;
    if (this.mission) this.guide(t);
    // Who tries for long and gets no farther is taken over.
    if (b.x > this.far + 30) { this.far = b.x; this.trying = 0; }
    else if (ask.way > 0 || ask.jump) this.trying += t;
    if (this.trying > 45 && b.on && !(this.mission && this.mission.state === 'work')) {
      const over = board.over.find(x => x > this.far + 60);
      this.trying = 0;
      if (over !== undefined) this.lose(over);
    }
    if (b.x > board.right - 130 && !this.ended && !board.last) { this.ended = true; this.tell('leave', b); }
  }

  /** The next thing to do in the mission. */
  goal() {
    return this.mission && this.mission.state === 'work' ? this.board.goals.find(goal => !this.flags[goal.flag] && !goal.all) || null : null;
  }

  guide(t) {
    const mission = this.mission;
    if (mission.state === 'wait' && this.me.x > this.board.mission.x0) { mission.state = 'work'; this.tell('mission', this.me); }
    if (mission.state !== 'work') return;
    mission.idle += t;
    if (mission.idle < PATIENCE) return;
    const goal = this.goal();
    mission.idle = 0;
    mission.hints++;
    if (!goal) return;
    if (mission.hints < 5) this.tell('hint', goal);
    else { this.tell('helped', goal); this.solve(goal); }
  }

  solve(goal) {
    if (this.carry && this.carry.goal === goal.flag) { this.carry.used = true; this.carry = null; }
    for (const target of this.targets) if (target.flag === goal.flag) { target.got = target.count || 1; target.holds = target.takes.slice(); for (const item of this.items) if (target.takes.indexOf(item.kind) >= 0) item.used = true; }
    for (const lever of this.levers) if (lever.flag === goal.flag) lever.done = 1;
    for (const knot of this.knots) if (knot.flag === goal.flag) knot.done = 1;
    for (const one of this.tasks) if (one.flag === goal.flag) one.solve();
    this.set(goal.flag);
  }

  next(who) {
    who.age = 0.06;
    if (who.line < who.told.length - 1) { who.line++; this.tell('talk', who); }
    if (who.line === who.told.length - 1) who.heard = true;
  }

  /** What the action button would do here: {what, thing}. */
  chance() {
    const b = this.me;
    if (!b.on || this.scene || this.gesture || this.lost || (this.sled && this.sled.rides)) return null;
    const near = (list, reach) => { let best = null; for (const one of list) if (this.has(one) && this.beside(one, reach) && (!best || Math.abs(one.x - b.x) < Math.abs(best.x - b.x))) best = one; return best; };
    if (this.sled && !this.sled.over && this.beside(this.sled, 170)) return { what: 'ride', thing: this.sled };
    for (const one of this.tasks) { const thing = this.flags[one.flag] ? null : one.chance(); if (thing) return { what: 'task', thing: Object.assign(thing, { task: one }) }; }
    if (this.carry) {
      const target = near(this.targets.filter(one => !this.flags[one.flag]), 120);
      if (target) return { what: 'put', thing: target };
    }
    const item = near(this.items.filter(one => !one.used && one !== this.carry), 80);
    if (item) return { what: 'take', thing: item };
    const lever = near(this.levers.filter(one => !this.flags[one.flag]), 80);
    if (lever) return { what: 'turn', thing: lever };
    const seat = near(this.board.seats, 130);
    if (seat) return { what: 'sit', thing: seat };
    const wall = this.blocks.find(block => block.boost && this.solid(block) && b.on === 'ground' && b.y > block.top + 60 && Math.abs(block.x - b.x) < block.half + BODY + 70);
    if (wall && !this.board.apart) return { what: 'boost', thing: wall };
    if (this.voice && this.voice.line < this.voice.told.length - 1) return { what: 'talk', thing: this.voice };
    return null;
  }

  /** What waits here for a gesture of theirs. */
  knot() { return this.knots.find(one => !this.flags[one.flag] && this.has(one) && this.beside(one, 250)); }

  /** The hanging bridge they are at, as long as they do not hold hands. */
  span() {
    const b = this.me;
    return this.stroll ? null : this.spots.find(one => one.kind === 'span' && this.has(one) && Math.abs(b.x - one.x) < one.half + 230 && Math.abs(b.y - one.y) < 60);
  }

  /** What the heart would do here for them: a gesture that opens the way, or a hand on the hanging bridge. */
  heart() {
    const b = this.me;
    if (!b.on || this.scene || this.gesture || this.lost || (this.sled && this.sled.rides)) return null;
    const knot = this.knot();
    if (knot) return { what: 'gesture', thing: knot };
    const span = this.span();
    return span ? { what: 'hands', thing: span } : null;
  }

  act() {
    const chance = this.chance();
    if (!chance) return;
    const { what, thing } = chance;
    if (what === 'take') {
      if (this.carry) Object.assign(this.carry, { x: this.carry.hx, y: this.carry.hy });
      this.carry = thing;
      this.tell('take', thing);
    } else if (what === 'put') {
      if (thing.takes.indexOf(this.carry.kind) < 0) { this.tell('wrong', thing); return; }
      this.carry.used = true;
      thing.got++;
      thing.holds.push(this.carry.kind);
      this.carry = null;
      this.tell('put', thing);
      if (thing.got >= (thing.count || 1)) this.set(thing.flag, thing);
      else if (this.mission) this.mission.idle = 0;
    } else if (what === 'talk') this.next(thing);
    else if (what === 'boost') this.boost(thing);
    else if (what === 'ride') this.board_(thing);
    else if (what === 'sit') this.sit(thing);
    else if (what === 'task') thing.task.act();
  }
}

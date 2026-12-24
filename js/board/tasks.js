// Missions that are played in their own way, not by fetching things. Each of them is a small game with its own rules, and none
// can be lost: who misses tries again, and after some hints it is done for them (World.guide).
//
// A task lives in `world.tasks` until its flag is set. The world asks it:
//   step(t, ask)   what goes on by itself            chance()   what the action would do here: {x, y, ask}
//   act()          the action was pressed there      turns(t)   the action is held: what is turned, or null
//   area()         [x0, y0, x1, y1]: what has to be seen now, so that no words lie over it, or null
//   span()         [x0, x1]: what the picture has to hold now, also on a narrow screen, or null
//   aim()          the next place to go to: see aim.js; null when it has to be found, or is in plain sight
//   lead(t)        it moves the other one (while `world.held` is this task)       solve()   it is done for them
import { clamp } from '../core/random.js';

class Task {
  constructor(world, plan) {
    Object.assign(this, plan);
    this.world = world;
  }

  /** Has the mission begun? */
  works() { return !this.world.mission || this.world.mission.state === 'work'; }
  free() { const { world } = this; return !world.scene && !world.lost && !world.gesture; }
  beside(x, reach, y = this.y) { const b = this.world.me; return Boolean(b.on) && Math.abs(b.x - x) < reach && Math.abs(b.y - y) < 90; }
  /** Something went well: no hint is needed for a while. */
  news() { const { mission } = this.world; if (mission) mission.idle = mission.hints = 0; }
  say(...lines) { this.world.tell('say', { lines }); }
  finish(x = this.x) { this.world.set(this.flag, { x, y: this.world.height(x) }); }
  step() {}
  chance() { return null; }
  act() {}
  turns() { return null; }
  area() { return null; }
  span() { return null; }
  aim() { return null; }
  solve() {}
}

/** Sheep run away from whoever comes near: so they are driven home by walking behind them. One of them sleeps and has to be woken. */
class Herd extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.sheep = plan.sheep.map((x, k) => ({ x, y: world.height(x), vx: 0, look: k % 2 ? 1 : -1, steps: k * 30, home: false, sleeps: k === plan.sleeper, place: this.x - 330 + k * 72, bleat: 2 + k * 1.7 }));
  }

  step(t) {
    const { world } = this, { me } = world;
    let first = null;
    for (const one of this.sheep) {
      const far = one.x - me.x;
      let goal = 0;
      if (one.home) goal = Math.abs(one.place - one.x) > 8 ? Math.sign(one.place - one.x) * 190 : 0;
      else {
        if (!first || one.x > first.x) first = one;
        if (!one.sleeps && this.works() && Math.abs(far) < 240 && Math.abs(me.y - one.y) < 260) {
          one.look = Math.sign(far) || 1;
          // Home they run as fast as they are driven; the other way they are slow, so that anybody can run past them.
          goal = one.look < 0 ? -(Math.abs(far) < 130 ? 480 : 340) : 230;
        }
        if ((one.bleat -= t) < 0) { one.bleat = 4 + (one.steps * 7 + one.x) % 5; if (Math.abs(far) < 900) world.tell('bleat', one); }
      }
      one.vx += clamp(goal - one.vx, -1700 * t, 1700 * t);
      const next = clamp(one.x + one.vx * t, this.x - 420, this.x1);
      one.steps += Math.abs(next - one.x);
      one.x = next;
      one.y = world.height(next);
      if (Math.abs(one.vx) > 30) one.look = Math.sign(one.vx);
      if (!one.home && one.x < this.x - 30) { one.home = true; this.news(); world.tell('put', one); }
    }
    if (first) this.goal.x = first.x; else this.finish();
  }

  /** First past the sheep that is farthest, then home behind it. */
  aim() {
    const first = this.sheep.filter(one => !one.home).sort((a, b) => b.x - a.x)[0];
    if (!first) return null;
    if (first.sleeps) return { x: first.x, y: first.y, high: 200 };
    return this.world.me.x < first.x + 50 ? { x: first.x + 130, y: first.y, high: 200 } : { x: this.x - 60, y: this.y, high: 330 };
  }

  asleep() { return this.sheep.find(one => one.sleeps && this.beside(one.x, 110, one.y)); }
  chance() { const one = this.works() && this.asleep(); return one ? { x: one.x, y: one.y, ask: 'mângâie oaia' } : null; }
  act() {
    const one = this.asleep();
    if (!one) return;
    one.sleeps = false;
    this.news();
    this.world.tell('bleat', one);
    this.say([this.world.me.who, 'Trezirea, somnoroaso!']);
  }

  solve() { for (const one of this.sheep) { one.home = true; one.sleeps = false; } }
}

/** Water carries the sacks along a trough while the crank is held. Let go in time, and the sack stops over the hatch and falls to the miller. */
export const HATCH = [250, 380];
class Sluice extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.top = this.y - 372;
    this.got = 0;
    this.water = this.wheel = this.flow = 0;
    this.done = [];
    this.next();
  }

  next() { this.sack = { d: -330, v: 0, calm: 0, falls: 0, over: false }; }
  area() { return Math.abs(this.world.me.x - this.x) < 600 ? [this.x - 470, this.top - 95, this.x + 400, this.top + 40] : null; }
  span() { return Math.abs(this.world.me.x - this.x) < 160 ? [this.x - 440, this.x + 90] : null; }
  aim() { return { x: this.x, y: this.y, high: 330 }; }
  /** Where something at `d` along the trough is. */
  at(d) { return this.x + d * this.way; }

  turns(t) {
    if (!this.works() || !this.beside(this.x, 80)) return null;
    this.held = true;
    if (!this.wheel) this.world.tell('mission', this);
    this.wheel += t;
    this.world.tell('turn', this);
    return this;
  }

  chance() { return this.works() && this.beside(this.x, 80) ? { x: this.x, y: this.y, ask: 'ține: dă drumul la apă' } : null; }

  step(t) {
    const one = this.sack, { world } = this, open = this.held;
    this.held = false;
    this.water += ((open ? 1 : 0) - this.water) * (1 - Math.exp(-t * 6));
    if (one.falls) {
      one.falls += t;
      if (one.falls < 0.9) return;
      if (one.over) this.next();
      else {
        this.got++;
        this.news();
        world.tell('put', { x: this.at(one.d), y: this.y });
        if (this.got === this.count) this.finish(this.at(315)); else this.next();
      }
      return;
    }
    one.v = open ? one.v + (190 + this.got * 35 - one.v) * 2.4 * t : Math.max(0, one.v - (one.v * 1.8 + 24) * t);
    one.d += one.v * t;
    const there = one.d > HATCH[0] && one.d < HATCH[1];
    one.calm = there && !open && one.v < 40 ? one.calm + t : 0;
    if (one.calm > 0.25) { one.falls = 0.001; world.tell('jump', one); }
    if (one.d > 440) {
      one.falls = 0.001;
      one.over = true;
      world.tell('dip', one);
      this.say([world.you.who, ['A trecut de trapă! Mai vine unul.', 'Oprește apa puțin mai devreme.', 'Aproape! Încă o dată.'][this.misses = ((this.misses || 0) + 1) % 3]]);
    }
  }

  solve() { this.got = this.count; }
}

/** Rain that comes in gusts: between two of them they run from roof to roof. */
const DRY = 3.6, GUST = 2.6;
class Rain extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.clock = 0;
    this.pour = this.wet = 0;
    this.last = plan.huts[0];
  }

  aim() { return { x: this.goal.x, high: 420 }; }

  /** Is there a roof over x? */
  roof(x) { return this.huts.some(hut => Math.abs(hut - x) < 165); }
  storm(x, kind) { return kind && kind !== 'rain' ? 0 : this.pour * clamp((x - this.x0) / 500, 0, 1); }
  gusts() { return this.clock > DRY; }

  step(t) {
    const { world, huts } = this, { me } = world, end = huts[huts.length - 1];
    if (!this.works()) return;
    const before = this.clock;
    this.clock = (this.clock + t) % (DRY + GUST);
    if (before < DRY - 0.9 && this.clock >= DRY - 0.9) world.tell('gust', me);
    const goal = this.gusts() ? 1 : this.clock > DRY - 0.9 ? 0.55 : 0.25;
    this.pour += (goal - this.pour) * (1 - Math.exp(-t * 5));
    for (const hut of huts) if (me.on && Math.abs(me.x - hut) < 165 && hut > this.last) { this.last = hut; this.news(); }
    this.goal.x = huts[Math.min(huts.indexOf(this.last) + 1, huts.length - 1)];
    if (this.last === end) { this.pour = 0; this.finish(end); return; }
    this.wet = this.gusts() && this.clock > DRY + 0.3 && this.free() && me.x > huts[0] && !this.roof(me.x) ? this.wet + t : 0;
    if (this.wet > 0.25) { this.wet = 0; world.lose(this.last, 'soaked'); }
  }

  solve() { this.pour = 0; }
}

/** A cake that sways the more they hurry. Standing still calms it, and so do four hands. */
class Cake extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.item = { kind: 'cake', x: this.x, y: this.y, hx: this.x, hy: this.y, scale: 1.25, lean: 0 };
    this.sway = 0;
    this.cherries = 3;
  }

  aim() { return this.world.carry === this.item ? { x: this.x1, high: 330 } : { x: this.x, y: this.y, high: 330 }; }

  chance() {
    if (!this.works()) return null;
    if (this.world.carry !== this.item) return this.beside(this.x, 90) ? { x: this.x, y: this.y, ask: 'ia tortul' } : null;
    return this.beside(this.x1, 130, this.world.height(this.x1)) ? { x: this.x1, y: this.world.height(this.x1), ask: 'pune tortul pe masă' } : null;
  }

  act() {
    const { world } = this;
    if (world.carry !== this.item) { world.carry = this.item; this.goal.x = this.x1; this.news(); world.tell('take', { x: this.x, y: this.y }); return; }
    world.carry = null;
    world.tell('put', { x: this.x1, y: world.height(this.x1) });
    this.finish(this.x1);
    this.say(...(this.cherries === 3 ? [['she', 'L-am dus întreg!'], ['he', 'Nici o cireașă n-a căzut.']] : [['he', 'A ajuns. Puțin strâmb.'], ['she', 'Așa se vede că l-am dus cu drag.']]));
  }

  step(t) {
    const { world } = this, { me } = world;
    if (world.carry !== this.item || !this.free()) return;
    const speed = Math.abs(me.vx), slope = Math.abs(world.height(me.x + 30) - world.height(me.x - 30)) / 60;
    let rate = speed < 60 ? -0.95 : world.stroll ? 0.015 : 0.24 * (1 + slope * 5) * speed / 430;
    if (!me.on) rate = 0.5;
    if (me.jumped && !this.jumped) this.sway += 0.35;
    this.jumped = me.jumped;
    this.sway = Math.max(0, this.sway + rate * t);
    this.item.lean = Math.sin(world.time * 5.5) * (0.03 + this.sway * 0.42);
    if (this.sway < 1) return;
    this.sway = 0.3;
    this.cherries = Math.max(0, this.cherries - 1);
    world.begin([[0.9, () => { world.you.pose = 'turn0'; world.you.look = Math.sign(me.x - world.you.x) || 1; }]], { kind: 'slip' });
    world.tell('slip', me);
    this.say([world.you.who, ['Stai, stai! Îl țin eu.', 'Încet! A căzut o cireașă.', 'Uf! Ia-mă de mână, merge mai lin.'][this.cherries]]);
  }

  solve() { if (this.world.carry === this.item) this.world.carry = null; }
}

/** The round dance: every heart that comes to the ring asks for a step, left, right or up. Who steps in time plays the tune. */
const BEAT = 0.74, STEPS = [1, 1, -1, -1, 1, -1, 1, 0, -1, -1, 1, 1, -1, 1, -1, 0];
class Dance extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.notes = [];
    this.got = this.missed = this.lost = this.way = this.sent = 0;
  }

  aim() { return this.on ? null : { x: this.x, y: this.y, high: 380 }; }
  area() { return this.on ? [this.x - 70, this.y - 480, this.x + 560, this.y - 360] : null; }
  chance() { return this.works() && !this.on && this.beside(this.x, 150) ? { x: this.x, y: this.y, ask: 'intrați în horă' } : null; }

  act() {
    const { world } = this, { me, you } = world;
    if (this.on || !world.close()) return;
    const she = me.who === 'she' ? me : you, he = she === me ? you : me;
    this.on = true;
    this.clock = -1.6;
    world.begin([
      world.places([[she, this.x - 34], [he, this.x + 34]]),
      [0.1, () => { world.scene.pair = 'dance'; world.scene.x = this.x; }],
      [1e9, () => { if (world.flags[this.flag]) world.scene.t = 2e9; }],
    ], { kind: 'hora' });
    world.tell('mission', me);
  }

  step(t, ask) {
    const { world } = this;
    if (!this.on || !world.scene || !world.scene.pair) return;
    const pressed = ask.pressed ? 0 : ask.way && ask.way !== this.way ? ask.way : null, room = Math.min(0.36, 0.24 + this.missed * 0.01);
    this.way = ask.way;
    this.clock += t;
    while (!this.notes.length || this.notes[this.notes.length - 1].at < this.clock + 3) { const k = this.sent++; this.notes.push({ at: 1 + k * BEAT, way: STEPS[k % STEPS.length], k }); }
    for (const note of this.notes) if (!note.rung && this.clock >= note.at) { note.rung = true; world.tell('tap', note); }
    if (pressed !== null) {
      this.lost = 0;
      const note = this.notes.find(one => one.hit === undefined && Math.abs(one.at - this.clock) < room && (one.way === pressed || this.missed > 12));
      if (note) { note.hit = this.clock; this.got++; this.news(); this.turned = this.got; world.tell('hora', { k: this.got - 1, x: this.x, y: this.y }); }
    }
    while (this.notes[0].at < this.clock - 0.7) if (this.notes.shift().hit === undefined) { this.missed++; this.lost++; }
    // Whoever stands still for long is led by the other one.
    const led = this.lost > 24 && this.notes.find(one => one.hit === undefined && Math.abs(one.at - this.clock) < 0.03);
    if (led) { led.hit = this.clock; this.got++; world.tell('hora', { k: this.got - 1, x: this.x, y: this.y }); }
    if (this.got >= this.need) this.finish();
  }

  solve() { this.on = true; }
}

/** One of them throws from the ground, the other one runs along the scaffold and catches. */
const FLIES = 1.7;
class Catch extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.got = this.missed = 0;
    this.pause = 0.6;
    this.flying = null;
  }

  aim() { return this.up() ? null : { x: this.x, y: this.y, high: 60 }; }
  up() { const { on } = this.world.me; return Boolean(on) && on.deck === this.flag; }

  step(t) {
    const { world } = this, { me, you } = world;
    if (world.held !== this) { if (this.works() && this.up() && this.free()) { world.held = this; world.trail.length = 0; } return; }
    if (me.on === 'ground' && Math.abs(me.x - this.x) > 800) { this.leave(); return; }
    if (this.flying) {
      const one = this.flying;
      one.t += t / FLIES;
      if (one.t > 0.12 && you.pose) you.pose = null;
      if (one.t < 1) return;
      this.flying = null;
      this.pause = 0.55;
      if (Math.abs(me.x - one.to) < (this.missed > 3 ? 135 : 92) && Math.abs(me.y - this.y) < 150) {
        this.got++;
        this.news();
        world.tell('put', { x: one.to, y: this.y });
        if (this.got === this.count) this.finish();
      } else { this.missed++; world.tell('dip', me); if (this.missed % 3 === 1) this.say([you.who, 'Nu-i nimic! Ți-o arunc iar.']); }
      return;
    }
    if (!this.up() || Math.abs(you.x - this.from) > 8 || you.on !== 'ground' || (this.pause -= t) > 0) return;
    const spots = [-0.55, 0.45, -0.05, 0.85, -0.8, 0.2, -0.4, 0.7];
    this.flying = { t: 0, x: you.x + 30, y: you.y - 250, to: this.x + this.half * spots[(this.got + this.missed) % spots.length], k: this.got + this.missed };
    you.pose = 'wave';
    you.look = 1;
    world.tell('jump', you);
  }

  /** The one who throws comes down and stands beside the scaffold. */
  lead(t) {
    const { world } = this, { you, me } = world, low = world.height(you.x);
    you.vx = 0;
    if (world.flags[this.flag] && me.on === 'ground') { this.leave(); return; }
    if (you.on !== 'ground') { you.leap = null; you.on = null; you.y = Math.min(low, you.y + 620 * t); if (you.y >= low) you.on = 'ground'; return; }
    if (world.stride(you, this.from, t, 330) && !you.pose) you.look = 1;
  }

  span() { return this.world.held === this && this.up() ? [this.x - this.half, this.x + this.half] : null; }
  leave() { const { world } = this; world.held = null; world.you.pose = null; world.trail.length = 0; this.flying = null; }
  solve() { this.got = this.count; this.flying = null; }
}

/** A paper boat runs down the stream, and they run ahead to open its way. */
class Race extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.boat = { x: this.x, gone: false, waits: 0 };
    this.gates = plan.gates.map(x => ({ x, crank: x - 120, done: 0, open: 0 }));
  }

  aim() {
    if (!this.boat.gone) return { x: this.x, y: this.y, high: 330 };
    return { x: this.goal.x, y: this.y, high: 330 };
  }

  gate() { return this.gates.find(one => !one.open && this.beside(one.crank, 85)); }

  chance() {
    if (!this.works()) return null;
    if (!this.boat.gone) return this.beside(this.x, 110) ? { x: this.x, y: this.y, ask: 'dă-i drumul pe apă' } : null;
    const gate = this.gate();
    return gate ? { x: gate.crank, y: this.y, ask: 'ține: deschide' } : null;
  }

  act() {
    if (this.boat.gone) return;
    this.boat.gone = true;
    this.news();
    this.world.tell('dip', this.boat);
    this.say(['girl', 'Pleacă fără noi! Fugiți!']);
  }

  turns(t) {
    const gate = this.boat.gone && this.works() && this.gate();
    if (!gate) return null;
    gate.done = Math.min(1, gate.done + t / 0.55);
    this.world.tell('turn', gate);
    if (gate.done === 1) { gate.open = this.world.time; this.news(); this.world.tell('pulled', { x: gate.crank, y: this.y }); }
    return { x: gate.crank };
  }

  step(t) {
    const { boat, world } = this;
    if (!boat.gone) return;
    const gate = this.gates.find(one => one.x > boat.x - 20 && !one.open), end = gate ? gate.x - 80 : this.x1;
    boat.speed = (boat.speed || 0) + ((boat.x < end - 4 ? 285 : 0) - (boat.speed || 0)) * (1 - Math.exp(-t * 4));
    boat.x = Math.min(end, boat.x + boat.speed * t);
    if (gate && boat.x >= end - 5) { boat.waits += t; if (!gate.told) { gate.told = true; this.say(['girl', 'S-a oprit! Deschideți-i!']); } }
    this.goal.x = gate ? gate.crank : this.x1 - 100;
    if (boat.x >= this.x1 - 5) { this.finish(this.x1); }
  }

  solve() { for (const gate of this.gates) gate.open = gate.open || this.world.time; this.boat.gone = true; this.boat.x = this.x1; }
}

/** Hide and seek with the children: the bush that giggles is the right one. */
class Hide extends Task {
  constructor(world, plan) {
    super(world, plan);
    this.round = 0;
    this.seeks = false;
    this.places = plan.places.map((x, k) => ({ x, y: world.height(x), kind: plan.kinds[k % plan.kinds.length], shakes: 0, empty: false }));
    this.giggle = 1;
  }

  /** Where they hide is not told. */
  aim() { return this.seeks || this.round ? null : { x: this.x, y: this.y, high: 330 }; }
  hidden() { return this.world.kids.list.filter(kid => kid.away !== undefined); }
  place() { return this.places.filter(one => !one.empty && this.beside(one.x, 100, one.y)).sort((a, b) => Math.abs(a.x - this.world.me.x) - Math.abs(b.x - this.world.me.x))[0]; }

  chance() {
    const { me } = this.world;
    if (!this.works() || !this.free()) return null;
    if (this.seeks) { const place = this.place(); return place ? { x: place.x, y: place.y, ask: 'caută aici' } : null; }
    return this.round || this.beside(this.x, 150) ? { x: me.x, y: me.y, ask: this.round ? 'încă o dată' : 'închideți ochii' } : null;
  }

  act() {
    const { world } = this;
    if (!this.seeks) {
      this.say([world.me.who, 'Unu… doi… trei…'], [world.you.who, 'Cine nu-i gata, îl iau cu lopata!']);
      world.busy = this;
      world.begin([[1.1, () => {}], [0.1, () => {
        this.seeks = true;
        for (const place of this.places) place.empty = false;
        world.kids.list.forEach((kid, k) => { kid.away = this.rounds[this.round][k]; });
      }], [1.1, () => {}]], { kind: 'eyes' });
      return;
    }
    const place = this.place();
    if (!place) return;
    const k = this.places.indexOf(place), kid = this.hidden().find(one => one.away === k);
    place.shakes = 1;
    if (!kid) { place.empty = true; world.tell('rustle', place); this.say([world.you.who, ['Aici nu-i nimeni.', 'Doar un arici. Doarme.', 'Nimeni. Ascultă, chicotește cineva!'][k % 3]]); return; }
    kid.away = undefined;
    kid.slip = place.x - kid.px;
    this.news();
    world.tell('found', place);
    this.say([kid.who, kid.who === 'girl' ? 'M-ați găsit!' : 'Bau!']);
    if (this.hidden().length) return;
    this.seeks = false;
    world.busy = null;
    if (++this.round === this.rounds.length) this.finish(place.x);
    else this.say([kid.who, kid.who === 'girl' ? 'M-ați găsit!' : 'Bau!'], ['girl', 'Încă o dată! Acum ne ascundem mai bine.']);
  }

  step(t) {
    const { world } = this, { me } = world;
    for (const place of this.places) place.shakes = Math.max(0, place.shakes - t * 1.3);
    const hidden = this.hidden();
    this.goal.x = hidden.length ? this.places[hidden[0].away].x : this.x;
    if (!this.seeks || !this.free() || (this.giggle -= t) > 0) return;
    this.giggle = 1.5;
    // Whoever is nearest cannot keep from laughing.
    const near = hidden.map(kid => this.places[kid.away]).sort((a, b) => Math.abs(a.x - me.x) - Math.abs(b.x - me.x))[0];
    if (!near || Math.abs(near.x - me.x) > 900) return;
    near.shakes = 1;
    world.tell('giggle', { x: near.x, y: near.y, far: Math.abs(near.x - me.x) / 900 });
  }

  solve() { for (const kid of this.world.kids.list) kid.away = undefined; this.world.busy = null; this.seeks = false; }
}

const KINDS = { herd: Herd, sluice: Sluice, rain: Rain, cake: Cake, dance: Dance, catch: Catch, race: Race, hide: Hide };
export const task = (world, plan) => new KINDS[plan.kind](world, plan);

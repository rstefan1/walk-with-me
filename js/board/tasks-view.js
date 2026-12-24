// How the missions of tasks.js look: `behind` is drawn before the two of them, `before` after them.
import { clamp, ease, mix } from '../core/random.js';
import { HATCH } from './tasks.js';

const GOLD = [1, 0.8, 0.36], WHITE = [1, 1, 1], ROSE = [1, 0.45, 0.4], SKY = [0.6, 0.86, 1];
const SPAN = 720;                        // units: nothing farther than this from the edge is drawn

const near = (view, x0, x1 = x0) => x1 > view.left - SPAN && x0 < view.left + view.width + SPAN;
const lit = (view, r, g, b) => [r * view.light[0], g * view.light[1], b * view.light[2]];

/** A crank on its post, as the others on the way. */
function crank(view, x, y, turn, done) {
  if (!done) view.gfx.glow(x, y - 110, 120, GOLD, 0.24 + 0.12 * Math.sin(view.time * 4));
  view.sprite('post', x, y + 12, 1.25);
  view.sprite('wheel', x, y - 122, 1, view.how(false, null, turn));
}

const BEHIND = {
  herd(view, task) {
    for (const one of task.sheep) {
      if (!near(view, one.x)) continue;
      const runs = Math.abs(one.vx) > 30, hop = runs ? Math.abs(Math.sin(one.steps * 0.045)) * 11 : 0, breath = Math.sin(view.time * 1.6 + one.place) * 0.02;
      view.shadow(one.x, one.y, 1.2);
      if (!one.home && !one.sleeps) view.gfx.glow(one.x, one.y - 60, 110, GOLD, 0.16);
      view.sprite(task.picture, one.x, one.y + 14 - hop, task.scale, view.how(one.look > 0, null, runs ? Math.sin(one.steps * 0.045) * 0.06 : 0, one.sleeps ? 0.74 + breath : 1 + breath * 0.5));
      if (one.sleeps) for (let k = 0; k < 3; k++) { const age = (view.time * 0.4 + k / 3) % 1; view.gfx.glow(one.x + 30 + age * 40, one.y - 110 - age * 90, 9 + 9 * age, WHITE, 0.8 * (1 - age)); }
    }
  },

  sluice(view, task) {
    if (!near(view, task.x - 400, task.x + 400)) return;
    const { gfx, time: t } = view, wood = lit(view, 0.47, 0.32, 0.18), dark = lit(view, 0.27, 0.17, 0.10), foam = lit(view, 0.75, 0.93, 1);
    const from = task.at(-390), to = task.at(455), x0 = Math.min(from, to), long = Math.abs(to - from), y = task.top, w = task.water;
    for (const d of [-350, -90, 180, 435]) { const x = task.at(d); view.sprite('leg', x, y + 34, 0.8, view.how(false, null, 0, Math.max(0.1, (view.world.height(x) - y - 24) / 320))); }
    // The water at the end falls on the wheel of the mill.
    if (w > 0.05) for (let k = 0; k < 5; k++) gfx.fill(9, 190, 1, 0, 0, 1, to + (task.way < 0 ? -6 - k * 7 : k * 7), y + 8 + (k * 31 + t * 260) % 30, 0.55 * w, foam[0], foam[1], foam[2]);
    gfx.fill(long, 46, 1, 0, 0, 1, x0, y - 6, 1, dark[0], dark[1], dark[2]);
    view.waves(x0, x0 + long, 0.42, () => y + 5 + 6 * (1 - w), () => y + 24, task.flow * task.way);
    task.flow += (view.time - (task.seen === undefined ? view.time : task.seen)) * 260 * w;
    task.seen = view.time;
    const one = task.sack, falls = one.falls / 0.9, sx = task.at(one.d + (one.over ? falls * 120 : 0)), sy = y + 12 + (one.falls ? falls * falls * (task.y - y) : Math.sin(t * 3) * 3 * w);
    if (!one.falls || one.over || falls < 1) view.sprite('sack', sx, sy, 0.86, view.how(false, null, one.over ? falls * 1.6 : one.v * 0.0004 * task.way, 1, one.over ? 1 - falls : 1));
    gfx.fill(long, 24, 1, 0, 0, 1, x0, y + 16, 1, wood[0], wood[1], wood[2]);
    gfx.fill(long, 4, 1, 0, 0, 1, x0, y + 16, 1, dark[0], dark[1], dark[2]);
    // The hatch: a light place in the trough, with light falling out of it.
    const h0 = Math.min(task.at(HATCH[0]), task.at(HATCH[1])), wide = HATCH[1] - HATCH[0], wink = 0.5 + 0.5 * Math.sin(t * 4);
    gfx.fill(wide, 28, 1, 0, 0, 1, h0, y + 14, 1, 0.98 * view.light[0], 0.76 * view.light[1], 0.30 * view.light[2]);
    for (const x of [h0, h0 + wide - 7]) gfx.fill(7, 60, 1, 0, 0, 1, x, y - 18, 1, dark[0], dark[1], dark[2]);
    gfx.glow(h0 + wide / 2, y + 60, 150, GOLD, 0.25 + 0.2 * wink);
    for (let k = 0; k < task.got; k++) view.sprite('sack', task.at(315) + (k === 2 ? 0 : (k - 0.5) * 92), task.y + (k === 2 ? -76 : 10), 0.86);
    crank(view, task.x, task.y, task.wheel * 5, view.world.flags[task.flag]);
  },

  cake(view, task) {
    const { world } = view, end = world.height(task.x1);
    if (near(view, task.x)) view.sprite('bench', task.x, task.y + 14, 0.8);
    if (world.flags[task.flag]) { if (near(view, task.x1)) view.sprite('cake', task.x1, end - 96, 1); return; }
    if (world.carry !== task.item && near(view, task.x)) { view.gfx.glow(task.x, task.y - 120, 150, GOLD, 0.4); view.sprite('cake', task.x, task.y - 58, 1); }
    if (world.carry === task.item && near(view, task.x1)) view.gfx.glow(task.x1, end - 130, 200, GOLD, 0.4 + 0.2 * Math.sin(view.time * 4));
  },

  catch(view, task) {
    if (!near(view, task.x - 500, task.x + 500)) return;
    const { world, gfx } = view;
    if (!world.flags[task.flag]) gfx.glow(task.x, task.y - 60, 330, GOLD, 0.16);
    if (!world.flags[task.flag]) for (let k = 0; k < task.got; k++) view.sprite('board', task.x + task.half - 60, task.y - 2 - k * 13, 0.9, view.how(k % 2 > 0));
    if (task.flying) {
      const k = task.flying.t;
      gfx.glow(task.flying.to, task.y - 4, 130 - 50 * k, GOLD, 0.35 + 0.6 * k);
      gfx.fill(120, 7, 1, 0, 0, 1, task.flying.to - 60, task.y - 3, 0.35 + 0.5 * k, 1, 0.84, 0.4);
    }
  },

  race(view, task) {
    const x0 = task.x - 190, x1 = task.x1 + 170;
    if (!near(view, x0, x1)) return;
    const { gfx, world, time: t } = view, low = task.y - 14, top = task.y - 128, left = Math.max(x0, view.left - 20), wide = Math.min(x1, view.left + view.width + 20) - left;
    const earth = lit(view, 0.45, 0.36, 0.20), wood = lit(view, 0.52, 0.36, 0.20), dark = lit(view, 0.28, 0.18, 0.10);
    if (wide > 0) {
      gfx.fill(wide, 26, 1, 0, 0, 1, left, top - 5, 1, earth[0], earth[1], earth[2]);
      view.waves(left, left + wide, 0.75, x => top + 17 + Math.sin(t * 1.5 + x * 0.014) * 2, () => low, t * 60);
      gfx.fill(wide, 9, 1, 0, 0, 1, left, low - 4, 1, earth[0], earth[1], earth[2]);
    }
    const { boat } = task;
    for (const gate of task.gates) {
      const open = gate.open ? ease(clamp((world.time - gate.open) / 0.6, 0, 1)) : gate.done * 0.25;
      gfx.fill(16, 112 * (1 - 0.86 * open), 1, 0, 0, 1, gate.x - 8, top - 4, 1, wood[0], wood[1], wood[2]);
      for (const y of [top - 40, low - 60]) gfx.fill(14, 66, 1, 0, 0, 1, gate.x - 7, y, 1, dark[0], dark[1], dark[2]);
      crank(view, gate.crank, task.y, gate.done * 6, gate.open);
    }
    view.gfx.glow(boat.x, low - 62, 130, GOLD, 0.35);
    view.sprite('boat', boat.x, low - 26 + Math.sin(t * 3) * 4, 1.05, view.how(false, null, Math.sin(t * 2.3) * 0.06));
    for (const [x, name] of [[x0, 'bush1'], [x0 - 60, 'grass2'], [x1, 'bush1'], [x1 + 50, 'grass3']]) view.sprite(name, x, task.y + 6, 1);
  },

  hide(view, task) {
    for (const one of task.places) {
      if (!near(view, one.x)) continue;
      const shake = Math.sin(view.time * 26) * 0.07 * one.shakes;
      if (task.seeks && one.shakes > 0) { view.gfx.glow(one.x, one.y - 90, 210, GOLD, 0.4 * one.shakes); if (Math.random() < 0.12 && one.kind !== 'hay') view.effects.push({ x: one.x + (Math.random() - 0.5) * 160, y: one.y - 130, vx: (Math.random() - 0.5) * 120, vy: -90, age: 0, long: 1, color: GOLD, size: 10, fall: 240 }); }
      view.sprite(one.kind, one.x, one.y + 18, one.kind === 'hay' ? 0.6 : 1.2, view.how(false, null, 0, 1 + 0.05 * one.shakes * Math.abs(Math.sin(view.time * 13)), 1, shake));
    }
  },
};

/** An arrow in a circle: left, right, or up for a jump. */
function arrow(view, x, y, way, size, alpha) {
  const line = (x0, y0, x1, y1) => { const long = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / long, uy = (y1 - y0) / long, thick = size * 0.2; view.gfx.fill(long, thick, ux, uy, -uy, ux, x + x0 + uy * thick / 2, y + y0 - ux * thick / 2, alpha, 1, 1, 1); };
  const s = size * 0.55;
  if (way) { line(-s * way, 0, s * way, 0); line(s * way, 0, 0, -s * 0.9); line(s * way, 0, 0, s * 0.9); }
  else { line(0, s, 0, -s); line(0, -s, -s * 0.9, 0); line(0, -s, s * 0.9, 0); }
}

const BEFORE = {
  dance(view, task) {
    const { world, gfx } = view;
    if (!world.scene || world.scene.kind !== 'hora' || !world.scene.pair) { if (!world.flags[task.flag] && !task.on) gfx.glow(task.x, task.y - 120, 260, GOLD, 0.25 + 0.1 * Math.sin(view.time * 4)); return; }
    const x = task.x, y = task.y - 430, reach = Math.min(view.width / 2, 620);
    gfx.fill(reach + 70, 92, 1, 0, 0, 1, x - 70, y - 46, 0.42, 0.10, 0.10, 0.20);
    for (let k = 0; k < 24; k++) { const a = k / 24 * 6.283; gfx.glow(x + Math.cos(a) * 50, y + Math.sin(a) * 50, 15, WHITE, 0.9); }
    for (const note of task.notes) {
      const far = note.at - task.clock, dx = far * 235;
      if (note.hit !== undefined) { const age = task.clock - note.hit; if (age < 0.35) { gfx.glow(x, y, 120 + age * 260, GOLD, 1 - age / 0.35); arrow(view, x, y - age * 90, note.way, 44, 1 - age / 0.35); } continue; }
      if (dx > reach || dx < -80) continue;
      const alpha = dx < 0 ? 1 + dx / 80 : clamp((reach - dx) / 90, 0, 1);
      view.sprite(note.way > 0 ? 'heart-red' : note.way < 0 ? 'heart-plum' : 'heart-gold', x + dx, y + 2, 1.5, view.how(false, WHITE, 0, 1, alpha));
      arrow(view, x + dx, y, note.way, 38, alpha);
    }
    for (let k = 0; k < task.need; k++) gfx.glow(x - 60 + k * (reach / task.need), y + 62, k < task.got ? 15 : 8, k < task.got ? GOLD : WHITE, k < task.got ? 1 : 0.5);
  },

  catch(view, task) {
    const one = task.flying;
    if (!one) return;
    const k = Math.min(1, one.t), x = mix(one.x, one.to, k), y = mix(one.y, task.y - 40, k) - Math.sin(k * Math.PI) * 330;
    view.gfx.glow(x, y, 90, GOLD, 0.3);
    view.sprite('board', x, y, 1, view.how(false, null, one.k + k * 7));
  },

  cake(view, task) {
    const { world } = view, b = world.me;
    if (world.carry !== task.item || task.sway < 0.35) return;
    view.gfx.glow(b.x + b.look * 40, b.y - 165, 120, ROSE, (task.sway - 0.35) * 1.1);
  },

  rain(view, task) {
    const { world } = view;
    if (!task.gusts() || !task.roof(world.me.x)) return;
    view.gfx.glow(world.me.x, world.me.y - 160, 300, SKY, 0.12);
  },
};

export function behind(view, task) { if (BEHIND[task.kind] && (!view.world.flags[task.flag] || task.kind !== 'dance')) BEHIND[task.kind](view, task); }
export function before(view, task) { if (BEFORE[task.kind]) BEFORE[task.kind](view, task); }

/** The hole in the roof of the house at x, y: every plank that was caught closes a row of it. */
export function patches(view, task, x, y, alpha) {
  const { gfx } = view, wood = lit(view, 0.50, 0.34, 0.20), edge = lit(view, 0.30, 0.19, 0.11), night = lit(view, 0.10, 0.09, 0.16);
  for (let k = 0; k < task.count; k++) {
    const x0 = x - 175 + [14, -8, 6, -14, 10, -4][k % 6], wide = [262, 300, 276, 312, 280, 304][k % 6], top = y - 418 - k * 32, there = k < task.got, tone = there ? wood : night;
    gfx.fill(wide, 33, 1, 0, 0, 1, x0, top, alpha, tone[0], tone[1], tone[2]);
    if (there) { gfx.fill(wide, 5, 1, 0, 0, 1, x0, top + 28, alpha, edge[0], edge[1], edge[2]); for (const dx of [16, wide - 22]) gfx.fill(6, 6, 1, 0, 0, 1, x0 + dx, top + 11, alpha, edge[0], edge[1], edge[2]); }
    else for (const dx of [70, 190]) gfx.fill(12, 33, 1, 0, 0, 1, x - 175 + dx, top, alpha, edge[0], edge[1], edge[2]);
  }
}

/** With closed eyes nothing is seen. */
export function eyes(view) {
  const { scene } = view.world;
  if (!scene || scene.kind !== 'eyes') return;
  const k = scene.at === 0 ? clamp(scene.t / 0.5, 0, 1) : scene.at === 1 ? 1 : 1 - clamp((scene.t - 0.4) / 0.6, 0, 1), half = (view.height + 20) / 2 * ease(k);
  view.gfx.fill(view.width + 20, half, 1, 0, 0, 1, view.left - 10, view.top - 10, 1, 0.12, 0.09, 0.14);
  view.gfx.fill(view.width + 20, half, 1, 0, 0, 1, view.left - 10, view.top + view.height + 10 - half, 1, 0.12, 0.09, 0.14);
}

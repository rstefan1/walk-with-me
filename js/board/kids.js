// The children. They are never controlled and never have to be waited for: they go the way that `me` has gone, some steps
// behind, jumps and all. For a walk or an embrace of all four they come to their places in the picture.
import { clamp, mix } from '../core/random.js';

const GRID = 9, FIRST = 215, NEXT = 88, SLACK = 14, FAR = 1300;
/** Who of them is drawn in which picture of the two. */
export const WITH = { swing: ['girl'], family: ['girl', 'boy'], evening: ['girl', 'boy'], three: ['girl'], four: ['girl', 'boy'] };
/** Where they stand in it: a child alone is in the middle. */
const PLACES = [{}, { girl: 0 }, { girl: -26, boy: 28 }];

export class Kids {
  constructor(world, names) {
    this.world = world;
    this.list = names.map((who, k) => ({ who, x: 0, y: 0, vx: 0, vy: 0, on: 'ground', look: 1, steps: k * 40, squash: 0, pose: null, pushing: null, turning: null, back: FIRST + k * NEXT, at: 0, s: 0, slip: 0, seen: 0 }));
    this.gather(world.me.x);
  }

  /** From here on: the way behind x is made up, everything else is forgotten. */
  gather(x) {
    const { world } = this, long = FIRST + NEXT * 2;
    this.path = [];
    // Never in the water behind: there they stand on this side of it.
    const wet = at => world.board.waters.some(one => at > one.x0 - 20 && at < one.x1 + 20);
    let near = 0;
    while (near < long && !wet(x - near - GRID)) near += GRID;
    for (let d = long; d >= 0; d -= GRID * 3) { const at = x - Math.min(d, near); this.path.push({ x: at, y: world.height(at), on: 'ground', s: long - d }); }
    for (const kid of this.list) Object.assign(kid, { s: long - kid.back, at: 0, slip: 0, on: 'ground' });
    this.put();
  }

  /** The kind of the picture that both or one of them belong to now. */
  picture() {
    const { gesture, scene, stroll } = this.world;
    if (gesture) return gesture.kind;
    if (scene && scene.pair) return scene.pair.replace(/\d$/, '');
    return stroll ? ['', 'three', 'four'][this.list.length] : '';
  }

  joins(kid) { const inside = WITH[this.picture()]; return Boolean(inside) && inside.indexOf(kid.who) >= 0; }
  /** All of them are where the picture shows them. */
  ready() { return this.list.every(kid => !this.joins(kid) || kid.there); }

  put() {
    const { world, path } = this;
    for (const kid of this.list) {
      while (kid.at < path.length - 2 && path[kid.at + 1].s <= kid.s) kid.at++;
      const a = path[kid.at], b = path[Math.min(kid.at + 1, path.length - 1)], k = b.s > a.s ? clamp((kid.s - a.s) / (b.s - a.s), 0, 1) : 0;
      kid.on = a.on && b.on ? (k < 0.5 ? a.on : b.on) : null;
      kid.px = mix(a.x, b.x, k);
      kid.py = mix(a.y, b.y, k);
      kid.rises = b.y - a.y;
    }
  }

  step(t) {
    const { world, path } = this, { me } = world, last = path[path.length - 1], gone = Math.hypot(me.x - last.x, me.y - last.y);
    if (gone > 700) this.gather(me.x);
    else if (gone > GRID || last.on !== me.on) path.push({ x: me.x, y: me.y, on: me.on, s: last.s + Math.max(gone, 0.5) });
    const end = path[path.length - 1].s;
    for (const kid of this.list) {
      if (kid.away !== undefined) { kid.s = end - kid.back; continue; }
      const far = end - kid.back - kid.s;
      // In the air it goes on: nobody waits in the middle of a jump.
      const speed = kid.on ? far > SLACK ? clamp((far - SLACK) * 5 + 50, 0, 640) : 0 : Math.max(420, far * 3);
      kid.s = Math.min(end, kid.s + speed * t);
      if (Math.abs(me.x - kid.x) > FAR) { this.gather(me.x); break; }
    }
    this.put();
    const picture = this.picture(), pair = world.gesture || world.scene, middle = pair && pair.x !== undefined ? pair.x : (me.x + world.you.x) / 2;
    for (const kid of this.list) {
      // Hidden somewhere: see Hide in tasks.js.
      if (kid.away !== undefined) { const place = world.tasks.find(one => one.places).places[kid.away]; Object.assign(kid, { x: place.x, y: place.y, on: 'ground', vx: 0, vy: 0, slip: 0, there: false }); continue; }
      const joins = WITH[picture] && WITH[picture].indexOf(kid.who) >= 0, goal = joins ? middle + PLACES[this.list.length][kid.who] - kid.px : 0, way = goal - kid.slip, before = kid.x, y = kid.y;
      kid.slip += clamp(way, -800 * t, 800 * t);
      kid.there = joins && Math.abs(way) < 40;
      kid.x = kid.px + kid.slip;
      if (kid.on && world.flat(kid.on)) { const over = world.over(kid.x); kid.on = over || 'ground'; }
      kid.y = kid.on ? world.top(kid.on, kid.x) : kid.py;
      kid.vx = (kid.x - before) / t;
      kid.vy = kid.on ? 0 : (kid.y - y) / t;
      kid.steps += Math.abs(kid.x - before);
      if (Math.abs(kid.vx) > 25) kid.look = Math.sign(kid.vx);
      else if (kid.on) kid.look = Math.sign(me.x - kid.x) || 1;
    }
    // What everybody has passed is forgotten.
    const done = this.list.reduce((least, kid) => Math.min(least, kid.at), path.length) - 2;
    if (done > 120) { path.splice(0, done); for (const kid of this.list) kid.at -= done; }
  }
}

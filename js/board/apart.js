// The first chapter: a river runs between them. The other one goes along on the far bank, and each opens the way of the other.
import { clamp } from '../core/random.js';

export class Apart {
  /** Where the one on the far bank goes: along with `me`, as far as its way is open, and to what it can do for `me`. */
  along(t) {
    const { me, you } = this, { gates, levers } = this.board.apart;
    // Always some steps ahead: right across the river one of them would hide the other.
    let goal = me.x + 240 + clamp(me.vx * 0.2, 0, 90);
    const work = levers.find(one => !this.flags[one.flag] && one.x < me.x + 900);
    if (work) goal = work.x;
    for (const gate of gates) if (!this.flags[gate.opens] && gate.x > you.x) goal = Math.min(goal, gate.x - 130);
    const far = goal - you.x;
    you.turning = null;
    if (work && Math.abs(far) < 8 && this.has(work)) {
      you.turning = work;
      you.vx = 0;
      work.done = Math.min(1, (work.done || 0) + t / 1.6);
      this.tell('turn', work);
      if (work.done === 1) { this.tell('pulled', work); this.set(work.flag, work); }
    } else {
      const wish = Math.abs(far) < 8 ? 0 : clamp(far * 4, -640, 640);
      you.vx += clamp(wish - you.vx, -3400 * t, 3400 * t);
      you.x += you.vx * t;
      you.steps += Math.abs(you.vx * t);
      if (Math.abs(you.vx) > 20) you.look = Math.sign(you.vx);
      else you.look = Math.sign(me.x - you.x) || 1;
    }
    you.y = this.height(you.x);
    you.on = 'ground';
  }

  greet(knot) {
    const { me, you } = this;
    this.gesture = { kind: 'wave', knot, t: 0, meet: true, x: (me.x + you.x) / 2 };
    me.vx = you.vx = 0;
    me.look = Math.sign(you.x - me.x) || 1;
    you.look = -me.look;
    this.tell('gesture', { x: me.x, y: me.y, kind: 'wave' });
  }

  waving(t, ask) {
    const g = this.gesture;
    g.t += t;
    this.me.wish = 9;
    if (g.knot && !this.flags[g.knot.flag]) {
      if (ask.love) g.knot.done = Math.min(1, g.knot.done + t / g.knot.time);
      if (g.knot.done === 1) { g.free = g.t + 1; this.tell('melt', g.knot); this.set(g.knot.flag, g.knot); }
    }
    if (g.free ? g.t > g.free : (!ask.love || ask.way) && g.t > 0.7) { this.gesture = null; this.tired = !ask.way; }
  }
}

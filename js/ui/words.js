// Words over the board: what the two of them and other people say, what the action button would do, and how things are done.

const $ = id => document.getElementById(id);
const NAMES = { she: 'Ea', he: 'El', girl: 'Fetița', boy: 'Băiețelul' };
const ASKS = { boost: 'ajutați-vă', ride: 'urcați în sanie', put: 'pune aici', take: 'ia', turn: 'ține apăsat', gesture: 'ține apăsat', sit: 'așezați-vă' };
/** How things are done: with keys, or with the buttons on the screen. */
export const TIPS = {
  move: ['WHO Mergi cu <kbd>←</kbd> și <kbd>→</kbd>', 'WHO Mergi cu săgețile de pe ecran'],
  jump: ['Sari cu <kbd>Spațiu</kbd>', 'Sari cu butonul din dreapta, cu săgeata în sus'],
  wave: ['Oprește-te și ține apăsat <kbd>F</kbd>: vă faceți cu mâna', 'Oprește-te și ține degetul pe inimă: vă faceți cu mâna'],
  trade: ['Lângă roată, ține apăsat <kbd>E</kbd>: se deschide poarta de dincolo', 'Lângă roată, ține degetul pe mână: se deschide poarta de dincolo'],
  bell: ['Lângă clopot, ține apăsat <kbd>E</kbd>', 'Lângă clopot, ține degetul pe mână'],
  rose: ['Ține apăsat <kbd>F</kbd>: trandafirul îmblânzește mărăcinii', 'Ține degetul pe inimă: trandafirul îmblânzește mărăcinii'],
  pumpkin: ['Împinge: mergi spre dovleac', 'Împinge: mergi spre dovleac'],
  hands: ['Puntea se trece doar de mână: ține apăsate <kbd>F</kbd> și <kbd>→</kbd> <b>în același timp</b>', 'Puntea se trece doar de mână: ține degetele pe <kbd>♥</kbd> și pe <kbd>→</kbd> <b>în același timp</b>'],
  light: ['Lângă felinar, ține apăsat <kbd>E</kbd>', 'Lângă felinar, ține degetul pe mână'],
  hug: ['Ține apăsat <kbd>F</kbd>: îmbrățișarea topește gheața', 'Ține degetul pe inimă: îmbrățișarea topește gheața'],
  stroll: ['Ține apăsate <kbd>F</kbd> și <kbd>→</kbd> împreună: mergeți de mână', 'Ține degetele pe inimă și pe săgeată împreună: mergeți de mână'],
  sled: ['Lângă sanie, apasă <kbd>E</kbd>. Pe drum, sari cu <kbd>Spațiu</kbd>', 'Lângă sanie, apasă pe mână. Pe drum, sari peste nămeți'],
  crank: ['Lângă roată, ține apăsat <kbd>E</kbd>', 'Lângă roată, ține degetul pe mână'],
  push: ['Împinge: mergi spre bulgăre', 'Împinge: mergi spre bulgăre'],
  cheek: ['Ține apăsat <kbd>F</kbd>: un sărut pe obraz înflorește creanga', 'Ține degetul pe inimă: un sărut pe obraz înflorește creanga'],
  umbrella: ['Ține apăsate <kbd>F</kbd> și <kbd>→</kbd> împreună: stați sub aceeași umbrelă', 'Ține degetele pe inimă și pe săgeată împreună: stați sub aceeași umbrelă'],
  fly: ['Apasă <kbd>E</kbd> și vă ia vântul. Ține <kbd>Spațiu</kbd> ca să urcați', 'Apasă pe mână și vă ia vântul. Ține butonul de săritură ca să urcați'],
  kiss: ['Ține apăsat <kbd>F</kbd>: un sărut coboară stelele', 'Ține degetul pe inimă: un sărut coboară stelele'],
  propose: ['Ține apăsat <kbd>F</kbd>: o întrebi, iar ceața se ridică', 'Ține degetul pe inimă: o întrebi, iar ceața se ridică'],
  dance: ['Ține apăsat <kbd>F</kbd>: dansați, iar panglica se desface', 'Ține degetul pe inimă: dansați, iar panglica se desface'],
  caress: ['Ține apăsat <kbd>F</kbd>: o mângâiere liniștește viscolul', 'Ține degetul pe inimă: o mângâiere liniștește viscolul'],
  forehead: ['Ține apăsat <kbd>F</kbd>: un sărut pe frunte risipește ceața', 'Ține degetul pe inimă: un sărut pe frunte risipește ceața'],
  rock: ['Ține apăsat <kbd>E</kbd> și legeni', 'Ține degetul pe mână și legeni'],
  swing: ['Ține apăsat <kbd>F</kbd>: o ridicați de mâini, iar ea suflă în păpădii', 'Ține degetul pe inimă: o ridicați de mâini, iar ea suflă în păpădii'],
  family: ['Ține apăsat <kbd>F</kbd>: îmbrățișarea în patru oprește vântul', 'Ține degetul pe inimă: îmbrățișarea în patru oprește vântul'],
  herd: ['Treci pe lângă oi și mergi în spatele lor: fug spre stână', 'Treci pe lângă oi și mergi în spatele lor: fug spre stână'],
  sluice: ['Ține apăsat <kbd>E</kbd>: apa duce sacul. Oprește-te puțin înainte de trapă', 'Ține degetul pe mână: apa duce sacul. Ridică-l puțin înainte de trapă'],
  gusts: ['Așteaptă sub acoperiș. După rafală, fugi la următorul', 'Așteaptă sub acoperiș. După rafală, fugi la următorul'],
  cake: ['Când se clatină, oprește-te puțin. De mână, cu <kbd>F</kbd> și <kbd>→</kbd>, merge lin', 'Când se clatină, oprește-te puțin. De mână merge lin'],
  hora: ['Apasă <kbd>←</kbd>, <kbd>→</kbd> sau <kbd>Spațiu</kbd> când inimioara ajunge în cerc', 'Apasă butonul cu aceeași săgeată când inimioara ajunge în cerc'],
  catch: ['Urcă pe schelă. Fugi unde cade scândura', 'Urcă pe schelă. Fugi unde cade scândura'],
  race: ['Fugi înaintea bărcuței. La fiecare stavilă, ține apăsat <kbd>E</kbd>', 'Fugi înaintea bărcuței. La fiecare stavilă, ține degetul pe mână'],
  hide: ['Caută tufa care se mișcă și chicotește, apoi apasă <kbd>E</kbd>', 'Caută tufa care se mișcă și chicotește, apoi apasă pe mână'],
  four: ['Ține apăsate <kbd>F</kbd> și <kbd>→</kbd> împreună: mergeți toți patru de mână', 'Ține degetele pe inimă și pe săgeată împreună: mergeți toți patru de mână'],
};
/** How high the pictures are in which they do not stand. */
const LOW = { sitting: 260, stars: 190, evening: 262 };
const OLD = ['she', 'he'];
const PATIENT = 0.9;                   // seconds that words stay where they are, although there is a better place
const reading = text => 1.5 + text.length * 0.058;

export class Words {
  open(world, state) {
    this.world = world;
    this.state = state;
    this.talk = this.tip = null;
    this.shown = this.told = null;
    this.places = {};
    this.pads = [];
    this.sized = '';
    this.met = this.under = undefined;
    world.board.talks.forEach(talk => { talk.done = talk.x < world.me.x - 600; });
  }

  /** Lines one after the other: [who, words], ... */
  say(lines) { this.talk = { lines, at: 0, until: this.world.time + reading(lines[0][1]) }; }
  /** What was said is over: they are doing it now. */
  hush() { this.talk = null; }
  /** The one who comes along says something. */
  think(text) { this.say([[this.world.you.who, text]]); }

  /** A touch on the bubble, or the action where nothing else is to be done, goes on. */
  next() {
    const talk = this.talk;
    if (!talk) { if (this.world.voice) this.world.next(this.world.voice); return; }
    if (++talk.at >= talk.lines.length) this.talk = null; else talk.until = this.world.time + reading(talk.lines[talk.at][1]);
  }

  /** What is said now, and above whom. */
  now(view) {
    const world = this.world, { me, you } = world;
    // Who runs ahead hears what belongs to the new place, not what is left from the old one.
    let fresh = null;
    for (const talk of world.board.talks) if (!talk.done && world.has(talk) && me.x > talk.x && me.on) { talk.done = true; if (me.x < talk.x + 900) fresh = talk; }
    if (fresh && !(world.scene && world.scene.kind === 'boost')) this.say(fresh.lines);
    if (this.talk && world.time > this.talk.until) this.next();
    if (this.talk) {
      const [who, text] = this.talk.lines[this.talk.at], kid = OLD.indexOf(who) < 0 && world.kids ? world.kids.list.find(each => each.who === who) : null, one = kid || (me.who === who ? me : you);
      // In the pictures of two they stand where the picture shows them.
      const pair = world.scene && world.scene.pair;
      if (kid) return { name: NAMES[who], who, text, x: pair ? world.scene.x : kid.x, y: kid.y - (LOW[pair] ? LOW[pair] + 25 : 240) };
      const x = pair ? world.scene.x + (who === 'she' ? -34 : 40) : one.x;
      return { name: NAMES[who], who, text, x, y: view.feet(one)[0] - (LOW[pair] ? LOW[pair] + 25 : 325 * view.feet(one)[1]) };
    }
    const voice = world.voice;
    if (voice && !(world.scene && world.scene.kind === 'hora')) return { text: voice.told[voice.line], more: voice.line < voice.told.length - 1, x: voice.x, y: voice.y - 330 };
    return null;
  }

  /** Where the two of them are on the screen: [left, top, right, bottom] each. */
  bodies(view) {
    const world = this.world, sits = world.scene && LOW[world.scene.pair];
    return [world.me, world.you].map(one => {
      const x = sits ? world.scene.x + (one.who === 'she' ? -34 : 40) : one.x, [y, scale] = view.feet(one), [left, top] = view.spot(x - 44 * scale, y - (sits ? sits : (one.who === 'she' ? 296 : 322) + (one === world.me && view.signed() ? 88 : 0)) * scale), [right, bottom] = view.spot(x + 44 * scale, y);
      return [left, top, right, bottom];
    });
  }

  /** The best place for words above a point of the board, but never over the two of them: higher, or beside them, or under their feet. */
  best(view, px, py, wide, high, roof, bodies) {
    const most = innerWidth - wide - 8, foot = Math.max(bodies[0][3], bodies[1][3]);
    let left = Math.min(Math.max(px - wide / 2, 8), most), top = py - 12 - high, tail = true;
    for (const one of bodies) if (one[0] < left + wide && one[2] > left) top = Math.min(top, one[1] - 12 - high);
    if (this.area && this.area[0] < left + wide && this.area[2] > left) top = Math.min(top, this.area[1] - 8 - high);
    if (top < roof) {
      top = roof;
      const over = bodies.filter(one => one[0] < left + wide && one[2] > left && one[1] < top + high + 6 && one[3] > top);
      if (over.length) {
        tail = false;
        const west = Math.min(bodies[0][0], bodies[1][0]) - 10 - wide, east = Math.max(bodies[0][2], bodies[1][2]) + 10;
        if (east <= most && (west < 8 || east - px < px - west - wide)) left = east;
        else if (west >= 8) left = west;
        else top = Math.min(foot + 14, innerHeight - high - this.floor);
      }
    }
    const kept = this.clear(left, top, wide, high, most, bodies, roof);
    return { left: kept[0], top: kept[1], tail: tail && kept[1] === top };
  }

  /** Off the arrow that shows the way and off the buttons on the screen: to the nearest place where nothing and nobody is covered.
   *  Where there is none they stay, or go above the arrow; else the arrow sinks below them. */
  clear(left, top, wide, high, most, bodies, roof) {
    const { arrow } = this, things = arrow ? this.pads.concat([arrow]) : this.pads, meets = (box, x, y) => box[0] < x + wide && box[2] > x && box[1] < y + high && box[3] > y;
    if (!things.some(one => meets(one, left, top))) return [left, top];
    const near = this.nearest(left, top, wide, high, most, bodies, roof, things) || (arrow && this.nearest(left, top, wide, high, most, bodies, roof, this.pads));
    return near || [left, arrow && meets(arrow, left, top) && arrow[1] - high - 6 >= roof ? arrow[1] - high - 6 : top];
  }

  /** The nearest place off `things`, off the two of them and off what a mission shows; null where there is none. */
  nearest(left, top, wide, high, most, bodies, roof, things) {
    const meets = (box, x, y) => box[0] < x + wide && box[2] > x && box[1] < y + high && box[3] > y;
    const all = things.concat(bodies, this.area ? [this.area] : []), low = innerHeight - high - 8, foot = Math.max(bodies[0][3], bodies[1][3]) + 14;
    let near = null, least = Infinity;
    for (const y of [top, roof, foot]) if (y >= roof && y <= low) for (const x of [left, 8, most].concat(...all.map(one => [one[0] - wide - 8, one[2] + 8]))) {
      const far = Math.abs(x - left) + Math.abs(y - top) * 1.5;
      if (x >= 8 && x <= most && far < least && !all.some(one => meets(one, x, y))) { near = [x, y]; least = far; }
    }
    return near;
  }

  /** What has a fixed place on the screen: the buttons, and what they would do now. [left, top, right, bottom] each, measured again only when something changes. */
  buttons(touch, asked) {
    const key = (touch && !$('pad').hidden) + asked + this.way + innerWidth + 'x' + innerHeight;
    if (key === this.sized) return;
    this.sized = key;
    this.pads = ['prompt', 'counter', 'sound', 'pad', 'jump', 'act', 'love'].map(id => $(id).getBoundingClientRect()).filter(box => box.width).map(box => [box.left, box.top, box.right, box.bottom]);
  }

  /** Words stay where they are: the best place changes with every step, and words that follow it cannot be read. They move with
   *  what they belong to (px, py), and to a better place only when something would be covered, or when that place has been better
   *  for a while; then they glide. `boxes` is what they must not cover. */
  settle(element, view, key, px, py, best, wide, high, roof, boxes) {
    const most = innerWidth - wide - 8, low = innerHeight - high - 8, time = view.time, kept = this.places[element.id];
    const at = (dx, dy) => [Math.min(Math.max(px + dx, 8), most), Math.max(Math.min(py + dy, low), roof)];
    // How much is covered from there. The arrow counts little, since it can sink, and a button less than a face.
    const covers = ([left, top], light = 0.05) => boxes.reduce((sum, one) => sum + (one ? (one === this.arrow ? light : this.pads.indexOf(one) >= 0 ? 0.5 : 1) * Math.max(0, Math.min(one[2], left + wide) - Math.max(one[0], left)) * Math.max(0, Math.min(one[3], top + high) - Math.max(one[1], top)) : 0), 0);
    const dx = best.left - px, dy = best.top - py;
    let one = kept;
    if (!kept || kept.key !== key || time < kept.time || time - kept.time > 0.5) one = this.places[element.id] = { key, dx, dy, x: dx, y: dy, tail: best.tail, time, better: time, bx: dx, by: dy };
    else {
      const gone = time - one.time, bad = covers(at(one.dx, one.dy), 0);
      one.time = time;
      if (Math.hypot(dx - one.dx, dy - one.dy) < 8 || Math.hypot(dx - one.bx, dy - one.by) > 12) { one.better = time; one.bx = dx; one.by = dy; }
      if (time - one.better > PATIENT) Object.assign(one, { dx, dy, tail: best.tail, better: time });
      else if (bad) {
        // Only as far aside as is needed: up, down, left or right of what would be covered, or the best place if that is nearer.
        const [x, y] = at(one.dx, one.dy), spots = [[best.left, best.top]];
        for (const box of boxes) if (box) spots.push(at(one.dx, box[1] - high - 3 - py), at(one.dx, box[3] + 3 - py), at(box[0] - wide - 3 - px, one.dy), at(box[2] + 3 - px, one.dy));
        const far = spot => Math.hypot(spot[0] - x, spot[1] - y), open = spots.filter(spot => !covers(spot)).sort((a, b) => far(a) - far(b))[0] || (covers(spots[0]) < bad * 0.7 ? spots[0] : null);
        if (open) Object.assign(one, { dx: open[0] - px, dy: open[1] - py, tail: open === spots[0] ? best.tail : one.tail && open[1] + high < py + 30, better: time });
      }
      const k = 1 - Math.exp(-gone * 14);
      one.x += (one.dx - one.x) * k;
      one.y += (one.dy - one.y) * k;
      // On the way to the new place nobody is covered either.
      if (Math.hypot(one.dx - one.x, one.dy - one.y) < 1 || covers(at(one.x, one.y), 0) > covers(at(one.dx, one.dy), 0)) { one.x = one.dx; one.y = one.dy; }
    }
    const [left, top] = at(one.x, one.y);
    element.style.transform = 'translate(' + Math.round(left) + 'px,' + Math.round(top) + 'px)';
    if (element.id === 'bubble') {
      element.style.setProperty('--tail', Math.round(Math.min(Math.max(px - left, 26), wide - 26)) + 'px');
      element.classList.toggle('aside', !one.tail);
    }
    return [left, top, left + wide, top + high];
  }

  /** The arrow sinks below words that found no other place. */
  sink(view, box) {
    const { arrow } = this, covered = arrow && box && arrow[0] < box[2] && arrow[2] > box[0] && arrow[1] < box[3] && arrow[3] > box[1];
    const goal = covered ? (box[3] + 4 - arrow[1]) / (view.spot(0, 1)[1] - view.spot(0, 0)[1]) : 0, gone = Math.min(0.1, Math.max(0, view.time - (this.sunk || 0)));
    this.sunk = view.time;
    view.sinks = Math.abs(goal - view.sinks) < 1 ? goal : view.sinks + (goal - view.sinks) * (1 - Math.exp(-gone * 12));
    if (covered) { arrow[3] += box[3] + 4 - arrow[1]; arrow[1] = box[3] + 4; }
  }

  show(view, plays, touch, roof) {
    // On a screen held upright the buttons take the whole width at the bottom.
    this.floor = touch && innerHeight > innerWidth ? 222 : 8;
    const lane = plays && this.world.tasks.find(one => !this.world.flags[one.flag] && one.area()), area = lane && lane.area();
    this.area = area ? view.spot(area[0], area[1]).concat(view.spot(area[2], area[3])) : null;
    // Nothing is said over the arrow that shows where to go.
    const hangs = plays ? view.leads() : null;
    this.arrow = hangs ? view.spot(hangs[0] - 50, hangs[1] - 70).concat(view.spot(hangs[0] + 50, hangs[1] + 50)) : null;
    this.advise(plays, touch);
    const chance = plays ? this.world.chance() : null, love = plays ? this.world.heart() : null, prompt = $('prompt'), ready = Boolean(chance), warm = Boolean(love);
    if (this.ready !== ready) { this.ready = ready; $('act').classList.toggle('ready', ready); }
    if (this.warm !== warm) { this.warm = warm; $('love').classList.toggle('ready', warm); }
    const ride = this.world.board.ride, text = !chance || chance.what === 'talk' ? '' : chance.thing.ask || (chance.what === 'ride' && ride.kind === 'umbrella' ? 'țineți-vă bine' : ASKS[chance.what]), sweet = !love || love.thing.tip ? '' : love.thing.ask || ASKS[love.what];
    if (prompt.hidden !== !(text || sweet)) prompt.hidden = !(text || sweet);
    if ((text || sweet) && this.asked !== text + '|' + sweet) {
      this.asked = text + '|' + sweet;
      // What has to be held says so before its key: "ține apăsat E: aprinde focul".
      [text, sweet].forEach((words, k) => {
        const line = prompt.children[k], [hold, , rest] = line.children, held = /^ține( apăsat|(?=:))/.exec(words);
        line.hidden = !words;
        hold.hidden = !held;
        rest.textContent = held ? words.slice(held[0].length) : words;
        // On a small phone there is only room for "ține: aprinde focul".
        line.classList.toggle('told', Boolean(rest.textContent));
      });
    }
    this.buttons(touch, text + '|' + sweet);
    const now = plays ? this.now(view) : null, bubble = $('bubble');
    const bodies = this.bodies(view);
    let said = null;
    if (bubble.hidden !== !now) bubble.hidden = !now;
    if (now) {
      const key = (now.name || '') + now.text + now.more;
      if (key !== this.shown) {
        this.shown = key;
        const [name, text, more] = bubble.children;
        name.textContent = now.name || '';
        name.hidden = !now.name;
        text.textContent = now.text;
        more.hidden = !now.more;
        bubble.className = now.who || '';
      }
      const [px, py] = view.spot(now.x, now.y), wide = bubble.offsetWidth, high = bubble.offsetHeight;
      said = this.settle(bubble, view, key, px, py, this.best(view, px, py, wide, high, roof, bodies), wide, high, roof, bodies.concat(this.pads, [this.area, this.arrow]));
    } else this.shown = null;
    this.sink(view, said);
    this.makeWay(view, bodies, said);
  }

  /** Two keys together: each lights up in the tip when it is held, and on the screen both buttons beat. */
  both(way) {
    if (this.way !== way) {
      this.way = way;
      $('tip').classList.toggle('both', Boolean(way));
      $('pad').classList.toggle('left', way < 0);
      $('pad').classList.toggle('right', way > 0);
    }
    if (!way) return;
    const { asks } = this.world, [heart, arrow] = $('tip').getElementsByTagName('kbd');
    heart.classList.toggle('held', Boolean(asks.love));
    arrow.classList.toggle('held', asks.way === way);
  }

  /** While the picture still follows them down a slope they may pass behind the corner: what is written there waits. The tip comes back
   *  when its place has been free for a while; the prompt never waits long, since it says what can be done now. */
  makeWay(view, bodies, said) {
    const { time } = view, meets = (box, one) => one && one[0] < box.right && one[2] > box.left && one[1] < box.bottom && one[3] > box.top;
    const hide = (element, away) => { if (away !== (element.style.visibility === 'hidden')) element.style.visibility = away ? 'hidden' : ''; };
    const tip = $('tip'), prompt = $('prompt');
    if (!prompt.hidden) {
      const box = prompt.getBoundingClientRect();
      if (!bodies.some(one => meets(box, one))) this.under = undefined; else if (this.under === undefined || time < this.under) this.under = time;
      hide(prompt, this.under !== undefined && time - this.under < 1.5);
    }
    if (tip.hidden) return;
    const box = tip.getBoundingClientRect(), met = bodies.concat([said]).some(one => meets(box, one));
    if (met) this.met = time;
    hide(tip, met || (this.met !== undefined && time >= this.met && time - this.met < PATIENT));
  }

  /** How something is done: shown in its place, once for every player; what a gesture does is said wherever it opens the way, and so is how a hanging bridge is crossed. */
  advise(plays, touch) {
    const world = this.world, x = world.me.x, seen = this.state.seen, free = plays && !(world.sled && world.sled.rides);
    const here = free && !world.scene ? world.knot() || world.span() : null, near = free ? world.board.tips.find(one => x > one.x0 && x < one.x1 && !seen[one.text] && world.has(one)) : null;
    const tip = here && here.tip ? here.tip : near ? near.text : null, element = $('tip');
    // Over a bridge they go to the end that is farther.
    const way = tip !== 'hands' ? 0 : x > here.x + here.half - 60 ? -1 : 1;
    if (this.tip && this.tip !== tip) { if (world.time - this.since > 2) seen[this.tip] = true; this.tip = null; }
    if (tip && !this.tip) { this.tip = tip; this.since = world.time; }
    if (element.hidden !== !tip) element.hidden = !tip;
    const key = tip ? tip + touch + way : null;
    if (key && key !== this.told) { this.told = key; element.innerHTML = TIPS[tip][touch ? 1 : 0].replace('WHO', world.me.who === 'she' ? 'Tu o conduci pe ea.' : 'Tu îl conduci pe el.').replace(way < 0 ? '→' : '', way < 0 ? '←' : ''); }
    this.both(way);
  }
}

// All sounds are made here, from plain waves. Nothing is recorded or borrowed.
const RATE_LOOK = 0.18;     // seconds of music planned ahead

const hertz = note => 440 * Math.pow(2, (note - 69) / 12);
const LADDER = [0, 2, 4, 7, 9];
const HORA = [74, 76, 78, 81, 79, 78, 76, 74, 78, 79, 81, 83, 81, 78, 76, 74];

export class Audio {
  constructor() {
    this.context = null;
    this.on = true;
    this.song = null;
  }

  /** Browsers allow sound only after a touch or a key. */
  wake() {
    if (this.context) {
      if (this.context.state === 'suspended' && this.on && !document.hidden) this.context.resume();
      return;
    }
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return;
    const context = this.context = new Context();
    this.master = context.createGain();
    this.master.gain.value = this.on ? 0.9 : 0;
    const guard = context.createDynamicsCompressor();
    guard.threshold.value = -14;
    guard.ratio.value = 5;
    this.master.connect(guard);
    guard.connect(context.destination);
    // A warm room: a few echoes that lose their brightness.
    this.room = context.createGain();
    this.room.gain.value = 0.34;
    for (const [time, back] of [[0.113, 0.42], [0.187, 0.36], [0.271, 0.28]]) {
      const delay = context.createDelay(0.5), soft = context.createBiquadFilter(), again = context.createGain();
      delay.delayTime.value = time;
      soft.type = 'lowpass';
      soft.frequency.value = 2300;
      again.gain.value = back;
      this.room.connect(delay);
      delay.connect(soft);
      soft.connect(again);
      again.connect(delay);
      soft.connect(this.master);
    }
    this.music = context.createGain();
    this.music.gain.value = 0.5;
    this.music.connect(this.master);
    this.music.connect(this.room);
    this.effects = context.createGain();
    this.effects.gain.value = 0.62;
    this.effects.connect(this.master);
    this.effects.connect(this.room);
    this.hiss = context.createBuffer(1, context.sampleRate, context.sampleRate);
    const data = this.hiss.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    if (context.state === 'suspended') context.resume();
    if (this.waiting) this.play(this.waiting);
  }

  toggle(on) {
    this.on = on;
    if (!this.context) return;
    this.master.gain.setTargetAtTime(on ? 0.9 : 0, this.context.currentTime, 0.05);
  }

  hush(hidden) {
    if (!this.context) return;
    if (hidden) this.context.suspend();
    else if (this.on) this.context.resume();
  }

  // ---- instruments --------------------------------------------------------------------------

  tone(kind, pitch, start, long, volume, into, bend) {
    const context = this.context, wave = context.createOscillator(), level = context.createGain();
    wave.type = kind;
    wave.frequency.setValueAtTime(pitch, start);
    if (bend) wave.frequency.exponentialRampToValueAtTime(bend, start + long);
    level.gain.setValueAtTime(0.0001, start);
    level.gain.exponentialRampToValueAtTime(volume, start + 0.006);
    level.gain.exponentialRampToValueAtTime(0.0001, start + long);
    wave.connect(level);
    level.connect(into);
    wave.start(start);
    wave.stop(start + long + 0.03);
  }

  /** A music box: a pure note with two small bright ones. */
  box(note, start, volume, into) {
    const pitch = hertz(note);
    this.tone('sine', pitch, start, 1.5, 0.30 * volume, into);
    this.tone('sine', pitch * 2.004, start, 0.8, 0.10 * volume, into);
    this.tone('sine', pitch * 5.41, start, 0.16, 0.05 * volume, into);
  }

  /** A soft harp for the low notes. */
  harp(note, start, volume, into) {
    const pitch = hertz(note);
    this.tone('triangle', pitch, start, 1.3, 0.26 * volume, into);
    this.tone('sine', pitch * 2, start, 0.7, 0.07 * volume, into);
  }

  /** Long, quiet strings. */
  strings(note, start, long, volume) {
    const context = this.context, level = context.createGain(), soft = context.createBiquadFilter();
    soft.type = 'lowpass';
    soft.frequency.value = 900;
    level.gain.setValueAtTime(0.0001, start);
    level.gain.linearRampToValueAtTime(0.045 * volume, start + long * 0.35);
    level.gain.linearRampToValueAtTime(0.0001, start + long * 1.1);
    for (const off of [-0.06, 0.05]) {
      const wave = context.createOscillator();
      wave.type = 'sawtooth';
      wave.frequency.value = hertz(note + off);
      wave.connect(soft);
      wave.start(start);
      wave.stop(start + long * 1.12);
    }
    soft.connect(level);
    level.connect(this.music);
  }

  /** A wooden flute that breathes. */
  flute(note, start, long, volume) {
    const context = this.context, pitch = hertz(note), level = context.createGain(), shake = context.createOscillator(), deep = context.createGain();
    level.gain.setValueAtTime(0.0001, start);
    level.gain.linearRampToValueAtTime(0.17 * volume, start + 0.07);
    level.gain.linearRampToValueAtTime(0.12 * volume, start + Math.max(0.1, long * 0.7));
    level.gain.linearRampToValueAtTime(0.0001, start + long + 0.12);
    shake.frequency.value = 4.6;
    deep.gain.setValueAtTime(0, start);
    deep.gain.linearRampToValueAtTime(pitch * 0.006, start + Math.max(0.2, long));
    shake.connect(deep);
    for (const [times, share] of [[1, 1], [2, 0.16], [3, 0.05]]) {
      const wave = context.createOscillator(), part = context.createGain();
      wave.frequency.value = pitch * times;
      part.gain.value = share;
      deep.connect(wave.frequency);
      wave.connect(part);
      part.connect(level);
      wave.start(start);
      wave.stop(start + long + 0.15);
    }
    shake.start(start);
    shake.stop(start + long + 0.15);
    level.connect(this.music);
  }

  /** A string plucked with a finger. */
  pluck(note, start, volume) {
    const pitch = hertz(note);
    this.tone('triangle', pitch, start, 0.34, 0.30 * volume, this.music);
    this.tone('sine', pitch * 3, start, 0.09, 0.07 * volume, this.music);
  }

  noise(start, long, from, to, volume, narrow, into) {
    const context = this.context, source = context.createBufferSource(), band = context.createBiquadFilter(), level = context.createGain();
    source.buffer = this.hiss;
    source.loop = true;
    band.type = 'bandpass';
    band.Q.value = narrow || 1.2;
    band.frequency.setValueAtTime(from, start);
    band.frequency.exponentialRampToValueAtTime(to, start + long);
    level.gain.setValueAtTime(0.0001, start);
    level.gain.exponentialRampToValueAtTime(volume, start + long * 0.25);
    level.gain.exponentialRampToValueAtTime(0.0001, start + long);
    source.connect(band);
    band.connect(level);
    level.connect(into || this.effects);
    source.start(start, Math.random() * 0.5);
    source.stop(start + long + 0.02);
  }

  // ---- effects ------------------------------------------------------------------------------

  effect(name) {
    if (!this.context || !this.on || this.context.state !== 'running') return;
    // They ring in the key of the song that is heard.
    const up = this.song && this.song.key || 0;
    const now = this.context.currentTime, into = this.effects, chime = (notes, gap, volume) => notes.forEach((note, k) => this.box(note + up, now + k * gap, volume, into)), rung = (notes, gap, volume) => notes.forEach((note, k) => this.harp(note + up, now + k * gap, volume, into));
    if (name === 'heart') { this.row = this.last && now - this.last < 1.2 ? (this.row + 1) % 10 : 0; this.last = now; this.box(74 + up + LADDER[this.row % 5] + 12 * Math.floor(this.row / 5), now, 0.5, into); }
    else if (name === 'jump') this.tone('sine', 260, now, 0.12, 0.05, into, 420);
    else if (name === 'land') this.noise(now, 0.08, 520, 240, 0.09, 0.8);
    else if (name === 'dip') this.noise(now, 0.3, 1200, 500, 0.08, 0.8);
    else if (name === 'push') { if (now - (this.creak || 0) > 0.28) { this.creak = now; this.noise(now, 0.22, 380, 240, 0.13, 0.9); } }
    else if (name === 'rolls') this.noise(now, 1.6, 200, 420, 0.22, 0.7);
    else if (name === 'crash') { this.noise(now, 0.9, 700, 180, 0.34, 0.5); rung([50, 57, 62, 66], 0.08, 0.8); }
    else if (name === 'bump') this.noise(now, 0.4, 900, 300, 0.20, 0.6);
    else if (name === 'splash') { this.noise(now, 0.5, 900, 300, 0.18, 0.6); chime([71, 74, 78], 0.14, 0.3); }
    else if (name === 'take') { this.tone('triangle', 660, now, 0.12, 0.10, into); this.tone('triangle', 880, now + 0.09, 0.2, 0.10, into); }
    else if (name === 'put') { this.tone('triangle', 523, now, 0.12, 0.12, into); this.tone('triangle', 784, now + 0.08, 0.3, 0.12, into); this.noise(now, 0.06, 500, 260, 0.12, 0.8); }
    else if (name === 'wrong') this.tone('sine', 240, now, 0.22, 0.12, into, 190);
    else if (name === 'talk') [66, 69].forEach((note, k) => this.pluck(note + up, now + k * 0.09, 0.4));
    else if (name === 'turn') { if (now - (this.creak || 0) > 0.17) { this.creak = now; this.noise(now, 0.09, 900, 620, 0.07, 5); this.tone('triangle', 150 + Math.random() * 40, now, 0.07, 0.05, into); } }
    else if (name === 'pulled') { this.noise(now, 0.1, 700, 300, 0.16, 1); rung([62, 69, 74], 0.09, 0.7); }
    else if (name === 'light') { this.noise(now, 0.25, 2600, 1400, 0.07, 1); chime([74, 81], 0.12, 0.5); }
    else if (name === 'boost') rung([57, 62, 66, 69], 0.2, 0.6);
    else if (name === 'hands') chime([69, 74], 0.12, 0.35);
    else if (name === 'gesture') { rung([50, 57, 62, 66, 69], 0.11, 0.7); chime([74, 78, 81], 0.22, 0.32); }
    else if (name === 'melt') { [95, 91, 88, 86, 83, 81, 78, 76, 74].forEach((note, k) => this.box(note + up, now + k * 0.09, 0.4, into)); this.noise(now, 1.4, 2600, 700, 0.09, 0.8); rung([50, 57, 62, 66], 0.12, 0.8); }
    else if (name === 'memory') { this.noise(now, 0.05, 3000, 2000, 0.16, 1); this.noise(now + 0.09, 0.05, 2200, 1500, 0.12, 1); chime([78, 81, 86], 0.14, 0.45); }
    else if (name === 'note') chime([74, 78, 81, 86, 90], 0.12, 0.45);
    else if (name === 'ride' || name === 'sit') rung([50, 57, 62, 66], 0.09, 0.7);
    else if (name === 'sway') this.tone('triangle', 210, now, 0.35, 0.07, into, 160);
    else if (name === 'soaked') { this.noise(now, 0.7, 1500, 400, 0.18, 0.6); chime([71, 74], 0.14, 0.3); }
    else if (name === 'tap') this.noise(now, 0.07, 260, 160, 0.14, 1);
    else if (name === 'slip') { this.tone('sine', 520, now, 0.3, 0.10, into, 300); this.noise(now + 0.2, 0.08, 500, 260, 0.12, 0.8); }
    else if (name === 'bleat') { for (let k = 0; k < 5; k++) this.tone('triangle', 430 - k * 9, now + k * 0.07, 0.085, 0.035, into, 400 - k * 9); }
    else if (name === 'giggle') [88, 91, 88, 93].forEach((note, k) => this.tone('sine', hertz(note), now + k * 0.1, 0.09, 0.045, into, hertz(note + 2)));
    else if (name === 'rustle') this.noise(now, 0.35, 2600, 1300, 0.09, 0.7);
    else if (name === 'found') chime([74, 78, 81, 86], 0.08, 0.5);
    else if (name === 'gust') this.noise(now, 0.9, 400, 900, 0.12, 0.9);
    else if (name === 'chimes') { for (const [note, volume] of [[62, 0.9], [69, 0.4], [74, 0.6], [78, 0.3]]) { this.box(note + up, now, volume, into); this.box(note + up, now + 0.7, volume * 0.6, into); } }
    else if (name === 'mission' || name === 'hint' || name === 'helped') chime([78, 81], 0.14, 0.4);
    else if (name === 'finish') [62, 66, 69, 74, 78, 81, 86].forEach((note, k) => { this.box(note + up, now + k * 0.11, 0.7, into); if (k < 3) this.harp(note + up - 12, now + k * 0.11, 0.8, into); });
  }

  /** A step of the round dance that was in time plays the next note of its tune. */
  step(k) {
    if (!this.context || !this.on || this.context.state !== 'running') return;
    const now = this.context.currentTime, note = HORA[k % HORA.length];
    this.flute(note, now, 0.5, 0.5);
    this.harp(note - 12, now, 0.8, this.effects);
    this.harp(k % 4 < 2 ? 50 : 45, now, 0.7, this.effects);
  }

  /** The runners of the sled on the snow. */
  glide(sled) {
    if (!this.context || !this.on || this.context.state !== 'running' || sled.air) return;
    const now = this.context.currentTime;
    if (now - (this.creak || 0) < 0.16) return;
    this.creak = now;
    this.noise(now, 0.3, 1100 + sled.vx, 900 + sled.vx, 0.035, 0.6);
  }

  /** The small sounds of the place, now and then: `around` is a season, 'night' or 'storm'. */
  live(time) {
    if (!this.context || !this.on || this.context.state !== 'running') return;
    this.until = (this.until === undefined ? 2 : this.until) - time;
    if (this.until > 0) return;
    const now = this.context.currentTime + 0.05, around = this.around, any = Math.random;
    if (around === 'storm') { this.until = 1.7; this.noise(now, 2.6, 320 + any() * 260, 460 + any() * 420, 0.13, 1.1); }
    else if (around === 'rain') { this.until = 1.3; this.noise(now, 2.2, 2300 + any() * 500, 2500, 0.05, 0.4); }
    else if (around === 'night') { this.until = 2.5 + any() * 3; for (let k = 0; k < 5; k++) this.tone('sine', 4100, now + k * 0.075, 0.045, 0.008, this.effects); }
    else if (around === 'spring' || around === 'summer') { this.until = 2.5 + any() * 5; const top = 2100 + any() * 1300, count = 2 + Math.floor(any() * 3); for (let k = 0; k < count; k++) this.tone('sine', top + any() * 300, now + k * 0.14, 0.09, 0.016, this.effects, top * (0.8 + any() * 0.4)); }
    else { this.until = 3.5 + any() * 4; this.noise(now, 3, 300 + any() * 200, 520, 0.045, 0.9); }
  }

  // ---- music --------------------------------------------------------------------------------

  play(song) {
    this.waiting = song;
    if (!this.context) return;
    if (this.song === song) return;
    this.song = song;
    this.beat = 0;
    this.when = this.context.currentTime + 0.15;
    if (!this.timer) this.timer = setInterval(() => this.plan(), 60);
  }

  plan() {
    const song = this.song, context = this.context;
    if (!song || context.state !== 'running') return;
    if (this.when < context.currentTime - 1) this.when = context.currentTime + 0.1;
    while (this.when < context.currentTime + RATE_LOOK) {
      song.step(this, this.beat, this.when);
      this.beat++;
      this.when += song.pace;
    }
  }
}

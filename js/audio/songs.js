// The tunes of the game, all composed for it. A song knows its pace (seconds for a step), its bar (steps) and what is played
// at every step.
//
// Every chapter has its own tune, in its own key, metre and colour: tests/songs.py sees to it that no two are alike.
// THEME belongs to the two of them. It is heard twice: when they first set out, and when all of them are home.
//
// `song` takes melodies as 'number:steps' words, with MIDI numbers; 0 is a rest. `piece` takes names of notes, a '|' after
// every bar, and '-' for a rest; it has two parts, A and B, sung in the order of its form, where '.' is only the accompaniment.

const line = text => {
  const tune = [];
  for (const word of text.trim().split(/\s+/)) { const [note, long] = word.split(':').map(Number); for (let k = 0; k < long; k++) tune.push(k ? null : [note, long]); }
  return tune;
};

/** Puts a song together: the melody sings once, rests while the chords go on, and so again. */
function song({ pace, bar, chords, tune, lead, under, rests = 1, key = 0 }) {
  // The rest ends together with a bar, so that the melody comes back on its first beat.
  const all = tune.length, round = Math.ceil(all * (1 + rests) / bar) * bar;
  return {
    pace, bar, key, parts: { A: { tune, chords } },
    step(audio, beat, when) {
      const place = beat % round, sings = place < all, count = Math.floor(place / bar) % chords.length, now = tune[place % all];
      if (sings && now && now[0]) lead(audio, now[0], when, now[1] * pace, beat);
      under(audio, chords[count], place % bar, when, sings, count, pace);
    },
  };
}

const D = [50, 57, 66], G = [43, 59, 62], A = [45, 61, 64], Bm = [47, 59, 66], Em = [52, 59, 67], FSm = [42, 57, 61], Am = [45, 60, 64];

const THEME = line('69:2 74:2 76:2 78:4 76:2 74:3 71:1 74:2 69:6 67:2 71:2 74:2 78:3 76:1 74:2 76:6 0:6 69:2 74:2 76:2 78:4 81:2 83:3 81:1 78:2 76:4 74:2 71:2 74:2 76:2 78:2 76:2 73:2 74:6 0:6');
const ANSWER = line('81:3 83:1 81:2 78:4 74:2 76:3 78:1 76:2 71:6 79:3 81:1 79:2 78:4 74:2 76:2 78:2 79:2 76:6');
const CHORDS = [D, D, G, D, G, Bm, A, A, D, Bm, G, A, G, A, D, D], TURN = [D, Bm, Em, G, Em, Bm, A, A];

const PITCH = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 };
const bend = text => (text === '#' ? 1 : text === 'b' ? -1 : 0);

/** 'c#5:2 e5:4 | -:6' */
function notes(text, bar) {
  const tune = [];
  text.split('|').forEach((words, count) => {
    let sum = 0;
    for (const word of words.trim().split(/\s+/)) {
      const [, letter, sign, octave, steps] = /^([a-g-])([#b]?)(\d?):(\d+)$/.exec(word), long = Number(steps);
      for (let k = 0; k < long; k++) tune.push(k ? null : [letter === '-' ? 0 : 12 * (Number(octave) + 1) + PITCH[letter] + bend(sign), long]);
      sum += long;
    }
    if (sum !== bar) throw new Error('bar ' + (count + 1) + ' has ' + sum + ' steps: ' + words);
  });
  return tune;
}

/** 'C Am F G': the bass, and the two other tones of each chord above it. */
const harmony = text => text.split(' ').map(name => {
  const [, letter, sign, minor] = /^([A-G])([#b]?)(m?)$/.exec(name), root = PITCH[letter.toLowerCase()] + bend(sign), above = tone => 55 + (((root + tone - 55) % 12) + 12) % 12;
  return [40 + (((root - 40) % 12) + 12) % 12, above(minor ? 3 : 4), above(7)].map((tone, k, all) => (k === 1 ? Math.min(all[1], all[2]) : k === 2 ? Math.max(all[1], all[2]) : tone));
});

/** Two parts and an accompaniment. `leads` take turns, so that a part that comes back is sung by another voice. `key` is the distance
 *  of its key (for a minor one, of the major one that shares its notes) from D, in which the sounds of the game are tuned. */
function piece({ pace, bar, key, a, b, form = 'AABA.', leads, under }) {
  const parts = { A: { tune: notes(a[1], bar), chords: harmony(a[0]) }, B: { tune: notes(b[1], bar), chords: harmony(b[0]) } }, plan = [];
  let turn = 0, all = 0;
  for (const letter of form) { const part = parts[letter] || parts.A; plan.push({ from: all, tune: letter === '.' ? null : part.tune, chords: part.chords, lead: leads[turn % leads.length] }); all += part.tune.length; if (letter !== '.') turn++; }
  return {
    pace, bar, key, parts,
    step(audio, beat, when) {
      const place = beat % all, part = plan.filter(one => one.from <= place).pop(), at = place - part.from, now = part.tune && part.tune[at], count = Math.floor(at / bar);
      if (now && now[0]) part.lead(audio, now[0], when, now[1] * pace, at);
      under(audio, part.chords[count], at % bar, when, Boolean(part.tune), count, pace);
    },
  };
}

const hum = (audio, chord, when, long, volume, up = 0) => { for (const tone of chord) audio.strings(tone + up, when, long, volume); };

// Summer: a walking song, whistled in the fields, over a bass that walks too.
const summer = piece({
  pace: 0.20, bar: 8, key: -2, form: 'AABAB.',
  a: ['C C F C Am F G G', 'g4:2 c5:2 d5:1 e5:3 | g5:3 e5:1 d5:2 c5:2 | a4:2 c5:2 a4:1 c5:1 f5:2 | e5:6 -:2 | e5:2 a5:2 g5:1 e5:1 c5:2 | a4:2 c5:2 d5:1 c5:3 | b4:2 d5:2 g5:2 f5:1 d5:1 | d5:6 -:2'],
  b: ['F C G Am F C G C', 'a5:3 g5:1 f5:2 c5:2 | g5:3 e5:1 c5:4 | d5:2 b4:2 d5:2 g5:2 | e5:4 c5:2 a4:2 | f5:3 e5:1 d5:2 c5:2 | e5:2 g5:2 c6:4 | b5:2 g5:2 f5:1 d5:1 b4:2 | c5:6 -:2'],
  leads: [(audio, note, when, long) => audio.flute(note, when, long, 0.42), (audio, note, when) => { audio.harp(note, when, 0.62, audio.music); audio.pluck(note + 12, when, 0.14); }],
  under(audio, chord, part, when, sings) {
    if (part % 4 === 0) audio.harp(chord[0] + (part ? 7 : 0), when, 0.6, audio.music);
    if (part % 4 === 2) { audio.pluck(chord[1] + 12, when, 0.17); audio.pluck(chord[2] + 12, when, 0.15); }
    if (!sings && part % 2) audio.pluck(chord[1 + (part % 4 === 1 ? 0 : 1)] + 24, when, 0.10);
  },
});

// Autumn: a waltz in a minor key, low and warm.
const autumn = piece({
  pace: 0.25, bar: 6, key: 5,
  a: ['Em Em Am Em C Am B B', 'e4:3 f#4:1 g4:2 | b4:4 g4:2 | c5:3 b4:1 a4:2 | b4:6 | e5:4 c5:2 | a4:3 b4:1 c5:2 | b4:2 d#5:2 f#5:2 | b4:4 -:2'],
  b: ['G D C G Am Em B Em', 'd5:4 b4:2 | a4:2 d5:2 f#5:2 | e5:4 c5:2 | b4:4 g4:2 | c5:3 b4:1 a4:2 | g4:4 e4:2 | f#4:2 d#4:2 f#4:2 | e4:6'],
  leads: [(audio, note, when, long) => { audio.flute(note, when, long, 0.40); audio.harp(note, when, 0.34, audio.music); }, (audio, note, when, long) => { audio.flute(note + 12, when, long, 0.30); audio.harp(note, when, 0.5, audio.music); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.65, audio.music); hum(audio, chord, when, 6 * pace, 0.4); }
    if (part === 2 || part === 4) { audio.pluck(chord[1], when, 0.26); audio.pluck(chord[2], when, 0.24); }
    if (!sings && part === 5) audio.harp(chord[2] + 12, when, 0.3, audio.music);
  },
});

// Winter: a music box that runs up and down like somebody skating.
const winter = piece({
  pace: 0.24, bar: 8, key: 3,
  a: ['F Dm Bb C F Dm Gm C', 'c5:1 f5:1 a5:2 g5:1 f5:1 c6:2 | a5:4 f5:2 d5:2 | d5:1 f5:1 bb5:2 a5:1 g5:1 f5:2 | g5:6 -:2 | c5:1 f5:1 a5:2 c6:1 a5:1 f5:2 | d6:4 a5:2 f5:2 | bb5:1 a5:1 g5:2 d5:2 g5:2 | e5:4 c5:2 -:2'],
  b: ['Bb F Gm Dm Bb F C F', 'f5:6 d5:2 | c5:6 f5:2 | g5:4 bb5:4 | a5:6 f5:2 | d6:4 bb5:4 | c6:4 a5:4 | g5:2 a5:2 g5:2 e5:2 | f5:6 -:2'],
  leads: [(audio, note, when) => { audio.box(note, when, 0.6, audio.music); audio.box(note + 12, when + 0.02, 0.12, audio.music); }, (audio, note, when) => { audio.box(note, when, 0.5, audio.music); audio.pluck(note - 12, when, 0.24); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.5, audio.music); hum(audio, chord, when, 8 * pace, sings ? 0.4 : 0.6, 12); }
    if (part === 4) audio.harp(chord[2], when, 0.32, audio.music);
    if (part % 2 === 0) audio.tone('sine', 3150, when, 0.07, 0.012, audio.music);
    if (!sings && part % 2) audio.box(chord[1 + (part === 3 || part === 7 ? 1 : 0)] + 24, when, 0.14, audio.music);
  },
});

// The storm: long low strings, and only pieces of the theme, far away.
const storm = song({
  pace: 0.30, bar: 6, chords: [Bm, Bm, G, G, Em, Em, FSm, FSm], rests: 0,
  tune: line('66:6 71:6 74:9 73:3 71:6 67:6 66:6 0:6'),
  lead: (audio, note, when, long) => audio.flute(note, when, long, 0.34),
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.7, audio.music); for (const tone of chord) audio.strings(tone, when, 7 * pace, 0.9); }
    if (part === 3) audio.harp(chord[0] + 7, when, 0.35, audio.music);
  },
});

// A night in winter: hardly any notes, falling as slowly as the snow.
const night = piece({
  pace: 0.33, bar: 6, key: 6, form: 'AB.',
  a: ['Ab Fm Db Eb Ab Db Eb Ab', 'eb5:5 c5:1 | ab4:6 | f5:5 db5:1 | bb4:6 | c5:3 eb5:3 | f5:3 ab5:3 | g5:3 eb5:3 | ab5:6'],
  b: ['Fm Cm Db Ab Bbm Eb Fm Eb', 'c5:6 | eb5:3 c5:3 | db5:5 f5:1 | eb5:6 | db5:3 bb4:3 | g4:3 bb4:3 | ab4:6 | bb4:4 -:2'],
  leads: [(audio, note, when, long) => audio.flute(note, when, long, 0.42), (audio, note, when) => audio.box(note + 12, when, 0.34, audio.music)],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.45, audio.music); hum(audio, chord, when, 6 * pace, 0.75); }
    if (part === 3) audio.harp(chord[1] + 12, when, 0.22, audio.music);
    if (part === 4) audio.harp(chord[2] + 12, when, 0.18, audio.music);
  },
});

// The carollers: a round, cheerful song with a drum and a bell.
const carol = song({
  pace: 0.19, bar: 8, key: 5, chords: [G, G, Am, G, G, Em, D, G], rests: 0,
  tune: line('67:2 71:2 74:2 71:1 72:1 74:2 76:2 74:4 72:2 71:2 69:2 71:1 72:1 71:2 69:2 67:4 74:2 79:2 78:1 76:1 74:2 76:2 74:1 72:1 71:4 69:2 72:2 71:2 69:2 66:2 67:8'),
  lead: (audio, note, when, long) => { audio.flute(note, when, long, 0.5); audio.flute(note - 12, when, long, 0.3); audio.box(note + 12, when, 0.16, audio.music); },
  under(audio, chord, part, when, sings, count, pace) {
    if (part % 4 === 0) { audio.harp(chord[0] + (part ? 7 : 0), when, 0.75, audio.music); audio.tone('sine', 95, when, 0.16, 0.12, audio.music, 60); }
    if (part % 4 === 2) { audio.pluck(chord[1] + 12, when, 0.26); audio.pluck(chord[2] + 12, when, 0.22); audio.noise(when, 0.04, 5200, 4200, 0.03, 1, audio.music); }
    if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 8 * pace, 0.35);
  },
});

// Spring: a flute sings the theme over quick, light strings, as if they still called to each other.
const spring = song({
  pace: 0.22, bar: 6, chords: CHORDS.concat(TURN), tune: THEME.concat(ANSWER), rests: 0.5,
  lead: (audio, note, when, long, beat) => { audio.flute(note, when, long, 0.40); if (beat % 12 === 0) audio.box(note + 12, when, 0.2, audio.music); },
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) audio.harp(chord[0], when, 0.5, audio.music);
    if (part) audio.pluck(chord[1 + part % 2] + 12, when, part % 3 ? 0.11 : 0.17);
    if (!sings && part === 0) for (const tone of chord) audio.strings(tone + 12, when, 6 * pace, 0.45);
  },
});

// The second spring: it skips from bough to bough, on plucked strings.
const blossom = piece({
  pace: 0.18, bar: 6, key: -5, form: 'AABAB.',
  a: ['A A D E A F#m Bm E', 'e5:2 c#5:1 a4:2 c#5:1 | e5:1 f#5:1 e5:1 c#5:3 | d5:2 f#5:1 a5:2 f#5:1 | e5:3 b4:3 | c#5:2 e5:1 a5:2 e5:1 | f#5:1 e5:1 c#5:1 a4:3 | b4:2 d5:1 f#5:2 d5:1 | e5:3 -:3'],
  b: ['D A E A D A E A', 'a5:3 f#5:3 | e5:1 f#5:1 e5:1 c#5:3 | b4:2 e5:1 g#5:2 b5:1 | a5:3 e5:3 | f#5:2 a5:1 f#5:1 d5:2 | c#5:2 e5:1 a5:3 | g#5:2 f#5:1 e5:2 d5:1 | c#5:3 a4:3'],
  leads: [(audio, note, when) => { audio.pluck(note, when, 0.62); audio.box(note, when, 0.16, audio.music); }, (audio, note, when, long) => { audio.flute(note, when, long, 0.30); audio.pluck(note, when, 0.34); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) audio.harp(chord[0], when, 0.5, audio.music);
    if (part === 3) audio.harp(chord[1], when, 0.36, audio.music);
    if (part === 2 || part === 5) audio.pluck(chord[2] + 12, when, 0.13);
    if (!sings && part === 0) hum(audio, chord, when, 6 * pace, 0.45, 12);
  },
});

// The first kiss: a slow song with wide leaps, that holds its breath at the end of every line.
const kiss = piece({
  pace: 0.28, bar: 8, key: 2, form: 'ABA.',
  a: ['E C#m A B E G#m A B', 'b4:2 g#5:4 f#5:2 | e5:6 c#5:2 | c#5:2 a5:4 g#5:2 | f#5:6 -:2 | b4:2 g#5:4 b5:2 | b5:3 g#5:1 d#5:4 | e5:2 c#5:2 a4:2 c#5:2 | b4:6 -:2'],
  b: ['A B G#m C#m A E B E', 'a5:4 g#5:2 e5:2 | f#5:4 d#5:2 b4:2 | g#5:4 b5:4 | c#6:6 g#5:2 | a5:2 g#5:2 e5:2 c#5:2 | b4:4 e5:4 | d#5:4 f#5:2 d#5:2 | e5:6 -:2'],
  leads: [(audio, note, when, long) => { audio.flute(note, when, long, 0.44); audio.flute(note - 12, when, long, 0.16); }, (audio, note, when, long) => { audio.harp(note, when, 0.6, audio.music); audio.flute(note, when, long, 0.18); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) hum(audio, chord, when, 8 * pace, 0.7);
    const run = [chord[0], chord[0] + 7, chord[1], chord[2], chord[1] + 12, chord[2], chord[1], chord[0] + 7];
    audio.harp(run[part], when, part ? 0.2 : 0.5, audio.music);
  },
});

// Midsummer night: five slow beats instead of four, so that nobody knows where the ring of the dancers closes.
const midsummer = piece({
  pace: 0.23, bar: 10, key: -2, form: 'AB.',
  a: ['Am F C G Am F C G', 'e5:3 c5:3 a4:4 | c5:3 f5:3 a5:4 | g5:3 e5:3 c5:4 | d5:6 b4:4 | e5:3 a5:3 g5:4 | a5:6 f5:4 | e5:3 g5:3 c6:4 | b5:6 g5:4'],
  b: ['Dm Am F E', 'a5:3 f5:3 d5:4 | c5:3 e5:3 a5:4 | a5:3 g5:3 f5:4 | e5:6 g#4:4'],
  leads: [(audio, note, when) => { audio.box(note, when, 0.42, audio.music); audio.harp(note, when, 0.32, audio.music); }, (audio, note, when, long) => audio.flute(note, when, long, 0.38)],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.5, audio.music); hum(audio, chord, when, 10 * pace, 0.55); }
    if (part === 3 || part === 6) audio.pluck(chord[part / 3] + 12, when, 0.2);
    if (part === 8 && count % 2) audio.box(chord[1] + 36, when, 0.09, audio.music);
  },
});

// The wedding: a round dance in the manner of a hora, two flutes a third apart over a quick bass.
const wedding = song({
  pace: 0.17, bar: 6, chords: [D, D, G, A, D, Bm, Em, A, G, D, A, D], rests: 0,
  tune: line('74:2 76:1 78:2 76:1 74:2 71:1 69:3 71:2 74:1 79:2 78:1 76:2 74:1 73:3 74:2 76:1 78:2 81:1 78:2 76:1 74:3 76:2 74:1 71:2 74:1 76:2 73:1 69:3 79:2 78:1 79:2 83:1 81:2 78:1 74:3 76:2 78:1 76:2 73:1 74:6'),
  lead: (audio, note, when, long, beat) => { audio.flute(note, when, long, 0.42); audio.flute(note - 5, when, long, 0.2); if (beat % 3 === 0) audio.pluck(note + 12, when, 0.12); },
  under(audio, chord, part, when, sings, count, pace) {
    if (part % 3 === 0) { audio.harp(chord[0] + (part ? 7 : 0), when, 0.7, audio.music); audio.tone('sine', 92, when, 0.13, 0.11, audio.music, 60); }
    if (part % 3 === 2) { audio.pluck(chord[1] + 12, when, 0.2); audio.pluck(chord[2] + 12, when, 0.17); }
    if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 6 * pace, 0.32);
  },
});

// Their first house: it swings a little, as somebody does who sings at work.
const hearth = piece({
  pace: 0.13, bar: 12, key: -4,
  a: ['Bb Gm Cm F Bb Eb F Bb', 'd5:2 eb5:1 f5:3 d5:2 bb4:1 g4:3 | bb4:2 d5:1 g5:3 f5:2 d5:1 bb4:3 | c5:2 eb5:1 g5:3 eb5:2 c5:1 g4:3 | a4:2 c5:1 f5:6 -:3 | d5:2 eb5:1 f5:3 bb5:2 f5:1 d5:3 | g5:2 f5:1 eb5:3 bb4:2 c5:1 eb5:3 | c5:2 d5:1 c5:3 a4:2 g4:1 a4:3 | bb4:9 -:3'],
  b: ['Eb Bb Cm F Gm Eb F Bb', 'g5:3 eb5:3 bb4:3 eb5:3 | f5:6 d5:3 bb4:3 | eb5:3 g5:3 c6:6 | a5:3 f5:3 c5:6 | d5:3 g5:3 bb5:6 | g5:2 f5:1 eb5:3 g5:6 | f5:2 eb5:1 c5:3 a4:6 | bb4:9 -:3'],
  leads: [(audio, note, when) => { audio.harp(note, when, 0.66, audio.music); audio.pluck(note, when, 0.2); }, (audio, note, when, long) => audio.flute(note, when, long, 0.36)],
  under(audio, chord, part, when, sings, count, pace) {
    if (part % 3 === 0) audio.harp([chord[0], chord[1] - 12, chord[2] - 12, chord[1] - 12][part / 3], when, 0.5, audio.music);
    if (part === 3 || part === 9) { audio.pluck(chord[1] + 12, when, 0.17); audio.pluck(chord[2] + 12, when, 0.15); audio.noise(when, 0.05, 4800, 4000, 0.02, 1, audio.music); }
    if (!sings && part === 0) hum(audio, chord, when, 12 * pace, 0.4, 12);
  },
});

// The lullaby: few notes, near each other, to and fro as a cradle.
const lullaby = piece({
  pace: 0.35, bar: 6, key: 5, form: 'AAB.',
  a: ['G G C G D G D G', 'b4:4 d5:2 | b4:4 d5:2 | e5:4 c5:2 | b4:6 | a4:4 d5:2 | b4:4 g4:2 | f#4:4 a4:2 | g4:6'],
  b: ['C G D Em C G D G', 'e5:2 g5:2 e5:2 | d5:6 | a4:2 d5:2 f#5:2 | e5:6 | c5:2 e5:2 c5:2 | b4:4 d5:2 | a4:4 f#4:2 | g4:6'],
  leads: [(audio, note, when) => audio.box(note + 12, when, 0.46, audio.music), (audio, note, when, long) => { audio.flute(note, when, long, 0.34); audio.box(note + 12, when, 0.14, audio.music); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.42, audio.music); hum(audio, chord, when, 6 * pace, 0.4); }
    if (part === 4) { audio.harp(chord[1], when, 0.2, audio.music); audio.harp(chord[2], when, 0.18, audio.music); }
  },
});

// Strawberries: a polka for short legs.
const family = piece({
  pace: 0.155, bar: 8, key: 1, form: 'AABBA.',
  a: ['Eb Eb Bb Eb Eb Ab Bb Eb', 'g5:1 g5:1 bb5:2 g5:1 eb5:1 bb4:2 | eb5:1 f5:1 g5:1 ab5:1 bb5:4 | ab5:1 ab5:1 f5:2 d5:1 f5:1 bb4:2 | g5:2 eb5:2 bb4:4 | g5:1 g5:1 bb5:2 g5:1 eb5:1 bb4:2 | c5:1 eb5:1 ab5:2 c6:2 ab5:2 | bb5:1 ab5:1 f5:1 d5:1 bb4:2 d5:2 | eb5:4 -:4'],
  b: ['Cm Gm Ab Bb Cm Gm Ab Bb', 'c5:2 eb5:2 g5:2 eb5:2 | d5:2 g5:2 bb5:4 | c6:1 bb5:1 ab5:2 eb5:2 c5:2 | d5:2 f5:2 bb5:4 | g5:1 f5:1 eb5:2 c5:2 g5:2 | bb5:2 g5:2 d5:4 | c5:1 eb5:1 ab5:2 ab5:1 g5:1 f5:2 | f5:2 d5:2 bb4:4'],
  leads: [(audio, note, when, long) => audio.flute(note, when, Math.min(long, 0.24), 0.42), (audio, note, when) => { audio.box(note, when, 0.4, audio.music); audio.pluck(note, when, 0.3); }],
  under(audio, chord, part, when) {
    if (part % 4 === 0) audio.harp(chord[0] + (part ? 7 : 0), when, 0.62, audio.music);
    if (part % 4 === 2) { audio.pluck(chord[1] + 12, when, 0.22); audio.pluck(chord[2] + 12, when, 0.19); audio.noise(when, 0.04, 5200, 4200, 0.022, 1, audio.music); }
  },
});

// Falling leaves: two, two and three, the limping step of the old dances.
const leaves = piece({
  pace: 0.18, bar: 7, key: -2, form: 'AABBA.',
  a: ['Dm Dm G Dm Dm C G Am', 'a4:2 d5:2 e5:3 | f5:2 e5:2 d5:3 | b4:2 d5:2 g5:3 | f5:2 d5:2 a4:3 | a4:2 d5:2 f5:3 | g5:2 e5:2 c5:3 | d5:2 b4:2 g4:3 | a4:4 -:3'],
  b: ['F C G Dm F C Am Dm', 'a5:2 f5:2 c5:3 | g5:2 e5:2 c5:3 | b4:2 d5:2 g5:3 | f5:4 d5:3 | a5:2 c6:2 a5:3 | g5:2 e5:2 g5:3 | e5:2 c5:2 a4:3 | d5:4 -:3'],
  leads: [(audio, note, when, long) => { audio.flute(note, when, long, 0.38); audio.pluck(note, when, 0.16); }, (audio, note, when) => audio.harp(note, when, 0.7, audio.music)],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.62, audio.music); audio.tone('sine', 88, when, 0.14, 0.09, audio.music, 58); }
    if (part === 2 || part === 4) audio.pluck(chord[part / 2] + 12, when, 0.24);
    if (part === 6) audio.pluck(chord[1] + 12, when, 0.12);
    if (!sings && part === 0) hum(audio, chord, when, 7 * pace, 0.5, 12);
  },
});

// Snow at the window: four voices, as in a small wooden church.
const snowlight = piece({
  pace: 0.30, bar: 8, key: -1, form: 'ABA.',
  a: ['Db Ab Bbm Gb Db Gb Ab Ab', 'ab4:4 db5:4 | c5:4 eb5:4 | db5:2 eb5:2 f5:4 | db5:4 bb4:4 | ab4:4 f5:4 | gb5:4 f5:2 db5:2 | eb5:6 c5:2 | eb5:4 -:4'],
  b: ['Gb Db Ab Bbm Gb Db Ab Db', 'bb4:4 db5:4 | f5:4 ab5:4 | ab5:4 eb5:4 | f5:6 db5:2 | gb5:4 db5:4 | f5:4 ab4:4 | c5:4 eb5:4 | db5:6 -:2'],
  leads: [(audio, note, when, long) => { audio.strings(note, when, long, 1.9); audio.box(note + 12, when, 0.26, audio.music); }, (audio, note, when, long) => { audio.flute(note, when, long, 0.36); audio.strings(note - 12, when, long, 0.9); }],
  under(audio, chord, part, when, sings, count, pace) {
    if (part === 0) { audio.harp(chord[0], when, 0.5, audio.music); hum(audio, chord, when, 8 * pace, 0.7); }
    if (part === 4) audio.harp(chord[1], when, 0.26, audio.music);
    if (!sings && part % 4 === 2) audio.box(chord[2] + 24, when, 0.14, audio.music);
  },
});

// Home: the theme whole and full, every instrument that was heard on the way together.
const home = song({
  pace: 0.29, bar: 6, chords: CHORDS.concat(TURN, TURN), rests: 0.2, tune: THEME.concat(ANSWER, ANSWER),
  lead: (audio, note, when, long, beat) => { audio.flute(note, when, long, 0.34); audio.box(note, when, 0.3, audio.music); audio.harp(note - 12, when, 0.34, audio.music); if (beat >= THEME.length + ANSWER.length) audio.flute(note - 5, when, long, 0.16); },
  under(audio, chord, part, when, sings, count, pace) {
    if (part % 2 === 0) audio.harp(part ? chord[part / 2] : chord[0], when, 0.42, audio.music);
    if (part === 3) audio.pluck(chord[2] + 24, when, 0.09);
    if (part === 0) { audio.tone('sine', 82, when, 0.16, 0.06, audio.music, 58); for (const tone of chord) audio.strings(tone + 12, when, 6 * pace, 0.55); }
  },
});

export const SONGS = { spring, summer, autumn, winter, storm, night, blossom, kiss, midsummer, wedding, hearth, lullaby, family, leaves, carol, snowlight, home };

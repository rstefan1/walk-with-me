// Puts the game on the page: loads the boards one after the other, runs the clock, and passes on what happens
// to the words, the sounds, the pictures of the album and the memory.
import { createGfx } from './core/gfx.js';
import { Library, choose } from './core/assets.js';
import { Pace } from './core/pace.js';
import { Input } from './core/input.js';
import { fresh, recall, keep } from './core/save.js';
import { Audio } from './audio/audio.js';
import { SONGS } from './audio/songs.js';
import { World } from './board/world.js';
import { View } from './board/view.js';
import { files, art, always } from './board/art.js';
import { BOARDS, CHAPTERS, build } from './boards/index.js';
import { Words } from './ui/words.js';
import { Album } from './ui/album.js';

const $ = id => document.getElementById(id);
const wish = new URLSearchParams(location.search), trial = wish.has('board');
const book = new Album(CHAPTERS, BOARDS, build);
const REST = { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };
/** What the other one says when somebody has fallen in. */
const SPLASH = {
  winter: ['Te-am prins! Hai, încă o dată.', 'Dă-mi mâna! Așa.', 'Zăpadă până la urechi! Nu-i nimic.'],
  water: ['Te-am prins! Hai, încă o dată.', 'Dă-mi mâna! Așa.', 'Ne-am udat puțin. Nu-i nimic.'],
  apart: ['Ai pățit ceva? Mai încearcă o dată!', 'E rece apa? Hai, poți!', 'Ia-ți avânt și sari!'],
};
const SOAKED = ['Ne-a prins ploaia! Fugim după ce trece rafala.', 'Umbrela s-a întors pe dos. Încă o dată!', 'Ud leoarcă. Hai înapoi sub acoperiș!'];
const FINAL = 'Au ajuns acasă, toți patru. Aici se termină jocul.';
const PHOTO = [384, 288];
/** The least time between two pictures, in seconds: screens with 120 and more pictures a second get every second one, and behind a
 *  title, where nobody plays, thirty are enough. */
const LEAST = 0.0095, CALM = 0.03;

const pace = new Pace(1), handheld = matchMedia('(pointer: coarse)').matches;
const audio = new Audio(), words = new Words(), input = new Input($('pad'), $('jump'), $('act'), $('love'));
const canvas = $('game'), gfx = createGfx(canvas, wish.has('plain')), library = new Library(gfx), stay = always(gfx);
let state = trial ? null : recall(), board, world, view;
let weak = false, best = 'full';          // what this device is by itself; a hard moment is told by `pace`
let mode = 'load', touch = handheld, last = 0, dense = 1, quiet = 0, shot = null, hung = 0, epilogue = 0, stale = true, veiled = 0;

/** A number with its noun, as it is said in Romanian: o inimioară, 15 inimioare, 20 de inimioare. */
const many = (n, one, more) => n === 1 ? one : n + (n % 100 > 0 && n % 100 < 20 ? ' ' : n ? ' de ' : ' ') + more;
const wait = seconds => new Promise(resolve => setTimeout(resolve, seconds * 1000));
const total = () => Object.keys(state.hearts).reduce((sum, id) => sum + state.hearts[id], 0);

/** Loads a board and puts it on the page. */
async function enter(index, told) {
  const next = build(index), list = files(next), soon = index + 1 < BOARDS.length ? files(build(index + 1)) : [];
  // After a hard moment the next board has smaller pictures; when all is well again, the full ones come back.
  const set = pace.level && best === 'full' && !wish.has('set') ? 'half' : best;
  if (set !== library.set) library.use(set);
  await library.fetch(list, told);
  const textures = await library.open(list, soon);
  board = next;
  world = new World(board, happen);
  view = new View(gfx, world, art(board, textures, stay), weak);
  view.low = weak || pace.level > 0;
  words.open(world, state);
  state.hearts[board.id] = 0;
  quiet = 0;
  resize();
  // The next board is loaded while this one is played.
  library.fetch(soon).catch(() => {});
  if (BOARDS[index + 1]) card(BOARDS[index + 1].chapter);
}

/**
 * The picture of a chapter. The file is asked for while the board before it is played; all of them are painted on
 * the one canvas of the veil, since a browser keeps an opened copy of every picture it has shown on the page.
 */
const cards = {};
function card(chapter) {
  const number = chapter.number;
  for (const other of Object.keys(cards)) if (Math.abs(other - number) > 1) delete cards[other];
  return cards[number] = cards[number] || new Promise(ready => {
    const ask = new XMLHttpRequest(), lost = () => { delete cards[number]; ready(null); };
    ask.open('GET', 'assets/cards/' + number + '.jpg');
    ask.responseType = 'blob';
    ask.onload = () => ask.status < 400 ? ready(ask.response) : lost();
    ask.onerror = lost;
    ask.send();
  });
}

/** Opens a file with a picture. Old browsers know only the way through an image. */
function open(file) {
  if (window.createImageBitmap) return createImageBitmap(file);
  return new Promise((ready, lost) => {
    const image = new Image(), url = URL.createObjectURL(file);
    image.onload = () => { URL.revokeObjectURL(url); ready(image); };
    image.onerror = lost;
    image.src = url;
  });
}

let turn = 0;
/** Paints the picture of a chapter on the veil, or empties it. */
async function paint(chapter) {
  const mine = ++turn, sheet = $('veil').querySelector('canvas');
  if (!chapter) { sheet.width = sheet.height = 0; return; }
  try {
    const file = await card(chapter), picture = file && await open(file);
    if (picture && mine === turn) {
      sheet.width = picture.width;
      sheet.height = picture.height;
      sheet.getContext('2d').drawImage(picture, 0, 0);
    }
    if (picture && picture.close) picture.close();
  } catch (error) { console.error(error); }
}

/** The name of a board on the veil between two boards. */
function name(plan) {
  $('veil').querySelector('i').textContent = plan.part ? '' : (plan.chapter.dream ? 'Viitorul, așa cum îl visează · ' : '') + plan.chapter.name;
  $('veil').querySelector('b').textContent = plan.name;
  $('veil').querySelector('span').textContent = plan.lead === 'she' ? 'Acum o conduci pe ea' : 'Acum îl conduci pe el';
}

/** From one board to the next. */
async function pass(index) {
  mode = 'pass';
  input.release();
  state.board = index;
  state.reached = Math.max(state.reached, index);
  remember();
  name(BOARDS[index]);
  // Without its picture the veil is one colour: nobody waits long for it.
  await Promise.race([paint(BOARDS[index].chapter), wait(0.5)]);
  $('veil').classList.add('on');
  await wait(2);
  for (;;) {
    try { await enter(index); break; } catch (error) {
      console.error(error);
      $('veil').querySelector('span').textContent = 'Aștept internetul…';
      await wait(3);
    }
  }
  mode = 'play';
  pace.rest(2);
  controls();
  $('veil').classList.remove('on');
  tune();
  // Once it has faded, the picture leaves the memory too.
  setTimeout(() => { if (mode !== 'pass') paint(null); }, 700);
}

function remember() { if (!trial) keep(state); }

function resize() {
  const width = innerWidth, height = innerHeight;
  dense = Math.min(window.devicePixelRatio || 1, 2, 1920 / Math.max(width, height) * 1.1);
  if (weak) dense = Math.min(dense, Math.max(0.8, 1280 / Math.max(width, height)));
  // On a large screen fewer than 640 000 pixels look blurred.
  const least = handheld ? 0 : Math.sqrt(640000 / (width * height));
  if (pace.level) dense = Math.max(dense * 0.7, Math.min(dense, least));
  gfx.resize(Math.round(width * dense), Math.round(height * dense));
  if (view) view.resize(canvas.width, canvas.height);
  stale = true;
}

function shown() { $('count').textContent = total(); }

// ---- what happens on the board ------------------------------------------------------------------

function happen(what, thing, more) {
  if (view) view.happen(what, thing, more);
  if (what === 'heart') {
    state.hearts[board.id]++;
    shown();
    $('counter').classList.remove('hop');
    void $('counter').offsetWidth;
    $('counter').classList.add('hop');
  }
  if (what === 'wrong') words.think('Aici se potrivește altceva.');
  if (what === 'splash') words.think(SPLASH[board.apart ? 'apart' : board.season === 'winter' ? 'winter' : 'water'][Math.floor(Math.random() * 3)]);
  if (what === 'say') return words.say(thing.lines);
  if (what === 'soaked') words.think(SOAKED[Math.floor(Math.random() * 3)]);
  if (what === 'hora') return audio.step(thing.k);
  if (what === 'early') words.think('Încă nu… Abia ne cunoaștem. Poate la toamnă!');
  if (what === 'sway') words.think('Se leagănă! Ia-mă de mână.');
  if (what === 'hint') words.think(thing.text);
  if (what === 'helped') words.think('Am rezolvat eu partea asta. Mergem mai departe!');
  if (what === 'boost' || what === 'ride') words.hush();
  if (what === 'mission' && (world.scene || thing.kind)) { words.hush(); tune(); }
  if (what === 'cross') words.say([[world.you.who, 'Ține bine! Trec și îl leg.']]);
  if (what === 'memory') shot = { find: thing, wait: 2 };
  if (what === 'note') { if (state.notes.indexOf(thing.id) < 0) state.notes.push(thing.id); remember(); setTimeout(() => read(thing.text), 350); }
  if (what === 'sit') { words.say(thing.lines); $('photo').hidden = true; epilogue = 0.01; }
  if (what === 'flag' && more === 'carol') tune();
  if (what === 'leave' && mode === 'play' && board.index + 1 < BOARDS.length) pass(board.index + 1);
  if (what === 'land' && more < 500) return;
  if (what === 'slide') return audio.glide(thing);
  if (what === 'pulled' && thing.kind === 'lantern') what = 'light';
  if (what === 'pulled' && thing.kind === 'bell') what = 'chimes';
  audio.effect(what);
}

/** A letter is read; meanwhile the board waits. */
function read(text) {
  if (mode !== 'play') return;
  mode = 'read';
  stale = true;
  input.release();
  input.enabled = false;
  controls();
  $('paper').querySelector('p').textContent = text;
  $('paper').hidden = false;
}

function fold() {
  if ($('paper').hidden) return;
  $('paper').hidden = true;
  mode = 'play';
  input.enabled = true;
  controls();
}

/** The picture of a memory is what is on the board right now: it must be taken in the same moment in which it was drawn. */
function snap() {
  if (!shot || --shot.wait > 0) return;
  const { find } = shot, [wide, high] = PHOTO, page = document.createElement('canvas');
  shot = null;
  page.width = wide;
  page.height = high;
  const units = Math.min(760, view.width), k = view.scale, w = units * k, h = w * high / wide, x = (find.x - view.left) * k - w / 2, y = (find.y - 175 - view.top) * k - h / 2;
  const left = Math.min(Math.max(0, x), Math.max(0, canvas.width - w)), top = Math.min(Math.max(0, y), Math.max(0, canvas.height - h));
  page.getContext('2d').drawImage(canvas, left, top, w, h, 0, 0, wide, high);
  const picture = page.toDataURL('image/jpeg', 0.74);
  state.memories[find.id] = { picture, text: find.text };
  remember();
  $('photo').querySelector('img').src = picture;
  $('photo').querySelector('p').textContent = find.text;
  $('photo').hidden = false;
  clearTimeout(hung);
  hung = setTimeout(() => { $('photo').hidden = true; }, 4600);
}

/** Music by the sky, the storm and what was done. */
function tune() {
  if (!board) return;
  const x = world.me.x, sky = board.skies.filter(([at]) => at < 900 || at < x).pop(), night = sky && sky[1] === 'night', storm = world.storm(x, 'snow'), rain = world.storm(x, 'rain');
  const carol = world.flags.carol && Math.abs(x - world.targets[0].x) < 2600;
  // In the round dance the steps are the music.
  const dances = world.scene && world.scene.kind === 'hora';
  audio.play(dances ? null : SONGS[carol ? 'carol' : storm > 0.35 ? 'storm' : night && !board.chapter.dream ? (board.season === 'winter' ? 'night' : 'midsummer') : board.song]);
  audio.around = storm > 0.2 ? 'storm' : rain > 0.2 ? 'rain' : night ? 'night' : board.season;
}

/** The end of a chapter: what has happened, and its pictures. After the last one it says that the game is over. */
function close() {
  const { chapter } = board, album = $('album');
  mode = 'end';
  state.done = board.index + 1 >= BOARDS.length;
  if (!state.done) { state.board = board.index + 1; state.reached = Math.max(state.reached, state.board); }
  remember();
  input.enabled = false;
  controls();
  const over = state.done, head = $('end').querySelector('h1');
  $('end').classList.toggle('final', over);
  $('end').querySelector('h2').hidden = over;
  head.hidden = !over;
  if (over) head.firstElementChild.src = 'assets/ui/final.png';
  view.feast = over;
  $('end').querySelector('h2').textContent = chapter.name;
  $('tale').textContent = over ? FINAL : chapter.end.join(' ');
  album.textContent = '';
  // At the very end the four of them by the fire are the picture.
  const mine = over ? [] : book.memories(chapter).filter(find => state.memories[find.id]).map(find => find.id);
  for (const id of mine) {
    const page = document.createElement('figure'), image = document.createElement('img'), text = document.createElement('figcaption');
    image.src = state.memories[id].picture;
    image.alt = '';
    text.textContent = state.memories[id].text;
    page.appendChild(image);
    page.appendChild(text);
    album.appendChild(page);
  }
  $('sum').textContent = 'Ați adunat ' + many(total(), 'o inimioară', 'inimioare') + (over ? ' și ați găsit ' + many(state.notes.length, 'o scrisoare', 'scrisori') + '. Vă mulțumim că ați mers împreună cu ei!' : state.notes.indexOf(chapter.id) >= 0 ? ' și ați găsit scrisoarea ascunsă.' : '. Undeva sus, pe scânduri, a rămas o scrisoare.');
  $('again').textContent = over ? 'Joacă de la început' : 'Mai departe';
  $('end').hidden = false;
  $('hud').hidden = true;
}

// ---- the page -----------------------------------------------------------------------------------

function controls() {
  const on = mode === 'play' && touch && input.enabled;
  for (const id of ['pad', 'jump', 'act', 'love']) $(id).hidden = !on;
  document.body.classList.toggle('by-touch', touch);
}

function play() {
  audio.wake();
  mode = 'play';
  pace.rest(2);
  input.enabled = true;
  view.time = 0;
  $('title').hidden = $('end').hidden = true;
  $('hud').hidden = false;
  shown();
  controls();
  tune();
}

/** After the end of a chapter comes the next one. */
async function onward() {
  epilogue = 0;
  $('end').hidden = true;
  await pass(state.board);
  play();
}

/** The album, from the title or from the end of a chapter; from it any chapter that was reached can be walked again. */
function leaf(from) {
  from.hidden = true;
  book.open(state, () => { from.hidden = false; }, async index => {
    epilogue = 0;
    state.done = false;
    await pass(index);
    play();
  });
}

/** From the first board. Who has come to the end keeps the album; a road that is left in the middle is forgotten. */
async function again() {
  const { done, reached, notes, memories, seen } = state, here = mode === 'title' && board.index === 0;
  state = done ? Object.assign(fresh(), { reached, notes, memories, seen }) : fresh();
  epilogue = 0;
  $('title').hidden = $('end').hidden = true;
  if (here) { state.hearts[board.id] = 0; words.open(world, state); } else await pass(0);
  play();
}

/** The question before a road is forgotten. */
function doubt(asks) { $('sure').hidden = !asks; $('menu').hidden = asks; }

function tick(now) {
  requestAnimationFrame(tick);
  if (document.hidden || gfx.lost || !view) return;
  const gone = (now - last) / 1000, time = Math.min(0.1, gone);
  if (gone < (mode === 'play' || mode === 'pass' ? LEAST : CALM)) return;
  last = now;
  if (mode === 'load' || (window.walk && window.walk.hold)) return;
  // A letter, the album and the veil between two boards hide the board or stop it: then the last picture stays.
  veiled = mode === 'pass' ? veiled + time : 0;
  if ((mode === 'read' || book.opened() || veiled > 0.6) && !stale) return audio.live(time);
  // While it is slow there are fewer pixels and less that moves; all of it comes back when it is fast again.
  if (mode === 'play' && pace.measure(gone)) { view.low = weak || pace.level > 0; resize(); }
  let ask = REST;
  if (mode === 'play') {
    ask = input.read();
    if (ask.acted && words.talk && !world.chance()) words.next();
  } else if (mode === 'pass') ask = Object.assign({}, REST, { way: world.ended ? 1 : 0 });
  if (mode !== 'read') world.step(time, ask);
  view.draw(mode === 'read' ? 0 : time);
  stale = false;
  snap();
  words.show(view, mode === 'play', touch, innerHeight < 520 ? 8 : 70);
  audio.live(time);
  if (epilogue && mode === 'play') { epilogue += time; if (epilogue > 3 && !words.talk && (epilogue += time) > 9) close(); }
  quiet += time;
  if (quiet > 1 && mode === 'play') { quiet = 0; tune(); }
}

const press = (id, act) => { $(id).onclick = event => { event.currentTarget.blur(); act(event); }; };
press('start', play);
press('again', () => state.done ? again() : onward());
press('fold', fold);
press('pages', () => leaf($('title')));
press('keep', () => leaf($('end')));
press('anew', () => $('start').hidden || trial ? again() : doubt(true));
press('yes', () => { doubt(false); again(); });
press('no', () => doubt(false));
$('bubble').onclick = () => words.next();
press('sound', () => { audio.wake(); audio.toggle(!audio.on); $('sound').classList.toggle('mute', !audio.on); });
addEventListener('resize', resize);
addEventListener('touchstart', () => { if (!touch) { touch = true; controls(); } audio.wake(); }, { passive: true });
addEventListener('keydown', event => {
  if (touch) { touch = false; controls(); }
  if (book.opened()) return;
  const go = ['Enter', 'Space', 'KeyE', 'Escape'].indexOf(event.code) >= 0 && document.activeElement.tagName !== 'BUTTON';
  if (mode === 'read' && go && !event.repeat) { event.preventDefault(); fold(); }
  if (mode === 'title' && go && event.code !== 'Escape' && $('sure').hidden) { event.preventDefault(); if ($('start').hidden) again(); else play(); }
});
document.addEventListener('visibilitychange', () => { audio.hush(document.hidden); last = performance.now(); pace.rest(4); if (document.hidden) input.release(); });
addEventListener('contextmenu', event => event.preventDefault());

async function start() {
  const begun = Boolean(state && state.board && !state.done);
  if (!state) state = fresh();
  if (state.done || state.board >= BOARDS.length) state.board = 0;
  // For a look at one board: `?board=2&x=3000`; `?set=half` or `old` for smaller pictures, `?plain` without WebGL.
  if (trial) state = Object.assign(fresh(), { board: Math.min(BOARDS.length - 1, Math.max(0, Number(wish.get('board')) || 0)) });
  library.set = best = await choose(gfx, wish.get('set'));
  weak = gfx.kind === '2d' || library.set === 'old' || (navigator.deviceMemory || 4) <= 2 || (navigator.hardwareConcurrency || 4) <= 2;
  const font = document.fonts ? document.fonts.load('700 20px "Baloo 2"', 'ș').catch(() => {}) : null;
  await Promise.all([enter(state.board, share => { $('bar').firstElementChild.style.width = 4 + 96 * share + '%'; }), font]);
  const x = Number(wish.get('x'));
  if (trial && x) { Object.assign(world.me, { x, y: world.height(x) }); Object.assign(world.you, { x: x - 100, y: world.height(x - 100) }); world.safe = world.far = x; words.open(world, state); view.follow(0, true); }
  // With nothing to go on with there is only the new game.
  $('start').hidden = !begun && !trial;
  $('start').querySelector('small').textContent = 'Capitolul ' + (CHAPTERS.indexOf(board.chapter) + 1) + ' · ' + board.name;
  $('pages').hidden = !Object.keys(state.memories).length;
  mode = 'title';
  $('title').hidden = false;
  $('curtain').classList.add('open');
  window.walk = { get world() { return world; }, get view() { return view; }, get board() { return board; }, get state() { return state; }, get mode() { return mode; }, get low() { return view.low; }, pace, get dense() { return dense; }, show() { for (let k = 0; k < 90; k++) view.follow(0.05); for (let k = 0; k < 3; k++) view.draw(0.016); snap(); words.show(view, mode === 'play', touch, innerHeight < 520 ? 8 : 70); }, play, pass, fold, input, gfx, words, audio, library };
  last = performance.now();
}

start().catch(error => { console.error(error); $('bar').textContent = 'Jocul nu s-a putut încărca.'; });
requestAnimationFrame(tick);

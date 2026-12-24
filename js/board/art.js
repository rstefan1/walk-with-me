// Which pictures a board needs, and how they are given to the view.
import { SHEETS } from '../../assets/places.js';

const COMMON = ['things', 'front'];

export function sheets(board) {
  const { season, wears } = board, own = name => wears[name] || name + '-' + season;
  return COMMON.concat(own('she'), own('he'), own('pair'), ['things', 'trees', 'houses'].map(name => name + '-' + season), board.sheets, board.kids.map(own));
}

/** The names of the pictures of a board. */
export function files(board) {
  const list = sheets(board).concat(['sky', 'mountains', 'hills', 'meadow', 'land'].map(name => board.season + '/' + name));
  if (board.skies.length && board.skies[0][0] < 900) list.splice(list.indexOf(board.season + '/sky'), 1);
  for (const [, name] of board.skies) if (name !== 'day' && list.indexOf('common/' + name) < 0) list.push('common/' + name);
  return list;
}

/** What the view draws with. */
export function art(board, textures, always) {
  const { season } = board, out = Object.assign({ places: {}, sheets: {}, skies: { day: textures[season + '/sky'] }, floor: textures[season + '/land'], strips: {} }, always);
  for (const sheet of sheets(board)) {
    out.sheets[sheet] = textures[sheet];
    for (const name of Object.keys(SHEETS[sheet])) out.places[name] = SHEETS[sheet][name].concat(sheet);
  }
  for (const name of ['evening', 'night']) out.skies[name] = textures['common/' + name];
  for (const name of ['mountains', 'hills', 'meadow']) out.strips[name] = textures[season + '/' + name];
  return out;
}

function blank(width, height, paint) {
  const page = document.createElement('canvas');
  page.width = width;
  page.height = height;
  paint(page.getContext('2d'));
  return page;
}

function spot(pen, half, stops) {
  const light = pen.createRadialGradient(half, half, 0, half, half, half);
  for (const [at, color] of stops) light.addColorStop(at, color);
  pen.fillStyle = light;
  pen.fillRect(0, 0, half * 2, half * 2);
}

/** Small pictures made here, the same for all boards. */
export function always(gfx) {
  return {
    dot: gfx.texture(blank(128, 128, pen => spot(pen, 64, [[0, '#fff'], [1, 'rgba(255, 255, 255, 0)']]))),
    shade: gfx.texture(blank(64, 32, pen => { pen.scale(1, 0.5); spot(pen, 32, [[0, 'rgba(20, 30, 50, .6)'], [0.5, 'rgba(20, 30, 50, .3)'], [1, 'rgba(20, 30, 50, 0)']]); })),
  };
}

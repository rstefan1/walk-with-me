import river from './river.js';
import meadow from './meadow.js';
import orchard from './orchard.js';
import winter from './winter.js';
import blossom from './blossom.js';
import midsummer from './midsummer.js';
import wedding from './wedding.js';
import hearth from './hearth.js';
import lullaby from './lullaby.js';
import strawberries from './strawberries.js';
import leaves from './leaves.js';
import homecoming from './homecoming.js';
import { Builder } from '../board/builder.js';

/** The chapters in the order of the story; each of them has three boards. The first six are the past, the others the future as they dream of it. */
export const CHAPTERS = [river, meadow, orchard, winter, blossom, midsummer, wedding, hearth, lullaby, strawberries, leaves, homecoming];
export const BOARDS = [];
CHAPTERS.forEach(chapter => chapter.boards.forEach((plan, part) => BOARDS.push(Object.assign({ chapter, part }, plan))));

export function build(index) {
  const plan = BOARDS[index], { chapter } = plan, sheets = (chapter.sheets || []).concat(plan.sheets || []), b = new Builder(chapter.season, 31 + index * 17);
  if (chapter.apart) b.apart = { gates: [], levers: [], things: [] };
  plan.make(b);
  return b.finish({ id: plan.id, index, season: chapter.season, chapter, name: plan.name, lead: plan.lead, last: Boolean(plan.last), gesture: chapter.gesture, holds: Boolean(chapter.holds), gap: plan.gap, shows: chapter.shows, rainbow: plan.rainbow, moon: plan.moon, song: plan.song || chapter.song, kids: chapter.kids || [], wears: Object.assign({}, chapter.wears, plan.wears), sheets });
}

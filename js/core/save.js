// What the game remembers between visits: the board, what was gathered, and the pictures of the album.
const KEY = 'walk-with-me', KIND = 2;

export const fresh = () => ({ kind: KIND, board: 0, reached: 0, hearts: {}, notes: [], memories: {}, seen: {}, done: false });

export function recall() {
  try {
    // `kind` changes when the boards are put in another order: old numbers would mean nothing.
    const kept = JSON.parse(localStorage.getItem(KEY));
    if (!kept || !kept.hearts || kept.kind !== KIND) return null;
    delete kept.set;          // older versions kept here that the device was slow once
    return Object.assign(fresh(), kept);
  } catch (error) { return null; }
}

export function keep(state) {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (error) { /* a private window, or no room left: the game goes on without memory */ }
}

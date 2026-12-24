// The album: a page for every chapter, with the pictures of its boards and the letter that was hidden in it. What was not
// found yet stays an empty frame. The last page belongs to whoever plays.
const LAST = 'Pe asta o scrieți voi.';

export class Album {
  constructor(chapters, boards, build) {
    this.chapters = chapters;
    this.boards = boards;
    this.build = build;
    this.known = {};
    this.page = 0;
    this.box = document.getElementById('book');
    const [back, next] = this.box.querySelectorAll('nav button'), [walk, close] = Array.from(this.box.children).filter(one => one.tagName === 'BUTTON');
    back.onclick = () => this.turn(this.page - 1);
    next.onclick = () => this.turn(this.page + 1);
    walk.onclick = () => { this.box.hidden = true; this.walk(this.first(this.page)); };
    close.onclick = () => { this.box.hidden = true; this.close(); };
    addEventListener('keydown', event => {
      if (this.box.hidden) return;
      if (event.code === 'ArrowLeft') this.turn(this.page - 1);
      if (event.code === 'ArrowRight') this.turn(this.page + 1);
      if (event.code === 'Escape') { event.stopImmediatePropagation(); close.onclick(); }
    });
  }

  opened() { return !this.box.hidden; }

  /** The number of the first board of a chapter. */
  first(chapter) { return this.boards.findIndex(one => one.chapter === this.chapters[chapter]); }

  finds(chapter) {
    if (!this.known[chapter.id]) {
      const first = this.boards.findIndex(one => one.chapter === chapter), all = [];
      chapter.boards.forEach((one, k) => this.build(first + k).finds.forEach(find => all.push(find)));
      this.known[chapter.id] = all;
    }
    return this.known[chapter.id];
  }

  memories(chapter) { return this.finds(chapter).filter(find => find.kind === 'memory'); }

  /** `close` puts back what was there before; `walk` begins at a board. */
  open(state, close, walk) {
    Object.assign(this, { state, close, walk });
    this.box.hidden = false;
    this.turn(state.done ? this.chapters.length : Math.max(0, this.chapters.indexOf(this.boards[Math.min(state.reached, this.boards.length - 1)].chapter)));
  }

  turn(page) {
    const { box, state, chapters } = this, count = chapters.length;
    this.page = page = Math.min(Math.max(page, 0), count);
    const chapter = chapters[page], frames = box.querySelector('.page'), letter = box.querySelector('.letter'), [back, next] = box.querySelectorAll('nav button'), walk = box.querySelector('.big');
    back.disabled = page === 0;
    next.disabled = page === count;
    box.querySelector('nav b').textContent = page + 1 + ' / ' + (count + 1);
    frames.textContent = '';
    if (!chapter) {
      box.querySelector('h2').textContent = 'Ultima pagină';
      box.querySelector('.when').textContent = '';
      frames.appendChild(this.frame(null, ''));
      letter.textContent = LAST;
      walk.hidden = true;
      return;
    }
    const reached = state.reached >= this.first(page) || state.done, note = this.finds(chapter).find(find => find.kind === 'note'), has = note && state.notes.indexOf(note.id) >= 0;
    box.querySelector('h2').textContent = reached ? chapter.name : 'Încă nescris';
    box.querySelector('.when').textContent = chapter.dream ? 'Viitorul' : 'Trecutul';
    for (const find of this.memories(chapter)) { const kept = state.memories[find.id]; frames.appendChild(this.frame(kept && kept.picture, kept ? kept.text : '')); }
    letter.textContent = has ? note.text : reached ? 'Scrisoarea acestui capitol e încă ascunsă, undeva sus.' : '';
    walk.hidden = !reached;
  }

  frame(picture, text) {
    const page = document.createElement('figure'), words = document.createElement('figcaption');
    if (picture) {
      const image = document.createElement('img');
      image.src = picture;
      image.alt = '';
      page.appendChild(image);
    } else page.className = 'empty';
    words.textContent = text;
    page.appendChild(words);
    return page;
  }
}

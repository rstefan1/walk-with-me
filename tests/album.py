"""The album on a screen of a given size: every page fits, turns, closes, and walks a chapter again. python3 tests/album.py folder [--size 1280x720] [--touch]"""
import os
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import option, serve

# Everything found up to a board, with a painted card for each picture.
FILL = '''async reached => {
  const { BOARDS, build } = await import('/js/boards/index.js'), page = document.createElement('canvas');
  const state = { kind: 2, board: Math.min(reached, 35), reached: Math.min(reached, 35), hearts: {}, notes: [], memories: {}, seen: {}, done: reached > 35 };
  page.width = 480; page.height = 320;
  for (let k = 0; k < Math.min(reached, 36); k++) for (const find of build(k).finds) {
    const pen = page.getContext('2d');
    pen.fillStyle = 'hsl(' + k * 37 + ',50%,60%)'; pen.fillRect(0, 0, 480, 320);
    if (find.kind === 'note') state.notes.push(find.id); else state.memories[find.id] = { picture: page.toDataURL('image/jpeg', 0.7), text: find.text };
  }
  localStorage.setItem('walk-with-me', JSON.stringify(state));
}'''

# What leaves the screen sideways, what is cut, and which buttons are too small for a finger.
LOOK = '''() => {
  const found = [], book = document.getElementById('book');
  if (book.scrollWidth > innerWidth + 1) found.push('wider than the screen');
  for (const one of book.querySelectorAll('h2, p, figure, button')) {
    const r = one.getBoundingClientRect();
    if (!r.width) continue;
    if (r.left < -1 || r.right > innerWidth + 1) found.push('outside: ' + one.tagName + ' ' + one.textContent.slice(0, 30));
    if (one.tagName === 'BUTTON' && (r.width < 44 || r.height < 44)) found.push('small: ' + one.textContent + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  return [found, Math.round(book.scrollHeight - innerHeight)];
}'''

if __name__ == '__main__':
    folder, failed = sys.argv[1], []
    os.makedirs(folder, exist_ok=True)
    size = option('--size', '1280x720')
    wide, high = map(int, size.split('x'))
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch='--touch' in sys.argv, is_mobile='--touch' in sys.argv).new_page()
        page.on('pageerror', lambda error: failed.append(str(error)))
        base = serve()
        page.goto(base + 'tests/robot.html')
        page.evaluate(FILL, 14)
        page.goto(base + '?set=half')
        page.wait_for_function('window.walk', timeout=60000)
        page.click('#pages')
        opened = page.inner_text('#book nav b')
        if opened != '5 / 13':
            failed.append('opens at ' + opened)
        for _ in range(4):
            page.click('#book nav button:first-child')
        for number in range(13):
            faults, longer = page.evaluate(LOOK)
            failed += ['page %d %s' % (number + 1, fault) for fault in faults]
            if number in (0, 4, 5, 8, 12):
                print('page', number + 1, '|', page.inner_text('#book h2'), '|', page.inner_text('#book .when'), '| scrolls', max(0, longer))
                page.screenshot(path=os.path.join(folder, '%s-%02d.jpg' % (size, number + 1)), type='jpeg', quality=80)
            if page.is_visible('#book .big') != (number < 5):
                failed.append('page %d: walking again is %s' % (number + 1, page.is_visible('#book .big')))
            if number < 12:
                page.click('#book nav button:last-child')
        page.click('#book > button:last-child')
        if not page.is_visible('#title'):
            failed.append('closing does not bring the title back')
        page.click('#pages')
        page.click('#book nav button:first-child')
        page.click('#book .big')
        page.wait_for_function('walk.mode === "play" && walk.board.index === 9', timeout=30000)
        kept = page.evaluate('[walk.state.reached, Object.keys(walk.state.memories).length, walk.state.notes.length]')
        print('walks again at 9; reached, pictures, letters:', kept)
        if kept[0] != 14:
            failed.append('forgets how far they came')
        browser.close()
    for line in failed:
        print('!', line)
    sys.exit(bool(failed))

"""Fingers and sounds: walking, jumping and holding the heart with real touches, then every sound and song once. python3 tests/touch.py"""
from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

SOUNDS = '''async () => {
  const { SONGS } = await import('./js/audio/songs.js'), { audio } = walk, bad = [];
  if (!audio.context || audio.context.state !== 'running') return ['the sound does not run: ' + (audio.context && audio.context.state)];
  const tell = (name, run) => { try { run(); } catch (error) { bad.push(name + ': ' + error.message); } };
  for (const name of ['heart', 'jump', 'land', 'dip', 'push', 'rolls', 'crash', 'bump', 'splash', 'take', 'put', 'wrong', 'talk', 'turn', 'pulled', 'light', 'boost', 'hands', 'gesture', 'melt', 'memory', 'note', 'ride', 'sit', 'sway', 'gust', 'chimes', 'mission', 'hint', 'helped', 'finish', 'soaked', 'tap', 'slip', 'bleat', 'giggle', 'rustle', 'found']) tell(name, () => audio.effect(name));
  for (let k = 0; k < 16; k++) tell('step ' + k, () => audio.step(k));
  tell('glide', () => audio.glide({ vx: 500 }));
  tell('live', () => { for (const around of ['storm', 'rain', 'night', 'winter', 'spring', 'summer', 'autumn']) { audio.around = around; audio.until = 0; audio.live(0.1); } });
  for (const name of Object.keys(SONGS)) tell(name, () => { for (let beat = 0; beat < 500; beat += 7) SONGS[name].step(audio, beat, audio.context.currentTime + 0.1); });
  return bad;
}'''

if __name__ == '__main__':
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True).new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.goto(serve() + '?board=9&set=half')
        page.wait_for_function('window.walk', timeout=60000)
        page.tap('#start')
        page.wait_for_timeout(300)
        # Several fingers at once, each with its own number, as a real screen tells them.
        page.evaluate("""() => {
          const down = {};
          let last = 0;
          window.finger = (kind, name, spot, share) => {
            if (spot) {
              const target = document.querySelector(spot), box = target.getBoundingClientRect();
              down[name] = new Touch({ identifier: ++last, target, clientX: box.left + box.width * share, clientY: box.top + box.height / 2 });
            }
            const one = down[name];
            if (kind === 'touchend') delete down[name];
            const all = Object.keys(down).map(key => down[key]);
            one.target.dispatchEvent(new TouchEvent(kind, { bubbles: true, cancelable: true, touches: all, targetTouches: all.filter(other => other.target === one.target), changedTouches: [one] }));
          };
        }""")

        def touch(kind, name, spot=(None, 0)):
            page.evaluate('args => finger(...args)', [kind.lower(), name, spot[0], spot[1]])

        where = lambda: page.evaluate('[Math.round(walk.world.me.x), Math.round(walk.world.me.y), Boolean(walk.world.me.on), Boolean(walk.world.stroll), walk.world.gesture ? walk.world.gesture.kind : null, JSON.stringify(walk.input.read())]')
        print('start', where())
        touch('touchStart', 'way', ('#pad', 0.75))
        page.wait_for_timeout(700)
        print('right', where())
        touch('touchStart', 'jump', ('#jump', 0.5))
        page.wait_for_timeout(250)
        print('and jump', where())
        touch('touchEnd', 'jump')
        page.wait_for_timeout(900)
        touch('touchStart', 'heart', ('#love', 0.5))
        page.wait_for_timeout(700)
        print('and heart: hand in hand', where())
        touch('touchEnd', 'way')
        page.wait_for_timeout(1500)
        print('heart alone: a hug', where())
        touch('touchEnd', 'heart')
        page.wait_for_timeout(1200)
        print('all let go', where())
        print('sounds that fail:', page.evaluate(SOUNDS))
        browser.close()

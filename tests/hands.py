"""How much of a walk hand in hand is really drawn hand in hand, with real keys and fingers: python3 tests/hands.py [board ...]"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

# The clock of the page stands still; the test moves the world itself, 60 steps in a second, and looks at what is drawn.
SETUP = """async () => {
  const { TIPS } = await import('./js/ui/words.js');
  walk.play();
  walk.hold = true;
  const key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, bubbles: true, cancelable: true }));
  const heart = new DOMParser().parseFromString(TIPS.stroll[0], 'text/html').querySelector('kbd').textContent;
  const fingers = {};
  const finger = (name, spot, share, down) => {
    const target = document.querySelector(spot), box = target.getBoundingClientRect();
    if (down) fingers[name] = new Touch({ identifier: name.length, target, clientX: box.left + box.width * share, clientY: box.top + box.height / 2 });
    const one = fingers[name];
    if (!down) delete fingers[name];
    target.dispatchEvent(new TouchEvent(down ? 'touchstart' : 'touchend', { bubbles: true, cancelable: true, touches: Object.keys(fingers).map(each => fingers[each]), changedTouches: [one] }));
  };
  window.hands = {
    heart,
    press(name, down) {
      if (hands.touch) name === 'love' ? finger('love', '#love', 0.5, down) : finger('way', '#pad', name === 'left' ? 0.25 : 0.75, down);
      else key(name === 'love' ? 'Key' + heart : name === 'left' ? 'ArrowLeft' : 'ArrowRight', down);
    },
    place(x, back) {
      const w = walk.world, set = (b, at) => { const spot = w.over(at); Object.assign(b, { x: at, y: w.top(spot || 'ground', at), on: spot || 'ground', vx: 0, vy: 0, pose: null, pushing: null }); };
      walk.input.release();
      set(w.me, x); set(w.you, x - back * 130);
      w.trail.length = 0; w.gesture = w.scene = w.lost = null; w.stroll = w.tired = false;
    },
    /** Some seconds: how many pictures the way was held in, how many the world says hand in hand, and how many show it. */
    run(seconds) {
      const w = walk.world, v = walk.view, sprite = v.sprite, seen = { asked: 0, stroll: 0, drawn: 0, apart: 0, from: Math.round(w.me.x), wide: 0 };
      let names = [];
      v.sprite = name => { names.push(name); };
      for (let k = 0; k < seconds * 60; k++) {
        const ask = walk.input.read();
        w.step(1 / 60, ask);
        names = [];
        v.both(1 / 60);
        const pair = names.some(name => /^(stroll|shelter|three|four)/.test(name));
        if (ask.way && ask.love) { seen.asked++; if (w.stroll) seen.stroll++; if (pair) seen.drawn++; }
        else if (pair) seen.apart++;
        if (w.stroll) seen.wide = Math.max(seen.wide, Math.round(Math.abs(w.you.x - w.me.x - w.side() * w.space() * w.me.look)));
      }
      v.sprite = sprite;
      seen.to = Math.round(w.me.x);
      return seen;
    },
    /** Level ground without anything in the way, as long as `wide`. */
    free(wide, from) {
      const w = walk.world, b = walk.board;
      for (let x = from; x < b.right - wide; x += 50) {
        let good = true;
        for (let at = x - 250; at <= x + wide && good; at += 50) good = w.flat('ground') && !b.waters.some(one => at > one.x0 - 150 && at < one.x1 + 150) && !w.blocks.some(one => Math.abs(one.x - at) < one.half + 160) && !w.knots.some(one => Math.abs(one.x - at) < 330) && !w.levers.some(one => Math.abs(one.x - at) < 120) && !w.spots.some(one => Math.abs(one.x - at) < one.half + 120);
        if (good) return x;
      }
      return null;
    },
    span() { const one = walk.world.spots.find(spot => spot.kind === 'span'); return one && { x: one.x, half: one.half, needs: one.needs }; },
  };
}"""

if __name__ == '__main__':
    bad = []
    with sync_playwright() as play:
        browser = chromium(play)
        for touch in (False, True):
            page = browser.new_context(viewport={'width': 844, 'height': 390} if touch else {'width': 960, 'height': 540}, has_touch=touch, is_mobile=touch).new_page()
            page.on('pageerror', lambda error: bad.append(str(error)))

            def check(name, right, seen):
                print('ok ' if right else 'BAD', 'phone' if touch else 'keys ', name, seen)
                if not right:
                    bad.append(name)

            def run(seconds):
                return page.evaluate('seconds => hands.run(seconds)', seconds)

            def press(name, down=True):
                page.evaluate('([name, down]) => hands.press(name, down)', [name, down])

            base = serve()
            for board in [int(word) for word in sys.argv[1:]] or ((6, 10) if touch else (6, 7, 9, 10, 12, 15, 27, 28, 30)):
                page.goto(base + '?board=%d&set=half' % board)
                page.wait_for_function('window.walk && walk.mode === "title"', timeout=60000)
                page.evaluate(SETUP)
                page.evaluate('touch => { hands.touch = touch; }', touch)
                who = page.evaluate('walk.world.me.who')
                x = page.evaluate('hands.free(900, 500)')
                if x is None:
                    x = page.evaluate('hands.free(500, 300)')
                name = '%d %s leads:' % (board, who)
                # With children between them everybody needs a moment longer to come to their places.
                slack = .12 if page.evaluate('Boolean(walk.world.kids)') else 0

                def share(title, way, order, seconds=2.4, least=.75):
                    page.evaluate('([x, back]) => hands.place(x, back)', [x if way == 'right' else x + 550, 1 if way == 'right' else -1])
                    run(.4)
                    for one in order:
                        press(one)
                        if one != order[-1]:
                            run(.35)
                    seen = run(seconds)
                    check('%s %s, %s' % (name, title, way), seen['drawn'] >= (least - slack) * max(1, seen['asked']) and seen['asked'] > 60 and (seen['to'] - seen['from'] > 300 if way == 'right' else seen['from'] - seen['to'] > 300), seen)
                    return seen

                share('the arrow, then the heart', 'right', ('right', 'love'))
                press('right', False)
                run(.5)
                press('right')
                seen = run(2)
                check(name + ' stopping and going on with the heart held', seen['drawn'] >= (.6 - slack) * seen['asked'], seen)
                press('love', False)
                seen = run(.5)
                check(name + ' without the heart they let go', seen['apart'] == 0 and not page.evaluate('walk.world.stroll'), seen)
                share('the heart, then the arrow', 'right', ('love', 'right'), least=.6)
                page.evaluate('() => hands.place(0, 1)')
                page.evaluate('([x]) => { hands.place(x, 1); hands.run(0.4); hands.press("love", true); hands.press("right", true); }', [x])
                seen = run(2.4)
                check(name + ' both at once', seen['drawn'] >= (.75 - slack) * seen['asked'], seen)
                share('the arrow, then the heart', 'left', ('left', 'love'))
                span = page.evaluate('hands.span()')
                if span:
                    page.evaluate('one => { if (one.needs) walk.world.set(one.needs); hands.place(one.x - one.half - 200, 1); hands.run(0.4); hands.press("right", true); hands.press("love", true); }', span)
                    seen = run(2 * (span['half'] + 260) / 215)
                    check(name + ' over the hanging bridge', seen['drawn'] >= .85 * seen['asked'] and seen['to'] > span['x'] + span['half'], seen)
            page.close()
        browser.close()
    print('faults:', bad)
    sys.exit(bool(bad))

"""Real keys: E for things, F for each other, also with full arms. python3 tests/keys.py"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

STATE = '() => { const w = walk.world; return { off: Math.round(Math.abs(w.you.x - w.me.x - w.side() * 68 * w.me.look)), x: Math.round(w.me.x), stroll: w.stroll, gesture: w.gesture && w.gesture.kind, carry: w.carry && w.carry.kind, flags: Object.keys(w.flags) }; }'

if __name__ == '__main__':
    bad = []

    def check(name, right, state):
        print('ok ' if right else 'BAD', name, state)
        if not right:
            bad.append(name)

    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_page(viewport={'width': 960, 'height': 540})
        page.on('pageerror', lambda error: bad.append(str(error)))

        def board(number, x):
            page.goto(serve() + '?board=%d&x=%d&set=half' % (number, x))
            page.wait_for_function('window.walk', timeout=60000)
            page.click('#start')
            page.wait_for_timeout(500)

        def held(keys, time):
            for key in keys:
                page.keyboard.down(key)
            page.wait_for_timeout(time)
            state = page.evaluate(STATE)
            for key in reversed(keys):
                page.keyboard.up(key)
            page.wait_for_timeout(1100)
            return state

        board(9, 400)
        state = held(['KeyF', 'ArrowRight'], 1200)
        check('hand in hand, F first', state['stroll'] and state['off'] < 6, state)
        state = held(['ArrowRight', 'KeyF'], 1200)
        check('hand in hand, arrow first', state['stroll'] and state['off'] < 6, state)
        page.keyboard.down('KeyF')
        page.wait_for_timeout(1200)
        state = held(['ArrowRight'], 1500)
        page.keyboard.up('KeyF')
        check('a hug, then walking on with F still held', state['stroll'], state)
        page.keyboard.down('ArrowRight')
        page.wait_for_timeout(400)
        state = page.evaluate(STATE)
        page.keyboard.up('ArrowRight')
        check('without F they let go', not state['stroll'], state)
        page.wait_for_timeout(900)
        state = held(['KeyE', 'ArrowRight'], 900)
        check('E alone does not take hands', not state['stroll'], state)

        # The cabin: wood in the arms, and a hug that must melt the ice.
        board(11, 1000)
        place = page.evaluate('walk.world.items[0].x')
        page.evaluate('x => { const w = walk.world; for (const [b, dx] of [[w.me, -40], [w.you, -150]]) Object.assign(b, { x: x + dx, y: w.height(x + dx), on: "ground", vx: 0 }); w.trail.length = 0; }', place)
        page.wait_for_timeout(300)
        page.keyboard.press('KeyE')
        page.wait_for_timeout(300)
        state = page.evaluate(STATE)
        check('E takes the wood', state['carry'] == 'firewood', state)
        state = held(['KeyF', 'ArrowRight'], 1200)
        check('hand in hand with the wood', state['stroll'] and state['carry'], state)
        page.evaluate('() => { const w = walk.world, k = w.knots[0]; for (const [b, dx] of [[w.me, -60], [w.you, -170]]) Object.assign(b, { x: k.x + dx, y: w.height(k.x + dx), on: "ground", vx: 0 }); w.trail.length = 0; }')
        state = held(['KeyF'], 5000)
        check('the hug melts the ice with the wood in the arms', 'open1' in state['flags'] and state['carry'], state)
        if len(sys.argv) > 2:
            board(9, 1500)
            page.keyboard.down('KeyF')
            page.keyboard.down('ArrowRight')
            page.wait_for_timeout(900)
            for k in range(6):
                page.wait_for_timeout(130)
                box = page.evaluate('() => { const [x, y] = walk.view.spot(walk.world.me.x, walk.world.me.y); return [x, y]; }')
                page.screenshot(path=sys.argv[2] + '%d.png' % k, clip={'x': max(0, box[0] - 130), 'y': box[1] - 190, 'width': 230, 'height': 210})
            page.keyboard.up('ArrowRight')
            page.keyboard.up('KeyF')
        if len(sys.argv) == 2:
            page.keyboard.down('KeyF')
            page.wait_for_timeout(1500)
            page.screenshot(path=sys.argv[1])
        browser.close()
    print('faults:', bad)
    sys.exit(bool(bad))

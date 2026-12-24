"""The page itself, in real time: title, passing between boards, a letter, the end, starting again, what is kept. python3 tests/flow.py folder [--size 1280x720] [--touch] [--query plain]"""
import os
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import option, serve

if __name__ == '__main__':
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    wide, high = map(int, option('--size', '1280x720').split('x'))
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch='--touch' in sys.argv, is_mobile='--touch' in sys.argv).new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.on('console', lambda message: print(message.text) if message.type == 'error' else None)
        shot = lambda name: page.screenshot(path=os.path.join(folder, name + '.jpg'), type='jpeg', quality=80)
        page.goto(serve() + '?' + option('--query', ''))
        page.wait_for_function('window.walk', timeout=60000)
        page.wait_for_timeout(900)
        shot('1-title')
        print('first visit: go on', page.is_visible('#start'), 'new game', page.is_visible('#anew'))
        page.click('#anew')
        page.wait_for_timeout(1200)
        shot('2-begin')
        # A memory in real time.
        page.evaluate('const w = walk.world, f = w.finds[0]; w.me.x = f.x - 60; w.you.x = f.x - 160; for (const b of [w.me, w.you]) { b.y = w.height(b.x); b.on = "ground"; }')
        page.wait_for_timeout(3300)
        shot('3-memory')
        go = 'const w = walk.world; if (w.mission) { w.mission.state = "done"; w.flags[w.mission.id] = 0.1; } w.me.x = w.board.right - 30; w.you.x = w.me.x - 100; for (const b of [w.me, w.you]) { b.y = w.height(b.x); b.on = "ground"; }'
        for board in (1, 2):
            page.evaluate(go)
            page.keyboard.down('ArrowRight')
            page.wait_for_function('walk.state.board === %d' % board, timeout=20000)
            page.keyboard.up('ArrowRight')
            page.wait_for_timeout(1000)
            shot('4-veil%d' % board)
            page.wait_for_function('walk.mode === "play" && walk.board.index === %d' % board, timeout=30000)
            page.wait_for_timeout(1500)
            shot('5-board%d' % board)
            if board == 1:
                page.evaluate('const w = walk.world, f = w.finds.find(one => one.kind === "note"); w.me.x = f.x; w.me.y = f.y - 60; w.me.on = null;')
                page.wait_for_function('walk.mode === "read"', timeout=8000)
                shot('6-letter')
                page.click('#fold')
        finish = 'const w = walk.world; for (const goal of w.board.goals) w.set(goal.flag); const s = w.board.seats[0]; w.me.x = s.x; w.you.x = s.x - 100; for (const b of [w.me, w.you]) { b.y = w.height(b.x); b.on = "ground"; }'
        page.evaluate(finish)
        page.wait_for_timeout(300)
        page.keyboard.press('KeyE')
        page.wait_for_function('walk.mode === "end"', timeout=40000)
        page.wait_for_timeout(900)
        shot('7-end')
        # Left at the end of the chapter: next time it begins with the next one.
        page.reload()
        page.wait_for_function('window.walk', timeout=60000)
        print('kept:', page.evaluate('[walk.board.index, walk.state.notes, Object.keys(walk.state.memories), JSON.stringify(walk.state).length]'))
        # The last board of the past leads on to the future; the last one of all leaves only the album.
        page.click('#start')
        for board in (17, 35):
            page.wait_for_timeout(600)
            page.evaluate('walk.pass(%d)' % board)
            page.wait_for_function('walk.mode === "play" && walk.board.index === %d' % board, timeout=30000)
            page.wait_for_timeout(600)
            page.evaluate(finish)
            page.wait_for_timeout(300)
            page.keyboard.press('KeyE')
            page.wait_for_timeout(5000)
            shot('8-rest%d' % board)
            page.wait_for_function('walk.mode === "end"', timeout=40000)
            page.wait_for_timeout(900)
            shot('9-end%d' % board)
            if board == 17:
                page.click('#again')
                page.wait_for_function('walk.mode === "play" && walk.board.index === 18', timeout=30000)
                print('after 17 comes', page.evaluate('walk.board.index'))
        kept = 'Object.keys(walk.state.memories).length'
        pictures = page.evaluate(kept)
        print('at the very end:', page.inner_text('#tale'), '|', page.inner_text('#again'), '| album', page.is_visible('#keep'), 'done', page.evaluate('walk.state.done'))
        # Over: nothing to go on with, only a new game; it begins on the first board and the album stays.
        page.reload()
        page.wait_for_function('window.walk', timeout=60000)
        print('after the end: go on', page.is_visible('#start'), 'new game', page.is_visible('#anew'), 'album', page.is_visible('#pages'))
        page.click('#anew')
        page.wait_for_function('walk.mode === "play"', timeout=30000)
        print('new game: board', page.evaluate('walk.board.index'), 'done', page.evaluate('walk.state.done'), 'the album stays', page.evaluate(kept) == pictures)
        # Left in the middle: go on, or a new game after a question.
        page.evaluate('walk.pass(9)')
        page.wait_for_function('walk.mode === "play" && walk.board.index === 9', timeout=30000)
        page.reload()
        page.wait_for_function('window.walk', timeout=60000)
        page.wait_for_timeout(1900)
        shot('10-title')
        page.click('#anew')
        shot('11-sure')
        page.click('#no')
        page.click('#start')
        page.wait_for_function('walk.mode === "play"', timeout=30000)
        print('go on: board', page.evaluate('walk.board.index'))
        page.reload()
        page.wait_for_function('window.walk', timeout=60000)
        page.click('#anew')
        page.click('#yes')
        page.wait_for_function('walk.mode === "play" && walk.board.index === 0', timeout=30000)
        print('new game: board 0, pictures', page.evaluate(kept))
        browser.close()

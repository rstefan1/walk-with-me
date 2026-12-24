"""The missions with rules of their own, played badly: by somebody who stops doing anything, and by somebody who presses anything half of the time.
python3 tests/tasks.py [board ...]"""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

if __name__ == '__main__':
    failed = False
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.goto(serve() + 'tests/robot.html')
        page.wait_for_function('window.robot', timeout=10000)
        for board in [int(word) for word in sys.argv[1:]] or (4, 7, 14, 19, 20, 22, 28, 30):
            for idle, seed in ((0, 1), (4, 1), (9, 1), (None, 1), (None, 2), (None, 3)):
                result = page.evaluate('([board, idle, seed]) => robot.stumble(board, idle, seed)', [board, idle, seed])
                bad = result.pop('bad')
                print(board, 'clumsy    ' if idle is None else 'idle at %2d' % idle, result)
                for line in bad:
                    failed = True
                    print('   !', line)
        browser.close()
    sys.exit(failed)

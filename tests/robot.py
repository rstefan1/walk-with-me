"""The robot plays all boards: python3 tests/robot.py [board ...]"""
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
        for index in [int(word) for word in sys.argv[1:]] or range(page.evaluate('robot.count')):
            result, missing, pits = page.evaluate('index => [robot.play(index), robot.missing(index), robot.pits(index).concat(robot.drowned(index))]', index)
            bad = result.pop('bad') + ['no picture: ' + name for name in missing] + pits
            print(index, result)
            slow = page.evaluate('index => robot.play(index, 1.2)', index)
            bad += ['with rests: ' + line for line in slow['bad']]
            print('  with rests, hidden:', slow['hidden'])
            for line in bad:
                failed = True
                print('   !', line)
        browser.close()
    sys.exit(failed)

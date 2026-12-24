"""Pictures of the boards, to look at: python3 tests/shots.py folder board:x[:seconds] ... [--size 1280x720] [--touch] [--query set=half]"""
import os
import sys
import threading
from functools import partial
from http.server import ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ROOT]
from browser import chromium
from serve import Handler


def serve():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % server.server_port


def option(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


if __name__ == '__main__':
    folder, base = sys.argv[1], serve()
    os.makedirs(folder, exist_ok=True)
    wide, high = map(int, option('--size', '1280x720').split('x'))
    places = [word for word in sys.argv[2:] if ':' in word]
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_context(viewport={'width': wide, 'height': high}, has_touch='--touch' in sys.argv, is_mobile='--touch' in sys.argv).new_page()
        page.on('console', lambda message: print(message.type, message.text) if message.type in ('error', 'warning') else None)
        page.on('pageerror', lambda error: print('ERROR', error))
        for place in places:
            board, x, *rest = place.split(':')
            page.goto(base + '?board=%s&x=%s&%s' % (board, x, option('--query', '')))
            page.wait_for_function('window.walk', timeout=60000)
            page.evaluate('walk.play()')
            page.wait_for_timeout(int(float(rest[0] if rest else 1.5) * 1000))
            page.screenshot(path=os.path.join(folder, '%s-%s.png' % (board, x)))
        browser.close()

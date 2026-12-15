# Screenshot render.html?s=N with headless Chrome; local files are served
# through Playwright request routing (no web server needed).
import sys, os, mimetypes
from playwright.sync_api import sync_playwright
root, slide, out = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = 'http://render.local/'

def serve(route):
    path = route.request.url[len(BASE):].split('?')[0]
    fp = os.path.join(root, path)
    if not os.path.isfile(fp):
        return route.fulfill(status=404, body='')
    ct = mimetypes.guess_type(fp)[0] or 'application/octet-stream'
    if fp.endswith('.js'):
        ct = 'text/javascript'
    route.fulfill(status=200, body=open(fp, 'rb').read(), headers={'content-type': ct})

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1700, 'height': 1100}, device_scale_factor=float(os.environ.get('DSF','2')))
    pg.route(BASE + '**', serve)
    pg.on('console', lambda m: print('console:', m.text))
    pg.on('pageerror', lambda e: print('ERR', e))
    pg.goto(BASE + 'render.html?s=' + slide)
    pg.wait_for_function("document.title=='done'", timeout=300000)
    pg.screenshot(path=out)
    b.close()

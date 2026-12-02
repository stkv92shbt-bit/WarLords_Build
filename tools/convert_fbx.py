import sys, os, base64, threading, http.server, functools
from playwright.sync_api import sync_playwright
ROOT, OUT, names = sys.argv[1], sys.argv[2], sys.argv[3:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8772), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8772/convert.html'); pg.wait_for_function('window.ready', timeout=20000)
    for n in names:
        data = base64.b64decode(pg.evaluate('u => convert(u)', f'/fbx/{n}.fbx'))
        open(os.path.join(OUT, n + '.glb'), 'wb').write(data); print(n, len(data))
    print('errs', errs[:2]); b.close()
srv.shutdown()

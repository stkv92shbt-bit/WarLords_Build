import sys, json, threading, http.server, functools, math
from playwright.sync_api import sync_playwright

REPO, THREE = sys.argv[1], sys.argv[2]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ') + name, detail)

def route_three(route):
    fn = route.request.url.split('/build/')[-1]
    route.fulfill(path=f'{THREE}/{fn}', content_type='application/javascript')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 800})
    ctx.route('https://cdn.jsdelivr.net/npm/three@0.187.0/build/*', route_three)

    # ---------------- arena ----------------
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('http://127.0.0.1:8765/hexvillage/index.html')
    pg.wait_for_function('window.__arena && window.__arena.MAP.tiles.size > 0', timeout=20000)
    pg.wait_for_timeout(2500)
    check('arena loads with no errors', not errs, '; '.join(errs[:3]))
    check('HUD labels from ACT', pg.inner_text('#nL') == 'light 7 dmg' and pg.inner_text('#nO') == 'bolt 11 dmg')

    # bug 1: frozen dead enemy respawns
    r = pg.evaluate('''async () => { const A = __arena; A.setFreeze(true);
        A.E.dead = 0.3; A.E.state = 'dead'; await new Promise(r => setTimeout(r, 900));
        const out = { dead: A.E.dead, state: A.E.state, hp: A.E.hp }; A.setFreeze(false); return out; }''')
    check('bug 1: frozen enemy respawns', r['dead'] <= 0 and r['state'] != 'dead' and r['hp'] == 120, json.dumps(r))

    # bug 2: flee target never null, and the flee state runs without throwing
    r = pg.evaluate('''async () => { const A = __arena; A.startFlee(); const ok = !!A.E.fleeTo;
        A.E.fleeTo = null; A.startFlee(); await new Promise(r => setTimeout(r, 500)); return { ok, to: !!A.E.fleeTo }; }''')
    check('bug 2: fleeTo always set', r['ok'] and r['to'] and not errs, json.dumps(r))

    # bug 3: reset clears queued attacks, bolts and cooldowns
    r = pg.evaluate('''async () => { const A = __arena; A.resetFight(); await new Promise(r => setTimeout(r, 100));
        A.trigger('bolt'); A.trigger('heavy'); const queued = A.pending.length;
        await new Promise(r => setTimeout(r, 150)); const flying = A.bolts.length;
        A.resetFight(); return { queued, flying, pending: A.pending.length, bolts: A.bolts.length, cd: A.ACT.bolt.t }; }''')
    check('bug 3: reset clears pending, bolts, cooldowns',
          r['pending'] == 0 and r['bolts'] == 0 and r['cd'] == 0 and (r['queued'] > 0 or r['flying'] > 0), json.dumps(r))

    # bug 4: slam measures horizontally, like arcs and bolts
    r = pg.evaluate('''async () => { const A = __arena; A.resetFight(); A.setFreeze(true);
        await new Promise(r => setTimeout(r, 100));
        A.E.pos.set(A.P.pos.x + 2.5, A.P.pos.y + 2.0, A.P.pos.z); const before = A.E.hp;
        A.ACT.slam.t = 0; A.P.rooted = 0; A.trigger('slam'); await new Promise(r => setTimeout(r, 500));
        const out = { before, after: A.E.hp }; A.setFreeze(false); return out; }''')
    check('bug 4: slam hits at 2.5 flat with a 2.0 height gap', r['after'] < r['before'], json.dumps(r))

    # bug 5: painted spawns are used when the toggle is on
    r = pg.evaluate('''() => { const A = __arena; A.setPaintedSpawns(true); const hits = [];
        for (let i = 0; i < 6; i++) { A.spawnEnemy();
          hits.push(Math.min(...A.MAP.spawns.map(s => Math.hypot(s.x - A.E.pos.x, s.z - A.E.pos.z)))); }
        A.setPaintedSpawns(false); A.spawnEnemy();
        const off = Math.hypot(A.E.pos.x - A.P.pos.x, A.E.pos.z - A.P.pos.z);
        return { n: A.MAP.spawns.length, worst: Math.max(...hits), off }; }''')
    check('bug 5: painted spawns used when on', r['n'] > 0 and r['worst'] < 0.01, json.dumps(r))
    check('default spawn still 4-7 from player', 3.9 <= r['off'] <= 7.1, json.dumps(r))

    # bug 6: fallback spawn lands on a walkable tile (no candidate within 4-7 on a tiny island)
    r = pg.evaluate('''() => { const A = __arena;
        const d = { version: 2, radius: 2, terrainKey: ['grass','mud','water','stone','slick'], heightKey: [-0.25,0,0.2,0.45,0.7,1,1.4], tiles: [], objects: [['start',0,0]] };
        for (let q = -2; q <= 2; q++) for (let r = Math.max(-2, -q-2); r <= Math.min(2, -q+2); r++) d.tiles.push([q, r, (q === 1 && r === 0) ? 0 : 2, 1, 0]);
        A.loadMap(d, 'island'); const t = [...A.MAP.tiles.values()].find(t => Math.abs(t.q - Math.round(A.E.pos.x)) < 1 && false);
        const a = { x: A.E.pos.x, z: A.E.pos.z };
        const tile = [...A.MAP.tiles.values()].map(t => ({ t, w: { x: t.q + t.r / 2, z: 1.5 / Math.sqrt(3) * t.r } }))
          .sort((m, n) => Math.hypot(m.w.x - a.x, m.w.z - a.z) - Math.hypot(n.w.x - a.x, n.w.z - a.z))[0].t;
        const res = { terrain: tile.t.name, q: tile.q, r: tile.r };
        A.loadMap(A.proceduralArena(), 'Arena'); return res; }''')
    check('bug 6: fallback spawn is walkable', r['terrain'] != 'water', json.dumps(r))

    pg.wait_for_timeout(800)
    check('arena still error-free after all tests', not errs, '; '.join(errs[:3]))
    pg.screenshot(path='/tmp/hvtest/arena.png')

    # ---------------- painter ----------------
    pp = ctx.new_page(); perrs = []
    pp.on('pageerror', lambda e: perrs.append(str(e)))
    pp.on('console', lambda m: perrs.append(m.text) if m.type == 'error' else None)
    pp.goto('http://127.0.0.1:8765/mappainter/index.html'); pp.wait_for_timeout(800)
    check('painter loads with no errors', not perrs, '; '.join(perrs[:3]))
    hint = pp.locator('.hint').last.inner_text()
    check('bug 7: hint says Shift-drag', 'Shift' in hint and 'space' not in hint.lower(), hint)

    r = pp.evaluate('''() => { const doc = { version: 2, radius: 3,
        terrainKey: ['grass','mud','water','stone','slick'], heightKey: [0, 1.0, 1.4],
        tiles: [[0,0,3,1,0],[1,0,0,2,0],[0,1,0,0,1]],
        objects: [['tree',0.2,0.1],['tree',50,50],['dragon',0,0],['block',1,0]] };
      fromJSON(JSON.stringify(doc));
      return { h00: height[index.get('0,0')], h10: height[index.get('1,0')], h01: height[index.get('0,1')],
               objs: objects.map(o => o.type), b10: block[index.get('1,0')] }; }''')
    check('bug 9: heightKey 1.0 -> Orange (5), 1.4 -> Red (6), 0 -> Indigo (1)',
          r['h00'] == 5 and r['h10'] == 6 and r['h01'] == 1, json.dumps(r))
    check('bug 10: off-map and unknown objects dropped', r['objs'] == ['tree'] and r['b10'] == 1, json.dumps(r))

    # bug 8: reload restores autosave and undo does not blank it
    pp.evaluate('save()'); pp.reload(); pp.wait_for_timeout(800)
    r = pp.evaluate('''() => { const before = objects.length; undo(); return { before, after: objects.length, stack: undoStack.length, radius }; }''')
    check('bug 8: undo after reload keeps the map', r['before'] == 1 and r['after'] == 1, json.dumps(r))
    check('painter still error-free', not perrs, '; '.join(perrs[:3]))
    pp.evaluate("localStorage.removeItem('hexmap.autosave')")
    b.close()

srv.shutdown()
fails = [n for n, ok, _ in results if not ok]
print(f'\n{len(results) - len(fails)}/{len(results)} passed')
sys.exit(1 if fails else 0)

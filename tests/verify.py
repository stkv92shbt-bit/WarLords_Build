"""Headless checks for the WarLord arena (v7). Playwright + Chrome; Three.js is routed from a local npm copy.
Usage: python3 -I tests/verify.py <repo dir> <three package dir (the npm package root)>
"""
import sys, json, threading, http.server, functools
from playwright.sync_api import sync_playwright

REPO, THREE = sys.argv[1], sys.argv[2]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8776), functools.partial(Q, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name, detail)
def route(r):
    r.fulfill(path=f"{THREE}/{r.request.url.split('three@0.187.0/')[-1]}", content_type='application/javascript')

# Drive the real physics for N steps with a fixed wish velocity, entirely in page time.
WALK = '''([x, z, vx, vz, secs]) => { const A = __arena; A.setFreeze(true);
  A.P.pos.set(x, A.heightAt(x, z), z); A.P.vel.set(0, 0, 0); A.P.vy = 0; A.P.air = false;
  let maxY = A.P.pos.y;
  for (let i = 0; i < secs * 60; i++) { A.P.vel.x = vx; A.P.vel.z = vz; A.physics(A.P, 1 / 60); maxY = Math.max(maxY, A.P.pos.y); }
  return { x: +A.P.pos.x.toFixed(2), y: +A.P.pos.y.toFixed(2), z: +A.P.pos.z.toFixed(2), maxY: +maxY.toFixed(2), air: A.P.air }; }'''

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 760})
    ctx.route('https://cdn.jsdelivr.net/npm/three@0.187.0/**', route)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('http://127.0.0.1:8776/warlord/index.html')
    pg.wait_for_function("document.getElementById('loading').style.display === 'none'", timeout=90000)
    pg.wait_for_timeout(1500)
    info = pg.evaluate('() => ({ trees: __arena.TREES.length, colliders: __arena.COLLIDERS.length, map: __arena.state.MAP.name })')
    check('loads with no errors', not errs, '; '.join(errs[:3]))
    check('test map has trees and colliders', info['trees'] > 50 and info['colliders'] > 60, json.dumps(info))
    pg.evaluate("() => __arena.setMode('duel')")      # one enemy for the feel checks; the director gets its own below

    # Flat west half really is flat grass.
    r = pg.evaluate('() => { const A = __arena; let m = 0; for (let x = -38; x <= -2; x += 2) for (let z = -20; z <= 38; z += 2) m = Math.max(m, Math.abs(A.heightAt(x, z))); return m; }')
    check('west half is flat', r < 0.01, f'max height {r}')

    # Ramps: at the default 40 degree limit, 20 and 30 climb to the 3 m platform, 50 and 60 do not.
    for deg, cx in zip([20, 30, 40, 50, 60], [-24, -12, 0, 12, 24]):
        r = pg.evaluate(WALK, [cx, -20, 0, -4.5, 6])
        if deg < 40: check(f'{deg} deg ramp is climbable at a 40 deg limit', r['y'] > 2.9, json.dumps(r))
        elif deg > 40: check(f'{deg} deg ramp is blocked at a 40 deg limit', r['maxY'] < 1.0, json.dumps(r))
        else: print(f'INFO 40 deg ramp at 40 deg limit (boundary case):', json.dumps(r))
    # Slider: raising the limit to 55 makes the 50 degree ramp climbable.
    r = pg.evaluate('([a]) => { __arena.TUNE.maxSlopeDeg = 55; return 0; }', [0])
    r = pg.evaluate(WALK, [12, -20, 0, -4.5, 6]); pg.evaluate('() => { __arena.TUNE.maxSlopeDeg = 40; }')
    check('raising the limit to 55 deg opens the 50 deg ramp', r['y'] > 2.9, json.dumps(r))

    # Cliff: walking into the 3 m face from below is blocked.
    r = pg.evaluate(WALK, [-30, -28, 0, -4.5, 3])
    check('3 m cliff blocks walking up', r['maxY'] < 0.5 and r['z'] > -33.5, json.dumps(r))
    # Walking off the cliff top falls and lands on the ground below.
    r = pg.evaluate(WALK, [-30, -36, 0, 4.5, 3])
    check('walking off the cliff falls and lands', r['y'] < 0.1 and r['z'] > -32 and not r['air'], json.dumps(r))

    # Trunks: running straight at a trunk stops at its collider.
    r = pg.evaluate('''() => { const A = __arena, c = A.COLLIDERS.find(c => c.x > 8 && c.x < 30 && c.z > -10 && c.z < 10 && c.r > 0.2);
      A.setFreeze(true); const sx = c.x - 4, z = c.z; A.P.pos.set(sx, A.heightAt(sx, z), z); A.P.vel.set(0, 0, 0); A.P.air = false;
      let minD = 99; for (let i = 0; i < 180; i++) { A.P.vel.x = 4.5; A.P.vel.z = 0; A.physics(A.P, 1 / 60); minD = Math.min(minD, Math.hypot(A.P.pos.x - c.x, A.P.pos.z - c.z)); }
      return { minD: +minD.toFixed(3), limit: +(c.r + 0.35).toFixed(3) }; }''')
    check('trunks are solid', r['minD'] >= r['limit'] - 0.02, json.dumps(r))
    # Foliage: ground cover has no colliders, and canopies sit above head height for walk-under trees.
    r = pg.evaluate('''() => fetch('assets/nature/manifest.json').then(r => r.json()).then(M => {
      const low = __arena.TREES.filter(t => /^(CommonTree_[1235]|Pine_[134])$/.test(t.name)).map(t => +(M[t.name].leafFloor * t.s).toFixed(2));
      return { n: low.length, lowest: Math.min(...low) }; })''')
    check('walk-under trees clear the player head', r['n'] > 20 and r['lowest'] > 1.81, json.dumps(r))

    # Camera: pitch never drops below 25 degrees.
    r = pg.evaluate('() => { const A = __arena; A.RIG.pitch = 5 * Math.PI / 180; A.updateCamera(1 / 60); return A.RIG.pitch * 180 / Math.PI; }')
    check('camera pitch clamps at 25 deg', abs(r - 25) < 0.01, f'{r:.2f}')
    r = pg.evaluate('() => { const A = __arena; A.RIG.pitch = A.CAM.pitchDefault * Math.PI / 180; return A.CAM.pitchDefault; }')
    check('default pitch is 39 deg', r == 39)

    # Lock-on: with the enemy 14 m away and zoom at 6 m, the camera widens until the enemy is in frame.
    r = pg.evaluate('''() => { const A = __arena; A.setFreeze(true); A.jumpTo('Start'); A.setZoom(6);
      const yaw = A.RIG.yaw; A.E.pos.set(A.P.pos.x + Math.sin(yaw + Math.PI) * 14 + 6, 0, A.P.pos.z + Math.cos(yaw + Math.PI) * 14);
      A.E.dead = 0; A.setLock(true);
      for (let i = 0; i < 240; i++) A.updateCamera(1 / 60);
      const p = A.E.pos.clone(); p.y += 1.1; p.project(A.camera);
      const out = { lockDist: +A.RIG.lockDist.toFixed(2), zoom: A.RIG.dist, ndc: [+p.x.toFixed(2), +p.y.toFixed(2)] };
      A.setLock(false); for (let i = 0; i < 240; i++) A.updateCamera(1 / 60); out.after = +A.RIG.lockDist.toFixed(2); return out; }''')
    check('lock-on widens to fit the target', r['lockDist'] > 6.5 and abs(r['ndc'][0]) <= 0.85 and abs(r['ndc'][1]) <= 0.85, json.dumps(r))
    check('lock-on release returns to your zoom', abs(r['after'] - 6) < 0.1, json.dumps(r))

    # Canopy fading: standing in the grove, at least one canopy between camera and player fades.
    pg.evaluate("() => { __arena.setZoom(14); __arena.jumpTo('Tree grid'); }")
    pg.wait_for_timeout(1500)
    r = pg.evaluate('() => __arena.TREES.filter(t => t.fade < 0.5).length')
    check('canopies between camera and player fade', r >= 1, f'{r} faded')
    pg.screenshot(path='/tmp/v5_grove.png')

    # Pixel filter toggle changes the render buffer size.
    r = pg.evaluate('''() => { const A = __arena, c = document.getElementById('game'); const on = c.width; A.CAM.pixel = false; A.layout(); const off = c.width; A.CAM.pixel = true; A.layout(); return { on, off }; }''')
    check('pixel filter toggles resolution', r['off'] > r['on'] * 2, json.dumps(r))

    # Map format: anything but version 5 is refused with a clear message.
    r = pg.evaluate('''() => __arena.loadMap({ version: 2, tiles: [] }).then(() => 'loaded').catch(e => e.message)''')
    check('old map versions are refused', 'version 2' in r, r)

    # ---------- v6: characters and clip-timed attacks ----------
    SETUP = """(d) => { const A = __arena; A.setFreeze(true); A.resetFight(); A.jumpTo('Start');
      const f = 0; A.P.facing = f; A.E.dead = 0; A.E.hp = A.E.maxHp; A.E.state = 'approach';
      A.E.pos.set(A.P.pos.x + Math.sin(f) * d, A.P.pos.y, A.P.pos.z + Math.cos(f) * d); return 0; }"""
    r = pg.evaluate('() => ({ bones: __arena.P.char.model.getObjectByName("hand_r") !== undefined, clips: Object.keys(__arena.CLIPMETA()).length })')
    check('characters and clips loaded', r['bones'] and r['clips'] >= 20, json.dumps(r))

    pg.evaluate(SETUP, 1.6)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, hp0 = A.E.hp; A.trigger('light');
      const hitAt = A.P.move.hitAt; setTimeout(() => { const early = A.E.hp; setTimeout(() => res({ hitAt, early, after: A.E.hp, hp0 }), (hitAt + 0.12) * 1000 - Math.max(0, hitAt - 0.08) * 1000); }, Math.max(0, hitAt - 0.08) * 1000); })""")
    check('light attack lands at the clip hit frame, not before', r['early'] == r['hp0'] and r['after'] == r['hp0'] - 7, json.dumps(r))

    pg.evaluate(SETUP, 12)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, z0 = A.P.pos.z; A.trigger('light');
      setTimeout(() => res({ moved: +(A.P.pos.z - z0).toFixed(2) }), 700); })""")
    check('light attack lunges by its root motion (about 0.8 m)', 0.55 < r['moved'] < 1.05, json.dumps(r))

    pg.evaluate(SETUP, 12)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.trigger('light'); setTimeout(() => A.trigger('light'), 60);
      setTimeout(() => res({ clip: A.P.move && A.P.move.clip }), 330); })""")
    check('a second light press chains into swing B', r['clip'] == 'Sword_Regular_B', json.dumps(r))

    pg.evaluate(SETUP, 1.8)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, hp0 = A.E.hp; A.trigger('heavy');
      setTimeout(() => res({ dmg: hp0 - A.E.hp, anim: A.E.char.oneName }), 600); })""")
    check('heavy attack deals 22 and knocks the enemy back', r['dmg'] == 22 and r['anim'] == 'Hit_Knockback', json.dumps(r))

    pg.evaluate(SETUP, 1.8)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.E.hp = 5; A.trigger('heavy');
      setTimeout(() => res({ dead: A.E.dead > 0, anim: A.E.char.oneName }), 600); })""")
    check('enemy death plays its death clip', r['dead'] and r['anim'] == 'Death01', json.dumps(r))

    # The enemy still lands hits on a player who stands still (the old whiff bug).
    pg.evaluate(SETUP, 5)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, hp0 = A.P.hp; A.setFreeze(false);
      setTimeout(() => { A.setFreeze(true); res({ taken: hp0 - A.P.hp }); }, 8000); })""")
    check('enemy lands hits on a stationary player', r['taken'] >= 12, json.dumps(r))

    # Real keyboard input: jogging plays the jog clip slowed to match 4.5 m/s, so feet stay planted.
    pg.evaluate(SETUP, 30)
    pg.mouse.click(640, 380); pg.keyboard.down('KeyW'); pg.wait_for_timeout(1500)
    r = pg.evaluate("() => { const c = __arena.P.char; return { speed: +Math.hypot(__arena.P.vel.x, __arena.P.vel.z).toFixed(2), rate: +c.loco.jog.timeScale.toFixed(2), w: +c.loco.jog.getEffectiveWeight().toFixed(2) }; }")
    pg.keyboard.up('KeyW')
    check('jog clip plays at speed / 5.36 m/s', abs(r['rate'] - r['speed'] / 5.36) < 0.03 and r['w'] > 0.6, json.dumps(r))

    pg.wait_for_timeout(600)
    pg.keyboard.down('KeyL'); pg.wait_for_timeout(700)
    r = pg.evaluate("() => ({ anim: __arena.P.char.oneName, held: __arena.P.char.one && __arena.P.char.one.paused })")
    pg.keyboard.up('KeyL')
    check('guard holds the block pose', r['anim'] == 'Sword_Block' and r['held'], json.dumps(r))

    # Hip drop: standing across a 30 degree ramp, the body lowers to the downhill foot.
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.resetFight(); A.setFreeze(true);
      const x = -12, z = -31; A.P.pos.set(x, A.heightAt(x, z), z); A.P.vel.set(0, 0, 0); A.P.air = false; A.P.facing = Math.PI / 2;
      setTimeout(() => res({ drop: +A.P.char.hipDrop.toFixed(3), slope: +(A.ground(x, z).slope * 180 / Math.PI).toFixed(1) }), 800); })""")
    check('hip drops on a slope', r['drop'] < -0.03, json.dumps(r))

    # ---------- v7: roll, dash, many enemies and the director ----------
    pg.evaluate(SETUP, 12)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, x0 = A.P.pos.x, z0 = A.P.pos.z, st0 = A.P.stamina; A.trigger('roll');
      setTimeout(() => { const inv = A.invulnerable(), hp0 = A.P.hp, hurt = A.hurtPlayer(20, A.E.pos, 5);
        setTimeout(() => res({ inv, hurt, lost: hp0 - A.P.hp, moved: +Math.hypot(A.P.pos.x - x0, A.P.pos.z - z0).toFixed(2), cost: +(st0 - A.P.stamina).toFixed(2) }), 1100); }, 150); })""")
    check('roll has i-frames (a hit mid-roll does nothing)', r['inv'] and not r['hurt'] and r['lost'] == 0, json.dumps(r))
    check('roll travels by its root motion (3-5 m)', 3 < r['moved'] < 5.2, json.dumps(r))
    pg.evaluate(SETUP, 12)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.trigger('roll');
      setTimeout(() => { const hp0 = A.P.hp; A.hurtPlayer(20, A.E.pos, 5); res({ lost: hp0 - A.P.hp }); }, 800); })""")
    check('roll is vulnerable after its window', r['lost'] > 0, json.dumps(r))

    pg.evaluate(SETUP, 3.2)
    r = pg.evaluate("""() => new Promise(res => { const A = __arena, hp0 = A.E.hp, z0 = A.P.pos.z; A.trigger('dash');
      setTimeout(() => res({ dmg: hp0 - A.E.hp, moved: +(A.P.pos.z - z0).toFixed(2), clip: A.CLIPMETA().Sword_Dash.hitTime }), 900); })""")
    check('sword dash closes the gap and hits for 14', r['dmg'] == 14 and r['moved'] > 1, json.dumps(r))

    # Many enemies: lock picks one, R cycles through all three and back.
    r = pg.evaluate("""() => { const A = __arena; A.setMode('director'); A.setFreeze(true); A.clearEnemies(); A.jumpTo('Start');
      const fwd = A.RIG.yaw + Math.PI, mk = (a, d) => { const e = A.spawnEnemy(); e.pos.set(A.P.pos.x + Math.sin(fwd + a) * d, A.P.pos.y, A.P.pos.z + Math.cos(fwd + a) * d); return e.id; };
      const ids = [mk(0, 6), mk(1.2, 8), mk(-1.2, 8)]; A.setLock(true); const first = A.target.id, seen = [first];
      for (let i = 0; i < 3; i++) { A.setTarget(A.nextTarget()); seen.push(A.target.id); }
      return { ids, first, seen }; }""")
    check('lock-on picks the centred, nearest enemy', r['first'] == r['ids'][0], json.dumps(r))
    check('switch target visits every enemy and wraps', len(set(r['seen'][:3])) == 3 and r['seen'][3] == r['seen'][0], json.dumps(r))
    r = pg.evaluate("""() => { const A = __arena, [a, b] = A.ENEMIES; b.pos.copy(a.pos); b.pos.x += 0.05;
      for (let i = 0; i < 10; i++) A.separate(); return +Math.hypot(a.pos.x - b.pos.x, a.pos.z - b.pos.z).toFixed(2); }""")
    check('enemies push apart instead of stacking', r >= 0.85, f'{r} m')

    # Attack tokens: five enemies around a standing player, never more than two swinging at once.
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.clearEnemies(); A.DIR.mode = 'duel'; A.P.hp = 1e6; A.P.maxHp = 1e6;
      for (let k = 0; k < 5; k++) { const e = A.spawnEnemy(), a = k / 5 * Math.PI * 2; e.pos.set(A.P.pos.x + Math.sin(a) * 3, A.P.pos.y, A.P.pos.z + Math.cos(a) * 3); e.atkCd = 0; }
      A.setFreeze(false); let peak = 0, winding = 0;
      const iv = setInterval(() => { peak = Math.max(peak, A.tokensHeld()); winding = Math.max(winding, A.ENEMIES.filter(e => e.state === 'windup' || e.state === 'strike').length); }, 16);
      setTimeout(() => { clearInterval(iv); A.setFreeze(true); A.P.maxHp = 100; A.P.hp = 100; A.DIR.mode = 'director'; res({ peak, winding }); }, 6000); })""")
    check('at most two enemies attack at once', r['winding'] <= 2 and r['peak'] <= 2 and r['winding'] >= 1, json.dumps(r))

    # Director spawns: 15-30 m away, out of view, off the recent trail.
    r = pg.evaluate("""() => { const A = __arena; A.clearEnemies(); A.jumpTo('Start'); A.updateCamera(1 / 60);
      A.trail.length = 0; A.trail.push({ x: A.P.pos.x + 20, z: A.P.pos.z, age: 0 });
      const out = []; for (let i = 0; i < 40; i++) { const s = A.spawnSpot(); if (s) out.push(s); }
      const d = out.map(s => Math.hypot(s.x - A.P.pos.x, s.z - A.P.pos.z));
      return { n: out.length, dmin: +Math.min(...d).toFixed(1), dmax: +Math.max(...d).toFixed(1),
        seen: out.filter(s => A.inView(s.x, s.h, s.z)).length, onTrail: out.filter(s => Math.hypot(s.x - A.P.pos.x - 20, s.z - A.P.pos.z) < 4).length }; }""")
    check('director spawns land 15-30 m away, hidden, off the trail', r['n'] >= 30 and r['dmin'] >= 15 and r['dmax'] <= 30 and r['seen'] == 0 and r['onTrail'] == 0, json.dumps(r))
    r = pg.evaluate("""() => { const A = __arena; A.clearEnemies(); A.resetDirector(); const o0 = A.director.overrun;
      const mob = A.spawnMob(false), o1 = A.director.overrun; A.clearEnemies(); const over = A.spawnMob(true), o2 = A.director.overrun; A.clearEnemies();
      return { mob, over, o0, o1: +o1.toFixed(2), o2 }; }""")
    check('a mob is 3-5, an overrun doubles it', 3 <= r['mob'] <= 5 and 6 <= r['over'] <= 10, json.dumps(r))
    check('overrun pity timer: +5 points per miss, reset on overrun', abs(r['o1'] - r['o0'] - 0.05) < 1e-6 and r['o2'] == r['o0'], json.dumps(r))
    r = pg.evaluate("""() => { const A = __arena, D = A.director; A.clearEnemies(); A.resetDirector(); const s = [D.state];
      D.intensity = 80; A.updateDirector(0.016); s.push(D.state); D.t = 0; A.updateDirector(0.016); s.push(D.state);
      D.intensity = 10; A.updateDirector(0.016); s.push(D.state); const relaxT = D.t; const n0 = A.ENEMIES.length;
      for (let i = 0; i < 600; i++) A.updateDirector(1 / 60); const n1 = A.ENEMIES.length;
      D.t = 0; A.updateDirector(0.016); s.push(D.state); A.clearEnemies(); return { s, relaxT: +relaxT.toFixed(1), spawnedInRelax: n1 - n0 }; }""")
    check('director cycles build, peak, fade, relax, build', r['s'] == ['build', 'peak', 'fade', 'relax', 'build'] and 20 <= r['relaxT'] <= 35, json.dumps(r))
    check('no spawns while relaxing', r['spawnedInRelax'] == 0, json.dumps(r))
    r = pg.evaluate("""() => new Promise(res => { const A = __arena; A.resetFight(); A.setFreeze(false);
      setTimeout(() => res({ alive: A.alive().length, cap: 3 }), 1500); })""")
    check('director starts the build-up with a spawn', r['alive'] >= 1 and r['alive'] <= 3, json.dumps(r))
    pg.screenshot(path='/tmp/v7_director.png')
    pg.evaluate("() => __arena.setMode('duel')")
    pg.evaluate("() => { __arena.setFreeze(false); __arena.resetFight(); }")
    pg.wait_for_timeout(2000)
    check('still error-free after all checks', not errs, '; '.join(errs[:3]))
    b.close()
srv.shutdown()
fails = [n for n, ok in results if not ok]
print(f'\n{len(results) - len(fails)}/{len(results)} passed')
sys.exit(1 if fails else 0)

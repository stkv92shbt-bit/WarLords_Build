"""Run pack.html headlessly and write the character and animation assets.
Usage: python3 -I pack.py <harness dir> <out dir: warlord/assets>
"""
import sys, os, json, base64, threading, http.server, functools
from playwright.sync_api import sync_playwright
ROOT, OUT = sys.argv[1], sys.argv[2]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8777), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
U1 = ['Idle_Loop', 'Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop', 'Jump_Start', 'Jump_Loop', 'Jump_Land', 'Death01',
      'Hit_Chest', 'Hit_Head', 'Sword_Attack', 'Sword_Idle', 'Spell_Simple_Shoot', 'Roll']
U2 = ['Sword_Regular_A', 'Sword_Regular_A_Rec', 'Sword_Regular_B', 'Sword_Regular_B_Rec', 'Sword_Regular_C',
      'Sword_Block', 'Hit_Knockback', 'NinjaJump_Land', 'Sword_Dash', 'Idle_Shield_Loop']
os.makedirs(f'{OUT}/characters', exist_ok=True); os.makedirs(f'{OUT}/anim', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8777/pack.html'); pg.wait_for_function('window.ready', timeout=20000)
    for name, src in [('hero', 'Superhero_Male_FullBody'), ('enemy', 'Superhero_Female_FullBody')]:
        data = base64.b64decode(pg.evaluate('u => packCharacter(u)', f'/chars/{src}.gltf'))
        open(f'{OUT}/characters/{name}.glb', 'wb').write(data); print(name, len(data))
    r = pg.evaluate('l => packClips(l)', [['/ual1/UAL1_Standard.glb', U1], ['/ual2/UAL2_Standard.glb', U2]])
    open(f'{OUT}/anim/clips.glb', 'wb').write(base64.b64decode(r['glb'])); print('clips', len(r['names']), os.path.getsize(f'{OUT}/anim/clips.glb'))
    meta = pg.evaluate('a => measure(...a)', ['/ual1/UAL1_Standard.glb', '/ual1/UAL1_Standard_RM.glb', U1])
    meta.update(pg.evaluate('a => measure(...a)', ['/ual2/UAL2_Standard.glb', '/ual2/UAL2_Standard_RM.glb', U2]))
    json.dump(meta, open(f'{OUT}/anim/clips.json', 'w'), separators=(',', ':'))
    for k, v in meta.items(): print(f"{k:22s} dur {v['duration']:5.2f}  hit {v['hitTime']:5.2f}  handPeak {v['handPeak']:5.2f}  rm {'%.2f m' % v['rm'][-1] if v['rm'] else '-'}")
    print('errs', errs[:3]); b.close()
srv.shutdown()

"""Measure root-motion travel per clip in a Quaternius UAL _RM.glb.
Prints clip, duration, root displacement (x, y, z) and implied speed, plus the
time of peak right-hand speed (a proxy for when a swing connects).
Usage: python3 -I rootmotion.py <file_RM.glb> [clip ...]
"""
import sys, json, struct, math

def load(path):
    b = open(path, 'rb').read()
    clen = struct.unpack_from('<I', b, 12)[0]
    g = json.loads(b[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from('<I', b, off)[0]
    return g, b[off + 8: off + 8 + blen]

COMP = {5126: ('f', 4)}
N = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}
def acc(g, bin_, i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    n = N[a['type']]; st = bv.get('byteStride', 4 * n); o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return [struct.unpack_from('<' + 'f' * n, bin_, o + k * st) for k in range(a['count'])]

g, bin_ = load(sys.argv[1]); want = set(sys.argv[2:])
names = [n.get('name', '') for n in g['nodes']]
root = next(i for i, n in enumerate(names) if n.lower() == 'root')
pelvis = next((i for i, n in enumerate(names) if n.lower() in ('pelvis', 'hips')), None)
hand = next((i for i, n in enumerate(names) if n.lower() in ('hand_r', 'hand.r', 'righthand')), None)
print('root node:', names[root], '| pelvis:', names[pelvis] if pelvis is not None else None, '| hand:', names[hand] if hand is not None else None)
for a in g['animations']:
    if want and a['name'] not in want: continue
    tr = None
    for ch in a['channels']:
        if ch['target'].get('node') == root and ch['target']['path'] == 'translation':
            s = a['samplers'][ch['sampler']]; tr = (acc(g, bin_, s['input']), acc(g, bin_, s['output']))
    if not tr: print(f"{a['name']:28s} no root translation"); continue
    t, v = tr; dur = t[-1][0] or 1e-6
    d = [v[-1][k] - v[0][k] for k in range(3)]
    horiz = math.hypot(d[0], d[2])
    # peak root speed time (useful for lunges)
    best, bt = 0, 0
    for k in range(1, len(t)):
        dt = t[k][0] - t[k - 1][0] or 1e-6
        sp = math.hypot(v[k][0] - v[k - 1][0], v[k][2] - v[k - 1][2]) / dt
        if sp > best: best, bt = sp, t[k][0]
    print(f"{a['name']:28s} {dur:5.2f}s  d=({d[0]:+.2f},{d[1]:+.2f},{d[2]:+.2f})  travel {horiz:.2f} m  avg {horiz / dur:.2f} m/s  peak {best:.2f} m/s at {bt:.2f}s")

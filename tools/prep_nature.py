"""Copy chosen MegaKit models into the game's assets folder for the web.

- Drops normal maps (pixel-filter look; saves ~4 MB per bark).
- Shrinks every referenced texture to at most 512 px.
- Measures each tree's trunk: centre and radius of bark vertices 0.3-1.0 m above ground.
Writes assets/nature/manifest.json with per-model metadata.
Usage: python3 -I prep_nature.py <src glTF dir> <dest assets/nature dir>
"""
import sys, os, json, struct, shutil, math, statistics
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
os.makedirs(DST, exist_ok=True)

TREES = ['CommonTree_1', 'CommonTree_2', 'CommonTree_3', 'CommonTree_4', 'CommonTree_5',
         'Pine_1', 'Pine_2', 'Pine_3', 'Pine_4', 'Pine_5', 'TwistedTree_1', 'DeadTree_2']
COVER = ['Grass_Common_Short', 'Grass_Wispy_Short', 'Fern_1', 'Bush_Common', 'Flower_3_Group', 'Clover_1', 'Plant_1']
MAX_TEX = 512

COMP = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def read_acc(g, binbuf, i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    fmt, size = COMP[a['componentType']]; n = NCOMP[a['type']]
    stride = bv.get('byteStride', size * n); off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return [struct.unpack_from('<' + fmt * n, binbuf, off + k * stride) for k in range(a['count'])]

def trunk(g, binbuf):
    pts = []
    for m in g['meshes']:
        for p in m['primitives']:
            name = g['materials'][p['material']]['name']
            if 'Bark' not in name: continue
            pts += [v for v in read_acc(g, binbuf, p['attributes']['POSITION']) if 0.3 <= v[1] <= 1.0]
    if not pts: return None
    cx = statistics.mean(v[0] for v in pts); cz = statistics.mean(v[2] for v in pts)
    d = sorted(math.hypot(v[0] - cx, v[2] - cz) for v in pts)
    return {'x': round(cx, 3), 'z': round(cz, 3), 'r': round(d[int(len(d) * 0.8)], 3)}

def leaf_floor(g, binbuf):
    lo = None
    for m in g['meshes']:
        for p in m['primitives']:
            if 'Leaves' not in g['materials'][p['material']]['name'] and 'Leaf' not in g['materials'][p['material']]['name']: continue
            a = g['accessors'][p['attributes']['POSITION']]
            lo = a['min'][1] if lo is None else min(lo, a['min'][1])
    return lo

done_images, manifest = set(), {}
for name in TREES + COVER:
    g = json.load(open(os.path.join(SRC, name + '.gltf')))
    binname = g['buffers'][0]['uri']; binbuf = open(os.path.join(SRC, binname), 'rb').read()
    for mat in g['materials']:
        mat.pop('normalTexture', None)
    used = {t['source'] for mat in g['materials'] for t in [mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')] if t
            for t in [g['textures'][t['index']]]}
    for i, im in enumerate(g.get('images', [])):
        if i not in used: continue
        uri = im['uri']
        if uri not in done_images:
            img = Image.open(os.path.join(SRC, uri))
            if max(img.size) > MAX_TEX: img.thumbnail((MAX_TEX, MAX_TEX), Image.LANCZOS)
            img.save(os.path.join(DST, uri), optimize=True); done_images.add(uri)
    shutil.copy(os.path.join(SRC, binname), os.path.join(DST, binname))
    json.dump(g, open(os.path.join(DST, name + '.gltf'), 'w'), separators=(',', ':'))
    acc = g['accessors']; lo = [1e9] * 3; hi = [-1e9] * 3
    for m in g['meshes']:
        for p in m['primitives']:
            a = acc[p['attributes']['POSITION']]; lo = [min(x, y) for x, y in zip(lo, a['min'])]; hi = [max(x, y) for x, y in zip(hi, a['max'])]
    manifest[name] = {'kind': 'tree' if name in TREES else 'cover', 'file': name + '.gltf',
                      'height': round(hi[1], 2), 'radius': round(max(abs(lo[0]), hi[0], abs(lo[2]), hi[2]), 2),
                      'trunk': trunk(g, binbuf) if name in TREES else None, 'leafFloor': leaf_floor(g, binbuf)}
json.dump(manifest, open(os.path.join(DST, 'manifest.json'), 'w'), indent=1)
for k, v in manifest.items(): print(k, v)
tot = sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST))
print('total', round(tot / 1e6, 2), 'MB in', len(os.listdir(DST)), 'files')

import json, math, os

src = os.path.join(os.path.dirname(__file__), 'sk.json')
d = json.load(open(src, encoding='utf-8'))

# aggregate bounds
minx = miny = 1e9
maxx = maxy = -1e9
for f in d['features']:
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        for ring in poly:
            for lon, lat in ring:
                minx = min(minx, lon); maxx = max(maxx, lon)
                miny = min(miny, lat); maxy = max(maxy, lat)

lat0 = math.radians((miny + maxy) / 2)
k = math.cos(lat0)
W = 760.0
pad = 6.0
spanx = (maxx - minx) * k
spany = (maxy - miny)
scale = (W - 2 * pad) / spanx
H = spany * scale + 2 * pad

def proj(lon, lat):
    x = pad + (lon - minx) * k * scale
    y = pad + (maxy - lat) * scale
    return x, y

def area(ring):
    a = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]; x2, y2 = ring[i + 1]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

out = []
for f in d['features']:
    p = f['properties']
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    parts = []
    best = None
    for poly in polys:
        for ri, ring in enumerate(poly):
            pts = [proj(lon, lat) for lon, lat in ring]
            if len(pts) < 4:
                continue
            s = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
            parts.append(s)
            if ri == 0:
                a = area(pts)
                if best is None or a > best[0]:
                    best = (a, pts)
    # label point: centroid of largest outer ring
    ring = best[1]
    cx = sum(p[0] for p in ring) / len(ring)
    cy = sum(p[1] for p in ring) / len(ring)
    out.append({
        'code': p['code'],
        'name': p['name'],
        'short': p['name'],
        'd': ''.join(parts),
        'cx': round(cx, 1),
        'cy': round(cy, 1),
    })

js = 'window.KR_GEO = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n'
js += 'window.KR_VIEWBOX = "0 0 %.0f %.0f";\n' % (W, H)
dst = os.path.join(os.path.dirname(__file__), '..', 'assets', 'korea-geo.js')
open(dst, 'w', encoding='utf-8').write(js)
print('wrote', dst, len(js), 'bytes; viewBox', W, H)
for o in out:
    print(o['code'], o['name'], round(o['cx']), round(o['cy']), len(o['d']))

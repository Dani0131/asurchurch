"""오시는 길 지도: 교회를 (0,0)으로 두고 1m = S px 로 그립니다. 자료 © OpenStreetMap"""
import json, math, os
here = os.path.dirname(os.path.abspath(__file__))
LAT, LON, S = 37.48735, 127.03137, 1.12
def xy(p): return ((p['lon'] - LON) * 111320 * math.cos(math.radians(LAT)) * S, -(p['lat'] - LAT) * 110950 * S)
E = json.load(open(os.path.join(here, 'map.json'), encoding='utf8'))['elements']
WALK = [xy({'lon': a, 'lat': b}) for a, b in json.load(open(os.path.join(here, 'route.json')))]
def path(pts, close=False):
    r = []
    for x, y in pts:
        q = f'{x:.0f} {y:.0f}'
        if not r or r[-1] != q: r.append(q)
    if close and len(r) > 1 and r[0] == r[-1]: r.pop()
    return 'M' + 'L'.join(r) + ('z' if close else '')
def seen(pts, w, h): return any(-w < x < w and -h < y < h for x, y in pts)
def inside(pts, x, y):
    c = False
    for (a, b), (d, e) in zip(pts, pts[1:] + pts[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
    return c
def near(pts, x, y): return min(math.dist((x, y), ((a+d)/2, (b+e)/2)) for (a, b), (d, e) in zip(pts, pts[1:]))
def draw(w, h):
    L = {k: [] for k in ('park', 'house', 'lane', 'mid', 'main')}; blds = []
    for e in E:
        t = e['tags']
        if e['type'] != 'way': continue
        pts = [xy(p) for p in e['geometry']]
        if not seen(pts, w, h): continue
        if 'building' in t: blds.append(pts); L['house'].append(path(pts, True))
        elif t.get('leisure'): L['park'].append(path(pts, True))
        elif t.get('tunnel') in ('yes',): continue
        else:
            k = t['highway'].replace('_link', '')
            if '_link' in t['highway'] or k in ('tertiary',): L['mid'].append(path(pts))
            elif k in ('trunk', 'primary', 'secondary'): L['main'].append(path(pts))
            elif k != 'service' or t.get('name'): L['lane'].append(path(pts))
    home = next((b for b in blds if inside(b, 0, 0)), None) or min(blds, key=lambda b: near(b, 0, 0))
    d = {k: ''.join(v) for k, v in L.items()}
    s = f'<path class="park" d="{d["park"]}"/><path class="house" d="{d["house"]}"/><path class="home" d="{path(home, True)}"/>'
    for k in ('lane', 'mid', 'main'): s += f'<path class="{k} edge" d="{d[k]}"/>'
    for k in ('lane', 'mid', 'main'): s += f'<path class="{k}" d="{d[k]}"/>'
    return s
def label(name, x, y, cls=''):
    """이름이 같은 길에서 (x,y)와 가장 가까운 곳을 찾아 길 방향으로 이름을 씁니다."""
    best = []
    for e in E:
        if e['type'] == 'way' and e['tags'].get('name') == name:
            pts = [xy(p) for p in e['geometry']]
            for (a, b), (c, d) in zip(pts, pts[1:]):
                l = math.dist((a, b), (c, d)) or 1; u = max(0, min(1, ((x-a)*(c-a)+(y-b)*(d-b))/l/l))
                px, py = a+u*(c-a), b+u*(d-b); g = math.degrees(math.atan2(d-b, c-a)); g = (g + 90) % 180 - 90
                best.append((math.dist((x, y), (px, py)), px, py, g, l))
    best.sort(); a = best[0]
    # 왕복 도로는 두 줄의 가운데에
    o = next((b for b in best[1:] if 6 < math.dist(a[1:3], b[1:3]) < 34 and abs(b[3]-a[3]) < 12 and abs((b[1]-a[1])*math.cos(math.radians(a[3]))+(b[2]-a[2])*math.sin(math.radians(a[3]))) < 5), a)
    return f'<text class="{cls}" transform="translate({(a[1]+o[1])/2:.0f} {(a[2]+o[2])/2:.0f}) rotate({a[3]:.0f})" dy=".36em">{name}</text>'

"""Fetch a small set of OpenStreetMap tiles (z14) once, cached, for schematic maps. (c) OpenStreetMap contributors, ODbL."""
import math, os, urllib.request, time
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'tiles'); os.makedirs(OUT, exist_ok=True)
def deg2num(lat, lon, z):
    n = 2 ** z; x = int((lon + 180) / 360 * n); y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n); return x, y
Z = 14
x0, y0 = deg2num(-6.215, 106.595, Z); x1, y1 = deg2num(-6.345, 106.715, Z)
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        fn = os.path.join(OUT, f'{Z}_{x}_{y}.png')
        if os.path.exists(fn): continue
        req = urllib.request.Request(f'https://tile.openstreetmap.org/{Z}/{x}/{y}.png', headers={'User-Agent': 'retail-site-study-research/1.0 (one-off, cached)'})
        open(fn, 'wb').write(urllib.request.urlopen(req, timeout=30).read()); time.sleep(0.3)
print('tiles', x0, x1, y0, y1)

"""Add a centre marker to automated Google Maps captures and give them final file names."""
import os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'auto')
MAP = {'raw_bsdplaza_map.png': 'AUTO-01_bsdplaza_map.jpg', 'raw_bsdplaza_sat.png': 'AUTO-02_bsdplaza_satellite.jpg',
       'raw_ararasa_map.png': 'AUTO-03_ararasa_map.jpg', 'raw_ararasa_sat.png': 'AUTO-04_ararasa_satellite.jpg',
       'raw_bsd_overview_map.png': 'AUTO-05_bsd_overview_map.jpg',
       'raw_peer_aeon_sat.png': 'AUTO-06_peer_aeon_satellite.jpg', 'raw_peer_breeze_sat.png': 'AUTO-07_peer_breeze_satellite.jpg',
       'raw_peer_qbig_sat.png': 'AUTO-08_peer_qbig_satellite.jpg', 'raw_peer_sms_sat.png': 'AUTO-09_peer_sms_satellite.jpg',
       'raw_peer_itcbsd_sat.png': 'AUTO-10_peer_itcbsd_satellite.jpg', 'raw_peer_teraskota_sat.png': 'AUTO-11_peer_teraskota_satellite.jpg',
       'raw_peer_bsdjunction_sat.png': 'AUTO-12_peer_bsdjunction_satellite.jpg', 'raw_peer_lwalamsutera_sat.png': 'AUTO-13_peer_lwalamsutera_satellite.jpg'}
for src, dst in MAP.items():
    im = Image.open(os.path.join(D, src)).convert('RGB'); d = ImageDraw.Draw(im)
    cx, cy = im.width // 2, im.height // 2
    if 'overview' not in dst:
        for r, w, col in [(34, 7, 'white'), (34, 4, '#ec4647')]: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
    im.save(os.path.join(D, dst), quality=85, optimize=True)
print('done')

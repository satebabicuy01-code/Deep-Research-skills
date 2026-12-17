"""Siapkan foto final: crop opsional, kecilkan ke sisi terpanjang <= max, simpan JPEG.
Usage: python3 -I prep_photo.py in.jpg out.jpg [--crop x1,y1,x2,y2] [--max 1400]
Crop memakai koordinat piksel gambar asli (cek ukurannya dulu, mis. dari contact_sheet).
Dipakai juga untuk memotong foto dari poster/screenshot. Beri tahu user bila hasil crop < 400px (resolusi rendah).
"""
import sys
from PIL import Image

a = sys.argv[1:]
src, dst = a[0], a[1]
crop = None; mx = 1400
if "--crop" in a: crop = tuple(int(v) for v in a[a.index("--crop") + 1].split(","))
if "--max" in a: mx = int(a[a.index("--max") + 1])
im = Image.open(src).convert("RGB")
if crop: im = im.crop(crop)
im.thumbnail((mx, mx))
im.save(dst, quality=88)
print(dst, im.size, "LOW-RES" if max(im.size) < 400 else "")

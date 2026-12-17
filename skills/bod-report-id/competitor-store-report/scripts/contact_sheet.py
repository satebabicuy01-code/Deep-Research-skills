"""Gabungkan banyak foto jadi satu lembar kontak bernama-file, untuk memilih foto dengan sekali lihat.
Usage: python3 -I contact_sheet.py out.jpg <kolom> foto1.jpg foto2.jpg ...
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
W, Hh = 360, 240
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * (Hh + 22)), "white")
d = ImageDraw.Draw(sheet)
font = None
for fp in ("/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(fp):
        font = ImageFont.truetype(fp, 14); break
font = font or ImageFont.load_default()
for i, fn in enumerate(files):
    try:
        im = Image.open(fn); im.thumbnail((W - 6, Hh - 6))
    except Exception:
        continue
    x, y = (i % cols) * W, (i // cols) * (Hh + 22)
    sheet.paste(im.convert("RGB"), (x + 3, y + 3))
    d.text((x + 4, y + Hh), f"{os.path.basename(fn)[:38]} {im.width}px", fill="red", font=font)
sheet.save(out, quality=80)
print("wrote", out, len(files), "images")

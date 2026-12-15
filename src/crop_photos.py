"""Usage: python3 src/crop_photos.py <dir with gm_photos.js screenshots>  (raw screenshots are not kept in the repo).
Crops Google Maps photo-viewer screenshots to the photo area (drops UI overlays and black letterbox)."""
import sys, os, glob
from PIL import Image, ImageChops

def crop(src, dst):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    box = im.crop((240, 72, 1225, 858))  # avoids search box, info card, minimap, share/close, footer
    # trim black letterbox
    bg = Image.new('RGB', box.size, (0, 0, 0))
    diff = ImageChops.difference(box, bg).convert('L').point(lambda v: 255 if v > 18 else 0)
    bb = diff.getbbox()
    if bb: box = box.crop(bb)
    # drop leading/trailing dark columns left by viewer chrome (e.g. the kebab-menu strip)
    import numpy as np
    a = np.asarray(box.convert('L'), dtype=float)
    col = a.mean(axis=0); l, r = 0, a.shape[1]
    while l < r - 50 and col[l] < 30: l += 1
    while r > l + 50 and col[r - 1] < 30: r -= 1
    if l > 0 or r < a.shape[1]: box = box.crop((l + (4 if l else 0), 0, r - (4 if r < a.shape[1] else 0), box.size[1]))
    if max(box.size) > 1400: box.thumbnail((1400, 1400))
    box.save(dst, quality=85, optimize=True)
    return box.size

if __name__ == '__main__':
    os.makedirs('assets/auto/photos', exist_ok=True)
    for f in sorted(glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else 'assets/auto/photos_raw', '*_0.png'))):
        key = os.path.basename(f)[:-6]
        print(key, crop(f, f'assets/auto/photos/{key}.jpg'))

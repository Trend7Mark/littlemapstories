"""Split a windmill sprite into a static base and a blade layer that can turn around the hub.
python canli_harita/araclar/yeldegirmeni.py sprite.png hub_x hub_y radius out_dir
-> <name>_base.png (blades removed, the tower behind them filled in) and <name>_blades.png (same size, blades only)"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

src, hx, hy, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
h, w = im.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
near = (xx - hx) ** 2 + (yy - hy) ** 2 <= R * R
r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
cream = (r > 225) & (g > 205) & (b > 140) & (a > 200) & near & (yy < hy + 92)
hub = (xx - hx) ** 2 + (yy - hy) ** 2 <= 18 * 18
m = Image.fromarray(((cream | hub) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))
mask = (np.asarray(m) > 0) & near
blades = im.copy(); blades[~mask, 3] = 0
base = im.copy()
# pixels of the mask that are over the tower (opaque and surrounded by tower) get filled by diffusion; the rest go transparent
inside_tower = (np.abs(xx - hx) < 62) & (yy > hy - 30)
fillm = (np.asarray(m.filter(ImageFilter.MaxFilter(7))) > 0) & near & inside_tower & (a > 200)
base[mask & ~inside_tower, 3] = 0
base[fillm, 3] = 0
base[near & (yy < hy + 60) & ~inside_tower, 3] = 0      # only blades and sky up there
known = ~fillm
# redraw the tower top where the blades were: a clean tapered tower with an outline and a cap
from PIL import ImageDraw
bim = Image.fromarray(base.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(bim)
tw0, tw1 = 26, 46                                    # half widths at the top / bottom of the redrawn part
yt, yb = hy - 22, hy + 100
d.polygon([(hx - tw0, yt), (hx + tw0, yt), (hx + tw1, yb), (hx - tw1, yb)], fill=(196, 128, 58, 255), outline=(58, 32, 8, 255), width=5)
d.polygon([(hx - tw0 + 8, yt + 4), (hx - 4, yt + 4), (hx - 10, yb - 4), (hx - tw1 + 10, yb - 4)], fill=(214, 148, 72, 255))
d.chord((hx - tw0 - 8, yt - 26, hx + tw0 + 8, yt + 22), 180, 360, fill=(122, 70, 26, 255), outline=(58, 32, 8, 255), width=5)
base = np.asarray(bim).astype(np.float32)
name = os.path.splitext(os.path.basename(src))[0]
Image.fromarray(base.clip(0, 255).astype(np.uint8)).save(os.path.join(out, name + "_base.png"))
Image.fromarray(blades.clip(0, 255).astype(np.uint8)).save(os.path.join(out, name + "_blades.png"))
print(name, "hub", hx, hy)

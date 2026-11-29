"""Crop character / icon PNGs to their visible content (alpha bounding box) into konular/<konu>/sprites/.

    python araclar/sprite_kirp.py konular/<konu> gelen_klasor_veya.zip [--white]

--white: images with a white (not transparent) background get it removed first (flood from the corners).
Names: lowercase, '_' instead of spaces/dashes, no extension (put(..., "egypt_no", ...)).
"""
import os, sys, re, zipfile, tempfile, argparse
import numpy as np
from PIL import Image
from scipy import ndimage
p = argparse.ArgumentParser(); p.add_argument("konu"); p.add_argument("src"); p.add_argument("--white", action="store_true"); a = p.parse_args()
src = a.src
if src.endswith(".zip"):
    d = tempfile.mkdtemp(); zipfile.ZipFile(src).extractall(d); src = d
out = os.path.join(a.konu, "sprites"); os.makedirs(out, exist_ok=True)
for root, _, files in os.walk(src):
    for f in sorted(files):
        if not f.lower().endswith((".png", ".webp", ".jpg", ".jpeg")) or f.startswith("."): continue
        im = Image.open(os.path.join(root, f)).convert("RGBA"); A = np.asarray(im).copy()
        if a.white or A[..., 3].min() == 255:
            wh = (A[..., :3].min(2) > 238); lab, _ = ndimage.label(wh)
            corner = {lab[0, 0], lab[0, -1], lab[-1, 0], lab[-1, -1]} - {0}
            A[np.isin(lab, list(corner)), 3] = 0; im = Image.fromarray(A)
        bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if not bb: continue
        name = re.sub(r"[^a-z0-9]+", "_", os.path.splitext(f)[0].lower()).strip("_")
        im.crop(bb).save(os.path.join(out, name + ".png")); print(name, im.crop(bb).size)

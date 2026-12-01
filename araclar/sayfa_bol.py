"""Split a sheet (white or transparent background) on a cols x rows grid into sprites.
    python araclar/sayfa_bol.py sheet.png konular/<konu>/sprites 4 1 name1,name2,name3,name4
Blobs are assigned to cells by their centre, so parts that cross a cell edge stay with their figure."""
"""split a white-background sheet on a cols x rows grid; within each cell keep blobs (white bg removed), crop"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, out, cols, rows, names = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(",")
A = np.asarray(Image.open(src).convert("RGBA")).copy(); h, w = A.shape[:2]
white = A[..., :3].min(2) > 236
lab, _ = ndimage.label(white)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
if A[..., 3].min() == 0: bg = A[..., 3] < 8
# big enclosed white areas (> 2% of cell) that touch nothing dark are background too (gaps between arm and body stay)
A[..., 3] = np.where(bg, 0, 255).astype(np.uint8); A[..., 3] = np.asarray(Image.fromarray(A[..., 3]).filter(ImageFilter.GaussianBlur(0.7)))
lbl, n = ndimage.label(ndimage.binary_dilation(A[..., 3] > 8, iterations=3))
cms = ndimage.center_of_mass(A[..., 3] > 8, lbl, range(1, n + 1)); szs = ndimage.sum(A[..., 3] > 8, lbl, range(1, n + 1))
k = 0
for r in range(rows):
    for c in range(cols):
        if k >= len(names): break
        ids = [i + 1 for i, (cy, cx) in enumerate(cms) if szs[i] > 150 and r * h // rows <= cy < (r + 1) * h // rows and c * w // cols <= cx < (c + 1) * w // cols]
        B = A.copy(); B[..., 3] = np.where(np.isin(lbl, ids), B[..., 3], 0)
        im = Image.fromarray(B); bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(bb)
        im.save(f"{out}/{names[k]}.png"); print(names[k], im.size); k += 1

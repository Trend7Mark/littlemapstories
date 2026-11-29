"""Builds the big illustrated map texture (Mercator) used as the tilted ground of the tomato short."""
import os, sys, math, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); COF = os.path.join(HERE, "..", "coffee")
sys.path.insert(0, COF); os.chdir(COF); os.environ["VERT"] = "1"
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_coffee as R

K = 48.0
LON0, LON1 = -135.0, 60.0
MTOP, MBOT = R.merc(74.0), R.merc(-10.0)
MW, MH = int((LON1 - LON0) * K), int((MTOP - MBOT) * K)

def uv(lon, lat): return ((lon - LON0) * K, (MTOP - R.merc(lat)) * K)
def uvm(a): return np.stack([(a[:, 0] - LON0) * K, (MTOP - a[:, 1]) * K], 1)

STORY = {"Mexico": (226, 196, 120), "United Kingdom": (196, 214, 150), "Italy": (232, 190, 128), "Spain": (230, 200, 130),
         "United States of America": (206, 208, 150)}

def build(K=K, LON0=LON0, LON1=LON1, MTOP=MTOP, MBOT=MBOT, names=("map_full.png", "map_2.png", "map_4.png", "map_8.png")):
    MW, MH = int((LON1 - LON0) * K), int((MTOP - MBOT) * K)
    def uvm(a): return np.stack([(a[:, 0] - LON0) * K, (MTOP - a[:, 1]) * K], 1)
    rng = np.random.default_rng(7)
    def noise(scale, w=MW, h=MH):
        a = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
        return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w + 2 * scale, h + 2 * scale), Image.BICUBIC))[:h, :w].astype(np.float32) / 255
    land = Image.new("L", (MW, MH), 0); dl = ImageDraw.Draw(land)
    tint = Image.new("RGB", (MW, MH), (0, 0, 0)); dt = ImageDraw.Draw(tint)
    lines = Image.new("L", (MW, MH), 0); dln = ImageDraw.Draw(lines)
    for name, polys in R.POLY.items():
        hsh = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
        base = STORY.get(name)
        if base is None:
            pal = [(214, 202, 150), (200, 204, 146), (222, 196, 146), (196, 196, 140), (216, 206, 160)]
            base = pal[hsh % len(pal)]
        for outer, holes, *_ in polys:
            if np.ptp(outer[:, 0]) > 200: continue
            pts = uvm(outer)
            if pts[:, 0].max() < -50 or pts[:, 0].min() > MW + 50 or pts[:, 1].max() < -50 or pts[:, 1].min() > MH + 50: continue
            P = [tuple(p) for p in pts]
            dl.polygon(P, fill=255); dt.polygon(P, fill=base)
            for hh in holes:
                Q = [tuple(p) for p in uvm(hh)]; dl.polygon(Q, fill=0)
            dln.line(P + [P[0]], fill=255, width=3)
    L = np.asarray(land).astype(np.float32) / 255
    N = 0.35 * noise(400) + 0.3 * noise(120) + 0.2 * noise(30) + 0.15 * noise(6)
    lat = np.zeros((MH, 1), np.float32)
    for r in range(MH):
        my = MTOP - r / K; lat[r] = math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)
    T = np.asarray(tint).astype(np.float32)
    green = np.clip((lat - 28) / 18, 0, 1)[..., None] * 0.35
    landc = T * (1 - green) + np.array([150, 178, 112], np.float32) * green
    landc = landc * (0.86 + 0.24 * N[..., None])
    # sea: deeper away from coasts
    near = np.asarray(land.filter(ImageFilter.GaussianBlur(70 * K / 48))).astype(np.float32) / 255
    near2 = np.asarray(land.filter(ImageFilter.GaussianBlur(16 * K / 48))).astype(np.float32) / 255
    shallow = np.clip(near * 2.2, 0, 1)[..., None]
    deep = np.array([62, 138, 176], np.float32); shal = np.array([120, 192, 204], np.float32)
    seac = deep * (1 - shallow) + shal * shallow
    seac = seac * (0.93 + 0.12 * N[..., None])
    rim = (np.clip(near2 * 3.0, 0, 1) * (1 - L))[..., None]
    seac = seac * (1 - 0.5 * rim) + np.array([214, 236, 228], np.float32) * 0.5 * rim
    img = seac * (1 - L[..., None]) + landc * L[..., None]
    # graticule (soft)
    g = Image.new("L", (MW, MH), 0); dg = ImageDraw.Draw(g)
    for lon in range(-120, 60, 15):
        x = (lon - LON0) * K; dg.line((x, 0, x, MH), fill=255, width=2)
    for la in range(-15, 80, 15):
        y = (MTOP - R.merc(la)) * K; dg.line((0, y, MW, y), fill=255, width=2)
    G = np.asarray(g).astype(np.float32)[..., None] / 255 * (1 - L[..., None]) * 0.18
    img = img * (1 - G) + 255 * G
    # coast / border ink
    coast = Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
    Cn = np.asarray(coast).astype(np.float32)[..., None] / 255
    Bn = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)[..., None] / 255 * 0.45
    img = img * (1 - Bn) + np.array([150, 120, 92], np.float32) * Bn
    img = img * (1 - Cn) + np.array([74, 54, 44], np.float32) * Cn
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    for i, n in enumerate(names): (out if i == 0 else out.reduce(2 ** i)).save(os.path.join(HERE, n))
    print(MW, MH)

GK, GLON0, GLON1, GMTOP, GMBOT = 16.0, -180.0, 180.0, R.merc(80.0), R.merc(-62.0)
if __name__ == "__main__":
    import sys as _s
    if "g" in _s.argv: build(GK, GLON0, GLON1, GMTOP, GMBOT, ("map_g.png",))
    else: build()

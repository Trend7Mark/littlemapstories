"""A kids'-style 3D globe for Little Map Stories (orthographic sphere, picture-book colours, plum outline).

The land comes from the same Natural Earth file as the flat map (data/countries10.geojson). Every frame the visible part
of the globe is drawn as an equirectangular texture at about the screen's own resolution (so a close-up of a tiny
island is as crisp as the whole Earth), then wrapped onto the sphere per pixel.

    import lms.kure as G
    cam = G.Cam(lon, lat, R, cx, cy)        # globe centred on (lon, lat), radius R px, centre on screen (cx, cy)
    img, lon, lat, inside = G.render(cam, size=(W, H), shade=fn)   # fn(lon, lat, rgb, inside) -> rgb (night, light...)
    x, y, front = G.proj(cam, lon, lat)     # screen point of a place; front False = behind the globe
"""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "countries10.geojson")
SEA = (96, 182, 236)            # kids' sea
SEA_DEEP = (70, 150, 222)
LANDC = (252, 236, 196)         # picture-book land
COAST = (92, 136, 168)          # soft coast line
PLUM = (70, 46, 84)

_RINGS = None
def rings():
    """[(lon0, lon1, lat0, lat1, Nx2 array)] of every land ring (outer rings only; lakes are ignored at this scale)"""
    global _RINGS
    if _RINGS is None:
        cache = os.path.join(ROOT, "data", "globe_rings.npz")
        if os.path.exists(cache):
            z = np.load(cache, allow_pickle=True); _RINGS = list(z["r"])
        else:
            d = json.load(open(SRC)); out = []
            for f in d["features"]:
                g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
                for p in polys:
                    a = np.array(p[0], np.float64)[:, :2]
                    if len(a) < 3: continue
                    out.append((a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a.astype(np.float32)))
            np.savez(cache, r=np.array(out, dtype=object)); _RINGS = out
    return _RINGS

class Cam:
    def __init__(s, lon, lat, R, cx, cy):
        s.lon, s.lat, s.R, s.cx, s.cy = lon, lat, R, cx, cy
        l0, p0 = math.radians(lon), math.radians(lat)
        s.c = np.array([math.cos(p0) * math.cos(l0), math.cos(p0) * math.sin(l0), math.sin(p0)])
        s.e = np.array([-math.sin(l0), math.cos(l0), 0.0])
        s.n = np.array([-math.sin(p0) * math.cos(l0), -math.sin(p0) * math.sin(l0), math.cos(p0)])
    @property
    def ppd(s): return s.R * math.pi / 180.0          # screen px per degree at the centre

def proj(cam, lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    x = P @ cam.e; y = P @ cam.n; z = P @ cam.c
    return cam.cx + cam.R * x, cam.cy - cam.R * y, z > 0.0

def unproj(cam, xs, ys):
    x = (xs - cam.cx) / cam.R; y = -(ys - cam.cy) / cam.R; r2 = x * x + y * y; inside = r2 < 1.0
    z = np.sqrt(np.clip(1.0 - r2, 0, 1))
    P = x[..., None] * cam.e + y[..., None] * cam.n + z[..., None] * cam.c
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    return lon, lat, inside, z

def texture(lon0, lon1, lat0, lat1, ppd, coast_px=2.6):
    """equirectangular picture of [lon0, lon1] x [lat0, lat1] at ppd px/degree (lon may run past +-180)"""
    w = max(8, int((lon1 - lon0) * ppd)); h = max(8, int((lat1 - lat0) * ppd))
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    simp = max(1, int(6 / max(ppd, 1e-3))) if ppd < 6 else 1
    for a0, a1, b0, b1, R in rings():
        if b1 < lat0 or b0 > lat1: continue
        for sh in (-360.0, 0.0, 360.0):
            if a1 + sh < lon0 or a0 + sh > lon1: continue
            if (a1 - a0) * ppd < 0.8 and (b1 - b0) * ppd < 0.8: continue          # specks under a pixel
            pts = R[::simp] if len(R) > 40 * simp else R
            xy = np.column_stack([(pts[:, 0] + sh - lon0) * ppd, (lat1 - pts[:, 1]) * ppd]).ravel().tolist()
            if len(xy) >= 6: d.polygon(xy, fill=255)
    k = max(3, int(round(coast_px)) * 2 + 1)
    coast = Image.fromarray(np.asarray(m.filter(ImageFilter.MaxFilter(k)), np.int16) - np.asarray(m, np.int16) > 0)
    A = np.asarray(m, np.float32)[..., None] / 255; Cm = np.asarray(coast, np.float32)[..., None]
    rgb = np.array(SEA, np.float32) * (1 - A) + np.array(LANDC, np.float32) * A
    rgb = rgb * (1 - Cm) + np.array(COAST, np.float32) * Cm
    im = Image.fromarray(rgb.astype(np.uint8))
    return np.asarray(im, np.uint8)

_TEX = {}
def _tex_for(cam, lon, lat, inside):
    """a texture covering the visible part of the globe at about screen resolution (cached on a coarse key)"""
    if not inside.any(): return None
    lo = (lon[inside] - cam.lon + 540.0) % 360.0 - 180.0 + cam.lon        # unwrap around the centre
    la = lat[inside]
    full = cam.R < 2000
    if full:      # most of a hemisphere: one shared texture per zoom level
        lv = 2 ** max(1, math.ceil(math.log2(max(2.0, cam.ppd * 1.1))))
        lv = min(lv, 16)
        key = ("full", lv)
        if key not in _TEX: _TEX[key] = (-180.0, 180.0, -90.0, 90.0, lv, texture(-180.0, 180.0, -90.0, 90.0, lv, coast_px=max(1.4, lv / cam.ppd * 2.6)))
        return _TEX[key]
    lv = cam.ppd * 1.15
    q = 2.0 ** (math.floor(math.log2(lv) * 4) / 4); pad = 40.0 / q
    a0, a1 = math.floor((lo.min() - pad) * 2) / 2, math.ceil((lo.max() + pad) * 2) / 2
    b0, b1 = max(-90, math.floor((la.min() - pad) * 2) / 2), min(90, math.ceil((la.max() + pad) * 2) / 2)
    key = ("win", round(q, 3), a0, a1, b0, b1)
    if key not in _TEX:
        if len(_TEX) > 6: [_TEX.pop(k) for k in list(_TEX) if k[0] == "win"][:1]
        _TEX[key] = (a0, a1, b0, b1, q, texture(a0, a1, b0, b1, q, coast_px=q / cam.ppd * 3.0))
    return _TEX[key]

def sample(T, lon, lat, cam):
    a0, a1, b0, b1, q, tex = T
    h, w = tex.shape[:2]; wrap = a1 - a0 >= 360.0
    lo = (lon + 180.0) % 360.0 - 180.0 if wrap else (lon - cam.lon + 540.0) % 360.0 - 180.0 + cam.lon
    fx = (lo - a0) * q - 0.5; fy = (b1 - lat) * q - 0.5
    x0 = np.floor(fx).astype(np.int32); ax = (fx - x0)[..., None]
    if wrap: x0 = x0 % w; x1 = (x0 + 1) % w
    else: x0 = np.clip(x0, 0, w - 2); x1 = x0 + 1; ax = np.clip(ax, 0, 1)
    y0 = np.clip(np.floor(fy).astype(np.int32), 0, h - 2); ay = np.clip(fy - y0, 0, 1)[..., None]
    f = lambda yy, xx: tex[yy, xx].astype(np.float32)
    c = (f(y0, x0) * (1 - ax) + f(y0, x1) * ax) * (1 - ay) + (f(y0 + 1, x0) * (1 - ax) + f(y0 + 1, x1) * ax) * ay
    return c

def render(cam, size, shade=None, step=1):
    """the globe on a transparent layer. Returns (RGBA image, lon, lat, inside) at full size."""
    Wd, Hd = size
    ys, xs = np.mgrid[0:Hd, 0:Wd].astype(np.float32); xs += 0.5; ys += 0.5
    lon, lat, inside, z = unproj(cam, xs, ys)
    rgb = np.zeros((Hd, Wd, 3), np.float32)
    T = _tex_for(cam, lon, lat, inside)
    if T is not None:
        idx = inside
        rgb[idx] = sample(T, lon[idx], lat[idx], cam)
        if shade is not None: rgb = shade(lon, lat, rgb, inside)
        # soft round shading: light from the upper left, a gentle darker rim (only when the limb is in view)
        x = (xs - cam.cx) / cam.R; y = (ys - cam.cy) / cam.R
        lam = np.clip(0.55 + 0.45 * (-0.45 * x - 0.5 * y + 0.74 * z), 0, 1)
        k = (0.80 + 0.26 * lam)[..., None]
        rim = np.clip((0.35 - z) / 0.35, 0, 1)[..., None]
        rgb = rgb * k * (1 - 0.18 * rim) + np.array(SEA_DEEP, np.float32) * 0.0
        hl = np.exp(-(((x + 0.38) ** 2 + (y + 0.42) ** 2) / 0.05))[..., None] * 0.16
        rgb = rgb + (255 - rgb) * hl
    # anti-aliased edge
    r = np.sqrt(((xs - cam.cx) ** 2 + (ys - cam.cy) ** 2)) - cam.R
    a = np.clip(0.5 - r, 0, 1)
    out = np.dstack([np.clip(rgb, 0, 255), a[..., None] * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA"), lon, lat, inside

def outline(fr, cam, w=9):
    """plum rim around the globe (drawn only when the edge is on screen)"""
    if cam.R > 40000: return
    d = ImageDraw.Draw(fr); r = cam.R + w / 2
    d.ellipse((cam.cx - r, cam.cy - r, cam.cx + r, cam.cy + r), outline=PLUM + (255,), width=w)

def polyline(cam, pts, n=8):
    """screen polyline of a lon/lat path, split where it goes behind the globe (great-circle-ish densified)"""
    segs, cur = [], []
    for (lo0, la0), (lo1, la1) in zip(pts, pts[1:]):
        for i in range(n):
            u = i / n; lo, la = lo0 + (lo1 - lo0) * u, la0 + (la1 - la0) * u
            x, y, f = proj(cam, lo, la)
            if f: cur.append((float(x), float(y)))
            elif cur: segs.append(cur); cur = []
    x, y, f = proj(cam, *pts[-1])
    if f: cur.append((float(x), float(y)))
    if cur: segs.append(cur)
    return segs

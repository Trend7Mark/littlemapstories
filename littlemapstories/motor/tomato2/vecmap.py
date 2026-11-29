"""Vector map ground: draws the illustrated map at screen resolution every frame.

Coasts, borders and country fills come from Natural Earth 10m polygons, projected through the
tilted camera and drawn at 2x supersampling, so they stay sharp at any zoom.  Sea depth, paper
noise and the graticule are anchored to map coordinates, so nothing slides with the camera.

Use:  import vecmap as V;  V.setup(M, MB, exclude=[(lon0, lon1, lat0, lat1), ...]);  M.ground = V.ground
"""
import os, math, json, hashlib, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import shapely
from shapely.geometry import Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "ne10", "countries10.geojson")
CACHE = os.path.join(HERE, "..", "ne10", "poly10.pkl")

def merc(lat): return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(lat, -80, 80)) / 2)))
def imerc(my): return np.degrees(2 * np.arctan(np.exp(np.radians(my))) - np.pi / 2)

STORY = {"Mexico": (226, 196, 120), "United Kingdom": (196, 214, 150), "Italy": (232, 190, 128), "Spain": (230, 200, 130),
         "United States of America": (206, 208, 150)}
PAL = [(214, 202, 150), (200, 204, 146), (222, 196, 146), (196, 196, 140), (216, 206, 160)]
DEEP = np.array([62, 138, 176], np.float32); SHAL = np.array([120, 192, 204], np.float32); FOAM = np.array([214, 236, 228], np.float32)
INKC = np.array([74, 54, 44], np.float32); BORC = np.array([150, 120, 92], np.float32); GREEN = np.array([150, 178, 112], np.float32)
NAME_FIX = {"Russian Federation": "Russia", "United States": "United States of America"}

def _load():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, "rb"))
    d = json.load(open(SRC)); parts = []
    for f in d["features"]:
        name = NAME_FIX.get(f["properties"]["ADMIN"], f["properties"]["ADMIN"]); g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for p in polys:
            rings = []
            for r in p:
                a = np.array(r, np.float64)[:, :2]; a = a[a[:, 1] > -75]
                if len(a) < 3: continue
                rings.append(np.column_stack([a[:, 0], merc(a[:, 1])]))
            if not rings: continue
            for sh in (0, -360, 360):
                lo, hi = rings[0][:, 0].min() + sh, rings[0][:, 0].max() + sh
                if hi < -280 or lo > 280: continue
                if sh and -180 <= lo and hi <= 180: continue
                rr = [r + [sh, 0] for r in rings]
                try: P = Polygon(rr[0], rr[1:]).buffer(0)
                except Exception: continue
                if P.is_empty: continue
                parts.append((name, P))
    pickle.dump(parts, open(CACHE, "wb")); return parts

PARTS = None; LODS = None; TREE = None; NEAR = None; M = MB = None; NOISE = None
TOL = [0.0, 0.004, 0.015, 0.05, 0.15]   # degrees

def setup(Mmod, MBmod, exclude=()):
    """exclude: boxes (lon0, lon1, lat0, lat1); parts fully inside are dropped (e.g. islands drawn by hand)."""
    global PARTS, LODS, TREE, NEAR, M, MB, NOISE
    M, MB = Mmod, MBmod
    parts = _load()
    ex = [(a, b, merc(c), merc(d)) for a, b, c, d in exclude]
    def keep(P):
        x0, y0, x1, y1 = P.bounds
        return not any(a <= x0 and x1 <= b and c <= y0 and y1 <= d for a, b, c, d in ex)
    PARTS = [(n, P) for n, P in parts if keep(P)]
    LODS = [[P if t == 0 else P.simplify(t, preserve_topology=True) for n, P in PARTS] for t in TOL]
    TREE = shapely.STRtree([P for n, P in PARTS])
    # low-frequency "near land" field in map space (only drives the sea colour, so a raster is fine)
    RK = 10.0; L0, L1, Y0, Y1 = -280.0, 280.0, -140.0, 140.0
    w, h = int((L1 - L0) * RK), int((Y1 - Y0) * RK)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for P in LODS[3]:
        for g in getattr(P, "geoms", [P]):
            d.polygon([((x - L0) * RK, (Y1 - y) * RK) for x, y in g.exterior.coords], fill=255)
    near = np.asarray(im.filter(ImageFilter.GaussianBlur(70 / 48 * RK))).astype(np.float32) / 255
    near2 = np.asarray(im.filter(ImageFilter.GaussianBlur(16 / 48 * RK))).astype(np.float32) / 255
    NEAR = (near, near2, RK, L0, Y1)
    rng = np.random.default_rng(7); n = rng.random((24, 24)).astype(np.float32)
    big = np.asarray(Image.fromarray((np.tile(n, (3, 3)) * 255).astype(np.uint8)).resize((768, 768), Image.BICUBIC)).astype(np.float32) / 255
    NOISE = big[256:512, 256:512]
    # same format as render_coffee.POLY, for overlays that fill countries
    poly = {}
    for nme, P in PARTS:
        for g in getattr(P, "geoms", [P]):
            o = np.array(g.exterior.coords); poly.setdefault(nme, []).append((o, [np.array(i.coords) for i in g.interiors], o[:, 0].min(), o[:, 0].max(), o[:, 1].min(), o[:, 1].max()))
    return poly

def _tint(name):
    if name in STORY: return STORY[name]
    return PAL[int(hashlib.md5(name.encode()).hexdigest()[:6], 16) % len(PAL)]

RAWFILL = False
GRAT = 0.18; BORDER = 0.45
def chaikin(P, closed=True):
    """Round off long straight segments (data vertices are far apart in close-ups)."""
    for _ in range(4):
        if len(P) < 3: break
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        if np.median(seg) < 5: break
        Q = np.roll(P, -1, 0)
        R = np.empty((len(P) * 2, 2)); R[0::2] = 0.75 * P + 0.25 * Q; R[1::2] = 0.25 * P + 0.75 * Q; P = R
    return P

def _homog(cam):
    """screen (x, y) -> (lon, mercY)."""
    W, H = M.W, M.H; cs = [(0, 0), (W, 0), (W, H), (0, H)]
    src = []
    for x, y in cs:
        u, v = cam.unproj(x, y); src.append((u / MB.K + MB.LON0, MB.MTOP - v / MB.K))
    return M.persp_coeffs(src, cs), src

def _grid(co, w, h, step):
    a, b, c, d, e, f, g, hh = co
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); xs = xs * step + step / 2; ys = ys * step + step / 2
    den = g * xs + hh * ys + 1
    return (a * xs + b * ys + c) / den, (d * xs + e * ys + f) / den

def ground(cam):
    W, H = M.W, M.H; S = 2
    co, src = _homog(cam)
    lons = [p[0] for p in src]; mys = [p[1] for p in src]
    mx = (max(lons) - min(lons)) * 0.5; my_ = (max(mys) - min(mys)) * 0.5
    view = box(min(lons) - mx, min(mys) - my_, max(lons) + mx, max(mys) + my_)
    px_deg = MB.K * cam.s                         # screen px per degree at the focus
    tol = 0.6 / px_deg; li = max(i for i, t in enumerate(TOL) if t <= tol)
    def proj(xy):
        u = (xy[:, 0] - MB.LON0) * MB.K; v = (MB.MTOP - xy[:, 1]) * MB.K
        return cam.projn(np.column_stack([u, v])) * S
    mask = Image.new("L", (W * S, H * S), 0); dm = ImageDraw.Draw(mask)
    tint = Image.new("RGB", (W * S, H * S), (0, 0, 0)); dt = ImageDraw.Draw(tint)
    bord = Image.new("L", (W * S, H * S), 0); db = ImageDraw.Draw(bord)
    for i in TREE.query(view):
        name = PARTS[i][0]; P = LODS[li][i].intersection(view)
        if P.is_empty: continue
        col = _tint(name)
        for g in getattr(P, "geoms", [P]):
            if g.geom_type != "Polygon": continue
            raw = proj(np.array(g.exterior.coords)[:-1])
            ext = [tuple(p) for p in chaikin(raw)]
            if len(ext) < 3: continue
            if RAWFILL and len(raw) > 2:   # unrounded fill underneath: closes the gaps rounding leaves at border tripoints
                rr = [tuple(p) for p in raw]; dm.polygon(rr, fill=255); dt.polygon(rr, fill=col)
            dm.polygon(ext, fill=255); dt.polygon(ext, fill=col)
            for r in g.interiors:
                q = [tuple(p) for p in chaikin(proj(np.array(r.coords)[:-1]))]; dm.polygon(q, fill=0)
            db.line(ext + [ext[0]], fill=255, width=3)
    L = np.asarray(mask.reduce(S)).astype(np.float32) / 255
    T = np.asarray(tint.reduce(S)).astype(np.float32)
    Lsafe = np.maximum(L, 1e-3)[..., None]; T = np.where(L[..., None] > 0.02, T / Lsafe, 0)   # un-premultiply the AA edge
    B = np.asarray(bord.reduce(S)).astype(np.float32) / 255
    # map-anchored fields at half resolution
    hs = 2; gw, gh = W // hs, H // hs
    LON, MY = _grid(co, gw, gh, hs)
    near, near2, RK, L0, Y1 = NEAR
    rr = (Y1 - MY) * RK; cc = (LON - L0) * RK
    N1 = ndimage.map_coordinates(near, [rr, cc], order=1, mode="nearest")
    N2 = ndimage.map_coordinates(near2, [rr, cc], order=1, mode="nearest")
    # paper noise: octaves in map units, weighted by their size on screen so the grain stays constant while zooming
    U = LON * MB.K; V = MY * MB.K; noise = np.zeros_like(U); wsum = 0.0
    for k in range(-10, 14):
        Lk = 2.0 ** k; ls = Lk * cam.s
        if ls < 6 or ls > 2000: continue
        x = math.log2(ls / 6) / math.log2(2000 / 6); wgt = 0.15 + 0.25 * x
        wgt *= min(1, (ls - 6) / 6) * min(1, (2000 - ls) / 600)
        o = (k * 37.3) % 256
        noise += wgt * ndimage.map_coordinates(NOISE, [(V / Lk * 32 + o) % 256, (U / Lk * 32 + o * 1.7) % 256], order=1, mode="grid-wrap"); wsum += wgt
    noise = noise / max(wsum, 1e-6)
    lat = imerc(MY); green = (np.clip((lat - 28) / 18, 0, 1) * 0.35).astype(np.float32)
    def up(a): return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((W, H), Image.BILINEAR))
    N1, N2, noise, green = up(N1), up(N2), up(noise), up(green)
    shallow = np.clip(N1 * 2.2, 0, 1)[..., None]
    sea = (DEEP * (1 - shallow) + SHAL * shallow) * (0.93 + 0.12 * noise[..., None])
    rim = (np.clip(N2 * 3.0, 0, 1) * (1 - L))[..., None]
    sea = sea * (1 - 0.5 * rim) + FOAM * 0.5 * rim
    land = (T * (1 - green[..., None]) + GREEN * green[..., None]) * (0.86 + 0.24 * noise[..., None])
    img = sea * (1 - L[..., None]) + land * L[..., None]
    # graticule every 15 degrees, on the sea only
    gr = Image.new("L", (W * S, H * S), 0); dg = ImageDraw.Draw(gr)
    lo0, lo1, y0, y1 = min(lons), max(lons), min(mys), max(mys)
    for lon in range(int(lo0 // 15 * 15), int(lo1) + 15, 15):
        P = proj(np.column_stack([np.full(60, lon), np.linspace(y0, y1, 60)])); dg.line([tuple(p) for p in P], fill=255, width=4)
    for la in range(-75, 90, 15):
        y = float(merc(la))
        if y0 <= y <= y1:
            P = proj(np.column_stack([np.linspace(lo0, lo1, 60), np.full(60, y)])); dg.line([tuple(p) for p in P], fill=255, width=4)
    G = (np.asarray(gr.reduce(S)).astype(np.float32) / 255 * (1 - L) * GRAT)[..., None]
    img = img * (1 - G) + 255 * G
    # borders (light) and coast ink (dark) at screen resolution
    Bn = (B * BORDER)[..., None]; img = img * (1 - Bn) + BORC * Bn
    ink = np.clip(ndimage.maximum_filter(L, 4) - ndimage.minimum_filter(L, 2), 0, 1)[..., None]
    img = img * (1 - ink) + INKC * ink
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    bl = im.filter(ImageFilter.GaussianBlur(5)); im = Image.composite(bl, im, M.TOPMASK)
    return Image.composite(M.HAZE, im, M.HAZEMASK)

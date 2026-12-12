"""Vector map ground: draws the map at screen resolution every frame from Natural Earth 10m polygons.

Coasts and country fills are projected through the tilted camera and drawn at 2x supersampling, so they
stay sharp at any zoom. Sea depth and paper noise are anchored to map coordinates, so nothing slides
with the camera. Defaults are the house style (soft, flat, one land colour, no graticule or borders).
"""
import os, math, json, hashlib, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import shapely, shapely.ops
from shapely.geometry import Polygon, box

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("LMS_DATA", os.path.join(ROOT, "data"))
SRC = os.path.join(DATA, "countries10.geojson")
CACHE = os.path.join(DATA, "poly10.pkl")

def merc(lat): return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(lat, -85, 85)) / 2)))
def imerc(my): return np.degrees(2 * np.arctan(np.exp(np.radians(my))) - np.pi / 2)

# ---- style (house defaults; a story may change them before rendering)
LANDC = (226, 212, 178)
STORY = {}                 # country name -> own ground colour (normally empty: owners are shown with overlays)
PAL = [LANDC]              # ground colours for all other countries
DEEP = np.array([92, 138, 150], np.float32); SHAL = np.array([108, 156, 166], np.float32); FOAM = np.array([150, 196, 206], np.float32)
INKC = np.array([78, 128, 150], np.float32); BORC = np.array([150, 120, 92], np.float32); GREEN = np.array(LANDC, np.float32)
RAWFILL = True             # unrounded fill underneath the rounded one: closes the gaps rounding leaves at tripoints
GRAT = 0.0; BORDER = 0.0   # graticule / internal border strength
GRATC = 255.0              # graticule colour (grey level or RGB array)
INKW = (4, 2)              # coastline ink: max / min filter sizes (bigger = thicker line)
TEX_LAND, TEX_SEA = 0.24, 0.12   # paper texture strength on land / sea
MIN_PX = 0.0               # parts smaller than this many square pixels on screen are not drawn (no specks of tiny islands)
NAME_FIX = {"Russian Federation": "Russia", "United States": "United States of America"}

def _load():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, "rb"))
    if not os.path.exists(SRC): raise SystemExit(f"Natural Earth data missing: {SRC}\nRun:  bash setup.sh")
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

def countries(names):
    """{name: shapely geometry in lon/lat} straight from the geojson (for fills, centroids, clipping)."""
    from shapely.geometry import shape
    d = json.load(open(SRC)); want = set(names)
    return {f["properties"]["ADMIN"]: shape(f["geometry"]) for f in d["features"] if f["properties"]["ADMIN"] in want}

PARTS = None; LODS = None; TREE = None; NEAR = None; C = None; NOISE = None
TOL = [0.0, 0.004, 0.015, 0.05, 0.15]   # degrees

def to_merc(g):
    """shapely geometry lon/lat -> lon/mercY (the space PARTS live in)"""
    return shapely.ops.transform(lambda x, y, z=None: (x, merc(np.asarray(y))), g)

def setup(core, exclude=(), fill_holes=(), patches=()):
    """exclude: boxes (lon0, lon1, lat0, lat1) whose parts are dropped; fill_holes: countries drawn without interior holes;
    patches: (lon0, lon1, lat0, lat1, land_geometry_lonlat, name): inside the box, Natural Earth land is replaced by this
    (more detailed) land, e.g. OSM coastline for a city close-up where 1:10m is too coarse."""
    global PARTS, LODS, TREE, NEAR, C, NOISE
    C = core
    parts = [(n, Polygon(P.exterior) if n in fill_holes and P.geom_type == "Polygon" else P) for n, P in _load()]
    for lo0, lo1, la0, la1, geom, pname in patches:
        bx = box(lo0, float(merc(la0)), lo1, float(merc(la1)))
        parts = [(n, P.difference(bx)) if P.intersects(bx) else (n, P) for n, P in parts]
        parts = [(n, P) for n, P in parts if not P.is_empty]
        parts.append((pname, to_merc(geom).intersection(bx).buffer(0)))
    ex = [(a, b, merc(c), merc(d)) for a, b, c, d in exclude]
    def keep(P):
        x0, y0, x1, y1 = P.bounds
        return not any(a <= x0 and x1 <= b and c <= y0 and y1 <= d for a, b, c, d in ex)
    PARTS = [(n, P) for n, P in parts if keep(P)]
    LODS = [[P if t == 0 else P.simplify(t, preserve_topology=True) for n, P in PARTS] for t in TOL]
    TREE = shapely.STRtree([P for n, P in PARTS])
    RK = 10.0; L0, L1, Y0, Y1 = -280.0, 280.0, -180.0, 180.0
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

def _tint(name):
    if name in STORY: return STORY[name]
    return PAL[int(hashlib.md5(name.encode()).hexdigest()[:6], 16) % len(PAL)]

def chaikin(P):
    """Round off long straight segments (data vertices are far apart in close-ups)."""
    for _ in range(4):
        if len(P) < 3: break
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        if np.median(seg) < 5: break
        Q = np.roll(P, -1, 0)
        R = np.empty((len(P) * 2, 2)); R[0::2] = 0.75 * P + 0.25 * Q; R[1::2] = 0.25 * P + 0.75 * Q; P = R
    return P

def _homog(cam):
    W, H = C.W, C.H; cs = [(0, 0), (W, 0), (W, H), (0, H)]
    src = []
    for x, y in cs:
        u, v = cam.unproj(x, y); src.append((u / C.MAP["K"] + C.MAP["LON0"], C.MAP["MTOP"] - v / C.MAP["K"]))
    return C.persp_coeffs(src, cs), src

def _grid(co, w, h, step):
    a, b, c, d, e, f, g, hh = co
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); xs = xs * step + step / 2; ys = ys * step + step / 2
    den = g * xs + hh * ys + 1
    return (a * xs + b * ys + c) / den, (d * xs + e * ys + f) / den

def ground(cam):
    W, H = C.W, C.H; S = 2; K, LON0, MTOP = C.MAP["K"], C.MAP["LON0"], C.MAP["MTOP"]
    co, src = _homog(cam)
    lons = [p[0] for p in src]; mys = [p[1] for p in src]
    mx = (max(lons) - min(lons)) * 0.5; my_ = (max(mys) - min(mys)) * 0.5
    view = box(min(lons) - mx, min(mys) - my_, max(lons) + mx, max(mys) + my_)
    px_deg = K * cam.s
    tol = 0.6 / px_deg; li = max(i for i, t in enumerate(TOL) if t <= tol)
    def proj(xy):
        u = (xy[:, 0] - LON0) * K; v = (MTOP - xy[:, 1]) * K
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
            if MIN_PX > 0:
                xs_, ys_ = raw[:, 0] / S, raw[:, 1] / S
                if 0.5 * abs(np.dot(xs_, np.roll(ys_, 1)) - np.dot(ys_, np.roll(xs_, 1))) < MIN_PX: continue
            if RAWFILL and len(raw) > 2:
                rr = [tuple(p) for p in raw]; dm.polygon(rr, fill=255); dt.polygon(rr, fill=col)
            dm.polygon(ext, fill=255); dt.polygon(ext, fill=col)
            for r in g.interiors:
                q = [tuple(p) for p in chaikin(proj(np.array(r.coords)[:-1]))]; dm.polygon(q, fill=0)
            db.line(ext + [ext[0]], fill=255, width=3)
    L = np.asarray(mask.reduce(S)).astype(np.float32) / 255
    T = np.asarray(tint.reduce(S)).astype(np.float32)
    Lsafe = np.maximum(L, 1e-3)[..., None]; T = np.where(L[..., None] > 0.02, T / Lsafe, 0)
    B = np.asarray(bord.reduce(S)).astype(np.float32) / 255
    hs = 2; gw, gh = W // hs, H // hs
    LON, MY = _grid(co, gw, gh, hs)
    near, near2, RK, L0, Y1 = NEAR
    rr = (Y1 - MY) * RK; cc = (LON - L0) * RK
    N1 = ndimage.map_coordinates(near, [rr, cc], order=1, mode="nearest")
    N2 = ndimage.map_coordinates(near2, [rr, cc], order=1, mode="nearest")
    U = LON * K; V = MY * K; noise = np.zeros_like(U); wsum = 0.0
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
    sea = (DEEP * (1 - shallow) + SHAL * shallow) * (1 - TEX_SEA * 0.58 + TEX_SEA * noise[..., None])
    rim = (np.clip(N2 * 3.0, 0, 1) * (1 - L))[..., None]
    sea = sea * (1 - 0.5 * rim) + FOAM * 0.5 * rim
    land = (T * (1 - green[..., None]) + GREEN * green[..., None]) * (1 - TEX_LAND * 0.58 + TEX_LAND * noise[..., None])
    img = sea * (1 - L[..., None]) + land * L[..., None]
    if GRAT > 0:
        gr = Image.new("L", (W * S, H * S), 0); dg = ImageDraw.Draw(gr)
        lo0, lo1, y0, y1 = min(lons), max(lons), min(mys), max(mys)
        for lon in range(int(lo0 // 15 * 15), int(lo1) + 15, 15):
            P = proj(np.column_stack([np.full(60, lon), np.linspace(y0, y1, 60)])); dg.line([tuple(p) for p in P], fill=255, width=4)
        for la in range(-75, 90, 15):
            y = float(merc(la))
            if y0 <= y <= y1:
                P = proj(np.column_stack([np.linspace(lo0, lo1, 60), np.full(60, y)])); dg.line([tuple(p) for p in P], fill=255, width=4)
        G = (np.asarray(gr.reduce(S)).astype(np.float32) / 255 * (1 - L) * GRAT)[..., None]
        img = img * (1 - G) + GRATC * G
    Bn = (B * BORDER)[..., None]; img = img * (1 - Bn) + BORC * Bn
    ink = np.clip(ndimage.maximum_filter(L, INKW[0]) - ndimage.minimum_filter(L, INKW[1]), 0, 1)[..., None]
    img = img * (1 - ink) + INKC * ink
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

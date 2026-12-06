"""N1 "Why Planes Don't Fly Straight": New York - Tokyo, the straight Mercator line vs the great circle over Alaska.
Python living look (the channel standard). Facts and sources: metin.txt.

The map runs across the date line: longitudes west of -180 are used for Asia (Tokyo = 139.78 - 360 = -220.22),
which vecmap already draws (it keeps copies of every country shifted by 360).

python story.py              -> out/ucak_rotasi.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math, json, functools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, poly_fill, path_line

C.setup_map(-250.0, 70.0, 84.0, -45.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ geography
NY = (-73.78, 40.64); TK = (139.78 - 360, 35.55)
def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat); return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
def unvec(v): return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(max(-1, min(1, v[2]))))
def slerp(a, b, n):
    A, B = vec(*a), vec(*b); om = math.acos(A @ B)
    return [unvec((math.sin((1 - u) * om) * A + math.sin(u * om) * B) / math.sin(om)) for u in np.linspace(0, 1, n)]
def unwrap(P):
    return [((lo - 360) if lo > -40 else lo, la) for lo, la in P]
GC = unwrap(slerp(NY, TK, 120))                                     # the great circle, peak ~69.8N over northern Alaska
def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
def imerc(y): return math.degrees(2 * math.atan(math.exp(math.radians(y))) - math.pi / 2)
RH = [(NY[0] + (TK[0] - NY[0]) * u, imerc(merc(NY[1]) + (merc(TK[1]) - merc(NY[1])) * u)) for u in np.linspace(0, 1, 120)]   # straight on Mercator
ARC = [(lo, 66.56) for lo in np.linspace(-235, -60, 80)]           # the Arctic Circle
# wind-bent real route: the great circle pushed a little south in the middle (jet stream, weather)
WIGGLE = [(lo, la - 3.2 * math.sin(math.pi * i / (len(GC) - 1)) * (0.6 + 0.4 * math.sin(i / 9))) for i, (lo, la) in enumerate(GC)]

G = C.V.countries(["United States of America", "Canada", "Greenland", "Japan"])
def parts(g): return list(getattr(g, "geoms", [g]))
from shapely.geometry import MultiPolygon
from shapely import affinity
ALASKA = MultiPolygon([p for p in parts(G["United States of America"]) if p.centroid.x < -129 and p.centroid.y > 50])
CANADA = G["Canada"]; GREEN = G["Greenland"]
JAPAN = affinity.translate(G["Japan"], -360, 0)
GR_MAIN = max(parts(GREEN), key=lambda p: p.area); GR_RING = np.array(GR_MAIN.simplify(0.15).exterior.coords)
AFRICA_C = (20.0, 4.0)
def rotate_to(P, a, b, u):
    """move lon/lat points on the sphere along the great circle that takes point a to point b (fraction u):
    the shape keeps its real size, so on Mercator it shrinks as it comes south"""
    A, B = vec(*a), vec(*b); ax = np.cross(A, B); ax /= np.linalg.norm(ax); th = math.acos(A @ B) * u
    out = []
    for lo, la in P:
        v = vec(lo, la); v = v * math.cos(th) + np.cross(ax, v) * math.sin(th) + ax * (ax @ v) * (1 - math.cos(th)); out.append(unvec(v))
    return out
GR_C = (-41.0, 74.0)

# ------------------------------------------------------------------ the globe (orthographic, drawn over a dimmed map)
@functools.lru_cache(None)
def land_rings():
    d = json.load(open(os.path.join(C.ROOT, "data", "countries10.geojson"))); out = {}
    for f in d["features"]:
        g = shape(f["geometry"]).simplify(0.35)
        R = [np.radians(np.array(p.exterior.coords)) for p in parts(g) if p.area > 0.4]
        if R: out[f["properties"]["ADMIN"]] = R
    return out
SEA, LAND = (98, 150, 170), (226, 212, 178)
def ortho(lon, lat, lo0, la0):
    lon, lat = np.radians(np.asarray(lon)), np.radians(np.asarray(lat)); l0, p0 = math.radians(lo0), math.radians(la0)
    x = np.cos(lat) * np.sin(lon - l0); y = math.cos(p0) * np.sin(lat) - math.sin(p0) * np.cos(lat) * np.cos(lon - l0)
    c = math.sin(p0) * np.sin(lat) + math.cos(p0) * np.cos(lat) * np.cos(lon - l0)
    return x, y, c
def globe(fr, cx, cy, R, lo0, la0, k=1.0, sy=1.0, string=0.0, ring=0.0, hi=None):
    """draws the globe; returns the screen projector. k = pop scale, sy = vertical squash (flattening),
    string = how much of the NY-Tokyo string is pulled, ring = the full great circle (dashed), hi = {country: colour}"""
    R = R * k; Sx = 2; n = int(2 * R + 40) * Sx
    if R < 6: return None
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = n / 2
    def P(lon, lat):
        x, y, c = ortho(lon, lat, lo0, la0); r = np.hypot(x, y) + 1e-9
        x = np.where(c < 0, x / r, x); y = np.where(c < 0, y / r, y)        # behind the globe: pushed to the rim
        return np.column_stack([o + x * R * Sx, o - y * R * Sx]), c
    d.ellipse((o - R * Sx, o - R * Sx, o + R * Sx, o + R * Sx), fill=SEA + (255,))
    for lat in range(-60, 90, 30):                                      # faint graticule
        Q, c = P(np.linspace(-180, 180, 180), np.full(180, lat)); seg = []
        for q, cc in zip(Q, c):
            if cc > 0: seg.append(tuple(q))
            elif len(seg) > 1: d.line(seg, fill=(150, 190, 205, 255), width=2 * Sx); seg = []
            else: seg = []
        if len(seg) > 1: d.line(seg, fill=(150, 190, 205, 255), width=2 * Sx)
    for lon in range(-180, 180, 30):
        Q, c = P(np.full(90, lon), np.linspace(-89, 89, 90)); seg = []
        for q, cc in zip(Q, c):
            if cc > 0: seg.append(tuple(q))
            elif len(seg) > 1: d.line(seg, fill=(150, 190, 205, 255), width=2 * Sx); seg = []
            else: seg = []
        if len(seg) > 1: d.line(seg, fill=(150, 190, 205, 255), width=2 * Sx)
    hi = hi or {}
    for name, RR in land_rings().items():
        col = hi.get(name, LAND)
        for r in RR:
            lon, lat = np.degrees(r[:, 0]), np.degrees(r[:, 1]); Q, c = P(lon, lat)
            if (c > 0).sum() < 2: continue
            d.polygon([tuple(q) for q in Q], fill=col + (255,), outline=(78, 128, 150, 255))
    # shading: darker to the rim, a soft highlight top-left
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); rr = np.hypot(xx - o, yy - o) / (R * Sx)
    a = np.asarray(im).astype(np.float32)
    sh = 1 - 0.28 * np.clip((rr - 0.55) / 0.45, 0, 1) ** 1.6
    hl = 0.16 * np.exp(-(((xx - o + 0.4 * R * Sx) ** 2 + (yy - o + 0.45 * R * Sx) ** 2) / (2 * (0.28 * R * Sx) ** 2)))
    a[..., :3] = np.clip(a[..., :3] * sh[..., None] + 255 * hl[..., None], 0, 255)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    if ring > 0:                                                        # the whole great circle through NY and Tokyo
        A, B = vec(*NY), vec(*(TK[0] + 360, TK[1])); nrm = np.cross(A, B); nrm /= np.linalg.norm(nrm); e1 = A; e2 = np.cross(nrm, A)
        pts = [unvec(e1 * math.cos(s) + e2 * math.sin(s)) for s in np.linspace(0, 2 * math.pi * ring, int(240 * ring) + 2)]
        Q, c = P([p[0] for p in pts], [p[1] for p in pts])
        for i in range(0, len(Q) - 3, 4):
            if c[i] > 0 and c[i + 2] > 0: d.line([tuple(Q[i]), tuple(Q[i + 1]), tuple(Q[i + 2])], fill=(255, 214, 72, 255), width=6 * Sx)
    if string > 0:
        pts = slerp(NY, (TK[0] + 360, TK[1]), 100)[:max(2, int(100 * string))]
        Q, c = P([p[0] for p in pts], [p[1] for p in pts]); Q = [tuple(q) for q in Q]
        d.line(Q, fill=(255, 250, 236, 255), width=14 * Sx, joint="curve"); d.line(Q, fill=(214, 48, 40, 255), width=8 * Sx, joint="curve")
    d.ellipse((o - R * Sx, o - R * Sx, o + R * Sx, o + R * Sx), outline=C.INK + (255,), width=6 * Sx)
    im = im.resize((n // Sx, max(2, int(n / Sx * sy))), Image.LANCZOS)
    sha = Image.new("RGBA", (int(R * 2.2), int(R * 0.5)), (0, 0, 0, 0)); ImageDraw.Draw(sha).ellipse((0, 0, sha.width, sha.height), fill=(30, 26, 48, 90))
    C.paste(fr, sha.filter(ImageFilter.GaussianBlur(14)), cx - sha.width / 2, cy + R * sy + 10 - sha.height / 2)
    C.paste(fr, im, cx - im.width / 2, cy - im.height / 2)
    C.reg("globe", (cx - R * 0.8, cy - R * sy * 0.8, cx + R * 0.8, cy + R * sy * 0.8), "globe")
    def proj(lon, lat):
        x, y, c = ortho(lon, lat, lo0, la0); return cx + float(x) * R, cy - float(y) * R * sy
    return proj

# ------------------------------------------------------------------ camera
K = C.K
ROUTE = (-147.0, 34.5, 172.0)
ROUTE2 = (-147.0, 35.5, 160.0)
WORLD = (-12.0, 40.0, 140.0)                 # Greenland and Africa, top to bottom
def hop(w, n, a, b, d=0.9, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.97), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (ROUTE[0], ROUTE[1], ROUTE[2] * 0.93), "lin"), K(2.4, ROUTE, "ease"),
    *hop("make", 1, ROUTE, WORLD, 1.3, 0.3, "fly"), *hop("So", 1, WORLD, ROUTE, 1.2, 0.3, "fly"),
    *hop("difference", 1, ROUTE, ROUTE2, 0.8, 0.3), *hop("So", 2, ROUTE2, ROUTE, 0.8, 0.4),
    K(TOTAL + 5, (ROUTE[0], ROUTE[1], ROUTE[2] * 1.05), "lin")]
C.LIVE["punches"] = [WT("Nope"), WT("shortcut"), WT("isn't", 2), WT("close"), WT("detour"), WT("North"), WT("bends"), WT("kilometres"), WT("stays"), WT("Your")]

# ------------------------------------------------------------------ helpers
def along(P, u):
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P[:-1], P[1:])]; d = max(0.0, min(1.0, u)) * sum(L)
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if d <= l: k = d / max(l, 1e-9); return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d -= l
    return P[-1]
@functools.lru_cache(None)
def plane_img(): return C.spr("icon_plane_top")
def plane(fr, cam, P, u, h=120, grey=False):
    """the plane on a lon/lat path at fraction u, nose along the path on screen"""
    x, y = scr(cam, *along(P, u)); x2, y2 = scr(cam, *along(P, min(1, u + 0.01))); x1, y1 = scr(cam, *along(P, max(0, u - 0.01)))
    ang = math.degrees(math.atan2(-(y2 - y1), x2 - x1))
    im = plane_img(); im = im.resize((int(h * im.width / im.height), h), Image.BICUBIC)
    if grey: im = Image.merge("RGBA", (*Image.merge("RGB", im.split()[:3]).convert("L").convert("RGB").split(), im.split()[3]))
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    C.paste(fr, im, x - im.width / 2, y - im.height / 2); C.reg("plane", (x - h * 0.4, y - h * 0.4, x + h * 0.4, y + h * 0.4), "plane")
def dim(fr, a):
    if a <= 0.01: return
    fr.alpha_composite(Image.new("RGBA", (W, H), (34, 40, 70, int(170 * a))))
def city(fr, cam, p, name, ds, dx=0, dy=-125):
    x, y = scr(cam, *p); C.dot(fr, x, y, 14)
    if ds >= 0: tag(fr, x + dx, y + dy, name, (70, 120, 205), ds, 44)

GC_COL, RH_COL = (214, 48, 40), (60, 70, 96)
def globe_state(t):
    """(on k, squash, string, ring, centre lon) of the globe for time t"""
    if WT("Earth") - 0.2 <= t < WT("make") - 0.1:                      # 'The Earth isn't flat. But maps are.'
        k = eback((t - WT("Earth") + 0.2) / 0.45); sq = 1 - 0.9 * ease((t - WT("maps") + 0.1) / 0.6)
        fade = 1 - ease((t - WT("are") - 0.2) / 0.4)
        return k * fade, sq, 0.0, 0.0, -150 + 18 * (t - WT("Earth"))
    if WT("Take") - 0.2 <= t < WT("back") + 0.2:                        # 'Take a globe ...' until the string goes back
        k = eback((t - WT("Take") + 0.2) / 0.45); sq = 1 - 0.9 * ease((t - WT("back") + 0.6) / 0.6)
        fade = 1 - ease((t - WT("back") + 0.1) / 0.3)
        s = ease((t - WT("stretch", 2) + 0.05) / (WT("goes", 3) - WT("stretch", 2)))
        ring = ease((t - WT("great") + 0.1) / 1.0)
        lo = -150 + 2.0 * math.sin((t - WT("Take")) * 0.6)
        return k * fade, sq, s, ring, lo
    return 0, 1, 0, 0, -150

# ------------------------------------------------------------------ the scene
def polar(fr, cam):
    """above ~79N the Mercator map ends (the engine clamps at 80): continue it with the map's own sea colour,
    a little darker towards the top edge (no white band, no streaks)"""
    ys = [scr(cam, lo, 78.5)[1] for lo in (cam_lon(cam) - 40, cam_lon(cam), cam_lon(cam) + 40)]; y0 = int(max(ys))
    if y0 <= 0: return
    A = np.asarray(fr).astype(np.float32); row = A[min(H - 1, y0 + 60), :, :3]
    sea = row[(row[:, 2] > row[:, 0] + 25)]
    col = np.median(sea, axis=0) if len(sea) > 20 else np.array([70, 140, 185], np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    a = np.clip((y0 + 20 - yy) / 80.0, 0, 1); a = a * a * (3 - 2 * a)
    dark = 1 - 0.18 * np.clip((y0 - yy) / max(1, y0), 0, 1)
    fillc = col[None, None, :] * dark[..., None]
    A[..., :3] = A[..., :3] * (1 - a[..., None]) + fillc * a[..., None]
    fr.paste(Image.fromarray(A.astype(np.uint8), "RGBA"))
def cam_lon(cam):
    u, v = cam.unproj(W / 2, H / 2); return u / C.MAP["K"] + C.MAP["LON0"]

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]; polar(fr, cam)
    world = WT("make") - 0.2 <= t < WT("So") + 0.6
    if world:
        # 'maps stretch the top and the bottom': parallels every 20 degrees, further apart towards the poles
        if t >= WT("stretch") - 0.2:
            k = ease((t - WT("stretch") + 0.2) / 0.8); d = ImageDraw.Draw(fr)
            for la in (-40, -20, 0, 20, 40, 60, 80):
                Q = [scr(cam, lo, la) for lo in np.linspace(-120, 100, 40)]
                d.line(Q, fill=(255, 250, 236, int(150 * k)), width=4)
        if t >= WT("Greenland") - 0.2:
            fill(fr, cam, GREEN, (90, 170, 220), 0.7 * ease((t - WT("Greenland") + 0.2) / 0.4))
        if t >= WT("Africa") - 0.2:
            fill(fr, cam, G_AFRICA(), (230, 150, 60), 0.62 * ease((t - WT("Africa") + 0.2) / 0.4))
        if t >= WT("isn't", 2) - 0.2:                                   # Greenland at its real size, moved onto Africa
            u = ease((t - WT("isn't", 2) + 0.2) / 1.3)
            P = rotate_to(GR_RING, GR_C, AFRICA_C, u); poly_fill(fr, cam, P, (90, 170, 220), 0.92)
        return fr
    # the route map
    hook_end = WT("Is") - 0.1
    if t >= WT("Alaska") - 0.2 and t < WT("Is") - 0.1:
        fill(fr, cam, ALASKA, (232, 170, 70), 0.6 * ease((t - WT("Alaska") + 0.2) / 0.4))
    if t >= WT("Arctic") - 0.3 and t < WT("Is") - 0.1:
        path_line(fr, cam, ARC, (255, 250, 236), w=5, dash=True, prog=ease((t - WT("Arctic") + 0.3) / 0.6))
    fill(fr, cam, JAPAN, (232, 120, 120), 0.5 * ease((t - WT("Tokyo") + 0.2) / 0.4))
    # the straight Mercator line
    if t >= WT("straight") - 0.2:
        u = ease((t - WT("straight") + 0.2) / 1.3)
        glow = 0.9 * ease((t - WT("straight", 2) + 0.3) / 0.4) * (1 - ease((t - WT("Take") + 0.4) / 0.4))
        path_line(fr, cam, RH, RH_COL, prog=u, w=9, dash=True, glow=glow)
    # the great circle: drawn behind the plane in the hook, then stays; bends back in at 'bends'
    gk = 0.0
    if t < hook_end: gk = ease((t - WT("but") + 0.1) / (WT("Arctic", end=True) - WT("but")))
    elif t < WT("Take") - 0.3: gk = 1.0
    elif t >= WT("and", 2) - 0.2: gk = ease((t - WT("and", 2) + 0.2) / 0.9)
    if gk > 0.01:
        gl = 0.9 * ease((t - WT("big", 2) + 0.2) / 0.4) if t >= WT("big", 2) - 0.2 else 0.0
        if WT("Winds") - 0.2 <= t:                                       # real routes: bent a little by the weather
            path_line(fr, cam, WIGGLE, (255, 250, 236), prog=ease((t - WT("Winds") + 0.2) / 1.4), w=6, dash=True)
        path_line(fr, cam, GC, GC_COL, prog=gk, w=10, glow=gl)
    if globe_state(t)[0] < 0.3:
        for p, nm, ds, dx in ((NY, "NEW YORK", t - WT("New"), -140), (TK, "TOKYO", t - WT("Tokyo"), 60)):
            city(fr, cam, p, nm, ds, dx, 75)
    return fr

@functools.lru_cache(None)
def G_AFRICA():
    from shapely.ops import unary_union
    d = json.load(open(os.path.join(C.ROOT, "data", "countries10.geojson")))
    return unary_union([shape(f["geometry"]).buffer(0) for f in d["features"] if f["properties"]["CONTINENT"] == "Africa" and shape(f["geometry"]).centroid.x > -20]).buffer(0.05).buffer(-0.05)

def characters(fr, t):
    cam = C.NOW["cam"]
    # the plane
    if t < WT("Is") - 0.1:
        u = ease((t - WT("but") + 0.1) / (WT("Arctic", end=True) - WT("but")))
        plane(fr, cam, GC, u, 120)
    elif WT("long") - 0.3 <= t < WT("Take") - 0.3:                       # the long detour: a grey plane on the straight line
        plane(fr, cam, RH, ease((t - WT("long") + 0.3) / 2.2), 105, grey=True)
    elif WT("So", 2) - 0.2 <= t:
        plane(fr, cam, GC, ease((t - WT("So", 2) + 0.2) / 2.4), 120)
    elif WT("Winds") - 0.2 <= t < WT("So", 2) - 0.2:
        plane(fr, cam, WIGGLE, ease((t - WT("Winds") + 0.2) / 3.2), 110)
    # the hook: pilot and passenger in the Pacific
    if t < WT("trick") - 0.2:
        if t < WT("Is") - 0.2:
            put(fr, "pilot_wave", [310, 1360], 0, 0, 290, -0.2, WT("Is") - 0.3)
            p = put(fr, "pass_map", [555, 1360], 0, 0, 290, WT("straight") - 0.3, WT("Is") - 0.3)
            if p and t >= WT("up") - 0.1: bubble(fr, p[0], p[1], "WHY UP THERE?", t - WT("up") + 0.1, size=40)
        else:
            p = put(fr, "pass_shock", [555, 1360], 0, 0, 290, WT("Is") - 0.1, WT("trick") - 0.3)
            if p and t < WT("Nope") - 0.1: bubble(fr, p[0], p[1], "ARE WE LOST?!", t - WT("Is"), burst=True, size=40)
            q = put(fr, "pilot_thumbs", [310, 1360], 0, 0, 290, WT("Is") - 0.1, WT("trick") - 0.3)
            if q and t >= WT("Nope") - 0.1: bubble(fr, q[0], q[1], "NOPE!", t - WT("Nope") + 0.1, size=44)
    # 'Here's the trick'
    if WT("trick") - 0.2 <= t < WT("make") - 0.3:
        put(fr, "kid_point", [300, 1370], 0, 0, 290, WT("trick") - 0.2, WT("make") - 0.4)
        put(fr, "pass_scratch", [880, 1370], 0, 0, 290, WT("flat") - 0.1, WT("make") - 0.4)
    # Greenland vs Africa
    if WT("make") <= t < WT("So") - 0.2:
        p = put(fr, "pass_map", [460, 1380], 0, 0, 280, WT("stretch") - 0.2, WT("isn't", 2) - 0.3)
        q = put(fr, "pass_shock", [460, 1380], 0, 0, 280, WT("isn't", 2) - 0.1, WT("So") - 0.3)
        if q and t >= WT("Not"): bubble(fr, q[0], q[1], "THAT SMALL?!", t - WT("Not"), burst=True, size=38)
        k = put(fr, "kid_smug", [190, 1380], 0, 0, 290, WT("Greenland") - 0.1, WT("So") - 0.3)
    # the long detour
    if WT("So") + 0.4 <= t < WT("Take") - 0.3:
        if t >= WT("straight", 2) - 0.2:                                 # a ruler laid along the 'straight' line
            u = ease((t - WT("straight", 2) + 0.2) / 0.4); x, y = scr(cam, *along(RH, 0.5))
            r = C.spr("icon_ruler").rotate(90, expand=True); h = int(110 * u)
            if h > 4:
                r = r.resize((int(h * r.width / r.height), h), Image.BICUBIC).rotate(-3, expand=True, resample=Image.BICUBIC)
                C.paste(fr, r, x - r.width / 2, y + 30); C.reg("ruler", (x - r.width / 2, y + 30, x + r.width / 2, y + 30 + r.height), "ruler")
        p = put(fr, "pass_shock", [800, 1370], 0, 0, 290, WT("detour") - 0.1, WT("Take") - 0.3)
        put(fr, "pilot_shrug", [250, 1370], 0, 0, 290, WT("So") + 0.5, WT("Take") - 0.3)
    # the globe and the string
    gk, sq, s, ring, lo = globe_state(t)
    if gk > 0.01:
        dim(fr, min(1, gk))
        hi = {}
        if t >= WT("Canada") - 0.2 and t < WT("That's", 2): hi["Canada"] = (232, 150, 150)
        if t >= WT("Alaska", 2) - 0.2 and t < WT("That's", 2): hi["United States of America"] = (232, 170, 70)
        pj = globe(fr, 540, 760, 330, lo, 52, k=gk, sy=sq, string=s, ring=ring, hi=hi)
        if pj and WT("Take") <= t < WT("back") - 0.3:
            x, y = pj(*NY); C.dot(fr, x, y, 12); x2, y2 = pj(TK[0] + 360, TK[1]); C.dot(fr, x2, y2, 12)
            if t >= WT("stretch", 2) - 0.1 and t < WT("goes", 3) + 0.3:
                pts = slerp(NY, (TK[0] + 360, TK[1]), 100); px, py = pj(*pts[min(99, int(99 * s))])
                C.sprite_at(fr, C.spr("icon_string"), px, py + 50, 100, shadow=False, label="string")
            if t >= WT("North") - 0.1 and t < WT("That's", 2):         # an arrow up to the north
                k = eback((t - WT("North") + 0.1) / 0.35); d = ImageDraw.Draw(fr); ax, ay = 540, 560
                d.line((ax, ay + 60 * k, ax, ay - 60 * k), fill=C.INK + (255,), width=22); d.line((ax, ay + 60 * k, ax, ay - 60 * k), fill=C.YEL + (255,), width=12)
                d.polygon([(ax - 34 * k, ay - 50 * k), (ax + 34 * k, ay - 50 * k), (ax, ay - 100 * k)], fill=C.YEL + (255,), outline=C.INK + (255,), width=5)
                C.reg("arrow", (ax - 36, ay - 100, ax + 36, ay + 60), "north")
            if t >= WT("Canada") - 0.1 and t < WT("That's", 2) - 0.1: x, y = pj(-100, 50); tag(fr, x, y, "CANADA", (200, 90, 90), t - WT("Canada"), 40)
            if t >= WT("Alaska", 2) - 0.1 and t < WT("That's", 2) - 0.1: x, y = pj(-158, 67); tag(fr, x - 40, y - 20, "ALASKA", (200, 140, 50), t - WT("Alaska", 2), 40)
        if WT("Take") - 0.2 <= t < WT("back"):
            p = put(fr, "kid_globe" if t < WT("stretch", 2) - 0.1 else "kid_point", [170, 1380], 0, 0, 290, WT("Take") - 0.2, WT("back") - 0.2)
            if p and WT("Where") - 0.1 <= t < WT("North") - 0.1: bubble(fr, p[0] + 40, p[1], "WHERE?", t - WT("Where") + 0.1, size=40)
            q = put(fr, "pilot_point", [880, 1380], 0, 0, 290, WT("Pilots") - 0.2, WT("back") - 0.2, flip=True)
    # 'it bends'
    if WT("Now") <= t < WT("difference") - 0.3:
        p = put(fr, "kid_string", [200, 1370], 0, 0, 290, WT("back") + 0.1, WT("difference") - 0.4)
        q = put(fr, "pass_laugh", [820, 1370], 0, 0, 290, WT("bends") - 0.2, WT("difference") - 0.4)
    # the cost
    if WT("difference") - 0.2 <= t < WT("Winds") - 0.3:
        put(fr, "icon_ruler", [190, 1360], 0, 0, 230, WT("thousand") - 0.2, WT("Winds") - 0.4, shadow=False)
        put(fr, "icon_clock", [520, 1360], 0, 0, 220, WT("hours") - 0.2, WT("Winds") - 0.4, shadow=False)
        put(fr, "icon_fuel", [830, 1360], 0, 0, 230, WT("fuel") - 0.3, WT("Winds") - 0.4, shadow=False)
    # winds and weather
    if WT("Winds") - 0.2 <= t < WT("So", 2) - 0.3:
        put(fr, "icon_wind", [300, 1330], 0, 0, 220, WT("Winds") - 0.2, WT("So", 2) - 0.4, shadow=False)
        put(fr, "pilot_point", [800, 1370], 0, 0, 290, WT("big", 2) - 0.2, WT("So", 2) - 0.4, flip=True)
    # the end
    if WT("So", 2) - 0.2 <= t:
        put(fr, "pilot_thumbs", [330, 1370], 0, 0, 290, WT("So", 2) - 0.2)
        k = put(fr, "kid_smug", [810, 1370], 0, 0, 290, WT("Your") - 0.3)
    # names on the route map
    if WT("Alaska") - 0.1 <= t < WT("Is") - 0.2:
        x, y = scr(cam, -152, 64); tag(fr, x - 40, y + 40, "ALASKA", (200, 140, 50), t - WT("Alaska"), 42)
    if WT("Arctic") - 0.1 <= t < WT("Is") - 0.2:
        x, y = scr(cam, -110, 66.56); tag(fr, x + 60, y - 50, "ARCTIC CIRCLE", (90, 140, 190), t - WT("Arctic"), 38)
    if WT("Greenland") - 0.1 <= t < WT("So") - 0.3:
        x, y = scr(cam, -41, 74); tag(fr, x, y, "GREENLAND", (60, 130, 190), t - WT("Greenland"), 42)
    if WT("Africa") - 0.1 <= t < WT("isn't", 2) + 0.8:
        x, y = scr(cam, 24, 12); tag(fr, x, y - 120, "AFRICA", (200, 110, 40), t - WT("Africa"), 42)

def frame(t):
    fr = scene(t); characters(fr, t)
    if t < WT("straight") - 0.3: sticker(fr, "NEW YORK > TOKYO", "b", t - WT("New") + 0.1, 1)
    if WT("straight") - 0.1 <= t < WT("but") - 0.1: sticker(fr, "THE STRAIGHT LINE", "note", t - WT("straight") + 0.1, 1)
    if WT("but") <= t < WT("Is") - 0.2: sticker(fr, "THE REAL ROUTE", "r", t - WT("but"), 1)
    if WT("shortcut") <= t < WT("trick") - 0.2: sticker(fr, "A SHORTCUT", "g", t - WT("shortcut"), 1)
    if WT("trick") <= t < WT("Earth") - 0.3: sticker(fr, "THE TRICK", "y", t - WT("trick"), 1)
    if WT("isn't") <= t < WT("maps") - 0.1: sticker(fr, "ROUND", "g", t - WT("isn't"), 1)
    if WT("maps") <= t < WT("make") - 0.3: sticker(fr, "MAPS: FLAT", "r", t - WT("maps"), 1)
    if WT("stretch") <= t < WT("Greenland") - 0.2:
        for yy, w_, x in ((300, "top", 540), (1250, "bottom", 760)):    # double arrows at the top and the bottom
            k = eback((t - WT(w_) + 0.1) / 0.35)
            if k > 0.05:
                d = ImageDraw.Draw(fr)
                d.line((x, yy - 60 * k, x, yy + 60 * k), fill=C.INK + (255,), width=22); d.line((x, yy - 60 * k, x, yy + 60 * k), fill=C.YEL + (255,), width=12)
                for e in (-1, 1):
                    tip = yy + e * 95 * k; d.polygon([(x - 34 * k, tip - e * 45 * k), (x + 34 * k, tip - e * 45 * k), (x, tip)], fill=C.YEL + (255,), outline=C.INK + (255,), width=5)
                C.reg("arrow", (x - 36, yy - 95, x + 36, yy + 95), "stretch")
        if t >= WT("top") - 0.1: tag(fr, 760, 300, "STRETCHED", (214, 72, 56), t - WT("top"), 40)
    if WT("isn't", 2) + 0.9 <= t < WT("So") - 0.3:
        x, y = scr(C.NOW["cam"], *AFRICA_C); tag(fr, x, y - 170, "REAL SIZE", (60, 130, 190), t - WT("isn't", 2) - 0.9, 38)
    if WT("Not") <= t < WT("So") - 0.3: stamp(fr, "NOT EVEN CLOSE", t - WT("Not"), x=330, y=740, size=56, rot=-8)
    if WT("straight", 2) - 0.1 <= t < WT("detour") - 0.1: sticker(fr, "LOOKS STRAIGHT...", "note", t - WT("straight", 2) + 0.1, 1)
    if WT("detour") <= t < WT("Take") - 0.3: sticker(fr, "A LONG DETOUR", "r", t - WT("detour"), 1)
    if WT("tight") <= t < WT("Where") - 0.1: sticker(fr, "PULL IT TIGHT", "y", t - WT("tight"), 1)
    if WT("shortest") <= t < WT("great") - 0.1: sticker(fr, "SHORTEST PATH", "g", t - WT("shortest"), 1)
    if WT("great") <= t < WT("Now") - 0.1: sticker(fr, "A GREAT CIRCLE", "y", t - WT("great"), 1)
    if WT("bends") - 0.1 <= t < WT("difference") - 0.3: sticker(fr, "IT BENDS!", "r", t - WT("bends") + 0.1, 1)
    if WT("Almost", 2) - 0.1 <= t < WT("Winds") - 0.3:
        bigtext(fr, "ALMOST", t - WT("Almost", 2) + 0.1, 99, y=260, size=80, col=C.CREAM)
        bigtext(fr, "2,000 KM", t - WT("two") + 0.1, 99, y=370, size=130, col=C.YEL)
    if WT("hours") - 0.1 <= t < WT("Winds") - 0.3: sticker(fr, "~2 HOURS", "b", t - WT("hours") + 0.1, 2.3)
    if WT("tons") - 0.1 <= t < WT("Winds") - 0.3: sticker(fr, "TONS OF FUEL", "r", t - WT("tons") + 0.1, 3.3)
    if WT("Winds") <= t < WT("big", 2) - 0.1: sticker(fr, "WIND + WEATHER", "b", t - WT("Winds"), 1)
    if WT("big", 2) - 0.1 <= t < WT("So", 2) - 0.3: sticker(fr, "THE CURVE STAYS", "g", t - WT("big", 2) + 0.1, 1)
    if WT("Your") - 0.1 <= t: stamp(fr, "YOUR MAP IS", t - WT("Your") + 0.1, x=540, y=440, size=80, rot=-8)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    s.add("whoosh", WT("but") - 0.1, 1.0, d=1.6); s.add("whoosh", WT("So", 2) - 0.2, 0.8, d=1.4)
    s.add("scratch", WT("straight") - 0.2, 0.5, d=1.3); s.add("scratch", WT("stretch", 2) - 0.1, 0.6, d=2.2)
    for at in (WT("Nope"), WT("isn't", 2), WT("detour"), WT("bends"), WT("kilometres"), WT("Your")): s.add("thud", at, 1.1)
    for at in (WT("New"), WT("Tokyo"), WT("Alaska"), WT("Arctic"), WT("shortcut"), WT("trick"), WT("Greenland"), WT("Africa"), WT("Not"),
               WT("tight"), WT("Canada"), WT("Alaska", 2), WT("shortest"), WT("hours"), WT("tons"), WT("stays")): s.add("pop", at, 0.9)
    for at in (WT("lost"), WT("maps"), WT("Where")): s.add("boing", at, 0.8)
    s.add("ding", WT("great"), 0.8); s.add("ding", WT("North"), 0.7); s.add("wind", WT("Winds") - 0.2, 0.4, d=3.2)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "ucak_rotasi")

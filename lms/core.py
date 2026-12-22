"""Little Map Stories engine: one continuous tilted map, big-head sprites standing on real places,
bubbles / stickers / stamps / big numbers for the jokes, word-pinned timing, sound and final mux.

A story module does:
    import lms.core as C
    C.setup_map(lon0, lon1, lat_top, lat_bot)          # map extent (degrees)
    S = C.Story(here)                                  # loads metin.txt, words.json, voice, sprites/
    WT = S.WT                                          # WT("word", n) -> time of the n-th occurrence
    C.KEYS = [C.K(t, (lon, lat, span), "ease"), ...]   # camera
    def frame(t): fr = C.base(t) ... ; return C.finish(fr, t)
    C.main(S, frame, audio)

Optional tools:
    counter and headline for rolling totals and two-tier titles
    swarm and march_path for moving columns and dashed arrows
    grade(im, mood) or LIVE["mood"] = lambda t: dict(snow=0.5)
    make_music(style="pad" or "none"), Sfx.add("tick" or "fire", at, d=seconds)
"""
import os, sys, math, json, re, functools, subprocess, time
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import box
from . import vecmap as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
INK = (52, 36, 30)
FD = os.path.join(ROOT, "fonts")
YEL, RED, GRN, BLU, CREAM = (255, 214, 72), (226, 46, 40), (96, 170, 90), (70, 120, 205), (255, 250, 238)

# ------------------------------------------------------------------ fonts / easing
@functools.lru_cache(None)
def nunito(sz, wt=1000):
    f = ImageFont.truetype(os.path.join(FD, "Nunito.ttf"), max(1, int(sz))); f.set_variation_by_axes([wt]); return f
@functools.lru_cache(None)
def devanagari(sz):
    """Baloo 2 (OFL), for Hindi words on screen; needs Pillow with raqm for the joined letters"""
    f = ImageFont.truetype(os.path.join(FD, "BalooDevanagari.ttf"), max(1, int(sz))); f.set_variation_by_axes([800]); return f
@functools.lru_cache(None)
def caveat(sz):
    f = ImageFont.truetype(os.path.join(FD, "Caveat.ttf"), max(1, int(sz))); f.set_variation_by_axes([700]); return f
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def eback(x): x = cl(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ------------------------------------------------------------------ map extent + projection
def mercs(lat): lat = max(-85, min(85, lat)); return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
MAP = dict(K=100.0, LON0=18.0, LON1=46.0, MTOP=mercs(36.0), MBOT=mercs(8.0))
def setup_map(lon0, lon1, lat_top, lat_bot, K=100.0, fill_holes=(), exclude=(), patches=()):
    """Map window (a little wider than everything the story shows). fill_holes: countries drawn without holes;
    patches: detailed land for a close-up (see vecmap.setup)."""
    MAP.update(K=K, LON0=lon0, LON1=lon1, MTOP=mercs(lat_top), MBOT=mercs(lat_bot))
    V.setup(sys.modules[__name__], exclude=exclude, fill_holes=fill_holes, patches=patches)
def uv(lon, lat): return ((lon - MAP["LON0"]) * MAP["K"], (MAP["MTOP"] - mercs(lat)) * MAP["K"])

TILT = math.radians(10); FOV = math.radians(50); F = (H / 2) / math.tan(FOV / 2)
class Cam:
    def __init__(s, lon, lat, span):
        s.tu, s.tv = uv(lon, lat); s.s = W / (span * MAP["K"]); D = F / s.s
        st, ct = math.sin(TILT), math.cos(TILT)
        s.C = np.array([s.tu, s.tv + D * st, D * ct]); s.f = np.array([0, -st, -ct]); s.r = np.array([1.0, 0, 0]); s.u = np.array([0, -ct, st])
    def proj(s, u, v, z=0.0):
        d = np.array([u, v, z]) - s.C; zz = d @ s.f
        return W / 2 + F * (d @ s.r) / zz, H / 2 - F * (d @ s.u) / zz, F / zz
    def projn(s, P):
        d = np.column_stack([P[:, 0] - s.C[0], P[:, 1] - s.C[1], -s.C[2] * np.ones(len(P))]); zz = d @ s.f
        return np.column_stack([W / 2 + F * (d @ s.r) / zz, H / 2 - F * (d @ s.u) / zz])
    def unproj(s, x, y):
        dr = s.f + ((x - W / 2) / F) * s.r - ((y - H / 2) / F) * s.u
        t = -s.C[2] / dr[2]; P = s.C + t * dr; return P[0], P[1]
def persp_coeffs(src, dst):
    A, B = [], []
    for (x, y), (U, Vv) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -U * x, -U * y]); B.append(U)
        A.append([0, 0, 0, x, y, 1, -Vv * x, -Vv * y]); B.append(Vv)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
def scr(cam, lon, lat): x, y, _ = cam.proj(*uv(lon, lat)); return x, y

# ------------------------------------------------------------------ camera keys: (t, lon, lat, span_degrees, mode)
KEYS = []
def K(t, v, mode): return (t, v[0], v[1] + v[2] * 0.02, v[2], mode)
def camera(t):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a[0] <= t <= b[0]: break
    else:
        a = b = KEYS[-1]
    u = (t - a[0]) / max(1e-6, b[0] - a[0]); mode = b[4]
    A = (a[1], mercs(a[2]), math.log(a[3])); B = (b[1], mercs(b[2]), math.log(b[3]))
    k = u if mode == "lin" else (u * u * u * (u * (u * 6 - 15) + 10))
    lon = A[0] + (B[0] - A[0]) * k; my = A[1] + (B[1] - A[1]) * k; ls = A[2] + (B[2] - A[2]) * k
    if mode == "fly":
        dist = math.hypot(B[0] - A[0], B[1] - A[1]); ls += math.sin(math.pi * u) * min(1.0, math.log(max(1.0, dist / 18.0)) * 0.8)
    lat = math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)
    span = math.exp(ls)
    if LIVE["on"]:   # living look: slow breathing, short zoom punches on chosen words (as the Remotion version)
        P = 2 * math.pi
        span *= 1 + 0.012 * math.sin(P * t / 5.3)
        lon += span * 0.004 * math.sin(P * t / 7.1 + 1.3); lat += span * 0.003 * math.sin(P * t / 6.3 + 0.4)
        for p in LIVE["punches"]:
            u = (t - p) / 0.45
            if 0 < u < 1: span *= 1 - 0.07 * math.sin(math.pi * min(1, u * 2.2)) * (1 - u) ** 0.5
    return Cam(lon, lat, span)
def hold(lon, lat, span):
    """fixed camera (covers, stills)"""
    KEYS[:] = [K(0, (lon, lat, span), "lin"), K(10000, (lon, lat, span), "lin")]

NOW = {"t": 0.0, "cam": None}
# living look in Python (no moving sea); a story sets LIVE["punches"] = [WT(...), ...] for its punchline words
LIVE = {"on": True, "punches": []}   # the channel standard since Pheasant Island; False = the old plain look
def grade(im, mood=None):
    """Living grade with optional saturation, brightness, RGB tint, amount and snow (0..1)."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    isW = np.clip((a[..., 2] - a[..., 0] - 0.02) / 0.08, 0, 1)[..., None]; isW = isW * isW * (3 - 2 * isW)
    g = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = g + (a - g) * 1.45; a = (a - 0.5) * 1.10 + 0.5
    a *= np.array([1.04, 1.01, 0.92], np.float32) * (1 - isW) + np.array([0.90, 1.00, 1.10], np.float32) * isW
    if mood:
        if "saturation" in mood:
            gray = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
            a = gray + (a - gray) * mood["saturation"]
        a *= mood.get("brightness", 1)
        if "tint" in mood:
            k = cl(mood.get("amount", 0.25))
            a = a * (1 - k) + np.asarray(mood["tint"], np.float32) * (k / 255)
    out = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA")
    if mood and mood.get("snow", 0) > 0:
        _snow(out, NOW["t"], cl(mood["snow"]))
    return out

def _snow(fr, t, strength):
    """Stable flake positions for random-access stills and parallel rendering."""
    layer = Image.new("RGBA", fr.size)
    draw = ImageDraw.Draw(layer)
    for i, (u, v, z) in enumerate(_rng(31).random((math.ceil(700 * strength), 3))):
        r = 1 + 3 * z
        x = (u * fr.width + 24 * t + 17 * math.sin(t + i)) % fr.width
        y = (v * fr.height + (55 + 95 * z) * t) % fr.height
        alpha = int((85 + 135 * z) * cl(700 * strength - i))
        draw.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, alpha))
    fr.alpha_composite(layer)

REG = []   # what was drawn this frame: (kind, label, (x0, y0, x1, y1)); used by the overlap audit (python story.py denetle)
def reg(kind, box, label=""):
    x0, y0, x1, y1 = box
    if x1 - x0 > 4 and y1 - y0 > 4: REG.append((kind, label, (x0, y0, x1, y1)))
def base(t):
    """map ground for time t (sets NOW; draw everything else on top)"""
    NOW["t"] = t; cam = camera(t); NOW["cam"] = cam; REG.clear()
    g = V.ground(cam)
    mood = LIVE.get("mood")
    if callable(mood): mood = mood(t)
    return grade(g, mood) if LIVE["on"] or mood else g.convert("RGBA")

# ------------------------------------------------------------------ geometry overlays
def view_box(cam):
    pts = []
    for x, y in ((0, 0), (W, 0), (W, H), (0, H), (W / 2, 0)):
        u, v = cam.unproj(x, y); lon = u / MAP["K"] + MAP["LON0"]; my = MAP["MTOP"] - v / MAP["K"]
        pts.append((lon, math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)))
    lo = [p[0] for p in pts]; la = [p[1] for p in pts]; mx = (max(lo) - min(lo)) * 0.15 + 0.2; my_ = (max(la) - min(la)) * 0.15 + 0.2
    return box(min(lo) - mx, max(-80, min(la) - my_), max(lo) + mx, min(80, max(la) + my_))
def rings(g, min_area=0.0):
    gs = g.geoms if hasattr(g, "geoms") else [g]
    return [np.array(p.exterior.coords) for p in gs if p.geom_type == "Polygon" and p.area > min_area]
@functools.lru_cache(maxsize=256)
def _simpl(gid, tol):
    return _GEOMS[gid].simplify(tol, preserve_topology=True)
_GEOMS = {}
def fill(fr, cam, G, col, a):
    """flat owner colour over a shapely geometry (lon/lat), clipped to the view.
    The geometry is simplified at a fixed, zoom-stepped tolerance BEFORE clipping, so the outline never
    changes from frame to frame (no flicker on big countries like Russia)."""
    if LIVE["on"]:   # fuller, more saturated owner colours
        a = min(0.86, a * 1.18); g = sum(col) / 3; col = tuple(int(max(0, min(255, g + (c - g) * 1.3))) for c in col)
    px_deg = cam.s * MAP["K"]; tol = 2 ** math.floor(math.log2(max(1e-4, 0.8 / px_deg)))
    _GEOMS[id(G)] = G; Gs = _simpl(id(G), tol)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for P in rings(Gs.intersection(view_box(cam))):
        Q = clip_ring(cam, P)
        if len(Q) > 2: d.polygon(Q, fill=col + (int(255 * a),))
    fr.alpha_composite(lay)
def clip_ring(cam, P, m=1200):
    """screen points of a lon/lat ring, clipped in homogeneous space to the screen grown by m px (points far off
    screen or behind the camera would otherwise project to huge or flipped coordinates)"""
    P = np.asarray(P, float); u = (P[:, 0] - MAP["LON0"]) * MAP["K"]
    my = np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(P[:, 1], -80, 80)) / 2))); v = (MAP["MTOP"] - my) * MAP["K"]
    d = np.column_stack([u - cam.C[0], v - cam.C[1], -cam.C[2] * np.ones(len(P))])
    Q = np.column_stack([F * (d @ cam.r), -F * (d @ cam.u), d @ cam.f])
    for g in (lambda q: q[:, 2] - 1e-6, lambda q: q[:, 0] + (W / 2 + m) * q[:, 2], lambda q: (W / 2 + m) * q[:, 2] - q[:, 0],
              lambda q: q[:, 1] + (H / 2 + m) * q[:, 2], lambda q: (H / 2 + m) * q[:, 2] - q[:, 1]):
        if len(Q) < 3: return []
        gv = g(Q); B = np.roll(Q, -1, 0); gb = np.roll(gv, -1); out = []
        for i in range(len(Q)):
            if gv[i] >= 0: out.append(Q[i])
            if (gv[i] >= 0) != (gb[i] >= 0): k = gv[i] / (gv[i] - gb[i]); out.append(Q[i] + (B[i] - Q[i]) * k)
        Q = np.array(out)
    if len(Q) < 3: return []
    return list(zip(W / 2 + Q[:, 0] / Q[:, 2], H / 2 + Q[:, 1] / Q[:, 2]))
def stripes(fr, cam, G, c1, c2, a):
    """disputed area: two-colour stripes"""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for P in rings(G.intersection(view_box(cam))): d.polygon([scr(cam, lo, la) for lo, la in P], fill=255)
    st = Image.new("RGBA", (W, H), c1 + (255,)); ds = ImageDraw.Draw(st)
    for x in range(-H, W, 44): ds.line((x, H, x + H, 0), fill=c2 + (255,), width=20)
    st.putalpha(m.point(lambda v: int(v * a))); fr.alpha_composite(st)
def poly_fill(fr, cam, P, col, a, hatch=False):
    """small polygon (array of lon/lat) with ink outline; hatch = the 'nobody's land' look"""
    Q = [scr(cam, lo, la) for lo, la in P]
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(Q, fill=int(255 * a))
    lay = Image.new("RGBA", (W, H), col + (0,)); lay.putalpha(m)
    if hatch:
        st = Image.new("L", (W, H), 0); d = ImageDraw.Draw(st)
        for x in range(-H, W, 34): d.line((x, H, x + H, 0), fill=255, width=10)
        hm = Image.fromarray(np.minimum(np.asarray(st), np.asarray(m)).astype(np.uint8)); lay2 = Image.new("RGBA", (W, H), (255, 250, 236, 0)); lay2.putalpha(hm.point(lambda v: int(v * 0.55)))
        fr.alpha_composite(lay); fr.alpha_composite(lay2)
    else: fr.alpha_composite(lay)
    ImageDraw.Draw(fr).line(Q + [Q[0]], fill=INK + (255,), width=5, joint="curve")
def outline(fr, cam, G, w=4):
    d = ImageDraw.Draw(fr)
    for P in rings(G): d.line([scr(cam, lo, la) for lo, la in P], fill=INK + (255,), width=w)
def path_line(fr, cam, P, col, prog=1.0, w=12, dash=False, glow=0.0):
    """a border line drawn as it is spoken (prog 0..1); glow highlights the line being discussed"""
    Q = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        n = max(2, int(math.hypot(c - a, d - b) * 12))
        for i in range(n): Q.append(scr(cam, a + (c - a) * i / n, b + (d - b) * i / n))
    Q.append(scr(cam, *P[-1])); Q = Q[:max(2, int(len(Q) * prog))]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(Q, fill=(255, 214, 90, int(220 * glow)), width=w * 4, joint="curve"); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(fr)
    if dash:
        for i in range(0, len(Q) - 2, 6): d.line(Q[i:i + 4], fill=col + (255,), width=w)
    else:
        d.line(Q, fill=(255, 250, 236, 255), width=w + 8, joint="curve"); d.line(Q, fill=col + (255,), width=w, joint="curve")
def smooth(P, n=3):
    A = np.array(P, float)
    for _ in range(n):
        Bq = [A[0]]
        for p, q in zip(A[:-1], A[1:]): Bq += [0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q]
        Bq.append(A[-1]); A = np.array(Bq)
    return A
def _route(cam, points, screen=False):
    """Cumulative lengths in Mercator degrees or screen pixels."""
    if len(points) < 2: return None
    path = smooth(points)
    if screen:
        path = np.array([scr(cam, *p) for p in path])
        coords = path
    else:
        coords = np.array([uv(*p) for p in path]) / MAP["K"]
    lengths = np.linalg.norm(np.diff(coords, axis=0), axis=1)
    keep = np.r_[True, lengths > 1e-9]
    if not keep[1:].any(): return None
    return path[keep], np.r_[0, lengths.cumsum()][keep]

def _sample(path, arc, distance):
    """Interpolate a point and return its segment index."""
    i = min(len(path) - 2, arc.searchsorted(distance, side="right") - 1)
    k = (distance - arc[i]) / (arc[i+1] - arc[i])
    return path[i] + k * (path[i+1] - path[i]), i

def march_path(fr, cam, P, col=YEL, prog=1.0, w=8, dash_phase=0, arrow=True):
    """Draw a smoothed route up to prog (0..1). Advance dash_phase in pixels."""
    route = _route(cam, P, screen=True)
    if route is None or prog <= 0 or w <= 0: return
    path, arc = route
    end = arc[-1] * cl(prog)
    draw = ImageDraw.Draw(fr)
    start = dash_phase % (5 * w) - 5 * w
    while start < end:
        stop = min(end, start + 3 * w)
        if stop > 0:
            a, i = _sample(path, arc, max(0, start))
            b, j = _sample(path, arc, stop)
            draw.line([tuple(a), *map(tuple, path[i+1:j+1]), tuple(b)], fill=col, width=w, joint="curve")
        start += 5 * w
    if arrow:
        tip, i = _sample(path, arc, end)
        axis = (path[i+1] - path[i]) / (arc[i+1] - arc[i])
        side = np.array([-axis[1], axis[0]]) * 1.7 * w
        base = tip - 3.5 * w * axis
        draw.polygon([tuple(tip), tuple(base + side), tuple(base - side)], fill=col)

def swarm(fr, cam, path_lonlat, sprite, n, ds, speed, spacing, scale, seed, thin=None):
    """March right-facing image/name copies. Speed is Mercator degrees/s, spacing in
    Mercator degrees, scale multiplies image height. thin(ds) gives fraction left."""
    if ds < 0 or n <= 0: return
    route = _route(cam, path_lonlat)
    if route is None: return
    path, arc = route
    img = spr(sprite) if isinstance(sprite, str) else sprite
    left = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    remaining = n * (cl(thin(ds)) if thin is not None else 1)
    h = img.height * scale
    for i, phase in enumerate(_rng(seed).uniform(0, math.tau, n)):
        distance = ds * speed - i * spacing
        alpha = cl(remaining - i)
        if distance < 0 or alpha <= 0: break
        if distance > arc[-1]: continue
        p, j = _sample(path, arc, distance)
        x, y = scr(cam, *p)
        facing = left if path[j+1, 0] < path[j, 0] else img
        foot = y - h * 0.05 * abs(math.sin(10 * ds + phase))
        sprite_at(fr, facing, x, foot, h, shadow=False, alpha=alpha, label="swarm")

def river(fr, cam, P, w=5, col=(88, 158, 196)):
    k = max(0.6, min(1.1, cam.s * MAP["K"] / 110)); Q = [scr(cam, lo, la) for lo, la in smooth(P)]
    d = ImageDraw.Draw(fr); d.line(Q, fill=(70, 120, 150, 255), width=int(w * k) + 4, joint="curve"); d.line(Q, fill=col + (255,), width=int(w * k), joint="curve")
def dot(fr, x, y, r=13):
    ImageDraw.Draw(fr).ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=INK + (255,), width=4)

# ------------------------------------------------------------------ sprites
SP = os.path.join(ROOT, "konular")
@functools.lru_cache(None)
def spr(name): return Image.open(os.path.join(SP, name + ".png")).convert("RGBA")
def paste(fr, im, x, y):
    x, y = int(round(x)), int(round(y)); w, h = im.size
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    fr.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))
def fade(im, a):
    if a >= 0.999: return im
    al = im.getchannel("A").point(lambda v: int(v * a)); im = im.copy(); im.putalpha(al); return im
@functools.lru_cache(maxsize=512)
def _shadow(w, hf, a):
    im = Image.new("RGBA", (w + 24, int(w * hf) + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((12, 12, w + 12, int(w * hf) + 12), fill=(36, 30, 52, a)); return im.filter(ImageFilter.GaussianBlur(5))
def sprite_at(fr, img, x, foot, h, shadow=True, alpha=1.0, label="sprite"):
    """sprite with its feet at (x, foot), h pixels tall"""
    if h < 4: return
    w = h * img.width / img.height
    reg("sprite", (x - w * 0.45, foot - h, x + w * 0.45, foot), label)
    im = img.resize((max(2, int(w)), max(2, int(h))), Image.BICUBIC)
    if alpha < 1: im = fade(im, alpha)
    if shadow:
        sh = _shadow(int(w * 0.75) // 2 * 2, 0.16, 85); paste(fr, sh, x - sh.width / 2, foot - sh.height / 2)
    paste(fr, im, x - im.width / 2, foot - im.height)
def put(fr, name, anc, dx, dy, h, t0, t1=1e9, flip=False, bob=False, shadow=True):
    """character/icon that pops in at t0 and out at t1, feet at anc: (lon, lat) tuple or [x, y] screen list.
    Returns the head-top point (x, y) for bubbles, or None while hidden."""
    t, cam = NOW["t"], NOW["cam"]
    if not (t0 - 0.05 <= t < t1 + 0.3): return None
    k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3))
    if k < 0.03: return None
    x, y = scr(cam, *anc) if isinstance(anc, tuple) else tuple(anc); x += dx; y += dy
    if bob: y -= abs(math.sin((t - t0) * 7)) * 10
    img = spr(name)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if LIVE["on"]:
        u = t - t0; sq = 0.17 * math.sin(min(1.0, max(0.0, (u - 0.25) / 0.35)) * math.pi) * (u < 0.6)
        ang = 2.2 * math.sin(u * 2.4 + len(name))
        hh = h * k * (1 - sq); ww = hh * img.width / img.height * (1 + sq * 1.4)
        if hh >= 4:
            im = img.resize((max(2, int(ww)), max(2, int(hh))), Image.BICUBIC)
            pad = Image.new("RGBA", (im.width, im.height * 2), (0, 0, 0, 0)); pad.paste(im, (0, 0))
            im = pad.rotate(ang, resample=Image.BICUBIC, expand=True, center=(im.width / 2, im.height))
            reg("sprite", (x - ww * 0.45, y - hh, x + ww * 0.45, y), name)
            if shadow:
                sh = _shadow(int(ww * 0.75) // 2 * 2, 0.16, 85); paste(fr, sh, x - sh.width / 2, y - sh.height / 2)
            paste(fr, im, x - im.width / 2, y - im.height / 2)
        return x, y - hh
    sprite_at(fr, img, x, y, h * k, shadow=shadow, label=name); return x, y - h * k

# ------------------------------------------------------------------ jokes: bubbles, tags, stickers, numbers, stamps
BUBBLE_ABOVE = True   # y is the speaker's head top: the whole bubble sits ABOVE it, never on the face
def bubble(fr, x, y, text, ds, burst=False, size=44, font=None):
    """speech bubble (or yellow burst for shouts) appearing ds seconds ago.
    (x, y) = the speaker's head top (what put() returns); the bubble is drawn entirely above that point."""
    k = eback(ds / 0.3)
    if k < 0.05: return
    f = (font or nunito)(int(size * k)); d = ImageDraw.Draw(fr); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 60), W - tw / 2 - 60)
    if BUBBLE_ABOVE:
        lift = ((tw / 2 + 44) * 0.6 if burst else size * 0.85 + 34) * k + 18
        y = max(170 + lift * 0.5, y - lift)
    if burst:
        r1, r2, n = (tw / 2 + 44) * k, (tw / 2 + 14) * k, 14
        P = [(x + (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n), y + (r1 if i % 2 == 0 else r2) * 0.6 * math.sin(math.pi * i / n)) for i in range(2 * n)]
        d.polygon(P, fill=YEL + (255,), outline=INK + (255,), width=5); reg("bubble", (x - r1, y - r1 * 0.6, x + r1, y + r1 * 0.6), text)
    else:
        bw, bh = tw / 2 + 26, size * 0.85 * k
        d.polygon([(x - 18, y + bh - 2), (x + 10, y + bh - 2), (x - 26, y + bh + 34 * k)], fill=(255, 252, 244, 255), outline=INK + (255,))
        d.rounded_rectangle((x - bw, y - bh, x + bw, y + bh), 22, fill=(255, 252, 244, 255), outline=INK + (255,), width=5)
        reg("bubble", (x - bw, y - bh, x + bw, y + bh + 30 * k), text)
    d.text((x, y + 2), text, font=f, fill=INK, anchor="mm")
def tag(fr, x, y, text, col, ds, size=48):
    """place-name label"""
    k = eback(ds / 0.3)
    if k < 0.05: return
    f = nunito(int(size * k)); d = ImageDraw.Draw(fr); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 50), W - tw / 2 - 50)
    y = min(y, CAP_Y - 100)          # never in the caption band
    d.rounded_rectangle((x - tw / 2 - 22, y - size * 0.8 * k, x + tw / 2 + 22, y + size * 0.8 * k), 16, fill=col + (255,), outline=INK + (255,), width=5)
    reg("tag", (x - tw / 2 - 22, y - size * 0.8 * k, x + tw / 2 + 22, y + size * 0.8 * k), text)
    d.text((x, y + 2), text, font=f, fill=(255, 250, 240), anchor="mm")
def sticker(fr, text, style, ds, slot):
    """top-of-screen sticker; style y/r/g/b/note; slot 1..4 stacks them"""
    if ds < 0: return
    a = eback(ds / 0.32)
    if style == "note": f = caveat(84); col = (200, 50, 40); bx = None
    else: f = nunito(82); col = {"y": YEL, "r": (226, 72, 56), "g": (120, 190, 90), "b": BLU}[style]; bx = col
    dd = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = dd.textlength(text, font=f)
    while tw > W * 0.84: f = (caveat if style == "note" else nunito)(f.size - 4); tw = dd.textlength(text, font=f)
    hh = f.size * 1.25; im = Image.new("RGBA", (int(tw + 90), int(hh + 60)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bx:
        d.rounded_rectangle((12, 12, im.width - 12, im.height - 12), 22, fill=bx + (255,), outline=INK + (255,), width=6)
        d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=(40, 28, 24) if style == "y" else (255, 250, 240), anchor="mm")
    else:
        d.text((im.width / 2, im.height / 2), text, font=f, fill=col + (255,), anchor="mm", stroke_width=8, stroke_fill=(255, 250, 240, 255))
    rot = (-4 if slot % 2 == 0 else 3)
    sc = max(0.05, a); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    paste(fr, im, W / 2 - im.width / 2, 250 + slot * 150 - im.height / 2)
    reg("sticker", (W / 2 - im.width / 2, 250 + slot * 150 - im.height / 2, W / 2 + im.width / 2, 250 + slot * 150 + im.height / 2), text)
def counter(fr, x, y, v0, v1, ds, dur, fmt="{:,}", size=112, col=YEL, prefix="", suffix=""):
    """Ease between integers, rolling changing digits vertically and holding the final value."""
    if ds < 0: return
    k = eout(ds / dur) if dur > 0 else 1
    steps = abs(v1 - v0) * k
    direction = 1 if v1 >= v0 else -1
    value = v0 + direction * int(steps)
    text = fmt.format(value)
    nxt = fmt.format(value + direction) if value != v1 else text
    # Cap the apparent roll rate so large jumps cannot alias to still digits.
    cycles = min(abs(v1 - v0), max(1, round(dur * 4)))
    roll = direction * math.sin(math.tau * cycles * k) * size * 0.09
    nxt = nxt.rjust(len(text))[-len(text):]
    font = nunito(size)
    draw = ImageDraw.Draw(fr)
    label = prefix + text + suffix
    x0 = x - font.getlength(label) / 2
    stroke = max(1, size // 18)
    for i, ch in enumerate(label):
        j = i - len(prefix)
        moving = 0 <= j < len(text) and ch.isdigit() and ch != nxt[j]
        pos = (x0 + font.getlength(label[:i]), y - roll if moving else y)
        draw.text(pos, ch, font=font, anchor="lm", fill=col, stroke_width=stroke, stroke_fill=INK)
    reg("bigtext", draw.textbbox((x, y), label, font=font, anchor="mm", stroke_width=stroke), label)

def headline(fr, kicker, main, ds, dur, y=310):
    """Pop a centered white kicker and yellow headline in and out over a soft shadow."""
    if not 0 < ds < dur: return
    k = eback(ds / min(0.32, dur / 2)) * ease((dur - ds) / min(0.24, dur / 2))
    if k < 0.03: return
    layer = Image.new("RGBA", (W, 240))
    draw = ImageDraw.Draw(layer)
    for text, size, cy, color in ((kicker, 54, 72, "white"), (main, 96, 158, YEL)):
        font = nunito(size)
        font = nunito(int(size * min(1, (W - 140) / max(1, font.getlength(text)))))
        draw.text((W / 2, cy), text, font=font, fill=color, anchor="mm")
    shadow = Image.new("RGBA", layer.size, (15, 22, 36))
    shadow.putalpha(layer.getchannel("A").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)))
    title = Image.new("RGBA", layer.size)
    title.alpha_composite(shadow, (0, 6))
    title.alpha_composite(layer)
    title = title.resize((round(W*k), round(240*k)), Image.LANCZOS)
    x0, y0 = (W-title.width)/2, y-title.height/2
    paste(fr, title, x0, y0)
    if title.getbbox():
        a, b, c, d = title.getbbox()
        reg("bigtext", (x0+a, y0+b, x0+c, y0+d), main)

OUTRO_DURATION = 3.0

@functools.lru_cache(None)
def _outro_art():
    navy = (22, 49, 76)
    badge = Image.new("RGBA", (200, 200))
    d = ImageDraw.Draw(badge)
    d.ellipse((7, 12, 193, 198), navy)
    d.ellipse((7, 4, 193, 190), (31, 167, 199), "white", 9)
    for inset in (28, 59):
        d.ellipse((16 + inset, 13, 184 - inset, 181), outline=(126, 218, 220), width=4)
    for y, half in [(55, 73), (97, 84), (139, 73)]:
        d.line((100-half, y, 100+half, y), (126, 218, 220), 4)
    for r, color in [(50, navy), (44, (255, 92, 68))]:
        d.polygon([(100-r*.8, 76+r*.6), (100, 76+r*1.75), (100+r*.8, 76+r*.6)], color)
        d.ellipse((100-r, 76-r, 100+r, 76+r), color)
    d.ellipse((80, 56, 120, 96), CREAM)

    title = Image.new("RGBA", (960, 290))
    d = ImageDraw.Draw(title)
    for y, line, size in [(75, "LITTLE MAP", 141), (207, "STORIES", 165)]:
        d.text((480, y), line, YEL, nunito(size), anchor="mm")
    shadow = Image.new("RGBA", title.size, (15, 22, 36))
    shadow.putalpha(title.getchannel("A").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)))
    shadow.alpha_composite(title, (0, -6))

    pill = Image.new("RGBA", (610, 113))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle((0, 7, 609, 112), 53, navy)
    d.rounded_rectangle((0, 0, 609, 105), 53, "white")
    d.text((305, 50), "@littlemapstories", navy, nunito(61), anchor="mm")
    call = Image.new("RGBA", (820, 90))
    ImageDraw.Draw(call).text((410, 45), "Follow for more map stories!", "white",
                              nunito(53), anchor="mm", stroke_width=5, stroke_fill=navy)
    return badge, shadow, pill, call

def outro(fr, t, t0, cast=(), short=False):
    """Draw a 3 s closing card on an RGBA map. Ease the camera span up from t0
    in KEYS, skip captions, and pass up to three sprite names or PIL images."""
    u = t - t0
    if u <= 0: return
    if short:
        fr.paste(Image.blend(fr, Image.new("RGBA", fr.size, (9, 32, 60)), .68 * ease(u / .25)))
        d = ImageDraw.Draw(fr)
        for line, y, size, color in [("Little Map Stories", 880, 102, YEL),
                                     ("@littlemapstories", 1010, 65, CREAM)]:
            pos = (W/2, y + 45*(1-eout(u/.28)))
            opts = dict(font=nunito(size), anchor="mm", stroke_width=6)
            d.text(pos, line, fill=color, stroke_fill=INK, **opts)
            reg("bigtext", d.textbbox(pos, line, **opts), line)
        return
    dim = ease(u / .65)
    muted = Image.blend(fr, fr.convert("L").convert("RGBA"), .14)
    fr.paste(Image.blend(fr, Image.blend(muted, Image.new("RGBA", fr.size, (9, 32, 60)), .32), dim))
    settle = ease((u - OUTRO_DURATION + .3) / .3)
    for i, (im, cy) in enumerate(zip(_outro_art(), (355, 615, 845, 990))):
        p = cl((u - .16*i) / .36)
        if not p: continue
        scale = .76 + .24*eback(p)
        tile = im.resize(tuple(round(v*scale) for v in im.size), Image.LANCZOS)
        x = 510 - tile.width/2
        y = cy + 65*(1-eout(p)) + 6*settle - tile.height/2
        paste(fr, fade(tile, ease(p)), x, y)
        reg("bigtext", (x, y, x+tile.width, y+tile.height), "outro " + str(i))

    actors = cast[:3]
    for i, actor in enumerate(actors):
        age = u - .64 - .17*i
        if age <= 0: continue
        im = spr(actor) if isinstance(actor, str) else actor.convert("RGBA")
        p = cl(age / .41)
        bounce = math.sin(age*9) * (1-settle)
        scale = .55 + .45*eback(p)
        squash = .035*bounce - .18*(1-eout(p))
        h = min(350, 218*im.height/im.width)
        size = (round(h*im.width/im.height*scale*(1-squash)), round(h*scale*(1+squash)))
        tile = im.resize(tuple(max(1, v) for v in size), Image.LANCZOS)
        tile = tile.rotate(4*bounce, Image.BICUBIC, expand=True)
        x = 510 + (i-(len(actors)-1)/2)*270
        foot = 1440 + 30*(1-eout(p)) - 9*bounce
        sprite_at(fr, tile, x, foot, tile.height, shadow=False, alpha=ease(p), label=str(actor))

def bigtext(fr, text, ds, dur, y=330, size=170, col=CREAM):
    """big number/word that pops for dur seconds (years, counters, x10)"""
    if ds < 0 or ds > dur: return
    k = eback(ds / 0.35) * (1 - ease((ds - dur + 0.3) / 0.3))
    if k < 0.03: return
    d = ImageDraw.Draw(fr); d.text((W / 2, y), text, font=nunito(int(size * k)), fill=col, anchor="mm", stroke_width=12, stroke_fill=INK)
    reg("bigtext", d.textbbox((W / 2, y), text, font=nunito(int(size * k)), anchor="mm", stroke_width=12), text)
def stamp(fr, text, ds, x=W / 2, y=1150, size=84, rot=-12):
    """red rubber stamp slammed down (NO OWNER, NOT RECOGNISED)"""
    if ds < 0: return
    k = 1 + 1.5 * (1 - eout(ds / 0.25)); f = nunito(int(size * k)); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=f)
    im = Image.new("RGBA", (int(tw + 80), int(size * k * 1.8)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), 18, outline=(210, 40, 40, 235), width=int(10 * k))
    d.text((im.width / 2, im.height / 2), text, font=f, fill=(210, 40, 40, 235), anchor="mm")
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC); paste(fr, im, x - im.width / 2, y - im.height / 2)
    reg("stamp", (x - im.width * 0.42, y - im.height * 0.35, x + im.width * 0.42, y + im.height * 0.35), text)
def red_x(fr, x, y, ds, s=70):
    k = eback(ds / 0.25)
    if k < 0.03: return
    d = ImageDraw.Draw(fr); s *= k
    for a_, b_ in (((x - s, y - s), (x + s, y + s)), ((x - s, y + s), (x + s, y - s))):
        d.line((a_, b_), fill=INK + (255,), width=30); d.line((a_, b_), fill=(220, 50, 40, 255), width=20)
def mini_shape(fr, P, center, cx, cy, s, col=(240, 200, 90)):
    """small copy of a lon/lat polygon at screen (cx, cy), s px per degree (for x10 comparisons)"""
    Q = (np.array(P) - np.array(center)) * np.array([1, -1]) * s
    ImageDraw.Draw(fr).polygon([(cx + p[0], cy + p[1]) for p in Q], fill=col + (255,), outline=INK + (255,))

# flags: stripes top->bottom, optional hoist triangle / centre disc; add more as stories need them
FLAGS = {
    "egypt": dict(stripes=[(206, 17, 38), (255, 255, 255), (20, 20, 20)], disc=(196, 160, 40)),
    "sudan": dict(stripes=[(206, 17, 38), (255, 255, 255), (20, 20, 20)], tri=(0, 114, 41)),
    "uk": "uk",
    "es": dict(stripes=[(198, 11, 30), (255, 196, 0), (255, 196, 0), (198, 11, 30)]),
    "fr": dict(vstripes=[(0, 35, 149), (255, 255, 255), (237, 41, 57)]),
}
FLAGS["in"] = dict(stripes=[(255, 153, 51), (255, 255, 255), (19, 136, 8)], wheel=(0, 0, 128))
FLAGS["fj"] = "fj"
def _jack(d, x, y, w, h, s):
    """Union Jack in a box; s scales the crosses (1 = a 70 x 46 flag)"""
    d.rectangle((x, y, x + w, y + h), fill=(1, 33, 105))
    for a, b in (((x, y), (x + w, y + h)), ((x, y + h), (x + w, y))): d.line((a, b), fill=(255, 255, 255), width=int(9 * s)); d.line((a, b), fill=(200, 16, 46), width=max(1, int(3 * s)))
    for q, c in ((7, (255, 255, 255)), (4, (200, 16, 46))):
        d.rectangle((x, y + h / 2 - q * s, x + w, y + h / 2 + q * s), fill=c); d.rectangle((x + w / 2 - q * s, y, x + w / 2 + q * s, y + h), fill=c)
def flag(fr, x, y, kind, s=1.0):
    """flag on a pole, pole foot at (x, y)"""
    w, h = int(70 * s), int(46 * s); im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); spec = FLAGS[kind]
    if spec == "uk":
        _jack(d, 4, 4, w, h, s)
    elif spec == "fj":   # Fiji: light blue, Union Jack canton, the shield (red chief, white field with a red cross)
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(98, 181, 229)); _jack(d, 4, 4, w // 2, h // 2, s * 0.5)
        cx, cy, a, b = 4 + w * 0.75, 4 + h * 0.5, w * 0.115, h * 0.27
        P = [(cx - a, cy - b), (cx + a, cy - b), (cx + a, cy + b * 0.25), (cx + a * 0.6, cy + b * 0.75), (cx, cy + b), (cx - a * 0.6, cy + b * 0.75), (cx - a, cy + b * 0.25)]
        d.polygon(P, fill=(255, 255, 255)); d.rectangle((cx - a, cy - b, cx + a, cy - b * 0.5), fill=(206, 17, 38))
        d.rectangle((cx - 1.4 * s, cy - b * 0.5, cx + 1.4 * s, cy + b * 0.9), fill=(206, 17, 38)); d.rectangle((cx - a, cy + b * 0.06 - 1.4 * s, cx + a, cy + b * 0.06 + 1.4 * s), fill=(206, 17, 38))
        d.line(P + [P[0]], fill=(70, 50, 40), width=max(1, int(0.8 * s)))
    elif "vstripes" in spec:
        n = len(spec["vstripes"])
        for i, c in enumerate(spec["vstripes"]): d.rectangle((4 + i * w / n, 4, 4 + (i + 1) * w / n, 4 + h), fill=c)
    else:
        n = len(spec["stripes"])
        for i, c in enumerate(spec["stripes"]): d.rectangle((4, 4 + i * h / n, 4 + w, 4 + (i + 1) * h / n), fill=c)
        if "wheel" in spec:   # India: the 24-spoke navy wheel
            cx, cy, q = 4 + w / 2, 4 + h / 2, h * 0.145
            for i in range(12): d.line((cx - q * math.cos(i * math.pi / 12), cy - q * math.sin(i * math.pi / 12), cx + q * math.cos(i * math.pi / 12), cy + q * math.sin(i * math.pi / 12)), fill=spec["wheel"], width=1)
            d.ellipse((cx - q, cy - q, cx + q, cy + q), outline=spec["wheel"], width=max(1, int(1.2 * s)))
        if "disc" in spec: d.ellipse((4 + w / 2 - 6 * s, 4 + h / 2 - 6 * s, 4 + w / 2 + 6 * s, 4 + h / 2 + 6 * s), fill=spec["disc"])
        if "tri" in spec: d.polygon([(4, 4), (4 + w * 0.42, 4 + h / 2), (4, 4 + h)], fill=spec["tri"])
        if "sun" in spec:   # Philippines: a sun in the hoist triangle, a star in each corner
            cx, cy, r = 4 + w * 0.145, 4 + h / 2, h * 0.13
            for i in range(8): d.line((cx, cy, cx + 1.75 * r * math.cos(i * math.pi / 4), cy + 1.75 * r * math.sin(i * math.pi / 4)), fill=spec["sun"], width=max(2, int(r * 0.4)))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=spec["sun"])
            for sx, sy in ((0.05, 0.14), (0.05, 0.86), (0.345, 0.5)):
                q = h * 0.045; d.ellipse((4 + w * sx - q, 4 + h * sy - q, 4 + w * sx + q, 4 + h * sy + q), fill=spec["sun"])
    d.rectangle((3, 3, 5 + w, 5 + h), outline=INK, width=3); off = 0
    if LIVE["on"]:   # the cloth waves: columns shift up and down (still at the pole), with a soft light/dark ripple
        a = np.asarray(im).copy(); pd = int(6 * s) + 2; out = np.zeros((a.shape[0] + 2 * pd, a.shape[1], 4), np.uint8); t = NOW["t"]
        for xx in range(a.shape[1]):
            u = xx / max(1, a.shape[1] - 1); ph = 6.0 * u - 7.0 * t
            dy = int(round(5.5 * s * u * math.sin(ph))) + pd; col = a[:, xx].astype(np.float32)
            col[:, :3] *= 1 + 0.10 * u * math.cos(ph); out[dy:dy + a.shape[0], xx] = np.clip(col, 0, 255).astype(np.uint8)
        im = Image.fromarray(out); off = pd
    ImageDraw.Draw(fr).line((x, y, x, y - 110 * s), fill=INK + (255,), width=int(5 * s)); paste(fr, im, x, y - 112 * s - off)
    reg("flag", (x - 4, y - 112 * s, x + w + 8, y), kind)

# ------------------------------------------------------------------ words, captions
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
WORDS = []
# Safe zones (Instagram Reels / YouTube Shorts UI): nothing important below SAFE_BOTTOM (name, description, buttons)
# or right of SAFE_RIGHT between y 950 and 1750 (like / comment / share column). Captions sit just above SAFE_BOTTOM.
SAFE_BOTTOM, SAFE_RIGHT = 1480, 930
CAP_Y = 1420
def caption(fr, t):
    """bottom caption: 3-word chunks, current word yellow"""
    chunks, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= 3 or w[2][-1] in ".,?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for i, c in enumerate(chunks):
        end = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.6
        end = min(end, c[-1][1] + 0.7)
        if c[0][0] - 0.05 <= t < end:
            d = ImageDraw.Draw(fr); fs = 74; f = nunito(fs); txt = [w[2] for w in c]
            while d.textlength(" ".join(txt), font=f) > 820 and fs > 48: fs -= 4; f = nunito(fs)
            tot = d.textlength(" ".join(txt), font=f); x = W / 2 - tot / 2
            reg("caption", (x, CAP_Y - fs * 0.6, x + tot, CAP_Y + fs * 0.6), " ".join(txt))
            for a, b, w in c:
                col = YEL if (a - 0.03 <= t < b + 0.05) else (255, 252, 244)
                d.text((x, CAP_Y), w, font=f, fill=col + (255,), anchor="lm", stroke_width=10, stroke_fill=INK + (255,))
                x += d.textlength(w + " ", font=f)
            return
def _vnoise(x, y):
    i, j = np.floor(x), np.floor(y); fx, fy = x - i, y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    h = lambda a, b: np.modf(np.sin(a * 127.1 + b * 311.7) * 43758.5453)[0] % 1.0
    return (h(i, j) * (1 - fx) + h(i + 1, j) * fx) * (1 - fy) + (h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx) * fy
def _fbm(x, y):
    s, a = 0.0, 0.5
    for _ in range(5): s = s + a * _vnoise(x, y); x, y, a = x * 2.03, y * 2.03, a * 0.5
    return s
@functools.lru_cache(None)
def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx / W - 0.5), (yy / H - 0.47) * 0.75)
    v = np.clip((d - 0.32) / 0.63, 0, 1); v = v * v * (3 - 2 * v)
    return 1 - 0.20 * v[..., None] * np.array([0.75, 0.85, 1.0], np.float32)
@functools.lru_cache(None)
def _grain(i):
    return 1 - 0.035 * np.random.default_rng(i).random((H, W, 1), dtype=np.float32)
def atmos(fr, t):
    """cloud shadows anchored to the map (drifting), a warm vignette, film grain (the Remotion Atmos pass)"""
    cam = NOW["cam"]; gw, gh = W // 8, H // 8
    ys, xs = np.mgrid[0:gh, 0:gw].astype(np.float64); xs = (xs + 0.5) * 8; ys = (ys + 0.5) * 8
    dr = cam.f[None, None, :] + ((xs - W / 2) / F)[..., None] * cam.r - ((ys - H / 2) / F)[..., None] * cam.u
    tt = -cam.C[2] / dr[..., 2]; mu = cam.C[0] + tt * dr[..., 0]; mv = cam.C[1] + tt * dr[..., 1]
    l = math.log2(520.0 / cam.s); k = math.floor(l); f = l - k
    cl_ = lambda L: _fbm(mu / L + t * 0.05, mv / L + t * 0.018)
    c = cl_(2.0 ** k) * (1 - f) + cl_(2.0 ** (k + 1)) * f
    sc = np.clip((c - 0.42) / 0.38, 0, 1); dark = 0.11 * sc * sc * (3 - 2 * sc)
    dk = np.asarray(Image.fromarray((dark * 1000).astype(np.float32), "F").resize((W, H), Image.BILINEAR)) / 1000.0
    mul = (1 - dk[..., None] * np.array([0.80, 0.72, 0.50], np.float32)) * _vignette() * _grain(int(t * FPS) % 24)
    a = np.asarray(fr.convert("RGB"), np.float32) * mul
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
def finish(fr, t):
    if LIVE["on"]: fr = atmos(fr, t)
    caption(fr, t); return fr.convert("RGB")

SEP = "-" * 64
class Story:
    """konular/<name>/: metin.txt (voice text between two lines of 64 dashes), words.json, voice.flac|voice.wav, sprites/"""
    def __init__(s, here, out=None):
        global SP, WORDS
        s.dir = here; s.out = out or os.path.join(here, "out"); os.makedirs(s.out, exist_ok=True)
        SP = os.path.join(here, "sprites"); spr.cache_clear()
        s.text = open(os.path.join(here, "metin.txt"), encoding="utf-8").read().split(SEP)[1].strip()
        s.tokens = s.text.split()
        s.voice = next((os.path.join(here, n) for n in ("voice.flac", "voice.wav") if os.path.exists(os.path.join(here, n))), None)
        wj = os.path.join(here, "words.json")
        if os.path.exists(wj): s.words = [tuple(w) for w in json.load(open(wj))]
        else:   # placeholder timing until the voice arrives (~2.5 words/s)
            s.words = []; t = 0.2
            for w in s.tokens:
                d = 0.2 + 0.028 * len(w); s.words.append((round(t, 2), round(t + d, 2), w)); t += d + (0.4 if w[-1] in ".:!?" else 0.15 if w[-1] == "," else 0.02)
        assert len(s.words) == len(s.tokens), ("words.json does not match metin.txt; re-run araclar/ses_hazirla.py", len(s.words), len(s.tokens))
        WORDS = s.words
        s.total = round((sf.info(s.voice).duration if s.voice else s.words[-1][1]) + 2.2, 2)
    def WT(s, word, n=1, end=False):
        k = 0
        for a, b, w in s.words:
            if norm(w) == norm(word):
                k += 1
                if k == n: return b if end else a
        raise KeyError((word, n))

# ------------------------------------------------------------------ sound
class Sfx:
    """sfx track: s.add(kind, at, gain); kinds: outro whoosh pop thud boing scratch ding wind waves, tick (roll length d), fire (crackle bed, length d);
    war: boom blast clash whistle(d: one blast) splash (one shots), gunfire battle front siege drums rumble (beds, length d)"""
    SR = 44100
    def __init__(s, total):
        s.n = int(total * s.SR); s.buf = np.zeros(s.n, np.float32); s.r = np.random.default_rng(7)
    def T(s, d): return np.arange(int(d * s.SR)) / s.SR
    def lp(s, x, k): return np.convolve(x, np.ones(k) / k, "same")
    def sig(s, kind, d=None):
        SR, r = s.SR, s.r
        if kind == "outro":
            t = s.T(1.85)
            tone = sum(np.sin(math.tau*f*t) * np.exp(-k*t)
                       for f, k in ((523.25, 3), (784, 4), (1046.5, 6)))
            air = s.lp(r.standard_normal(len(t)), 23) * np.sin(np.pi*np.minimum(t/.48, 1))**2
            return (.09*tone*(1-np.exp(-85*t)) + .10*air).astype(np.float32)
        if kind == "tick":
            # Follow the counter's cubic ease-out.
            duration = 1.0 if d is None else d
            x = np.zeros(int(duration * SR), np.float32)
            t = s.T(0.016)
            click = (0.15 * np.sin(math.tau * 1750 * t) + 0.06 * r.standard_normal(len(t))) * np.exp(-310 * t)
            # A slow baseline keeps the last clicks close to the landing.
            u = np.linspace(0, 1, 1025)
            progress = 0.8 * (1 - (1-u)**3) + 0.2 * u
            beats = np.linspace(0, 1, max(2, round(duration * 14)))
            for at in np.interp(beats, progress, u):
                start = int(max(0, len(x) - len(click)) * at)
                x[start:start+len(click)] += click[:len(x)-start]
            return x
        if kind == "fire":
            t = s.T(4 if d is None else d)
            if not len(t): return np.zeros(0, np.float32)
            x = 0.18 * s.lp(r.standard_normal(len(t)), min(75, len(t)))
            for start in r.integers(len(t), size=int(28 * len(t) / SR)):
                tt = t[:min(len(t)-start, int(0.04 * SR))]
                x[start:start+len(tt)] += r.uniform(0.02, 0.14) * r.standard_normal(len(tt)) * np.exp(-tt * r.uniform(100, 550))
            return (x * np.minimum(1, np.minimum(t, t[-1]-t) / 0.12)).astype(np.float32)
        if kind == "whoosh": m = int((d or 0.8) * SR); return (s.lp(r.standard_normal(m), 14) * np.sin(np.linspace(0, np.pi, m)) ** 2 * 0.07).astype(np.float32)
        if kind == "pop": t = s.T(0.12); return (0.2 * np.sin(2 * np.pi * (500 + 900 * t) * t) * np.exp(-t * 30)).astype(np.float32)
        if kind == "thud": t = s.T(0.3); return (0.4 * np.sin(2 * np.pi * (95 - 60 * t) * t) * np.exp(-t * 14)).astype(np.float32)
        if kind == "boing": t = s.T(0.35); return (0.25 * np.sin(2 * np.pi * (300 - 180 * t) * t) * np.exp(-t * 8)).astype(np.float32)
        if kind == "ding": t = s.T(1.2); return (0.18 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((880, 4), (1320, 6)))).astype(np.float32)
        if kind == "scratch":
            m = int((d or 2.4) * SR); x = r.standard_normal(m) * 0.05; x = x - s.lp(x, 6)
            return (x * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.05 * SR))).astype(np.float32)
        if kind in ("wind", "waves"):
            m = int((d or 4.0) * SR); a, b, g, fq, fd = (90, 60, 0.5, 0.25, 0.6) if kind == "wind" else (60, 40, 0.45, 0.4, 0.5)
            x = s.lp(s.lp(r.standard_normal(m), a), b) * g
            x *= (0.55 + 0.45 * np.sin(2 * np.pi * fq * np.arange(m) / SR)) * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (fd * SR)); return x.astype(np.float32)
        if kind == "boom":  # cannon shot / shell landing: low thump + noise burst + crack
            # every shot differs: pitch, decay, tail length and brightness (a fixed recipe sounds like a kick drum)
            f0, dk, tl, br = r.uniform(50, 85), r.uniform(4, 7), r.uniform(1.6, 3.2), int(r.uniform(12, 30))
            t = s.T(1.6); m = len(t); x = 0.55 * np.sin(2 * np.pi * (f0 - 0.4 * f0 * t) * t) * np.exp(-t * dk)
            x += s.lp(r.standard_normal(m), br) * np.exp(-t * 7) * 0.8 + s.lp(s.lp(r.standard_normal(m), 60), 40) * np.exp(-t * tl) * 1.6
            x += (r.standard_normal(m) * np.exp(-t * 90)) * r.uniform(0.05, 0.14)
            return (x * 0.55).astype(np.float32)
        if kind == "blast":  # a big explosion with a long rolling tail
            t = s.T(2.6); m = len(t); x = 0.6 * np.sin(2 * np.pi * (48 - 18 * t) * t) * np.exp(-t * 3)
            x += s.lp(s.lp(r.standard_normal(m), 30), 20) * np.exp(-t * 1.8) * 1.6 + r.standard_normal(m) * np.exp(-t * 60) * 0.15
            return (x * 0.55).astype(np.float32)
        if kind == "clash":  # two swords: an inharmonic metal clang
            t = s.T(0.9); x = sum(np.sin(2 * np.pi * f * t + p) * np.exp(-t * k) for f, k, p in ((1180, 7, 0), (1873, 9, 1), (2654, 12, 2), (3530, 16, 3)))
            x += r.standard_normal(len(t)) * np.exp(-t * 160) * 0.8
            return (x * 0.06).astype(np.float32)
        if kind == "whistle":  # an officer's trench whistle (two short blasts)
            t = s.T(1.0); x = np.sin(2 * np.pi * (2350 * t + 1.6 * np.sin(2 * np.pi * 34 * t))) * 0.7 + 0.25 * np.sin(2 * np.pi * (4700 * t))
            x += s.lp(r.standard_normal(len(t)), 8) * 0.10  # breath
            env = (t < d) if d else ((t < 0.32) | ((t > 0.42) & (t < 0.95)))  # d: one blast of d seconds
            env = s.lp(env.astype(float), 300)
            return (x * env * 0.18).astype(np.float32)
        if kind == "splash":  # a cannonball into the sea
            t = s.T(0.35); n_ = r.standard_normal(len(t))
            return ((s.lp(n_, 4) - s.lp(n_, 24)) * np.exp(-t * 9) * 0.9).astype(np.float32)
        if kind in ("gunfire", "battle", "front", "siege", "drums", "rumble"):
            m = int((d or 3.0) * SR); x = np.zeros(m); t = np.arange(m) / SR
            def shot(at, g, k):
                st = int(at * SR); L = min(int(0.12 * SR), m - st)
                if L > 0: x[st:st + L] += g * r.standard_normal(L) * np.exp(-np.arange(L) / SR * k)
            if kind in ("gunfire", "front"):  # rifles crackling in the distance
                for at in np.cumsum(r.exponential(0.16, int(m / SR / 0.16) + 5)):
                    if at < m / SR - 0.15: shot(at, r.uniform(0.08, 0.3), 70)
                x = s.lp(x, 4)
            if kind in ("battle", "front", "siege"):  # a crowd roar under it
                x += s.lp(s.lp(r.standard_normal(m), 40), 30) * (0.9 + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * 0.55
            if kind == "battle":  # swords and the odd cannon
                for at in np.cumsum(r.exponential(0.33, int(m / SR / 0.33) + 5)):
                    st = int(at * SR); c = s.sig("clash")[:max(0, m - st)]
                    if st < m: x[st:st + len(c)] += c * r.uniform(0.5, 1.0)
            if kind in ("battle", "front", "siege"):  # siege: roar + distant cannon, no rifles (before guns)
                for at in np.cumsum(r.exponential(1.4 if kind == "battle" else 0.9, int(m / SR) + 5)):
                    st = int(at * SR); b = s.lp(s.sig("boom"), 6)[:max(0, m - st)]
                    if st < m: x[st:st + len(b)] += b * r.uniform(0.35, 0.6)
            if kind == "drums":  # war drums: a big drum on a marching pattern + a dry snap
                beat = 0.5
                for i, acc in enumerate([1, 0, 0.6, 0, 1, 0.6, 0.6, 0] * int(m / SR / beat / 8 + 2)):
                    if acc and i * beat < m / SR - 0.05:
                        st = int(i * beat * SR); L = min(int(0.4 * SR), m - st); tt = np.arange(L) / SR
                        x[st:st + L] += acc * (0.5 * np.sin(2 * np.pi * (85 - 30 * tt) * tt) * np.exp(-tt * 9) + 0.08 * r.standard_normal(L) * np.exp(-tt * 40))
            if kind == "rumble":  # a tank: low engine throb and track rattle
                x += 0.22 * np.sign(np.sin(2 * np.pi * 34 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))
                x = s.lp(s.lp(x, 40), 25) + s.lp(r.standard_normal(m), 18) * 0.12 * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
            fade_ = np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.35 * SR))
            return (x * fade_ * 0.5).astype(np.float32)
        raise KeyError(kind)
    def add(s, kind, at, g=1.0, d=None):
        x = s.sig(kind, d); st = int(at * s.SR); e = min(s.n, st + len(x))
        if 0 <= st < s.n: s.buf[st:e] += g * x[:e - st]
    def camera_whooshes(s):
        for k in KEYS:
            if k[4] in ("ease", "fly") and k[0] > 0.5: s.add("whoosh", k[0] - 0.8)
    def write(s, path): sf.write(path, np.clip(s.buf, -1, 1), s.SR); return path

def make_music(total, path, style=None):
    """Default light loop, sustained low "pad", or silence ("none")."""
    SR = 44100; n = int(total * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    if style in ("none", "pad"):
        if style == "pad" and n:
            for i, freq in enumerate((73.42, 110, 146.83, 147.1)):
                swell = 0.72 + 0.28 * np.sin(math.tau * (0.07 + i * 0.012) * t + i)
                out += 0.025 * swell * np.sin(math.tau * freq * t)
            out *= np.minimum(1, np.minimum(t / 2, (t[-1] - t) / 3))
        sf.write(path, out, SR)
        return path
    bpm = 92; beat = 60 / bpm
    prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
    mel = [69, 72, 74, 72, 69, 67, 69, 64]
    for b in range(int(total / beat)):
        st = int(b * beat * SR); ch = prog[(b // 4) % 4]
        if b % 2 == 0:
            f = 440 * 2 ** ((ch[0] - 12 - 69) / 12); L = min(int(0.5 * SR), n - st); tt = np.arange(L) / SR; out[st:st + L] += 0.10 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5)
        if b % 2 == 1:
            nt = mel[(b // 2) % len(mel)]; f = 440 * 2 ** ((nt - 69) / 12); L = min(int(0.35 * SR), n - st); tt = np.arange(L) / SR
            out[st:st + L] += 0.05 * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7)
        L = min(int(0.05 * SR), n - st); out[st:st + L] += 0.03 * np.random.default_rng(b).standard_normal(L) * np.exp(-np.arange(L) / SR * 80)
    fade_ = np.minimum(1, np.minimum(t / 2, (t[-1] - t) / 3)); sf.write(path, (out * fade_).astype(np.float32), SR); return path

# ------------------------------------------------------------------ render
MIX = ("[1:a]aresample=48000,apad,asplit=2[v][vsc];[2:a]aresample=48000,volume=0.13[m];[3:a]aresample=48000,volume=0.75[x];"
       "[m][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[md];[v][md][x]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]")
def render(story, frame, sfx_path, music_path, name):
    mp4 = os.path.join(story.out, name + ".mp4"); T = story.total
    ins = ["-i", story.voice] if story.voice else ["-f", "lavfi", "-t", str(T), "-i", "anullsrc=r=48000:cl=mono"]
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        *ins, "-i", music_path, "-i", sfx_path, "-filter_complex", MIX,
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-t", str(T), mp4], stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(int(T * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
        if fi % 300 == 0: print(f"{fi}/{int(T * FPS)} frames, {round(time.time() - t0)} s", flush=True)
    proc.stdin.close(); proc.wait(); print(mp4, T); return mp4
def mix_audio(story, sfx_path, music_path, out):
    """the same mix as render(), without the picture (input 0 stands in for the video, so MIX keeps its indices)"""
    T = story.total; ins = ["-i", story.voice] if story.voice else ["-f", "lavfi", "-t", str(T), "-i", "anullsrc=r=48000:cl=mono"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", "1", "-i", "anullsrc", *ins, "-i", music_path, "-i", sfx_path, "-filter_complex", MIX, "-map", "[a]",
                    "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", "-t", str(T), out], check=True)
    return out
def stills(story, frame, times, scale=0.5):
    out = []
    for x in times:
        p = os.path.join(story.out, f"kare_{x:06.2f}.jpg"); frame(x).resize((int(W * scale), int(H * scale)), Image.LANCZOS).save(p, quality=88); out.append(p)
    return out
def sheet(paths, out, cols=10, w=270):
    ims = [Image.open(p).convert("RGB") for p in paths]; h = int(w * H / W); rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (cols * w, rows * h), (30, 30, 36))
    for i, im in enumerate(ims): sh.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    sh.save(out, quality=88); return out
def cover_first_frame(mp4, png, out):
    """put a cover image on the first 2 frames (platforms use it as the default thumbnail)"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-loop", "1", "-i", png, "-filter_complex",
                    "[1:v]format=yuv420p[c];[0:v][c]overlay=0:0:enable='lt(t,0.07)':shortest=1[v]", "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    return out
IGNORE_PAIRS = {("sticker", "sticker")}
def audit(story, frame, step=0.25, out_name="denetim", min_ratio=0.15):
    """Render every `step` seconds (no video), report every pair of drawn things that overlap by more than
    min_ratio of the smaller one, and save a sheet of the worst frames with the boxes drawn."""
    hits = []
    t = 0.0
    while t < story.total - 0.5:
        fr = frame(t); boxes = list(REG); found = []
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                (k1, l1, a), (k2, l2, b) = boxes[i], boxes[j]
                if tuple(sorted((k1, k2))) in IGNORE_PAIRS: continue
                ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
                aa = (a[2] - a[0]) * (a[3] - a[1]); bb = (b[2] - b[0]) * (b[3] - b[1])
                r = ix * iy / max(1.0, min(aa, bb))
                if r > min_ratio: found.append((round(r, 2), f"{k1}:{l1}", f"{k2}:{l2}", a, b))
        if found: hits.append((t, found, fr))
        t = round(t + step, 3)
    # group consecutive times with the same pair
    lines, groups = [], {}
    for t, found, fr in hits:
        for r, n1, n2, a, b in found:
            key = (n1, n2); g = groups.setdefault(key, [])
            g.append((t, r, fr, a, b))
    for (n1, n2), g in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        lines.append(f"{g[0][0]:6.2f}-{g[-1][0]:6.2f} s  {n1}  <->  {n2}  (en fazla %{int(max(x[1] for x in g) * 100)})")
    rep = os.path.join(story.out, out_name + ".txt"); open(rep, "w").write("\n".join(lines) + "\n")
    thumbs = []
    for (n1, n2), g in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        t, r, fr, a, b = max(g, key=lambda x: x[1]); im = fr.copy(); d = ImageDraw.Draw(im)
        d.rectangle(a, outline=(255, 0, 255), width=6); d.rectangle(b, outline=(0, 255, 255), width=6)
        d.text((20, 20), f"{t:.2f}s", font=nunito(60), fill=(255, 0, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        thumbs.append(im.resize((270, 480)))
    if thumbs:
        cols = 8; rows = (len(thumbs) + cols - 1) // cols; sh = Image.new("RGB", (cols * 278, rows * 488), (30, 30, 36))
        for i, im in enumerate(thumbs): sh.paste(im, ((i % cols) * 278, (i // cols) * 488))
        sh.save(os.path.join(story.out, out_name + ".jpg"), quality=85)
    print(len(groups), "cakisma ->", rep); print("\n".join(lines))
    return lines

def main(story, frame, audio, name):
    """CLI: python story.py            -> full render (4 processes at once; python story.py 6 -> 6; "tek" -> one)
            python story.py kare 4 12  -> stills at those seconds + a contact sheet
            python story.py ses        -> the audio mix alone (out/<name>_ses.wav)"""
    a = sys.argv[1:]
    if a and a[0] == "denetle":
        audit(story, frame); return
    if a and a[0] == "ses":      # the audio mix alone (voice + music + sfx, -14 LUFS) -> out/<name>_ses.wav, for the living version
        sp, mp = audio(); print(mix_audio(story, sp, mp, os.path.join(story.out, name + "_ses.wav"))); return
    if a and a[0] == "kare":
        ts = [float(x) for x in a[1:]] or [round(story.total * i / 20, 1) for i in range(20)]
        p = stills(story, frame, ts); print(sheet(p, os.path.join(story.out, "kareler.jpg")))
    elif a and a[0] == "parca":   # one part of a parallel render (started by render_parallel)
        f0, f1, out = int(a[1]), int(a[2]), a[3]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
    elif a and a[0] == "tek":     # the old single-process render
        sp, mp = audio(); render(story, frame, sp, mp, name)
    else:
        sp, mp = audio(); render_parallel(story, sp, mp, name, int(a[0]) if a else 4)
def render_parallel(story, sfx_path, music_path, name, n=4):
    """full render in n processes at once (one core each), then joined with the audio mix: about n times faster"""
    T = story.total; N = int(T * FPS); cut = [round(N * i / n) for i in range(n + 1)]; t0 = time.time()
    parts = [os.path.join(story.out, f"_parca_{i}.mp4") for i in range(n)]
    ps = [subprocess.Popen([sys.executable, os.path.abspath(sys.argv[0]), "parca", str(cut[i]), str(cut[i + 1]), parts[i]]) for i in range(n)]
    if any(p.wait() for p in ps): raise SystemExit("a render part failed")
    wav = mix_audio(story, sfx_path, music_path, os.path.join(story.out, name + "_ses.wav"))
    lst = os.path.join(story.out, "_parcalar.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    mp4 = os.path.join(story.out, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(T), mp4], check=True)
    for p in parts + [lst]: os.remove(p)
    print(mp4, T, f"{round(time.time() - t0)} s"); return mp4

# ------------------------------------------------------------------ battle kit (war topics): explosions, fight clouds, smoke, crossed swords
# Cartoon war on the map: no blood, nobody hit, nothing aimed at a person. Everything here is decoration (not registered
# for the audit); call it under the characters. Times are pinned to words like everything else; the sounds of the same
# events come from Sfx kinds boom / blast / gunfire / clash / battle / front / drums / whistle / rumble.
def _rng(*k): return np.random.default_rng(abs(hash(tuple(round(float(v), 2) for v in k))) % (2 ** 32))
SMOKE = [(236, 230, 218), (214, 206, 194), (186, 178, 168)]
def _blob(d, pts, col, ink=True, w=5):
    """overlapping circles drawn as ONE cartoon cloud: all outlines first, then all fills"""
    if ink:
        for x, y, r in pts: d.ellipse((x - r - w, y - r - w, x + r + w, y + r + w), fill=INK + (255,))
    for x, y, r in pts: d.ellipse((x - r, y - r, x + r, y + r), fill=col)
def _star(d, x, y, r, rot, col, n=4):
    P = []
    for i in range(2 * n):
        a = rot + i * math.pi / n; rr = r if i % 2 == 0 else r * 0.38; P.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(P, fill=col, outline=INK + (255,), width=3)
def blast(fr, x, y, ds, s=1.0, dur=1.25, seed=0):
    """explosion where a cannonball / shell lands: flash, fireball, dirt, grey smoke drifting up and fading (dur s)"""
    if ds < 0 or ds > dur: return
    u = ds / dur; R = int(150 * s); im = Image.new("RGBA", (2 * R, 2 * R + int(60 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = R, R + int(40 * s); g = _rng(x, y, seed)
    angs = g.uniform(0, 2 * math.pi, 7); spd = g.uniform(0.6, 1.0, 7)
    k = eout(min(1, ds / 0.45))
    puffs = [(cx + math.cos(a) * 58 * s * k * v, cy - 30 * s * k * v * 0.6 + math.sin(a) * 34 * s * k * v - 40 * s * u, (18 + 34 * k) * s * (1 - 0.25 * u))
             for a, v in zip(angs, spd)]
    # fire-orange -> charcoal -> grey: never white (white puffs + an orange core read as a fried egg)
    col = (240, 112, 40) if ds < 0.22 else (96, 88, 86) if u < 0.55 else (150, 142, 136)
    _blob(d, puffs, col + (255,))
    if ds < 0.42:  # fireball inside the smoke
        fk = 1 - ds / 0.42
        _blob(d, [(cx + math.cos(a) * 30 * s, cy - 22 * s + math.sin(a) * 18 * s, 34 * s * fk) for a in angs[:6]], (255, 140, 36, 255), ink=False)
        _blob(d, [(cx + math.cos(a) * 14 * s, cy - 24 * s + math.sin(a) * 9 * s, 22 * s * fk) for a in angs[:4]], (255, 222, 96, 255), ink=False)
    if ds < 0.14:  # flash
        _star(d, cx, cy - 20 * s, (60 + 380 * ds) * s, g.uniform(0, 1), (255, 244, 170, 255), 6)
    for i in range(6):  # dirt clods: up and down again
        a = -math.pi / 2 + g.uniform(-1.1, 1.1); v = g.uniform(110, 190) * s; tt = min(ds, 0.9)
        px, py = cx + math.cos(a) * v * tt, cy + math.sin(a) * v * tt + 260 * s * tt * tt
        if tt < 0.85: d.ellipse((px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s), fill=(110, 78, 52, 255))
    a = 1.0 if u < 0.6 else 1 - (u - 0.6) / 0.4
    paste(fr, fade(im, a), x - cx, y - cy)
def fight(fr, x, y, ds, dur, s=1.0, swords=True):
    """cartoon battle cloud: a churning dust ball with popping stars and sparks (two armies clashing); no blood"""
    if ds < 0 or ds > dur: return
    k = eback(min(1, ds / 0.3)) * (1 if ds < dur - 0.3 else max(0, (dur - ds) / 0.3))
    if k < 0.03: return
    R = int(190 * s); im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = _rng(x, y)
    ph = g.uniform(0, 6, 9)
    pts = [(R + math.cos(i * 0.7 + ds * 2.4) * (52 + 14 * math.sin(ds * 9 + ph[i])) * s * k,
            R + math.sin(i * 0.7 + ds * 2.4) * (34 + 10 * math.sin(ds * 7 + ph[i])) * s * k,
            (44 + 9 * math.sin(ds * 11 + ph[i])) * s * k) for i in range(9)]
    _blob(d, pts, (178, 160, 136, 255))
    _blob(d, [(px - 8 * s, py - 10 * s, r * 0.6) for px, py, r in pts[::2]], (206, 190, 166, 255), ink=False)
    step = int(ds / 0.13); h = _rng(x, y, step)
    for i in range(3):  # stars / sparks around the cloud, a new set every 0.13 s
        a = h.uniform(0, 2 * math.pi); rr = h.uniform(95, 130) * s * k
        _star(d, R + math.cos(a) * rr, R + math.sin(a) * rr * 0.75, h.uniform(14, 24) * s, h.uniform(0, 1), (YEL if i else (255, 255, 255)) + (255,))
    for i in range(2):  # little dust puffs flung out
        a = h.uniform(0, 2 * math.pi); rr = h.uniform(120, 160) * s * k
        _blob(d, [(R + math.cos(a) * rr, R + math.sin(a) * rr * 0.7, 12 * s)], (220, 210, 190, 255), w=3)
    paste(fr, im, x - R, y - R)
    if swords: crossed_swords(fr, x, y - 95 * s * k, ds, s * 0.9)
def crossed_swords(fr, x, y, ds, s=1.0):
    """the map symbol for a battle: two crossed sabres, popping in"""
    k = eback(min(1, max(0, ds) / 0.3))
    if ds < 0 or k < 0.03: return
    R = int(80 * s * k) + 2; im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for sg in (-1, 1):
        a = math.radians(45 * sg); L = 66 * s * k; bx, by = R - math.sin(a) * L * 0.5, R + math.cos(a) * L * 0.5
        tx, ty = R + math.sin(a) * L * 0.5, R - math.cos(a) * L * 0.5
        for col, w in ((INK, 15), ((214, 222, 230), 8)): d.line((bx, by, tx, ty), fill=col + (255,), width=max(1, int(w * s * k)))
        gx, gy = R - math.sin(a) * L * 0.28, R + math.cos(a) * L * 0.28; q = 13 * s * k
        d.line((gx - math.cos(a) * q, gy - math.sin(a) * q, gx + math.cos(a) * q, gy + math.sin(a) * q), fill=INK + (255,), width=max(1, int(9 * s * k)))
        d.ellipse((bx - 7 * s * k, by - 7 * s * k, bx + 7 * s * k, by + 7 * s * k), fill=(176, 112, 52, 255), outline=INK + (255,), width=3)
    paste(fr, im, x - R, y - R)
def smoke(fr, x, y, ds, dur, s=1.0, dark=False):
    """a column of smoke rising and leaning with the wind (a burning city, a siege, a sunk ship)"""
    if ds < 0 or ds > dur: return
    a = min(1, ds / 0.4, (dur - ds) / 0.6)
    R = int(160 * s); im = Image.new("RGBA", (2 * R, 3 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = (120, 112, 110, 255) if dark else (205, 198, 188, 255)
    pts = []
    for i in range(7):
        v = ((ds * 0.55 + i / 7) % 1.0)
        pts.append((R + 40 * s * v + 8 * s * math.sin(ds * 2 + i), 3 * R - 20 * s - v * 2.4 * R, (14 + 40 * v) * s))
    _blob(d, pts, col, w=4)
    paste(fr, fade(im, a), x - R, y - 3 * R + 20 * s)
def muzzle(fr, x, y, ds, direction=1, s=1.0):
    """cannon fire: a flash out of the barrel and a smoke puff that rolls forward (direction +1 right, -1 left)"""
    if ds < 0 or ds > 0.9: return
    R = int(170 * s); im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = ds / 0.9; k = eout(min(1, ds / 0.35))
    _blob(d, [(R + direction * (20 + 60 * k + 12 * i) * s, R - 10 * s * i - 20 * s * u, (16 + 20 * k - 4 * i) * s) for i in range(3)], (236, 230, 218, 255), w=4)
    if ds < 0.12: _star(d, R + direction * 18 * s, R, (30 + 200 * ds) * s, 0.4, (255, 220, 90, 255), 5)
    paste(fr, fade(im, 1 if u < 0.55 else 1 - (u - 0.55) / 0.45), x - R, y - R)
def barrage(t0, t1, n, seed=1):
    """n shell times between t0 and t1 (with a little jitter) and where along a path each one lands (0..1);
    use the same call for the picture (blast) and the sound (boom), so they always agree"""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        at = t0 + (t1 - t0) * (i + g.uniform(0.15, 0.85)) / n; out.append((float(at), float(g.uniform(0, 1)), float(g.uniform(0.8, 1.15))))
    return out

# ------------------------------------------------------------------ faces drawn on the map (a country "reacts")
FACE = {  # lid (0 open .. 1 shut), brow tilt (+ = worried, - = angry, None = no brows), mouth
    "calm": (0.0, None, "line"), "happy": (0.0, None, "smile"), "worried": (0.2, 1, "frown"), "shocked": (0.0, 0.6, "o"),
    "sad": (0.35, 1, "frown"), "smug": (0.45, None, "smile"), "sweat": (0.2, 1, "wobble"), "angry": (0.3, -1, "frown")}
FACE_DIR = os.path.join(ROOT, "yuzler")
FACE_FILE = {"calm": "happy", "happy": "happy", "worried": "worried", "shocked": "shocked", "sad": "sad", "smug": "smug", "sweat": "sweat", "angry": "angry", "laugh": "laugh"}
@functools.lru_cache(None)
def _face_img(expr):
    p = os.path.join(FACE_DIR, "face_" + FACE_FILE.get(expr, expr) + ".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None
def face(fr, x, y, s, expr="calm", ds=1.0, look=0.0, lidc=(232, 200, 150)):
    """cartoon face on a country at (x, y); s = eye spacing in px. Uses the Figma face set in yuzler/ (face_<expr>.png):
    happy shocked worried sweat sad smug angry laugh (calm = happy). Pops in over 0.3 s (ds = seconds since it appeared)."""
    k = eback(ds / 0.3)
    if k < 0.05: return
    im = _face_img(expr)
    if im is not None:
        w = s * 2.3 * k; h = w * im.height / im.width
        paste(fr, im.resize((max(2, int(w)), max(2, int(h))), Image.LANCZOS), x - w / 2, y - h * 0.45)
        reg("face", (x - w * 0.45, y - h * 0.42, x + w * 0.45, y + h * 0.5), expr); return
    s *= k; lid, brow, mouth = FACE[expr]; ink = INK + (255,); R = s * 0.34 * (1.2 if expr == "shocked" else 1.0); lw = max(3, int(s * 0.07))
    for sx in (-1, 1):
        ex = x + sx * s / 2; w, h = int(R * 2 + 8), int(R * 2.3 + 8)
        eye = Image.new("RGBA", (w, h), (0, 0, 0, 0)); de = ImageDraw.Draw(eye); box_ = (4, 4, w - 4, h - 4)
        de.ellipse(box_, fill=(255, 255, 255, 255))
        pr = R * (0.36 if expr == "shocked" else 0.5); cx, cy = w / 2 + look * R * 0.35, h / 2 + R * 0.12
        de.ellipse((cx - pr, cy - pr * 1.1, cx + pr, cy + pr * 1.1), fill=ink); de.ellipse((cx - pr * 0.1, cy - pr * 0.8, cx + pr * 0.45, cy - pr * 0.25), fill=(255, 255, 255, 255))
        if lid > 0:
            m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).ellipse(box_, fill=255)
            lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((0, 0, w, 4 + (h - 8) * lid), fill=lidc + (255,))
            eye.alpha_composite(Image.composite(lay, Image.new("RGBA", (w, h), (0, 0, 0, 0)), m))
            ImageDraw.Draw(eye).line((4, 4 + (h - 8) * lid, w - 4, 4 + (h - 8) * lid), fill=ink, width=lw)
        ImageDraw.Draw(eye).ellipse(box_, outline=ink, width=lw)
        paste(fr, eye, ex - w / 2, y - h / 2)
        if brow is not None:
            by = y - h / 2 - R * 0.35; t_ = brow * sx * R * 0.3
            ImageDraw.Draw(fr).line((ex - R * 0.8, by - t_, ex + R * 0.8, by + t_), fill=ink, width=lw + 2)
    d = ImageDraw.Draw(fr); my = y + R * 1.75; mw = s * 0.3
    if mouth == "smile": d.arc((x - mw, my - mw * 0.8, x + mw, my + mw * 0.5), 15, 165, fill=ink, width=lw + 1)
    elif mouth == "o": d.ellipse((x - mw * 0.42, my - mw * 0.2, x + mw * 0.42, my + mw * 0.75), fill=(120, 40, 40, 255), outline=ink, width=lw)
    elif mouth == "frown": d.arc((x - mw * 0.8, my, x + mw * 0.8, my + mw * 1.0), 200, 340, fill=ink, width=lw + 1)
    elif mouth == "wobble": d.line([(x - mw + i * mw / 3, my + (6 if i % 2 else 0)) for i in range(7)], fill=ink, width=lw)
    else: d.line((x - mw * 0.55, my + 4, x + mw * 0.55, my + 4), fill=ink, width=lw + 1)
    if expr in ("happy", "calm", "smug"):
        for sx in (-1, 1): d.ellipse((x + sx * s * 0.68 - R * 0.55, my - R * 0.85, x + sx * s * 0.68 + R * 0.55, my - R * 0.35), fill=(240, 130, 130, 140))
    if expr == "sweat":
        sx_, sy_, r_ = x + s * 0.95, y - R * 0.9, R * 0.45
        d.polygon([(sx_, sy_ - r_ * 2), (sx_ - r_, sy_), (sx_ + r_, sy_)], fill=(140, 200, 240, 255)); d.ellipse((sx_ - r_, sy_ - r_, sx_ + r_, sy_ + r_), fill=(140, 200, 240, 255))

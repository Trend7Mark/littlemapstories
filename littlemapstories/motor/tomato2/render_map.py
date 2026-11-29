"""Tomato short v2: everything staged on one tilted 3D map, one continuous camera, user's Antigravity sprites."""
import os, sys, math, json, random, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); COF = os.path.join(HERE, "..", "coffee")
sys.path.insert(0, COF); sys.path.insert(0, HERE); os.chdir(COF); os.environ["VERT"] = "1"
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render_coffee as R
import mapbuild as MB

W, H, FPS = 1080, 1920, 30
SP = os.path.join(HERE, "sp"); BG = os.path.join(HERE, "..", "assets2", "x", "assets", "backgrounds")
TOM = os.path.join(HERE, "..", "tomato")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
INK = (52, 36, 30)
FD = os.path.join(HERE, "..", "fonts")
@functools.lru_cache(None)
def nunito(sz, wt=1000):
    f = ImageFont.truetype(os.path.join(FD, "Nunito.ttf"), sz); f.set_variation_by_axes([wt]); return f
@functools.lru_cache(None)
def caveat(sz):
    f = ImageFont.truetype(os.path.join(FD, "Caveat.ttf"), sz); f.set_variation_by_axes([700]); return f
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def eback(x): x = cl(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ------------------------------------------------------------------ map textures
MAPS = [Image.open(os.path.join(HERE, n)).convert("RGB") for n in ("map_full.png", "map_2.png")]
GMAP = Image.open(os.path.join(HERE, "map_g.png")).convert("RGB")
SEA = (62, 138, 176)
def uv(lon, lat): return MB.uv(lon, lat)

# ------------------------------------------------------------------ camera
TILT = math.radians(40); FOV = math.radians(50); F = (H / 2) / math.tan(FOV / 2)
class Cam:
    def __init__(s, lon, lat, span, roll=0.0):
        s.tu, s.tv = uv(lon, lat); s.s = W / (span * MB.K); D = F / s.s
        st, ct = math.sin(TILT), math.cos(TILT)
        s.C = np.array([s.tu, s.tv + D * st, D * ct]); s.f = np.array([0, -st, -ct]); s.r = np.array([1.0, 0, 0]); s.u = np.array([0, -ct, st])
    def proj(s, u, v, z=0.0):
        d = np.array([u, v, z]) - s.C; zz = d @ s.f
        return W / 2 + F * (d @ s.r) / zz, H / 2 - F * (d @ s.u) / zz, F / zz
    def projn(s, P):  # P: n x 2 ground points
        d = np.column_stack([P[:, 0] - s.C[0], P[:, 1] - s.C[1], -s.C[2] * np.ones(len(P))]); zz = d @ s.f
        return np.column_stack([W / 2 + F * (d @ s.r) / zz, H / 2 - F * (d @ s.u) / zz])
    def unproj(s, x, y):
        dr = s.f + ((x - W / 2) / F) * s.r - ((y - H / 2) / F) * s.u
        t = -s.C[2] / dr[2]; P = s.C + t * dr; return P[0], P[1]

def persp_coeffs(src, dst):
    A, B = [], []
    for (x, y), (U, V) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -U * x, -U * y]); B.append(U)
        A.append([0, 0, 0, x, y, 1, -V * x, -V * y]); B.append(V)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

yy_ = np.linspace(0, 1, H)[:, None]
TOPMASK = Image.fromarray((np.clip((0.40 - yy_) / 0.34, 0, 1) ** 1.2 * 255 * np.ones((1, W))).astype(np.uint8))
HAZE = Image.new("RGB", (W, H), (214, 226, 222))
HAZEMASK = Image.fromarray((np.clip((0.30 - yy_) / 0.30, 0, 1) ** 1.6 * 150 * np.ones((1, W))).astype(np.uint8))
def ground(cam):
    corners = [(0, 0), (W, 0), (W, H), (0, H)]
    P = [cam.unproj(x, y) for x, y in corners]
    if cam.s >= 0.62: src, tex = P, MAPS[0]
    elif cam.s >= 0.36: src, tex = [(u / 2, v / 2) for u, v in P], MAPS[1]
    else:
        src = [((u / MB.K + MB.LON0 - MB.GLON0) * MB.GK, (v / MB.K - MB.MTOP + MB.GMTOP) * MB.GK) for u, v in P]; tex = GMAP
    co = persp_coeffs(src, corners)
    im = tex.transform((W, H), Image.PERSPECTIVE, co, Image.BILINEAR, fillcolor=SEA)
    bl = im.filter(ImageFilter.GaussianBlur(5)); im = Image.composite(bl, im, TOPMASK)
    im = Image.composite(HAZE, im, HAZEMASK)
    return im

# ------------------------------------------------------------------ sprites
@functools.lru_cache(None)
def spr(name):
    return Image.open(os.path.join(SP, name + ".png")).convert("RGBA")
def paste(fr, im, x, y):
    x, y = int(round(x)), int(round(y)); w, h = im.size
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    fr.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))
def fade(im, a):
    if a >= 0.999: return im
    al = im.getchannel("A").point(lambda v: int(v * a)); im = im.copy(); im.putalpha(al); return im

@functools.lru_cache(None)
def card_img(bgname):
    im = Image.open(os.path.join(BG, bgname + ".png")).convert("RGB").crop((0, 0, 1080, 1300)).resize((720, 866), Image.LANCZOS)
    w, h = im.size; bd = 14
    out = Image.new("RGBA", (w + 2 * bd, h + 2 * bd), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w + 2 * bd - 1, h + 2 * bd - 1), 40, fill=(252, 246, 232, 255), outline=INK + (255,), width=5)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=255)
    out.paste(im, (bd, bd), m)
    ImageDraw.Draw(out).rounded_rectangle((bd, bd, bd + w - 1, bd + h - 1), 30, outline=INK + (255,), width=3)
    return out

# ------------------------------------------------------------------ voice envelope / words
def load_audio(p):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32)
VO = load_audio(os.path.join(TOM, "voice.mp3"))
ENV = np.array([np.sqrt(np.mean(VO[int(i / FPS * 16000):int((i + 1) / FPS * 16000)] ** 2) + 1e-9) for i in range(int(len(VO) / 16000 * FPS) + 2)])
ENV = np.nan_to_num(ENV); ENV = ENV / np.percentile(ENV, 95)
WORDS = json.load(open(os.path.join(TOM, "words.json")))
FIX = {"Tomatl.": "tomatl.", "Nightshade": "nightshade", "Belladonna.": "belladonna.", "Pomodoro,": "pomodoro,", "Then,": "Then"}
WORDS = [(a, b, FIX.get(w, w)) for a, b, w in WORDS]
def env(t):
    i = int(t * FPS); return float(ENV[i]) if 0 <= i < len(ENV) else 0.0
def talking(t): return env(t) > 0.28 and (t * 7.5) % 1 < 0.6

# ------------------------------------------------------------------ places (lon, lat)
ENG = (-1.6, 51.9); MEX = (-100.8, 20.2); ITA = (15.2, 40.9); PEN = (-79.2, 40.6)
ROUTE = [
    (9.0, 12.4, [(-96.1, 19.2), (-86.0, 24.6), (-66.0, 29.5), (-40.0, 33.8), (-18.0, 36.4), (-6.3, 36.9)]),
    (12.6, 14.0, [(-6.3, 36.9), (-9.6, 41.0), (-6.5, 46.0), (-3.4, 49.8), (-1.6, 51.9)]),
    (28.3, 29.5, [(-1.6, 51.9), (2.5, 47.0), (7.4, 44.0), (11.5, 42.6), (15.2, 40.9)]),
    (41.3, 43.0, [(15.2, 40.9), (8.0, 38.6), (-5.8, 35.9), (-30.0, 37.5), (-58.0, 40.0), (-79.2, 40.6)]),
]
def bez(pts, n=160):
    P = np.array([uv(*p) for p in pts]); out = []
    # Catmull-Rom through points
    P2 = np.vstack([P[0], P, P[-1]])
    for i in range(1, len(P2) - 2):
        p0, p1, p2, p3 = P2[i - 1], P2[i], P2[i + 1], P2[i + 2]
        for t in np.linspace(0, 1, n // (len(P) - 1), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); return np.array(out)
RPATH = [(a, b, bez(p)) for a, b, p in ROUTE]
def along(path, u):
    u = cl(u); i = u * (len(path) - 1); a = int(i); b = min(len(path) - 1, a + 1); f = i - a
    p = path[a] * (1 - f) + path[b] * f; q = path[min(len(path) - 1, a + 4)] - path[max(0, a - 4)]
    return p, math.atan2(q[1], q[0])

# ------------------------------------------------------------------ camera keys: (t, lon, lat, span, mode)  mode: how we arrive at this key
#   'lin' slow drift, 'ease' glide, 'fly' glide with a zoom-out arc
def ship_cam(t):
    p, _ = along(RPATH[0][2], ease((t - 9.0) / 3.4))
    lon = p[0] / MB.K + MB.LON0; my = MB.MTOP - p[1] / MB.K
    lat = math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)
    return lon, lat + 3.2
def C(p, t_, span, mode, dx=0.0):
    return (t_, p[0] + dx, p[1] + span * 0.165, span, mode)
KEYS = [
    C(ENG, 0.0, 19.5, "lin", 0.6), C(ENG, 4.15, 18.5, "lin", -0.3),
    C(MEX, 5.7, 20.0, "fly"), C(MEX, 8.6, 18.6, "lin", 0.8),
    (9.3, "ship", None, 34.0, "ease"), (12.5, "ship", None, 34.0, "lin"),
    C(ENG, 14.1, 20.0, "ease"), C(ENG, 19.8, 19.0, "lin", -1.0),
    C(ENG, 21.0, 16.5, "ease", -0.3), C(ENG, 24.8, 15.8, "lin", 0.3),
    C(ENG, 25.8, 18.8, "ease"), C(ENG, 28.2, 18.2, "lin", 0.6),
    C(ITA, 29.6, 19.5, "fly"), C(ITA, 33.7, 17.6, "lin", 0.7),
    C(ITA, 34.6, 19.6, "ease"), C(ITA, 41.2, 18.4, "lin", -0.9),
    C(PEN, 43.1, 19.5, "fly"), C(PEN, 45.7, 18.2, "lin", 0.7),
    (47.6, -43.0, 36.0, 90.0, "ease"), (51.4, -41.0, 36.5, 84.0, "lin"), (53.45, -42.0, 36.5, 82.0, "lin"),
    C(MEX, 55.0, 18.5, "fly"), C(MEX, 58.0, 17.0, "lin", 0.6),
]
def key_val(k, t):
    if k[1] == "ship": lon, lat = ship_cam(t); return lon, R.merc(lat), math.log(k[3])
    return k[1], R.merc(k[2]), math.log(k[3])
def camera(t):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a[0] <= t <= b[0]: break
    else:
        a = b = KEYS[-1]
    u = (t - a[0]) / max(1e-6, b[0] - a[0]); mode = b[4]
    A, B = key_val(a, t), key_val(b, t)
    k = u if mode == "lin" else (u * u * u * (u * (u * 6 - 15) + 10))
    lon = A[0] + (B[0] - A[0]) * k; my = A[1] + (B[1] - A[1]) * k; ls = A[2] + (B[2] - A[2]) * k
    if mode == "fly":
        dist = math.hypot(B[0] - A[0], B[1] - A[1]); ls += math.sin(math.pi * u) * min(1.0, math.log(max(1.0, dist / 18.0)) * 0.8)
    lat = math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)
    return Cam(lon, lat, math.exp(ls))

# ------------------------------------------------------------------ actors
class Actor:
    def __init__(s, who, place, du, dv, hw, poses, speak, appear=-1.0, seed=0):
        s.who, s.hw, s.poses, s.speak, s.appear = who, hw, poses, speak, appear
        u0, v0 = uv(*place); s.u, s.v = u0 + du, v0 + dv
        r = random.Random(seed); s.blinks = []; t = r.uniform(0.3, 1.5)
        while t < 60: s.blinks.append(t); t += r.uniform(1.6, 3.4)
    def pose(s, t):
        p, t0 = s.poses[0][1], -9.0
        for st, q in s.poses:
            if t >= st: p, t0 = q, st
        return p, t - t0
    def image(s, t):
        p, dtp = s.pose(t)
        name = s.who + "_" + p
        blink = any(0 <= t - b < 0.12 for b in s.blinks) or (0.02 < dtp < 0.12)
        spk = any(a <= t < b for a, b in s.speak) and talking(t)
        if blink: name += "_eyes_closed"
        elif spk: name += "_mouth_open"
        return spr(name), dtp

def actors_list():
    return [
        Actor("collector", ENG, 0, 0, 500, [(0, "surprised"), (4.5, "neutral"), (12.9, "surprised"), (14.9, "talking"), (19.9, "reading"), (24.9, "displaying_plant"), (28.6, "neutral"), (53.6, "happy")],
              [(14.9, 19.8), (19.9, 24.8), (24.9, 28.4)], seed=1),
        Actor("grower", MEX, 0, 0, 500, [(0, "neutral"), (4.8, "talking"), (6.05, "holding_tomato"), (8.9, "neutral"), (53.6, "happy")], [(4.8, 6.0), (6.1, 8.4)], seed=2),
        Actor("cook", ITA, 0, 0, 500, [(0, "stirring"), (39.1, "happy"), (41.4, "neutral"), (53.6, "happy")], [(35.4, 38.4), (39.6, 41.0)], appear=34.25, seed=3),
    ]
ACT = actors_list()

# props: (name, place, du, dv, hw, t_in, t_out, extra)
PROPS = [
    ("item_tomato", ENG, 150, 120, 150, -1, 4.35, "shake"),
    ("item_reed_basket", MEX, -230, 60, 120, 5.1, 8.9, ""), ("item_tomato_plant", MEX, 235, 50, 190, 5.4, 8.9, ""),
    ("item_tomato_plant", ENG, 250, 50, 190, 15.1, 19.85, ""), ("item_belladonna", ENG, -250, 50, 190, 17.4, 19.85, "deadly"),
    ("item_illustrated_herbal", ENG, -220, 120, 150, 21.4, 24.85, ""),
    ("item_yellow_tomato", ITA, -120, 140, 130, 30.85, 33.75, ""), ("item_golden_apple", ITA, 140, 140, 130, 32.45, 33.75, ""),
    ("item_printing_press", ITA, -250, 40, 210, 36.0, 39.05, ""), ("item_recipe_leaf", ITA, 245, 90, 150, 36.85, 39.05, "float"),
    ("item_pizza", ITA, 190, 150, 150, 40.25, 41.3, "slide"),
    ("item_tomato_crate", MEX, 230, 70, 130, 54.9, 60, ""), ("item_tomato", MEX, -200, 110, 110, 55.1, 60, "float"),
    ("item_ketchup_bottle", PEN, 40, 120, 210, 44.15, 45.75, ""), ("item_tomato_crate", PEN, -230, 70, 130, 44.6, 45.75, ""),
]
CARDS = [  # (bg, place, t_in, t_out)
    ("bg_english_garden", ENG, -1, 4.4), ("bg_mexican_garden", MEX, 4.9, 8.9), ("bg_english_garden", ENG, 13.3, 28.5),
    ("bg_italian_courtyard", ITA, 28.9, 33.8), ("bg_naples_kitchen", ITA, 34.05, 39.0), ("bg_naples_bakehouse", ITA, 39.15, 41.3),
    ("bg_pennsylvania_bottling_room", PEN, 42.8, 45.8), ("bg_modern_tomato_farm", MEX, 54.4, 60),
]
CARD_W, CARD_DV = 560, -150
PINS = [("ENGLAND", ENG, 0.5), ("MEXICO", MEX, 4.95), ("SEVILLE", (-6.0, 37.4), 12.3), ("NAPLES", ITA, 29.4), ("PENNSYLVANIA", PEN, 43.3)]
STICKERS = [  # (t0, t1, text, style)
    (0.35, 4.3, "200 YEARS", "y"), (2.65, 4.3, "OF FEAR", "r"),
    (7.6, 8.8, "“TOMATL”", "y"), (8.95, 12.8, "1500s", "y"),
    (16.05, 19.8, "NIGHTSHADE FAMILY", "y"), (18.25, 19.8, "DEADLY!", "r"),
    (20.05, 24.8, "1597", "y"), (23.0, 24.8, "“rank & stinking”", "note"),
    (27.0, 28.5, "DECORATION", "g"), (28.0, 28.5, "NOT DINNER", "r"),
    (31.35, 33.7, "POMODORO", "y"), (32.5, 33.7, "= GOLDEN APPLE", "note"),
    (34.0, 39.0, "1692", "y"), (37.2, 39.0, "FIRST SAUCE RECIPES", "note"),
    (40.5, 41.3, "PIZZA!", "r"), (41.75, 45.7, "1876", "y"), (44.3, 45.7, "KETCHUP", "r"),
    (47.7, 51.4, "180 MILLION TONS", "y"), (50.1, 51.4, "EVERY YEAR", "g"),
    (55.6, 57.6, "FOLLOW FOR MORE", "y"),
]

CUR = {}
@functools.lru_cache(maxsize=512)
def _shadow(w, hf, a):
    im = Image.new("RGBA", (w + 24, int(w * hf) + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((12, 12, w + 12, int(w * hf) + 12), fill=(36, 30, 52, a)); return im.filter(ImageFilter.GaussianBlur(5))
def shadow(d, x, y, w, hf=0.22, a=90):
    w = int(max(4, w)) // 2 * 2; im = _shadow(w, hf, a); paste(CUR["fr"], im, x - im.width / 2, y - im.height / 2)

def sticker(fr, text, style, ds, slot):
    if ds < 0: return
    a = eback(ds / 0.32); fade_ = 1.0
    if style == "note":
        f = caveat(84); col = (200, 50, 40); box = None
    else:
        f = nunito(82); col = {"y": (255, 214, 72), "r": (226, 72, 56), "g": (120, 190, 90), "b": (70, 120, 205)}[style]; box = col
    tmp = Image.new("RGBA", (1, 1)); dd = ImageDraw.Draw(tmp); tw = dd.textlength(text, font=f)
    while tw > W * 0.84: f = (caveat if style == "note" else nunito)(f.size - 4); tw = dd.textlength(text, font=f)
    hh = f.size * 1.25; im = Image.new("RGBA", (int(tw + 90), int(hh + 60)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle((12, 12, im.width - 12, im.height - 12), 22, fill=box + (255,), outline=INK + (255,), width=6)
        d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=(40, 28, 24) if style == "y" else (255, 250, 240), anchor="mm")
    else:
        d.text((im.width / 2, im.height / 2), text, font=f, fill=col + (255,), anchor="mm", stroke_width=8, stroke_fill=(255, 250, 240, 255))
    rot = (-4 if slot % 2 == 0 else 3)
    sc = max(0.05, a); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    y = 250 + slot * 150
    paste(fr, im, W / 2 - im.width / 2, y - im.height / 2)

CAP_Y = 1360
def caption(fr, t):
    # 3-word chunks, current word highlighted
    chunks, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= 3 or w[2][-1] in ".,?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for i, c in enumerate(chunks):
        end = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.6
        end = min(end, c[-1][1] + 0.7)
        if c[0][0] - 0.05 <= t < end:
            d = ImageDraw.Draw(fr); f = nunito(66); txt = [w[2] for w in c]
            tot = d.textlength(" ".join(txt), font=f); x = W / 2 - tot / 2; y = CAP_Y
            for a, b, w in c:
                on = a - 0.03 <= t
                col = (255, 214, 72) if (a - 0.03 <= t < b + 0.05) else (255, 252, 244)
                if not on: col = (255, 252, 244)
                d.text((x, y), w, font=f, fill=col + (255,), anchor="lm", stroke_width=9, stroke_fill=INK + (255,))
                x += d.textlength(w + " ", font=f)
            return

PIN_DU = 300
def pin(fr, d, cam, name, place, ds, du=None, side=None):
    if ds < 0: return
    u, v = uv(*place); x, y, sc = cam.proj(u + (PIN_DU if du is None else du), v + 10)
    if not (-200 < x < W + 200 and -200 < y < H + 200): return
    s = max(0.35, min(1.2, sc * 1.2)); a = eback(ds / 0.45); yy = y - (1 - a) * 200
    shadow(d, x, y, 34 * s)
    d.ellipse((x - 26 * s, yy - 80 * s, x + 26 * s, yy - 28 * s), fill=(214, 62, 48, 255), outline=INK + (255,), width=4)
    d.polygon([(x - 20 * s, yy - 44 * s), (x + 20 * s, yy - 44 * s), (x, yy)], fill=(214, 62, 48, 255), outline=INK + (255,))
    d.ellipse((x - 9 * s, yy - 63 * s, x + 9 * s, yy - 45 * s), fill=(255, 255, 255, 255))
    if ds > 0.25 and y > 560 and sc >= 0.55 * cam.s:
        f = nunito(max(20, int(40 * s))); tw = d.textlength(name, font=f)
        bx, by = x + 22 * s, yy - 70 * s
        if side == 'l' or (side is None and bx + tw + 40 > W): bx = x - 22 * s - tw - 28
        d.rounded_rectangle((bx, by - f.size * 0.7, bx + tw + 28, by + f.size * 0.7), 12, fill=(255, 250, 238, 255), outline=INK + (255,), width=4)
        d.text((bx + 14, by), name, font=f, fill=INK + (255,), anchor="lm")

def dashed(d, cam, path, prog, w=9):
    n = max(2, int(len(path) * prog))
    P = cam.projn(path[:n])
    for i in range(0, n - 1, 2):
        d.line((*P[i], *P[i + 1]), fill=(255, 252, 240, 255), width=w)

FIELD = None
def world_tomatoes():
    global FIELD
    if FIELD is None:
        r = np.random.default_rng(11); land = Image.open(os.path.join(HERE, "map_8.png")).convert("RGB"); A = np.asarray(land).astype(int)
        pts = []
        while len(pts) < 70:
            x, y = r.integers(0, A.shape[1]), r.integers(0, A.shape[0])
            c = A[y, x]
            if c[2] < c[0] and 140 < y * 8 < 4000:
                pts.append((x * 8.0, y * 8.0, float(r.uniform(47.7, 50.3))))
        FIELD = pts
    return FIELD

# ------------------------------------------------------------------ frame
def frame(t):
    cam = camera(t)
    fr = ground(cam).convert("RGBA"); CUR["fr"] = fr
    d = ImageDraw.Draw(fr, "RGBA")
    # routes
    for a, b, path in RPATH:
        if t >= a: dashed(d, cam, path, ease((t - a) / (b - a)))
    items = []  # (depth key v, callable)
    # cards
    for bg, place, t0, t1 in CARDS:
        if not (t0 <= t < t1 + 0.3): continue
        k = eback((t - t0) / 0.5) if t < t1 else 1 - ease((t - t1) / 0.3)
        if k <= 0.01: continue
        u, v = uv(*place); v += CARD_DV
        def dr(bg=bg, u=u, v=v, k=k):
            x, y, sc = cam.proj(u, v); img = card_img(bg); w = CARD_W * sc; h = w * img.height / img.width
            if w < 8: return
            im = img.resize((int(w), max(2, int(h * k))), Image.BILINEAR)
            shadow(d, x, y, w * 0.95, 0.08, 70); paste(fr, im, x - im.width / 2, y - im.height)
        items.append((v, dr))
    # actors
    for A in ACT:
        if t < A.appear: continue
        img, dtp = A.image(t)
        ap = eback((t - A.appear) / 0.4) if A.appear > 0 else 1.0
        sq = 1 + 0.08 * math.sin(min(1, dtp / 0.25) * math.pi) * (1 - min(1, dtp / 0.25))
        grow = 1.0
        hop = abs(math.sin((t - 54.6) * 6)) * 60 if (t > 54.6 and A.who == 'grower') else 0
        def dr(A=A, img=img, ap=ap, sq=sq, grow=grow, hop=hop):
            x, y, sc = cam.proj(A.u, A.v); h = A.hw * sc * ap * grow
            if h < 6: return
            w = h * img.width / img.height; im = img.resize((max(2, int(w * (2 - sq))), max(2, int(h * sq))), Image.BILINEAR)
            shadow(d, x, y, w * 0.7); paste(fr, im, x - im.width / 2, y - im.height - hop * sc * grow)
        items.append((A.v, dr))
    # props
    for name, place, du, dv, hw, t0, t1, ex in PROPS:
        if not (t0 <= t < t1 + 0.25): continue
        k = eback((t - t0) / 0.4) if t < t1 else 1 - ease((t - t1) / 0.25)
        if k <= 0.01: continue
        u, v = uv(*place); u += du; v += dv
        if ex == "slide": u += (1 - eout((t - t0) / 0.5)) * 500
        def dr(name=name, u=u, v=v, hw=hw, k=k, ex=ex):
            x, y, sc = cam.proj(u, v); img = spr(name); h = hw * sc * k
            if h < 4: return
            w = h * img.width / img.height; im = img.resize((max(2, int(w)), max(2, int(h))), Image.BILINEAR)
            ox = oy = 0
            if ex == "shake": ox = math.sin(t * 40) * 6 * sc; im = im.rotate(math.sin(t * 9) * 6, expand=True, resample=Image.BICUBIC)
            if ex == "float": oy = -abs(math.sin(t * 3)) * 30 * sc
            if ex == "deadly" and t > 18.25:
                g = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((0, 0, g.width, g.height), fill=(230, 40, 40, int(90 + 50 * math.sin(t * 12))))
                paste(fr, g.filter(ImageFilter.GaussianBlur(14)), x - g.width / 2, y - im.height - 20)
            shadow(d, x, y, w * 0.8); paste(fr, im, x - im.width / 2 + ox, y - im.height + oy)
        items.append((v, dr))
    # ship
    if t >= 8.7:
        path = RPATH[0][2]; p, ang = along(path, ease((t - 9.0) / 3.4))
        bob = math.sin(t * 4) * 6
        def dr(p=p, ang=ang, bob=bob):
            x, y, sc = cam.proj(p[0], p[1]); img = spr("item_ship"); h = 300 * sc * (eback((t - 8.7) / 0.4))
            if h < 4: return
            im = img.resize((max(2, int(h * img.width / img.height)), max(2, int(h))), Image.BILINEAR)
            if math.cos(ang) < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            im = im.rotate(math.sin(t * 3.1) * 3, expand=True, resample=Image.BICUBIC)
            shadow(d, x, y, im.width * 0.7); paste(fr, im, x - im.width / 2, y - im.height + bob * sc)
        items.append((p[1], dr))
    # travelling tomato on later routes
    for a, b, path in RPATH[1:]:
        if a <= t < b + 0.3:
            p, _ = along(path, ease((t - a) / (b - a)))
            def dr(p=p):
                x, y, sc = cam.proj(p[0], p[1]); img = spr("item_tomato"); h = max(30, 90 * sc)
                im = img.resize((int(h), int(h)), Image.BILINEAR); shadow(d, x, y, h * 0.8); paste(fr, im, x - h / 2, y - h - abs(math.sin(t * 9)) * 30)
            items.append((p[1], dr))
    # world tomatoes
    if t >= 47.6:
        for (u, v, t0) in world_tomatoes():
            if t < t0 or t > 54.4: continue
            def dr(u=u, v=v, t0=t0):
                x, y, sc = cam.proj(u, v)
                if not (-60 < x < W + 60 and -60 < y < H + 60): return
                h = 42 * eback((t - t0) / 0.35) * max(0.6, sc * 4)
                if h < 3: return
                im = spr("item_tomato").resize((int(h), int(h)), Image.BILINEAR); paste(fr, im, x - h / 2, y - h)
            items.append((v, dr))
    for _, dr in sorted(items, key=lambda z: z[0]): dr()
    for name, place, t0 in PINS: pin(fr, d, cam, name, place, t - t0)
    # poison -> golden overlay (screen space)
    if 51.55 <= t < 53.9:
        k = eback((t - 51.55) / 0.4) * (1 - ease((t - 53.6) / 0.3))
        m = ease((t - 52.85) / 0.35)
        sz = int(520 * k)
        if sz > 4:
            glow = Image.new("RGBA", (sz + 200, sz + 200), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((0, 0, glow.width, glow.height), fill=(255, 246, 220, int(200 * k)))
            paste(fr, glow.filter(ImageFilter.GaussianBlur(40)), W / 2 - glow.width / 2, 900 - glow.height / 2)
            for nm, a_ in (("item_belladonna", 1 - m), ("item_yellow_tomato", m)):
                if a_ <= 0.01: continue
                img = spr(nm); im = img.resize((sz, int(sz * img.height / img.width)), Image.BICUBIC)
                paste(fr, fade(im, a_), W / 2 - sz / 2, 900 - im.height / 2)
            sticker(fr, "POISON APPLE", "r", t - 51.7, 0) if t < 52.85 else sticker(fr, "GOLDEN APPLE", "y", t - 52.85, 0)
    slot = 0
    for t0, t1, text, style in STICKERS:
        if t0 <= t < t1:
            sticker(fr, text, style, t - t0, slot); slot += 1
    caption(fr, t)
    return fr.convert("RGB")

TOTAL = 57.6
def audio():
    SRA = 44100; n = int(TOTAL * SRA); sfx = np.zeros(n, np.float32); r = np.random.default_rng(3)
    def add(sig, at):
        st = int(at * SRA); e = min(n, st + len(sig))
        if 0 <= st < n: sfx[st:e] += sig[:e - st]
    def whoosh(dur):
        m = int(dur * SRA); return (np.convolve(r.standard_normal(m), np.ones(14) / 14, "same") * np.sin(np.linspace(0, np.pi, m)) ** 2 * 0.11).astype(np.float32)
    tq = np.arange(int(0.3 * SRA)) / SRA; th = (0.45 * np.sin(2 * np.pi * (95 - 60 * tq) * tq) * np.exp(-tq * 14)).astype(np.float32)
    tp = np.arange(int(0.12 * SRA)) / SRA; pop = (0.22 * np.sin(2 * np.pi * (500 + 900 * tp) * tp) * np.exp(-tp * 30)).astype(np.float32)
    for at, dur in ((4.2, 1.5), (8.7, 0.8), (12.5, 1.6), (28.2, 1.4), (41.2, 1.9), (45.8, 1.8)): add(whoosh(dur), at)
    for t0, *_ in STICKERS: add(th, t0)
    for p in PROPS:
        if p[5] > 0: add(pop, p[5])
    for c in CARDS:
        if c[2] > 0: add(pop * 0.8, c[2])
    for (_, _, t0) in world_tomatoes(): add(pop * 0.25, t0)
    add(pop, 34.25); add(pop, 51.55); add(th, 52.85)
    sp = os.path.join(OUT, "sfx.wav"); sf.write(sp, sfx, SRA); mp = os.path.join(OUT, "music.wav"); R.make_music(TOTAL, mp)
    return sp, mp

def main():
    only = os.environ.get("ONLY")
    if only:
        for x in only.split(","):
            frame(float(x)).resize((540, 960), Image.LANCZOS).save(os.path.join(OUT, f"s_{float(x):05.2f}.jpg"), quality=88)
        return
    sp, mp = audio()
    mp4 = os.path.join(OUT, "domates_harita.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", os.path.join(TOM, "voice.mp3"), "-i", mp, "-i", sp, "-filter_complex",
        "[1:a]aresample=48000,highpass=f=50,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150[v];[2:a]aresample=48000,volume=0.14[m];[3:a]aresample=48000,volume=0.7[x];[v][m][x]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(TOTAL), mp4], stdin=subprocess.PIPE)
    import time; t0 = time.time()
    for fi in range(int(TOTAL * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
        if fi % 150 == 0: print(fi, round(time.time() - t0), flush=True)
    proc.stdin.close(); proc.wait(); print(mp4)

if __name__ == "__main__":
    main()

"""Everyday Origins - coffee map video (16:9) synced to the user's ElevenLabs voiceover."""
import json, math, os, re, sys, subprocess, functools, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); MAPD = os.path.join(HERE, "..", "mapstyle")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
W, H, FPS = (1080, 1920, 30) if os.environ.get("VERT") else (1920, 1080, 30)
SEA, LAND, BORDER = (150, 192, 190), (236, 224, 196), (176, 152, 116)
INK = (40, 34, 30); CREAM = (255, 246, 226); GOLD = (255, 205, 70); RED = (205, 60, 45); GREEN = (60, 150, 80)
HI = {"Ethiopia": (214, 150, 70), "Yemen": (170, 90, 60), "Saudi Arabia": (196, 170, 90), "Egypt": (205, 180, 100), "Turkey": (196, 80, 70),
      "Syria": (186, 120, 90), "Italy": (92, 168, 98), "Netherlands": (232, 128, 40), "India": (110, 160, 110), "Indonesia": (180, 110, 150),
      "United Kingdom": (72, 112, 196), "Austria": (200, 70, 80), "Germany": (150, 150, 150), "France": (100, 130, 200)}
SER = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; SERI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(None)
def font(n, s):
    return ImageFont.truetype({"serif": SER, "serifi": SERI, "black": FD + "InterDisplay-Black.otf", "xbold": FD + "Inter-ExtraBold.otf",
                               "bold": FD + "Inter-Bold.otf", "semi": FD + "Inter-SemiBold.otf"}[n], s)
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def eout(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eback(x): x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def merc(lat): lat = max(-80, min(80, lat)); return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))

# ---------------------------------------------------------------- map geometry
topo = json.load(open(os.path.join(MAPD, "countries-50m.json")))
sc_, tr_ = topo["transform"]["scale"], topo["transform"]["translate"]
ARCS = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc: x += dx; y += dy; pts.append((x * sc_[0] + tr_[0], y * sc_[1] + tr_[1]))
    ARCS.append(pts)
def ring(idx):
    pts = []
    for i in idx:
        a = ARCS[i] if i >= 0 else ARCS[~i][::-1]; pts.extend(a[1:] if pts else a)
    return pts
POLY = {}  # name -> list of (outer np array [lon, mercY], holes)
for g in topo["objects"]["countries"]["geometries"]:
    name = g["properties"]["name"]; arcs = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"] if g["type"] == "MultiPolygon" else []
    out = []
    for p in arcs:
        rings = []
        for r in p:
            a = np.array(ring(r)); a = a[(a[:, 1] > -75)]
            if len(a) < 3: continue
            a[:, 1] = np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(a[:, 1], -80, 80)) / 2)))
            rings.append(a)
        if rings: out.append((rings[0], rings[1:], rings[0][:, 0].min(), rings[0][:, 0].max(), rings[0][:, 1].min(), rings[0][:, 1].max()))
    POLY[name] = out

rng = np.random.default_rng(5)
_n = rng.normal(0, 1, (H // 10 + 1, W // 10 + 1)).astype(np.float32)
_n = np.asarray(Image.fromarray(((_n - _n.min()) / (_n.max() - _n.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
PAPER = (0.95 + 0.08 * _n[..., None]).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]; _r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - 0.30 * np.clip(_r - 0.6, 0, None) ** 1.5, 0.6, 1)[..., None].astype(np.float32)
SHADE = PAPER * VIG

class Cam:
    def __init__(s, lon, lat, span):
        s.lon, s.my, s.k = lon, merc(lat), W / span
    def xy(s, lon, lat): return ((lon - s.lon) * s.k + W / 2, (s.my - merc(lat)) * s.k + H / 2)
    def arr(s, a): return np.stack([(a[:, 0] - s.lon) * s.k + W / 2, (s.my - a[:, 1]) * s.k + H / 2], 1)
    def bounds(s):
        hw, hh = W / 2 / s.k, H / 2 / s.k; return s.lon - hw, s.lon + hw, s.my - hh, s.my + hh

def draw_map(cam, hi_alpha):
    im = Image.new("RGB", (W, H), SEA); d = ImageDraw.Draw(im, "RGBA")
    x0, x1, y0, y1 = cam.bounds()
    simplify = max(1, int(2.5 / max(cam.k, 0.1) * 10)) if cam.k < 25 else 1
    for name, polys in POLY.items():
        a = hi_alpha.get(name, 0.0)
        col = LAND
        if a > 0:
            c2 = HI.get(name, (200, 160, 90)); col = tuple(int(LAND[i] * (1 - 0.62 * a) + c2[i] * 0.62 * a) for i in range(3))
        for outer, holes, lx0, lx1, ly0, ly1 in polys:
            if lx1 < x0 or lx0 > x1 or ly1 < y0 or ly0 > y1: continue
            pts = cam.arr(outer[::simplify] if len(outer) > 60 else outer)
            if (pts.max(0) - pts.min(0)).max() < 2: continue
            d.polygon([tuple(p) for p in pts], fill=col, outline=BORDER)
            for hh in holes: d.polygon([tuple(p) for p in cam.arr(hh)], fill=SEA)
    a = np.asarray(im).astype(np.float32) * SHADE
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- places
P = {"ethiopia": (37.5, 8.5), "kaffa": (36.2, 7.3), "yemen_hi": (44.2, 15.3), "mocha": (43.25, 13.32), "mecca": (39.83, 21.42), "cairo": (31.24, 30.04),
     "alexandria": (29.92, 31.2), "aleppo": (37.16, 36.2), "damascus": (36.29, 33.51), "istanbul": (28.97, 41.01), "venice": (12.33, 45.44),
     "amsterdam": (4.9, 52.37), "india": (75.77, 13.32), "java": (106.85, -6.2), "oxford": (-1.26, 51.75), "london": (-0.09, 51.51), "vienna": (16.37, 48.21),
     "aden_g": (48.0, 12.0), "cape": (19.0, -36.0), "w_africa": (-14.0, 10.0), "biscay": (-8.0, 45.0), "channel": (2.0, 50.5), "s_india": (70.0, 8.0),
     "malacca": (98.0, 3.0), "red_sea": (38.5, 20.0), "suez": (32.5, 29.9), "med_e": (28.0, 33.5), "med_c": (18.0, 37.0), "adriatic": (15.5, 42.5)}
NAMES = {"mocha": "Mocha", "mecca": "Mecca", "cairo": "Cairo", "aleppo": "Aleppo", "damascus": "Damascus", "istanbul": "Istanbul", "venice": "Venice",
         "amsterdam": "Amsterdam", "india": "Chikmagalur", "java": "Java", "oxford": "Oxford", "london": "London", "vienna": "Vienna", "kaffa": "Ethiopian highlands",
         "alexandria": "Alexandria"}

def bez(pts, n=60):
    """smooth path through waypoints (Catmull-Rom)"""
    P_ = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = map(np.array, P_[i - 1:i + 3])
        for t in np.linspace(0, 1, n // max(1, len(pts) - 1), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-1])); return out

def draw_route(d, cam, keys, prog, col=RED, beans=True, t=0, lab=None):
    pts = [cam.xy(*P[k]) for k in keys]
    if len(pts) == 2:
        (ax, ay), (bx, by) = pts; mx, my = (ax + bx) / 2, (ay + by) / 2; dx, dy = bx - ax, by - ay
        pts = [pts[0], (mx - dy * 0.18, my + dx * 0.18), pts[1]]
    path = bez(pts, 90); n = max(2, int(len(path) * prog))
    seg = path[:n]
    for i in range(0, len(seg) - 1, 2): d.line((*seg[i], *seg[i + 1]), fill=col + (255,), width=7)
    if prog >= 0.98 and len(seg) > 3:
        (ax, ay), (bx, by) = seg[-3], seg[-1]; ang = math.atan2(by - ay, bx - ax)
        d.polygon([(bx + 22 * math.cos(ang), by + 22 * math.sin(ang)), (bx + 18 * math.cos(ang + 2.5), by + 18 * math.sin(ang + 2.5)),
                   (bx + 18 * math.cos(ang - 2.5), by + 18 * math.sin(ang - 2.5))], fill=col + (255,))
        if beans:
            for k in range(3):
                u = ((t * 0.35 + k / 3) % 1.0); px, py = path[int(u * (len(path) - 1))]
                bean_icon(d, px, py, 11, ang)
    if lab and prog > 0.6:
        mx, my = path[len(path) // 2]
        d.text((mx, my - 26), lab, font=font("serifi", 40), fill=col + (255,), anchor="mm", stroke_width=5, stroke_fill=(255, 250, 235, 255))

def bean_icon(d, x, y, r, ang=0):
    d.ellipse((x - r, y - r * 0.72, x + r, y + r * 0.72), fill=(92, 52, 30, 255), outline=(40, 22, 12, 255), width=2)
    d.arc((x - r * 0.5, y - r * 0.6, x + r * 0.5, y + r * 0.6), 280, 80, fill=(200, 150, 100, 255), width=2)

def city(d, cam, key, t, big=False):
    x, y = cam.xy(*P[key]); r = 11 + 4 * math.sin(t * 6)
    if not (-50 < x < W + 50 and -50 < y < H + 50): return
    d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), outline=RED + (120,), width=4)
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=RED + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((x + 24, y - 4), NAMES.get(key, key), font=font("serif", 44 if big else 38), fill=INK + (255,), anchor="lm", stroke_width=6, stroke_fill=(255, 248, 232, 255))

# ---------------------------------------------------------------- characters (original bean figures)
def bean(d, x, y, s, body, face="smile", talk=0.0, blink=False, hat=None, prop=None, wave=0.0, beard=False):
    bw, bh = 150 * s, 250 * s; top = y - bh
    d.ellipse((x - bw * 0.55, y - 14 * s, x + bw * 0.55, y + 14 * s), fill=(0, 0, 0, 60))
    d.rounded_rectangle((x - bw / 2, top, x + bw / 2, y), radius=bw / 2, fill=body, outline=INK, width=max(3, int(6 * s)))
    fx0, fy0, fx1, fy1 = x - bw * 0.36, top + bh * 0.12, x + bw * 0.36, top + bh * 0.48
    d.rounded_rectangle((fx0, fy0, fx1, fy1), radius=bw * 0.3, fill=(236, 196, 160), outline=INK, width=max(2, int(4 * s)))
    ey = fy0 + (fy1 - fy0) * 0.42; ex = bw * 0.13
    for sx in (-1, 1):
        if blink: d.line((x + sx * ex - 9 * s, ey, x + sx * ex + 9 * s, ey), fill=INK, width=max(2, int(5 * s)))
        elif face == "surprised": d.ellipse((x + sx * ex - 11 * s, ey - 13 * s, x + sx * ex + 11 * s, ey + 13 * s), fill=INK)
        elif face == "sleepy": d.arc((x + sx * ex - 10 * s, ey - 8 * s, x + sx * ex + 10 * s, ey + 8 * s), 200, 340, fill=INK, width=max(2, int(5 * s)))
        else: d.ellipse((x + sx * ex - 8 * s, ey - 10 * s, x + sx * ex + 8 * s, ey + 10 * s), fill=INK)
    my = fy0 + (fy1 - fy0) * 0.75
    if beard:
        d.pieslice((x - bw * 0.38, my - 30 * s, x + bw * 0.38, my + 60 * s), 0, 180, fill=(245, 245, 245), outline=INK, width=max(2, int(4 * s)))
        for k in range(7):  # seven hidden beans
            bx = x - bw * 0.22 + (k % 4) * bw * 0.15; by = my + 12 * s + (k // 4) * 18 * s; bean_icon(d, bx, by, 7 * s)
    if face == "surprised" or talk > 0.5:
        o = 10 + 14 * (talk if face != "surprised" else 1)
        d.ellipse((x - 12 * s, my - o * s * 0.6, x + 12 * s, my + o * s * 0.6), fill=(120, 40, 40), outline=INK, width=max(2, int(3 * s)))
    elif face == "angry":
        d.line((x - 16 * s, my + 2 * s, x + 16 * s, my + 2 * s), fill=INK, width=max(2, int(5 * s)))
        for sx in (-1, 1): d.line((x + sx * ex - 14 * s, ey - 22 * s, x + sx * ex + 6 * s * sx * -1, ey - 14 * s), fill=INK, width=max(2, int(5 * s)))
    elif not beard:
        d.arc((x - 20 * s, my - 16 * s, x + 20 * s, my + 8 * s), 20, 160, fill=INK, width=max(2, int(5 * s)))
    ax, ay = x + bw * 0.42, top + bh * 0.62; ang = -0.5 - 0.9 * wave + 0.25 * math.sin(wave * 12)
    ex2, ey2 = ax + 70 * s * math.cos(ang), ay + 70 * s * math.sin(ang)
    d.line((ax, ay, ex2, ey2), fill=INK, width=max(4, int(14 * s))); d.line((ax, ay, ex2, ey2), fill=body, width=max(2, int(8 * s)))
    if prop == "cup":
        cx, cy = ex2 + 4 * s, ey2 - 6 * s
        d.rounded_rectangle((cx - 22 * s, cy - 26 * s, cx + 22 * s, cy + 18 * s), 8 * s, fill=(250, 250, 245), outline=INK, width=3)
        d.arc((cx + 12 * s, cy - 16 * s, cx + 36 * s, cy + 8 * s), 270, 90, fill=INK, width=4)
        d.ellipse((cx - 18 * s, cy - 30 * s, cx + 18 * s, cy - 20 * s), fill=(90, 52, 30))
        for k in range(2): d.arc((cx - 14 * s + k * 14 * s, cy - 70 * s, cx + k * 14 * s, cy - 36 * s), 100, 260, fill=(255, 255, 255, 180), width=3)
    if prop == "book":
        bx, by = x - bw * 0.62, top + bh * 0.68
        d.rectangle((bx - 30 * s, by - 36 * s, bx + 30 * s, by + 36 * s), fill=(150, 40, 40), outline=INK, width=3)
    if prop == "sack":
        bx, by = x - bw * 0.66, y - 40 * s
        d.rounded_rectangle((bx - 40 * s, by - 50 * s, bx + 40 * s, by + 40 * s), 25 * s, fill=(196, 170, 120), outline=INK, width=3)
        d.text((bx, by - 2 * s), "☕", font=font("bold", int(30 * s)), fill=INK, anchor="mm") if False else bean_icon(d, bx, by - 2 * s, 16 * s)
    if hat == "turban":
        d.ellipse((x - bw * 0.46, top - 34 * s, x + bw * 0.46, top + 44 * s), fill=(250, 250, 245), outline=INK, width=max(2, int(5 * s)))
        d.arc((x - bw * 0.4, top - 20 * s, x + bw * 0.4, top + 30 * s), 200, 340, fill=(200, 196, 186), width=max(2, int(4 * s)))
    if hat == "fez":
        d.polygon([(x - bw * 0.28, top + 20 * s), (x + bw * 0.28, top + 20 * s), (x + bw * 0.22, top - 40 * s), (x - bw * 0.22, top - 40 * s)], fill=(190, 40, 40), outline=INK)
        d.line((x, top - 40 * s, x + bw * 0.3, top - 10 * s), fill=INK, width=3)
    if hat == "tricorn":
        d.polygon([(x - bw * 0.62, top + 26 * s), (x + bw * 0.62, top + 26 * s), (x, top - 40 * s)], fill=(30, 30, 36), outline=INK)
    if hat == "dutch":
        d.ellipse((x - bw * 0.62, top + 4 * s, x + bw * 0.62, top + 34 * s), fill=(28, 28, 32), outline=INK, width=2)
        d.rectangle((x - bw * 0.3, top - 40 * s, x + bw * 0.3, top + 20 * s), fill=(28, 28, 32), outline=INK, width=2)
        d.rectangle((x - bw * 0.3, top + 4 * s, x + bw * 0.3, top + 14 * s), fill=(200, 160, 60))
    if hat == "cap":
        d.pieslice((x - bw * 0.45, top - 20 * s, x + bw * 0.45, top + 60 * s), 180, 360, fill=(110, 70, 40), outline=INK, width=max(2, int(5 * s)))
    if hat == "wig":
        for sx in (-1, 1): d.ellipse((x + sx * bw * 0.42 - 26 * s, top + 20 * s, x + sx * bw * 0.42 + 26 * s, top + 110 * s), fill=(236, 230, 214), outline=INK, width=3)
        d.ellipse((x - bw * 0.45, top - 18 * s, x + bw * 0.45, top + 40 * s), fill=(236, 230, 214), outline=INK, width=3)
    if hat == "mitre":
        d.polygon([(x - bw * 0.3, top + 18 * s), (x + bw * 0.3, top + 18 * s), (x, top - 70 * s)], fill=(250, 245, 230), outline=INK)
        d.line((x, top - 60 * s, x, top + 16 * s), fill=(210, 170, 60), width=5)

CH = {"narrator": dict(body=(120, 72, 44), hat="cap", prop="cup"), "herder": dict(body=(160, 120, 70)), "sufi": dict(body=(244, 240, 230), hat="turban", prop="cup"),
      "merchant": dict(body=(70, 110, 150), hat="fez", prop="sack"), "merchant2": dict(body=(150, 90, 60), hat="turban"), "doctor": dict(body=(40, 40, 48), prop="book"),
      "venetian": dict(body=(120, 30, 40), hat="tricorn"), "pope": dict(body=(250, 245, 230), hat="mitre"), "dutch": dict(body=(28, 28, 32), hat="dutch"),
      "budan": dict(body=(110, 140, 100), hat="turban", beard=True), "english": dict(body=(70, 50, 90), hat="wig", prop="cup"), "insurer": dict(body=(40, 60, 90), hat="wig", prop="book")}

# ---------------------------------------------------------------- overlays
def stamp(d, lab, big, a, sc=1.0, col=GOLD, y=150, x=None):
    if a <= 0: return
    x = x or W / 2; fb = font("black", int(108 * sc)); tw = d.textlength(big, font=fb)
    while tw > W * 0.8: fb = font("black", fb.size - 6); tw = d.textlength(big, font=fb)
    if lab: d.text((x, y - 78), lab, font=font("serif", 42), fill=INK + (int(255 * a),), anchor="mm", stroke_width=6, stroke_fill=(255, 248, 232, int(255 * a)))
    d.text((x, y), big, font=fb, fill=col + (int(255 * a),), anchor="mm", stroke_width=10, stroke_fill=INK + (int(255 * a),))

def chain(d, words, prog, y=520):
    f = font("black", 84); gap = 70; ws = [d.textlength(w, font=f) for w in words]; tot = sum(ws) + gap * (len(words) - 1)
    x = W / 2 - tot / 2; cols = [(170, 90, 60), (196, 80, 70), (92, 168, 98), (72, 112, 196), (232, 128, 40)]
    for i, w in enumerate(words):
        a = eout((prog * len(words) - i) / 0.6)
        if a <= 0: break
        d.rounded_rectangle((x - 22, y - 70, x + ws[i] + 22, y + 60), 26, fill=cols[i % 5] + (int(240 * a),), outline=INK + (int(255 * a),), width=5)
        d.text((x + ws[i] / 2, y - 4), w, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        if i < len(words) - 1 and a > 0.8: d.text((x + ws[i] + gap / 2, y - 4), "→", font=font("black", 64), fill=INK + (255,), anchor="mm")
        x += ws[i] + gap

def title_card(d, small, big, a):
    if a <= 0: return
    d.rectangle((0, 0, W, H), fill=(28, 22, 18, int(150 * a)))
    d.text((W / 2, H / 2 - 90), small, font=font("serif", 46), fill=GOLD + (int(255 * a),), anchor="mm")
    lines = big.split("\n")
    for i, l in enumerate(lines):
        d.text((W / 2, H / 2 + i * 120), l, font=font("black", 110), fill=CREAM + (int(255 * a),), anchor="mm", stroke_width=6, stroke_fill=INK + (int(255 * a),))

@functools.lru_cache(None)
def photo(key, h=520):
    p = os.path.join(HERE, "img", key + ".jpg")
    if not os.path.exists(p): return None
    im = Image.open(p).convert("RGB"); s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); lum = a.mean(2, keepdims=True); a = (a * 0.8 + lum * 0.2) * np.array([1.04, 1.0, 0.9])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    fr = Image.new("RGBA", (im.width + 36, im.height + 36), CREAM + (255,)); fr.paste(im, (18, 18))
    ImageDraw.Draw(fr).rectangle((0, 0, fr.width - 1, fr.height - 1), outline=INK + (255,), width=4)
    return fr.rotate(-2.5, expand=True, resample=Image.BICUBIC)

# ---------------------------------------------------------------- script + alignment
HEAD = []
def script_tokens():
    s = open(os.path.join(MAPD, "KAHVE_SESLENDIRME_METNI.md")).read().split("## ANA VİDEO")[1].split("## SHORT 1")[0]
    toks = []; global HEAD
    for line in s.splitlines()[1:]:
        line = line.strip()
        if not line or line.startswith("---") or line.startswith("## "): continue
        head = line.startswith("### ")
        line = line.replace("### ", "").replace("—", ",")
        for k in sorted(NUMS, key=len, reverse=True): line = re.sub(r"\b" + k + r"\b", NUMS[k], line)
        for w in line.split(): toks.append(w); HEAD.append(head)
    return toks
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
WORDS = json.load(open(os.path.join(HERE, "words.json")))
NUMS = {"fifteen eleven": "1511", "fifteen fifty four": "1554", "fifteen seventy three": "1573", "fifteen eighty": "1580", "sixteen sixteen": "1616",
        "sixteen seventy": "1670", "seventeen nineteen": "1719", "sixteen fifty": "1650", "sixteen seventy five": "1675", "sixteen eighty three": "1683",
        "fifteen hundreds": "1500s", "fifteenth": "15th", "five hundred": "500", "two hundred": "200", "three thousand": "3,000", "seven": "seven"}
def align():
    st = script_tokens(); a = [norm(w) for w in st]; b = [norm(w[2]) for w in WORDS]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); times = [None] * len(st)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1): times[i1 + k] = (WORDS[j1 + k][0], WORDS[j1 + k][1])
        elif op == "replace" and j2 > j1:
            t0, t1 = WORDS[j1][0], WORDS[j2 - 1][1]
            for k in range(i2 - i1): times[i1 + k] = (t0 + (t1 - t0) * k / (i2 - i1), t0 + (t1 - t0) * (k + 1) / (i2 - i1))
    last = 0.0
    for i in range(len(times)):
        if times[i] is None: times[i] = (last, last + 0.2)
        last = times[i][1]
    return st, times, sm.ratio()
ST, TIMES, RATIO = align()
HEAD_ST = HEAD if len(HEAD) == len(ST) else [False] * len(ST)
def t_of(phrase, after=0.0):
    p = [norm(w) for w in phrase.split()]; a = [norm(w) for w in ST]
    for i in range(len(a) - len(p)):
        if a[i:i + len(p)] == p and TIMES[i][0] >= after - 0.01: return TIMES[i][0]
    raise ValueError("anchor not found: " + phrase)

# ---------------------------------------------------------------- scenes
# cam=(lon,lat,span_deg)  hi={country:..}  cities, routes=[(keys,label)], chars=[(who,face)], stamp=(lab,big[,col]), photo=key, title=(small,big)
SC = [
 ("Intro Every morning", dict(cam=(30, 28, 150), chars=[("narrator", "smile")], stamp=("EVERY DAY", "1 BILLION+ CUPS"))),
 ("To reach your cup", dict(cam=(25, 32, 70), routes=[(["mocha", "red_sea", "istanbul", "venice", "london"], None)], chars=[("narrator", "surprised")], stamp=("", "BANS · MONOPOLY · SMUGGLERS"))),
 ("This is how coffee traveled", dict(cam=(25, 32, 70), title=("EVERYDAY ORIGINS", "HOW COFFEE TRAVELED\nFROM YEMEN TO EUROPE"))),
 ("Chapter 1", dict(cam=(40, 12, 40), title=("CHAPTER 1", "THE MONKS WHO\nCOULDN'T SLEEP"))),
 ("The coffee plant grows wild", dict(cam=(38, 9, 22), hi=["Ethiopia"], cities=["kaffa"], photo="coffea", stamp=("WHERE IT GROWS WILD", "ETHIOPIA"))),
 ("You may have heard the story of Kaldi", dict(cam=(38, 9, 18), hi=["Ethiopia"], chars=[("herder", "surprised")])),
 ("It's a charming tale", dict(cam=(38, 9, 18), hi=["Ethiopia"], chars=[("herder", "smile")], stamp=("KALDI & THE GOATS", "LEGEND", RED))),
 ("The real story of coffee as a drink", dict(cam=(42, 13, 18), hi=["Ethiopia", "Yemen"], routes=[(["kaffa", "yemen_hi"], "across the Red Sea")])),
 ("In the 15th century, Sufi", dict(cam=(44, 16, 22), hi=["Yemen"], cities=["mocha"], chars=[("sufi", "sleepy")], night=True, stamp=("YEMEN", "1400s"))),
 ("They had a very practical reason", dict(cam=(44, 16, 22), hi=["Yemen"], chars=[("sufi", "smile")], night=True)),
 ("They called it qahwa", dict(cam=(44, 16, 22), hi=["Yemen"], chars=[("sufi", "smile")], stamp=("QAHWA", "= \"DARK\""))),
 ("Chapter 2", dict(cam=(43, 14, 14), title=("CHAPTER 2", "THE PORT THAT\nRULED THE WORLD"))),
 ("Yemen's farmers grew coffee", dict(cam=(44, 15, 11), hi=["Yemen"], cities=["mocha"], routes=[(["yemen_hi", "mocha"], "caravans")], chars=[("merchant2", "smile")])),
 ("For almost 200 years", dict(cam=(43.6, 14.2, 12), hi=["Yemen"], cities=["mocha"], photo="mocha", stamp=("THE WORLD'S ONLY GATEWAY", "MOCHA"))),
 ("By the early 1500s", dict(cam=(37, 24, 32), hi=["Yemen", "Saudi Arabia", "Egypt"], cities=["mocha", "mecca", "cairo"], routes=[(["mocha", "mecca", "cairo"], None)], stamp=("", "EARLY 1500s"))),
 ("Coffeehouses opened", dict(cam=(37, 24, 32), hi=["Saudi Arabia", "Egypt"], cities=["mecca", "cairo"], chars=[("merchant", "smile"), ("merchant2", "smile")], photo="ottoman_cafe")),
 ("Not everyone liked that", dict(cam=(39, 23, 24), hi=["Saudi Arabia"], cities=["mecca"], chars=[("merchant", "surprised")], stamp=("MECCA · 1511", "BANNED!", RED))),
 ("But the ban didn't last", dict(cam=(39, 23, 24), hi=["Saudi Arabia"], cities=["mecca"], chars=[("merchant", "smile")], stamp=("A FEW YEARS LATER", "LIFTED", GREEN))),
 ("Chapter 3", dict(cam=(32, 38, 18), title=("CHAPTER 3", "ISTANBUL AND THE\nWORD WE USE TODAY"))),
 ("In 1554, two merchants", dict(cam=(33, 38.5, 24), hi=["Turkey", "Syria"], cities=["aleppo", "damascus", "istanbul"], routes=[(["aleppo", "istanbul"], None), (["damascus", "istanbul"], None)],
      chars=[("merchant", "smile"), ("merchant2", "smile")], stamp=("ISTANBUL", "1554"))),
 ("It was a hit", dict(cam=(30, 40, 16), hi=["Turkey"], cities=["istanbul"], photo="ottoman_cafe", stamp=("", "\"SCHOOLS OF WISDOM\""))),
 ("And here, the drink got a new name", dict(cam=(30, 40, 16), hi=["Turkey"], cities=["istanbul"], chain=["QAHWA", "KAHVE"])),
 ("Chapter 4", dict(cam=(20, 40, 24), title=("CHAPTER 4", "VENICE TASTES THE\nDEVIL'S DRINK"))),
 ("The first European to describe coffee", dict(cam=(35, 37, 20), hi=["Syria"], cities=["aleppo"], chars=[("doctor", "surprised")], stamp=("ALEPPO", "1573"))),
 ("But the real door to Europe", dict(cam=(22, 38, 26), hi=["Italy", "Egypt"], cities=["alexandria", "venice"], routes=[(["alexandria", "med_c", "adriatic", "venice"], "by ship")], chars=[("venetian", "smile")], stamp=("VENICE", "~1580"))),
 ("At first, it was expensive", dict(cam=(12.5, 43, 16), hi=["Italy"], cities=["venice"], chars=[("pope", "surprised")], photo="clement")),
 ("There is a famous story", dict(cam=(12.5, 43, 16), hi=["Italy"], chars=[("pope", "smile")], photo="clement", stamp=("THE POPE'S BLESSING?", "LEGEND", RED))),
 ("In Italy, kahve became", dict(cam=(22, 35, 50), hi=["Yemen", "Turkey", "Italy", "United Kingdom", "France"], chain=["QAHWA", "KAHVE", "CAFFÈ", "COFFEE"])),
 ("Chapter 5", dict(cam=(45, 15, 30), title=("CHAPTER 5", "THE SECRET\nGETS OUT"))),
 ("There was just one problem", dict(cam=(45, 16, 24), hi=["Yemen"], cities=["mocha"], stamp=("ALL COFFEE CAME FROM", "YEMEN"), lock=True)),
 ("Beans were usually exported roasted", dict(cam=(45, 16, 24), hi=["Yemen"], cities=["mocha"], chars=[("merchant2", "smile")], stamp=("ROASTED BEANS", "CAN'T BE PLANTED", RED), lock=True)),
 ("Then the smuggling began", dict(cam=(20, 15, 110), hi=["Yemen", "Netherlands"], cities=["mocha", "amsterdam"],
      routes=[(["mocha", "aden_g", "cape", "w_africa", "biscay", "channel", "amsterdam"], None)], chars=[("dutch", "smile")], stamp=("AMSTERDAM", "1616"))),
 ("According to Indian tradition", dict(cam=(60, 16, 46), hi=["India", "Yemen"], cities=["mecca", "mocha", "india"], routes=[(["mecca", "mocha", "s_india", "india"], None)],
      chars=[("budan", "smile")], stamp=("HIDDEN IN HIS BEARD", "7 SEEDS"))),
 ("And the Dutch took coffee", dict(cam=(95, 4, 50), hi=["Indonesia", "India"], cities=["india", "java"], routes=[(["india", "malacca", "java"], None)], chars=[("dutch", "smile")], stamp=("JAVA COFFEE", "1719"))),
 ("The monopoly was broken", dict(cam=(60, 15, 90), hi=["Yemen", "India", "Indonesia", "Netherlands"], stamp=("", "MONOPOLY BROKEN", GREEN), lock=False, broken=True)),
 ("Chapter 6", dict(cam=(0, 51.5, 10), title=("CHAPTER 6", "PENNY\nUNIVERSITIES"))),
 ("Meanwhile, Europe was falling in love", dict(cam=(-0.7, 51.6, 4), hi=["United Kingdom"], cities=["oxford", "london"], chars=[("english", "smile")], stamp=("OXFORD ~1650 · LONDON 1652", "ENGLAND"))),
 ("For about a penny", dict(cam=(-0.5, 51.6, 4), hi=["United Kingdom"], cities=["london"], photo="lloyds", chars=[("english", "smile")], stamp=("1 PENNY", "\"PENNY UNIVERSITIES\""))),
 ("By 1675, England had", dict(cam=(-2, 53, 12), hi=["United Kingdom"], cups=True, stamp=("BY 1675", "3,000+ COFFEEHOUSES"))),
 ("Some of them changed history", dict(cam=(-0.09, 51.5, 3), hi=["United Kingdom"], cities=["london"], chars=[("insurer", "smile")], photo="lloyds", stamp=("EDWARD LLOYD'S COFFEEHOUSE", "LLOYD'S OF LONDON"))),
 ("And in Vienna", dict(cam=(15, 48, 14), hi=["Austria"], cities=["vienna"], chars=[("merchant", "smile")], stamp=("THE 1683 STORY", "MYTH?", RED))),
 ("But historians say", dict(cam=(15, 48, 14), hi=["Austria"], cities=["vienna"], chars=[("merchant2", "smile")], stamp=("JOHANNES DIODATO", "1685", GREEN))),
 ("Outro So the next time", dict(cam=(30, 28, 90), chars=[("narrator", "smile")])),
 ("Wild plants in Ethiopia", dict(cam=(30, 28, 90), hi=["Ethiopia", "Yemen", "Turkey", "Italy", "Netherlands", "United Kingdom"],
      cities=["kaffa", "mocha", "istanbul", "venice", "london"], routes=[(["kaffa", "mocha", "red_sea", "suez", "istanbul", "med_c", "venice", "london"], None)], recap=True)),
 ("It took more than 200 years", dict(cam=(30, 28, 90), hi=["Yemen", "United Kingdom"], stamp=("200+ YEARS →", "2 MINUTES"), chars=[("narrator", "smile")])),
 ("If you like the hidden stories", dict(cam=(30, 28, 90), chars=[("narrator", "smile"), ("sufi", "smile"), ("english", "smile")], wave=True, title=("EVERYDAY ORIGINS", "SUBSCRIBE\nFOR MORE"))),
]

def build_timeline():
    segs, last = [], 0.0
    for anchor, sp in SC:
        t0 = 0.0 if not segs else t_of(anchor, last)
        segs.append(dict(start=t0, **sp)); last = t0
    total = TIMES[-1][1] + 1.5
    for i, s in enumerate(segs): s["end"] = segs[i + 1]["start"] if i + 1 < len(segs) else total
    return segs, total

def captions():
    """chunks of script words with real timings"""
    out, cur, c0 = [], [], None
    skip = set()
    for i, (w, (a, b)) in enumerate(zip(ST, TIMES)):
        if HEAD_ST[i]:
            if cur: out.append((c0, TIMES[i - 1][1], " ".join(cur))); cur, c0 = [], None
            continue
        if c0 is None: c0 = a
        cur.append(w)
        if len(cur) >= 7 or re.search(r"[.,?!:]$", w) and len(cur) >= 3:
            out.append((c0, b, " ".join(cur))); cur, c0 = [], None
    if cur: out.append((c0, TIMES[-1][1], " ".join(cur)))
    return [(a, b, t.strip(",")) for a, b, t in out if not re.match(r"^(Intro|Outro|Chapter)", t)]

def render(preview=None):
    segs, total = build_timeline(); caps = captions()
    print(f"alignment ratio {RATIO:.3f}, {len(segs)} scenes, {total:.1f}s")
    voice = os.path.join(HERE, "voice_main.mp3")
    mus = os.path.join(OUT, "music.wav"); make_music(total, mus)
    mp4 = os.path.join(OUT, "coffee_main.mp4" if preview is None else "preview.mp4")
    rng_t = (0, total) if preview is None else preview
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-ss", str(rng_t[0]), "-i", voice, "-ss", str(rng_t[0]), "-i", mus,
        "-filter_complex", "[1:a]aresample=48000,highpass=f=50,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150[v];[2:a]aresample=48000,volume=0.16[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    env = voice_env(voice)
    f0, f1 = int(rng_t[0] * FPS), int(rng_t[1] * FPS); si = 0
    for fi in range(f0, f1):
        t = fi / FPS
        while si + 1 < len(segs) and segs[si + 1]["start"] <= t: si += 1
        s = segs[si]; prev = segs[si - 1] if si else s; dt = t - s["start"]; p_in = dt / max(0.01, s["end"] - s["start"])
        k = ease(dt / 1.0)
        lon = prev["cam"][0] + (s["cam"][0] - prev["cam"][0]) * k
        my = merc(prev["cam"][1]) + (merc(s["cam"][1]) - merc(prev["cam"][1])) * k
        span = math.exp(math.log(prev["cam"][2]) + (math.log(s["cam"][2]) - math.log(prev["cam"][2])) * k) * (1 - 0.04 * p_in)
        cam = Cam(lon, 0, span); cam.my = my
        his = {}
        for n in prev.get("hi", []): his[n] = 1 - ease(dt / 0.6)
        for n in s.get("hi", []): his[n] = 1.0 if n in prev.get("hi", []) else ease(dt / 0.6)
        im = draw_map(cam, his); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if s.get("night"):
            na = ease(dt / 0.8) if not prev.get("night") else 1
            d.rectangle((0, 0, W, H), fill=(20, 24, 60, int(110 * na)))
            for i in range(40):
                sx, sy = (i * 197) % W, (i * 113) % (H // 2); tw = 0.5 + 0.5 * math.sin(t * 3 + i)
                d.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(255, 255, 230, int(200 * tw * na)))
        for keys, lab in s.get("routes", []):
            draw_route(d, cam, keys, eout((dt - 0.3) / 1.6), t=t, lab=lab)
        for c in s.get("cities", []): city(d, cam, c, t)
        if s.get("recap"):
            for i, c in enumerate(["kaffa", "mocha", "mecca", "istanbul", "venice", "amsterdam", "london"]):
                if dt > 0.5 + i * 1.1: city(d, cam, c, t)
        if s.get("cups"):
            for i in range(int(min(60, dt * 25))):
                lo = -5 + (i * 37 % 70) / 10; la = 50.3 + (i * 53 % 48) / 10
                x, y = cam.xy(lo, la); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(92, 52, 30, 230), outline=(255, 255, 255, 230), width=2)
        if s.get("lock") or s.get("broken"):
            x, y = cam.xy(*P["yemen_hi"]); x += 160
            d.rounded_rectangle((x - 50, y - 20, x + 50, y + 60), 10, fill=(200, 160, 50, 255), outline=INK + (255,), width=5)
            op = 30 * eout(dt / 0.6) if s.get("broken") else 0
            d.arc((x - 32, y - 70 - op, x + 32, y - 2 - op), 180, 360, fill=INK + (255,), width=10)
        if s.get("chain"): chain(d, s["chain"], eout(dt / (0.9 * len(s["chain"]))))
        ph = s.get("photo")
        if ph and photo(ph) is not None:
            pim = photo(ph); a = eout((dt - 0.2) / 0.5) if prev.get("photo") != ph else 1.0
            if a > 0:
                x = W - pim.width - 70; y = 250 + int(40 * (1 - a))
                p2 = pim.copy(); p2.putalpha(p2.getchannel("A").point(lambda v: int(v * a))); ov.alpha_composite(p2, (x, y))
        chars = s.get("chars", [])
        for ci, (who, face) in enumerate(chars):
            sp = CH[who]; n = len(chars); cx = 260 + ci * 230; base_y = H - 70
            same = any(w == who for w, _ in prev.get("chars", [])) and si > 0
            ap = 1.0 if same else eback((dt - 0.1) / 0.5)
            y = base_y + (1 - ap) * 450 + 6 * math.sin(t * 5 + ci)
            talk = env[min(len(env) - 1, int(t * 100))] if ci == 0 else 0
            bean(d, cx, y, 0.95, sp["body"], face=face, talk=talk * 1.7, blink=((int(t * 10) + ci * 7) % 37 == 0), hat=sp.get("hat"), prop=sp.get("prop"),
                 beard=sp.get("beard", False), wave=(math.sin(t * 6) * 0.5 + 0.5) if s.get("wave") else 0)
        if s.get("stamp"):
            lab, big = s["stamp"][0], s["stamp"][1]; col = s["stamp"][2] if len(s["stamp"]) > 2 else GOLD
            a = eout((dt - 0.35) / 0.25); sc = 1 + 0.35 * (1 - eout((dt - 0.35) / 0.15))
            stamp(d, lab, big, a, sc, col, y=170 if not s.get("chain") else 170)
        if s.get("title"):
            a = eout(dt / 0.4) if not prev.get("title") or prev["title"] != s["title"] else 1
            title_card(d, s["title"][0], s["title"][1], a)
        for a0, a1, txt in caps:
            if a0 <= t < a1 + 0.1:
                f = font("xbold", 46); tw = d.textlength(txt, font=f)
                d.rounded_rectangle((W / 2 - tw / 2 - 22, H - 118, W / 2 + tw / 2 + 22, H - 52), 14, fill=(20, 16, 12, 170))
                d.text((W / 2, H - 85), txt, font=f, fill=(255, 255, 255, 255), anchor="mm"); break
        d.text((40, 40), "EVERYDAY ORIGINS", font=font("bold", 26), fill=INK + (190,), anchor="lm", stroke_width=4, stroke_fill=(255, 248, 232, 190))
        im.alpha_composite(ov); fr = im.convert("RGB")
        proc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f"frame {fi}/{f1}", end="\r", flush=True)
    proc.stdin.close(); proc.wait(); print("\n", mp4)
    # chapters + srt
    chap = [(0.0, "Intro")] + [(segs[i]["start"], s["title"][1].replace("\n", " ").title()) for i, s in enumerate(segs) if s.get("title") and s["title"][0].startswith("CHAPTER")]
    chap.append((segs[[i for i, (a, _) in enumerate(SC) if a.startswith("Outro")][0]]["start"], "Outro"))
    open(os.path.join(OUT, "chapters.txt"), "w").write("\n".join(f"{int(a // 60)}:{int(a % 60):02d} {n}" for a, n in chap) + "\n")
    def st(x): ms = int(x * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    open(os.path.join(OUT, "coffee_main_en.srt"), "w").write("".join(f"{i}\n{st(a)} --> {st(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(caps, 1)))

def voice_env(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
    a = np.abs(np.frombuffer(raw, np.float32)); n = len(a) // 80
    e = a[:n * 80].reshape(n, 80).mean(1); e = np.convolve(e, np.ones(5) / 5, "same"); return e / (e.max() + 1e-6)

def make_music(total, path):
    import soundfile as sf
    SR = 44100; n = int(total * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    bpm = 92; beat = 60 / bpm
    prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
    mel = [69, 72, 74, 72, 69, 67, 69, 64]
    for b in range(int(total / beat)):
        st = int(b * beat * SR); ch = prog[(b // 4) % 4]
        for j, nt in enumerate(ch):
            f = 440 * 2 ** ((nt - 12 - 69) / 12) if j == 0 and b % 2 == 0 else None
            if f:
                L = min(int(0.5 * SR), n - st); tt = np.arange(L) / SR; out[st:st + L] += 0.10 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5)
        if b % 2 == 1:
            nt = mel[(b // 2) % len(mel)]; f = 440 * 2 ** ((nt - 69) / 12); L = min(int(0.35 * SR), n - st); tt = np.arange(L) / SR
            out[st:st + L] += 0.05 * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7)
        L = min(int(0.05 * SR), n - st); out[st:st + L] += 0.03 * np.random.default_rng(b).standard_normal(L) * np.exp(-np.arange(L) / SR * 80)
    fade = np.minimum(1, np.minimum(t / 2, (t[-1] - t) / 3)); sf.write(path, (out * fade).astype(np.float32), SR)

if __name__ == "__main__":
    if len(sys.argv) > 2: render((float(sys.argv[1]), float(sys.argv[2])))
    else: render()

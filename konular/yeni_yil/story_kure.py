# Globe try (rejected: "beğenmedim önceki gibi haritaları tam göstersin"). Kept for reference; story.py is the flat-map version.
"""Ç8 "Who Says Happy New Year First?" on a turning 3D globe (lms/kure.py) in the kids' style. Facts and sources: metin.txt.

The user turned the flat map down ("haritalar ekranda düz bir şekilde kalıyor") and chose a spinning globe.
The whole story happens on one picture-book Earth floating in a starry night sky:
  - the globe turns like a merry-go-round; a golden midnight line stays where it is and the Earth turns under it
    (that is what really happens), so every place that passes the line lights up and gets fireworks;
  - New Year starts at Kiritimati, rolls west round the whole world, meets the zigzag date line, splits the two Samoas
    by a whole day and ends on Baker and Howland;
  - close-ups are the same globe seen from very near (crisp coastlines at any zoom).
Every point has a "New Year longitude" e: east of the date line its normal (negative) longitude, west of it the
longitude counted past 180 (Kiritimati 202.6). The front L(t) runs from 211 down to -181; e >= L is celebrating.

python story.py              -> out/yeni_yil.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C, lms.cocuk as KID, lms.kure as G
from lms.core import W, H, ease, eout, eback
from lms.cocuk import put, icon, sparkles, bubble, tag, arrow, CANDY

C.setup_map(-200.0, 220.0, 74.0, -58.0, K=20.0); KID.enable()
C.hold(0, 0, 100)                                  # the flat map camera is not used
S = C.Story(HERE); TOTAL = S.total
_WT = S.WT
def WT(w, n=1, end=False): return _WT(w, n, end)

# ------------------------------------------------------------------ places (true longitudes)
KIRI = (-157.4, 1.9)                 # Kiritimati
SAMOA = (-171.85, -13.85)            # Upolu
ASAM = (-170.7, -14.3)               # Tutuila
BAKER = (-176.48, 0.19)              # Baker Island
HOWL = (-176.62, 0.81)               # Howland Island
NZ, AUS, ASIA, AFR, EUR, AMER = (174.0, -41.0), (134.0, -25.0), (100.0, 32.0), (22.0, 5.0), (12.0, 48.0), (-90.0, 20.0)

# the date line (lon + 360 east of 180): pockets keep Baker and Howland east of it, Kiribati's Phoenix and Line Islands
# west of it, and the line runs between Samoa and American Samoa
DL = [(180, 90), (180, 68), (191, 67), (191, 65.5), (170, 52), (180, 47.5), (180, -1.0), (191, -1.0), (191, 6.0), (210, 6.0),
      (210, -11.5), (188.75, -11.5), (188.75, -15.5), (187.5, -16.5), (187.5, -45), (180, -52), (180, -90)]
WEST_P = np.array(DL + [(60, -90), (60, 90)], float)
def in_west(x, y):
    ins = np.zeros(len(x), bool); P = WEST_P; n = len(P)
    for i in range(n):
        x0, y0 = P[i]; x1, y1 = P[(i + 1) % n]
        if y0 == y1: continue
        ins ^= ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return ins

# ------------------------------------------------------------------ the New Year front
LK = [(0.0, 999), (WT("Kiritimati,") - 0.05, 999), (WT("Kiritimati,") - 0.04, 211.0), (WT("Kiritimati,") + 0.75, 201.5), (WT("Then") - 0.2, 190.0),
      (WT("Zealand,"), 176.0), (WT("Australia,"), 154.0), (WT("Asia,"), 128.0), (WT("Africa,"), 45.0), (WT("Europe!"), 10.0),
      (WT("Hour"), -5.0), (WT("Then", 2), -25.0), (WT("Americas"), -60.0), (WT("party."), -120.0), (WT("Line."), -150.0),
      (WT("almost", 2) - 0.3, -160.0), (WT("whole", 2) - 0.1, -168.0), (WT("whole", 2) + 0.4, -172.0),
      (WT("Howland.") + 0.2, -175.6), (WT("seabirds") - 0.1, -177.4), (WT("seabirds") + 0.5, -181.0), (WT("seabirds") + 1.2, -200.0), (TOTAL + 1, -200.0)]
def L(t):
    for (a, la), (b, lb) in zip(LK, LK[1:]):
        if a <= t <= b:
            if la > 900 or lb > 900: return 999.0 if t < b else lb
            return la + (lb - la) * ease((t - a) / max(1e-6, b - a))
    return LK[-1][1]
def e_of(lon, lat):
    p = np.mod(np.asarray(lon, float), 360.0)
    e = np.where(p < 150, p, p - 360.0)
    band = (p >= 150) & (p <= 230)
    if band.any():
        e[band] = np.where(in_west(p[band], np.asarray(lat, float)[band]), p[band], p[band] - 360.0)
    return e
_LT = {}
def lit_time(lon, lat):
    key = (round(lon, 2), round(lat, 2))
    if key not in _LT:
        e = e_of(np.array([lon]), np.array([lat]))[0]; _LT[key] = None
        for i in range(int(TOTAL * 20)):
            if L(i / 20) <= e: _LT[key] = i / 20; break
    return _LT[key]

# ------------------------------------------------------------------ globe camera
# keys: (t, lon, lat, R, cy, mode); lon is unwrapped on purpose (a spin of -360 turns the globe once).
# FOLLOW windows: the globe turns with the front, so the midnight line stays at the same place on screen.
def HZ(lon, lat, R, yp=900.0, yl=250.0):
    """a close-up that still shows the Earth's curve: the place sits at y=yp, the horizon (the globe's top edge) at y=yl"""
    d = math.degrees(math.asin(max(0.0, min(0.99, (R + yl - yp) / R))))
    return lon, lat - d, R, yl + R
GLOBE = 440.0; CY0 = 780.0
FRONT_OFF = 28.0                      # the midnight line sits this many degrees left (west) of the globe's centre
def follow_lon(t): return L(t) + FRONT_OFF
T_ROLL0, T_ROLL1 = WT("Then") - 0.3, WT("party.") + 0.4
GK = [(0.0, 150.0, 12.0, GLOBE * 0.94, CY0, "lin"), (2.4, 150.0, 12.0, GLOBE, CY0, "ease"),
      (WT("Our") - 0.1, 150.0, 12.0, GLOBE, CY0, "lin"),
      (WT("As") - 0.1, -30.0, 12.0, GLOBE, CY0, "spin"),                      # merry-go-round: half a turn
      (WT("So") - 0.1, -150.0, 12.0, GLOBE, CY0, "lin"),                      # keeps turning while midnight sweeps
      (WT("travels!") - 0.2, -190.0, 8.0, GLOBE, CY0, "ease"),
      (WT("travels!") + 1.4, *HZ(KIRI[0], KIRI[1], 3200.0), "zoom"),
      (T_ROLL0, *HZ(KIRI[0] - 1.5, KIRI[1], 3200.0), "lin"),
      (WT("Zealand,") - 0.1, follow_lon(WT("Zealand,") - 0.1) - 360.0, -12.0, 520.0, 820.0, "zoom"),
      ("FOLLOW",),
      (T_ROLL1, follow_lon(T_ROLL1) - 360.0, 8.0, 520.0, 820.0, "lin"),
      (WT("There's") + 0.5, *HZ(-178.0 - 360.0, 2.0, 1500.0, yp=950.0), "zoom"),
      (WT("Samoa") - 1.0, *HZ(-178.5 - 360.0, 2.0, 1500.0, yp=950.0), "lin"),
      (WT("Samoa") + 0.3, *HZ(SAMOA[0] + 0.6 - 360.0, -14.1, 9000.0), "zoom"),
      (WT("And", 4) - 0.2, *HZ(SAMOA[0] + 0.45 - 360.0, -14.1, 9000.0), "lin"),
      (WT("Two") - 0.05, *HZ(-176.55 - 360.0, 0.5, 6000.0), "zoom"),
      (WT("watch.", end=True) + 0.05, *HZ(-176.7 - 360.0, 0.5, 6000.0), "lin"),
      (WT("first", 4) + 0.3, -176.55 - 360.0, 10.0, GLOBE, CY0, "zoom"),
      (WT("world!", 2) + 0.3, -176.55 - 720.0, 10.0, GLOBE, CY0, "spin"),           # one whole turn round the lit world
      (TOTAL + 1, -176.55 - 760.0, 10.0, GLOBE, CY0, "lin")]
def _smooth(u): return u * u * u * (u * (u * 6 - 15) + 10)
def gcam(t):
    keys = GK; i_f = next(i for i, k in enumerate(keys) if k[0] == "FOLLOW")
    if T_ROLL0 <= t and keys[i_f - 1][0] <= t <= keys[i_f + 1][0]:
        a, b = keys[i_f - 1], keys[i_f + 1]; u = (t - a[0]) / (b[0] - a[0])
        lat = a[2] + (b[2] - a[2]) * _smooth(u)
        return G.Cam(follow_lon(t) - 360.0, lat, a[3] * (1 + 0.012 * math.sin(2 * math.pi * t / 5.3)), W / 2, a[4])
    ks = [k for k in keys if k[0] != "FOLLOW"]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]: break
    else: a = b = ks[-1]
    u = (t - a[0]) / max(1e-6, b[0] - a[0]); mode = b[5]
    k = u if mode in ("lin",) else (u if mode == "spin" and False else _smooth(u))
    if mode == "zoom":          # zoom on a log scale; the centre moves early when zooming in, late when zooming out
        kin = b[3] > a[3]; kc = _smooth(min(1, u * 1.6)) if kin else _smooth(max(0, u * 1.6 - 0.6))
        lon = a[1] + (b[1] - a[1]) * kc; lat = a[2] + (b[2] - a[2]) * kc
        R = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * _smooth(u))
    else:
        lon = a[1] + (b[1] - a[1]) * k; lat = a[2] + (b[2] - a[2]) * k
        R = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * k)
    ka = _smooth(u) if mode == "zoom" else k
    top = (a[4] - a[3]) + ((b[4] - b[3]) - (a[4] - a[3])) * ka; cy = top + R
    # gentle breathing so the camera never stands still
    R *= 1 + 0.012 * math.sin(2 * math.pi * t / 5.3)
    return G.Cam(lon, lat, R, W / 2, cy)
NOW = {"cam": None}
def P(lon, lat):
    """screen point of a place on the globe and how much it faces us (0 at the edge, 1 in the middle; <0 behind)"""
    cam = NOW["cam"]; x, y, f = G.proj(cam, lon, lat)
    lo, la = math.radians(lon), math.radians(lat)
    z = float(np.dot([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)], cam.c))
    return float(x), float(y), z

# ------------------------------------------------------------------ sky and globe
_SKY = None
def sky(t):
    global _SKY
    if _SKY is None:
        y = np.linspace(0, 1, H)[:, None, None]
        top, bot = np.array([28, 30, 78], np.float32), np.array([86, 56, 128], np.float32)
        g = top * (1 - y) + bot * y
        _SKY = np.repeat(g, W, axis=1).astype(np.uint8)
    im = Image.fromarray(_SKY).convert("RGBA"); d = ImageDraw.Draw(im)
    r = np.random.default_rng(7)
    for i in range(140):
        x, y, s = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4.5)
        tw = 0.55 + 0.45 * math.sin(t * r.uniform(1.5, 3.5) + i)
        c = int(170 + 85 * tw)
        if s > 3.6:      # a few chunky candy stars
            d.polygon([(x, y - s * 2.2), (x + s * 0.6, y - s * 0.6), (x + s * 2.2, y), (x + s * 0.6, y + s * 0.6), (x, y + s * 2.2),
                       (x - s * 0.6, y + s * 0.6), (x - s * 2.2, y), (x - s * 0.6, y - s * 0.6)], fill=(255, 236, 170, c))
        else: d.ellipse((x - s / 2, y - s / 2, x + s / 2, y + s / 2), fill=(255, 255, 255, c))
    return im

def shade_fn(t):
    lt = L(t)
    def f(lon, lat, rgb, inside):
        cam = NOW["cam"]
        e = np.full(lon.shape, -999.0, np.float32)
        e[inside] = e_of(lon[inside], lat[inside])
        lit = (e >= lt).astype(np.float32)
        if lt < 900:      # soften the edge a little (a few px on screen)
            lit = np.asarray(Image.fromarray((lit * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255
        m = lit[..., None]
        lum = rgb.mean(axis=2, keepdims=True)
        dark = 0.42 * rgb + 0.58 * (lum * np.array([0.40, 0.44, 0.78], np.float32) + np.array([16, 20, 54], np.float32))
        warm = np.minimum(255, rgb * np.array([1.05, 1.0, 0.92], np.float32) + np.array([12, 8, 0], np.float32))
        out = dark * (1 - m) + warm * m
        if lt < 900:      # golden glow along the front, about 22 px wide at the centre of the view
            sig = 22.0 / cam.ppd
            vis = max(1 - ease((t - WT("whole", 2) - 0.6) / 0.4), ease((t - WT("Howland.")) / 0.3)) * ease((t - WT("Kiritimati,") + 0.05) / 0.4)
            vis *= 1 - ease((t - WT("seabirds") - 0.5) / 0.5)
            g = (np.exp(-((e - lt) / sig) ** 2) * vis * inside)[..., None]
            out = out * (1 - 0.6 * g) + g * 0.6 * np.array([255, 200, 90], np.float32)
        return out
    return f

def midnight_arc(fr, cam, t, a):
    """the golden midnight meridian at a fixed place on screen (FRONT_OFF west of the centre)"""
    if a <= 0: return
    lon = cam.lon - FRONT_OFF
    for seg in G.polyline(cam, [(lon, la) for la in range(-88, 89, 4)], n=2):
        if len(seg) > 1:
            d = ImageDraw.Draw(fr)
            d.line(seg, fill=(255, 214, 110, int(120 * a)), width=26, joint="curve")
            d.line(seg, fill=(255, 236, 170, int(255 * a)), width=8, joint="curve")

def dateline(fr, cam, t, t0, a=1.0):
    p = ease((t - t0) / 1.2)
    if p <= 0 or a <= 0: return
    pts = [(lo - 360.0 if lo > 180 else lo, la) for lo, la in DL]
    n = int(len(pts) * p * 8); d = ImageDraw.Draw(fr); col = CANDY["yellow"] + (int(255 * a),)
    k = 0
    for seg in G.polyline(cam, pts, n=8):
        for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
            k += 1
            if k > n: return
            L_ = math.hypot(x1 - x0, y1 - y0); m = max(1, int(L_ / 28))
            for i in range(m):
                v0, v1 = i / m, (i + 0.55) / m
                d.line([(x0 + (x1 - x0) * v0, y0 + (y1 - y0) * v0), (x0 + (x1 - x0) * v1, y0 + (y1 - y0) * v1)], fill=col, width=10)

def scene(t):
    C.NOW["t"] = t; C.REG.clear()
    cam = gcam(t); NOW["cam"] = cam
    fr = sky(t)
    gk = max(0.0, min(1.0, (5000.0 - cam.R) / 3500.0))
    if gk > 0:            # a soft glow behind the globe, fading out smoothly in the close-ups
        gl = Image.new("L", (W, H), 0); dg = ImageDraw.Draw(gl); r = cam.R + min(cam.R * 0.12, 70)
        dg.ellipse((cam.cx - r, cam.cy - r, cam.cx + r, cam.cy + r), fill=int(90 * gk))
        gl = gl.filter(ImageFilter.GaussianBlur(min(cam.R * 0.08, 40)))
        fr.paste(Image.new("RGBA", (W, H), (150, 190, 255, 255)), (0, 0), gl)
    if WT("As") - 0.1 <= t < WT("So") + 0.2:      # the moon crosses the sky behind the globe
        u = ease((t - WT("As")) / (WT("another.") - WT("As") + 0.4))
        icon(fr, "moon", W + 120 - (W + 240) * u, cam.cy - 60 - 120 * math.sin(u * math.pi), 210, WT("As") - 0.1, WT("So"), bob=4)
    g, lon, lat, inside = G.render(cam, (W, H), shade=shade_fn(t))
    fr.alpha_composite(g); G.outline(fr, cam)
    # the midnight line on show while the globe turns (before New Year starts, and while it rolls round the world)
    a = glowk(t, WT("midnight") - 0.2, WT("travels!") - 0.2) + glowk(t, WT("Zealand,") + 0.1, T_ROLL1 - 0.3)
    midnight_arc(fr, cam, t, min(1, a))
    if WT("zigzag") - 0.3 <= t < WT("watch.", end=True) + 0.3:
        dateline(fr, cam, t, WT("zigzag") - 0.2, a=1 - 0.5 * ease((t - WT("Two")) / 0.3) - 0.5 * ease((t - WT("watch.", end=True)) / 0.3))
    elif WT("Kiritimati,") - 0.2 <= t < T_ROLL0 + 0.6:
        dateline(fr, cam, t, -10, a=0.5 * glowk(t, WT("Kiritimati,") - 0.2, T_ROLL0 + 0.2))
    return fr

# ------------------------------------------------------------------ helpers
def glowk(t, a, b, fade=0.3): return ease((t - a) / fade) * (1 - ease((t - b) / fade))
def fw(fr, x, y, h, t0, n=3, gap=1.25, t1=1e9):
    t = C.NOW["t"]
    for k in range(n):
        ds = t - (t0 + k * gap)
        if not (0 <= ds < 1.1) or t0 + k * gap > t1: continue
        s = h * (0.3 + 0.7 * eout(ds / 0.4)); al = 1 - ease((ds - 0.55) / 0.5)
        im = C.spr("firework").resize((max(2, int(s)), max(2, int(s))), Image.BICUBIC)
        if al < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
        xx, yy = x, min(y, 1320 - im.height / 2)
        if yy + im.height / 2 > 950: xx = min(xx, 920 - im.width / 2)
        C.paste(fr, im, xx - im.width / 2, yy - im.height / 2)
def fw_place(fr, lon, lat, h, seed=0, n=3, gap=1.2, dy=-40):
    """fireworks over a place on the globe, from the moment midnight reaches it (only on the side facing us)"""
    t0 = lit_time(lon, lat)
    if t0 is None or C.NOW["t"] < t0: return
    x, y, z = P(lon, lat)
    if z > 0.25: fw(fr, x + 30 * math.sin(seed * 2.3), y + dy - h * 0.3, h * (0.55 + 0.45 * z), t0 + 0.1 + 0.15 * (seed % 3), n=n, gap=gap)
def date_card(fr, x, y, h, top, num, t0, t1=1e9):
    p = icon(fr, "calendar", x, y, h, t0, t1, bob=3)
    if p is None: return
    d = ImageDraw.Draw(fr); k = min(1, eback((C.NOW["t"] - t0) / 0.3))
    d.text((x - h * 0.08, y - h * 0.08), top, font=C.nunito(int(h * 0.15 * k)), fill=(214, 70, 92), anchor="mm")
    d.text((x - h * 0.08, y + h * 0.13), num, font=C.nunito(int(h * 0.30 * k)), fill=KID.PLUM, anchor="mm")
def tag_w(text, size): return ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=C.nunito(size)) + 64
def safe_x(x, y, text, size):
    w = tag_w(text, size); x = max(x, 24 + w / 2)
    return min(x, 920 - w / 2) if y + size > 950 else min(x, W - 24 - w / 2)
def on_top(cam, dy=0):
    """screen point standing on top of the globe"""
    return [cam.cx, cam.cy - cam.R + 26 + dy]

# ------------------------------------------------------------------ labels
ROLL = [("Zealand,", "NEW ZEALAND", NZ), ("Australia,", "AUSTRALIA", AUS), ("Asia,", "ASIA", ASIA), ("Africa,", "AFRICA", AFR), ("Europe!", "EUROPE", EUR)]
def labels(fr, t):
    cam = NOW["cam"]
    if WT("Kiritimati,") - 0.05 <= t < T_ROLL0 + 0.2:
        x, y, z = P(*KIRI); tag(fr, safe_x(x, y + 120, "KIRITIMATI", 58), y + 120, "KIRITIMATI", "yellow", t - WT("Kiritimati,") + 0.05, size=58, out=T_ROLL0 - WT("Kiritimati,"))
    for i, (w, txt, pl) in enumerate(ROLL):
        t0 = (WT("New", 3) if i == 0 else WT(w)) - 0.05; t1 = max(t0 + 1.7, WT("Hour") + 0.3 if i == 4 else 0)
        if t0 <= t < t1 + 0.3:
            x, y, z = P(*pl)
            if z > 0.1:
                y = min(max(y + 90, 300), 1250); tag(fr, safe_x(x, y, txt, 56), y, txt, "yellow", t - t0, size=56, out=t1 - t0)
    if WT("Americas") - 0.1 <= t < WT("But") - 0.1:
        x, y, z = P(-75, 15); y = min(max(y + 60, 300), 1250)
        tag(fr, safe_x(x, y, "THE AMERICAS", 56), y, "THE AMERICAS", "yellow", t - WT("Americas") + 0.1, size=56, out=WT("But") - 0.35 - WT("Americas"))
    if WT("International") - 0.1 <= t < WT("Samoa") - 0.9:
        tag(fr, W / 2, 300, "INTERNATIONAL DATE LINE", "yellow", t - WT("International") + 0.1, size=50, out=WT("Samoa") - 1.15 - WT("International"))
    if WT("Samoa") + 0.1 <= t < WT("And", 4) + 0.1:
        x, y, z = P(*SAMOA); x -= 90; tag(fr, safe_x(x - 40, y + 150, "SAMOA", 50), y + 150, "SAMOA", "mint", t - WT("Samoa") - 0.1, size=50, out=WT("And", 4) - 0.45 - WT("Samoa") - 0.1)
        x, y, z = P(*ASAM); x += 90; dlx = P(-171.25, -14.3)[0]; yy = y + 230
        wA = tag_w("AMERICAN SAMOA", 34)
        tag(fr, min(920 - wA / 2, max(dlx + wA / 2 + 14, x + 30)), yy, "AMERICAN SAMOA", "coral", t - WT("American") - 0.05, size=34, out=WT("And", 4) - 0.45 - WT("American") + 0.05)
    OFF = WT("watch.", end=True) - 0.05
    if WT("Baker") - 0.1 <= t < OFF:
        x, y, z = P(*BAKER); x += 130; y += 40; tag(fr, x, y + 120, "BAKER", "mint", t - WT("Baker") + 0.1, size=48, out=OFF - 0.3 - WT("Baker") + 0.1)
    if WT("Howland.") - 0.1 <= t < OFF:
        x, y, z = P(*HOWL); x -= 130; tag(fr, safe_x(x, y + 120, "HOWLAND", 48), y + 120, "HOWLAND", "mint", t - WT("Howland.") + 0.1, size=48, out=OFF - 0.3 - WT("Howland.") + 0.1)

# ------------------------------------------------------------------ characters and props
CITIES = [NZ, AUS, (151, -34), ASIA, (116, 40), (139.7, 35.7), (77, 28), (90, 45), (105, 15), AFR, (31, 30), (28, -26), (40, 0), (55, 25), (60, 50),
          EUR, (2.3, 48.9), (-0.1, 51.5), (37.6, 55.7), (-3.7, 40.4), (15, 60), (-43, -22), (-74, 40.7), (-99, 19.4), (-118, 34), (-58, -34.6),
          (-79, 43.7), (-47, -15), (-70, -15), (-87, 41.8), (-123, 49), (-106, 35)]
def characters(fr, t):
    cam = NOW["cam"]
    whole = cam.R < 700
    # hook: who says it first? (the bear stands on top of the globe)
    if whole:
        p = put(fr, "bear_horn", on_top(cam), 0, 0, 300, 0.0, WT("Look") - 0.1, leave="swap")
        if p and t >= 0.5: bubble(fr, p[0] + 100, p[1] + 10, "?", t - 0.5, size=90, out=WT("Look") - 0.65)
        put(fr, "bear_point", on_top(cam), 0, 0, 300, WT("Look") - 0.1, WT("Our") - 0.1, enter="swap", leave="swap")
        put(fr, "bear_amazed", on_top(cam), 0, 0, 300, WT("Our") - 0.1, WT("As") - 0.1, enter="swap", leave="swap")
        put(fr, "bear_yawn", on_top(cam), 0, 0, 300, WT("As") - 0.1, WT("So") - 0.1, enter="swap", leave="swap")
        put(fr, "bear_puzzled", on_top(cam), 0, 0, 300, WT("So") - 0.1, WT("It", 2) - 0.1, enter="swap", leave="swap")
        put(fr, "bear_jump", on_top(cam), 0, 0, 310, WT("It", 2) - 0.1, WT("travels!") + 0.6, enter="swap", hop=10)
    # merry-go-round: two curved arrows round the turning globe
    k = glowk(t, WT("spins") - 0.1, WT("As") + 0.1)
    if k > 0:
        for j, (yk, rr) in enumerate(((0.36, 1.10), (0.20, 1.06))):
            ph = ((t - WT("spins")) * 0.5 + j * 0.5) % 1.0
            a0 = math.radians(160 - 140 * ph); a1 = a0 - math.radians(45)
            pts = [(cam.cx + cam.R * rr * math.cos(a0 + (a1 - a0) * i / 10), cam.cy + cam.R * (0.25 + yk) * math.sin(a0 + (a1 - a0) * i / 10) + cam.R * 0.25) for i in range(11)]
            arrow(fr, pts[0], pts[-1], CANDY["white"], prog=k * min(1, ph * 5) * (1 - ease((ph - 0.85) / 0.15)), w=18, head=44)
    # midnight sweeps across: the moon, the clock striking twelve
    if WT("As") - 0.1 <= t < WT("So") + 0.2:
        u = ease((t - WT("As")) / (WT("another.") - WT("As") + 0.4))
        icon(fr, "clock", 170, 1180, 240, WT("midnight") - 0.1, WT("So") - 0.1, rock=8.0 if t < WT("midnight") + 0.8 else 0.0)
    if WT("travels!") - 0.1 <= t < WT("travels!") + 1.2:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        arrow(lay, (W - 140, 1200), (140, 1200), CANDY["yellow"], prog=ease((t - WT("travels!") + 0.1) / 0.6), w=26, head=64)
        fa = 1 - ease((t - WT("travels!") - 0.9) / 0.3)
        if fa < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fa)))
        fr.alpha_composite(lay)
    # Kiritimati: the very first cheers
    if WT("travels!") + 1.0 <= t < T_ROLL0 + 0.7:
        x, y, z = P(*KIRI)
        icon(fr, "island", x, y - 20, 230, WT("travels!") + 1.0, T_ROLL0 + 0.3, bob=2)
        put(fr, "kidA_cheer", [x, y - 50], 0, 0, 280, WT("Kiritimati,") + 0.2, T_ROLL0 + 0.3, hop=8)
        fw(fr, x - 230, y - 560, 300, WT("Kiritimati,") + 0.3, n=4, gap=1.0); fw(fr, x + 230, y - 470, 240, WT("Kiritimati,") + 0.8, n=3, gap=1.1)
        if t >= WT("first", 2) - 0.1: sparkles(fr, x, y - 360, t - WT("first", 2) + 0.1, n=10, r=200)
    # midnight rolls west round the world: fireworks wherever it has been
    if T_ROLL0 <= t < WT("But") + 0.3:
        for i, (lo, la) in enumerate(CITIES): fw_place(fr, lo, la, 200, seed=i, n=3, gap=1.1)
    if T_ROLL0 + 0.3 <= t < WT("But") + 0.1:
        if cam.R < 800:
            put(fr, "bear_horn", on_top(cam), 0, 0, 250, WT("Zealand,") + 0.2, WT("Then", 2) - 0.1, leave="swap")
            put(fr, "bear_thumbs", on_top(cam), 0, 0, 250, WT("Then", 2) - 0.1, WT("But") - 0.2, enter="swap")
    # the funny part: the zigzag line, the calendar jumps a whole day
    put(fr, "bear_puzzled", [150, 1340], 0, 0, 270, WT("But") + 0.1, WT("Cross") - 0.1, enter="drop", leave="swap")
    put(fr, "bear_amazed", [150, 1340], 0, 0, 270, WT("Cross") - 0.1, WT("Samoa") - 0.9, enter="swap")
    if WT("Cross") - 0.1 <= t < WT("Samoa") - 0.6:
        flip = WT("jumps") - 0.05
        date_card(fr, W / 2 + 160, 640, 330, "DEC" if t < flip else "JAN", "31" if t < flip else "1", WT("Cross") - 0.1, WT("Samoa") - 1.0)
        if t >= flip: sparkles(fr, W / 2 + 160, 580, t - flip, n=10, r=220)
    # Samoa and American Samoa: close neighbours, a whole day apart
    if WT("Samoa") - 0.2 <= t < WT("And", 4) + 0.3:
        sx, sy, _ = P(*SAMOA); ax, ay, _ = P(*ASAM); sx -= 90; ax += 90
        icon(fr, "island", sx - 30, sy + 40, 190, WT("Samoa") - 0.1, WT("And", 4) - 0.2, bob=2)
        icon(fr, "island", ax + 10, ay + 30, 190, WT("American") - 0.25, WT("And", 4) - 0.2, bob=2)
        put(fr, "kidA_wave", [sx - 30, sy + 30], 0, 0, 260, WT("Samoa") + 0.1, WT("So", 2) - 0.1, leave="swap")
        put(fr, "kidA_cheer", [sx - 30, sy + 30], 0, 0, 260, WT("So", 2) - 0.1, WT("And", 4) - 0.2, enter="swap", hop=8)
        put(fr, "kidB_wave", [ax + 10, ay + 20], 0, 0, 260, WT("American") - 0.05, WT("American", 2) - 0.1, leave="swap")
        put(fr, "kidB_shock", [ax + 10, ay + 20], 0, 0, 260, WT("American", 2) - 0.1, WT("whole", 2) + 0.4, enter="swap", leave="swap")
        put(fr, "kidB_wave", [ax + 10, ay + 20], 0, 0, 260, WT("whole", 2) + 0.4, WT("And", 4) - 0.2, enter="swap", hop=8)
        if WT("cheers", 2) - 0.1 <= t:
            date_card(fr, sx - 60, sy - 430, 230, "JAN", "1", WT("cheers", 2) - 0.1, WT("And", 4) - 0.3)
            fw(fr, sx + 10, sy - 640, 230, WT("cheers", 2), n=2, gap=0.8)
        if WT("American", 2) - 0.1 <= t:
            flip = WT("whole", 2) + 0.35
            date_card(fr, ax + 40, ay - 420, 230, "DEC" if t < flip else "JAN", "31" if t < flip else "1", WT("American", 2) - 0.1, WT("And", 4) - 0.3)
            if t >= flip: fw(fr, ax + 60, ay - 640, 230, flip, n=3, gap=1.1)
    # the very last place: two empty islands, only seabirds
    OFF = WT("watch.", end=True) - 0.05
    if WT("And", 4) - 0.2 <= t < OFF + 0.3:
        bx, by, _ = P(*BAKER); hx, hy, _ = P(*HOWL); bx += 130; hx -= 130; by += 40
        icon(fr, "island", hx, hy, 170, WT("Two") + 0.1, OFF, bob=2)
        icon(fr, "island", bx, by, 170, WT("Two") + 0.3, OFF, bob=2)
        put(fr, "bird_group", [hx + 10, hy - 40], 0, 0, 200, WT("seabirds") - 0.1, OFF, hop=5)
        put(fr, "bird_cheer", [bx + 10, by - 40], 0, 0, 190, WT("seabirds") + 0.05, OFF, hop=6)
        if t < WT("seabirds") - 0.1: icon(fr, "moon", W - 220, 330, 200, WT("very", 2) - 0.1, WT("seabirds") - 0.3, bob=4)
        fw(fr, bx - 260, by - 470, 220, WT("seabirds") + 0.3, n=1); fw(fr, hx + 270, hy - 420, 200, WT("watch.") - 0.5, n=1)
    # first cheer to the last: a loop all the way round the globe, more than a day
    if WT("first", 4) - 0.1 <= t < WT("So", 3) + 0.2 and whole:
        k = ease((t - WT("takes") + 0.1) / 1.8) * (1 - ease((t - WT("So", 3) + 0.4) / 0.4))
        if k > 0:
            pts = [(cam.cx + (cam.R + 70) * math.cos(-math.pi / 2 - 2 * math.pi * 0.92 * i / 40 * k),
                    cam.cy + (cam.R + 70) * math.sin(-math.pi / 2 - 2 * math.pi * 0.92 * i / 40 * k)) for i in range(41)]
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).line(pts[:-2], fill=CANDY["yellow"] + (255,), width=20, joint="curve")
            arrow(lay, pts[-3], pts[-1], CANDY["yellow"], prog=1, w=20, head=50)
            fade = 1 - ease((t - WT("So", 3) + 0.4) / 0.4)
            if fade < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fade)))
            fr.alpha_composite(lay)
        icon(fr, "clock", 190, 250, 200, WT("more") - 0.1, WT("So", 3) - 0.1, spin=-360.0 if t < WT("world!", 2) + 0.4 else 0.0, bob=0)
        for i, (lo, la) in enumerate(CITIES[::3]):
            x, y, z = P(lo, la)
            if z > 0.3: fw(fr, x, y - 50, 160 * z, WT("first", 4) + 0.3 * i, n=4, gap=1.3)
    # so when is it YOUR turn?
    if WT("So", 3) - 0.15 <= t:
        top = cam.cy - cam.R + 26
        icon(fr, "bear_point", cam.cx, top - 160, 320, WT("So", 3) - 0.15, TOTAL + 1, bob=0)
        p = (cam.cx, top - 320)
        if t >= WT("turn?") - 0.1: bubble(fr, p[0] + 130, p[1] + 10, "?", t - WT("turn?") + 0.1, size=90)
        icon(fr, "balloons", 170, 1150, 280, WT("when") - 0.1, TOTAL + 1, bob=8)
        icon(fr, "confetti", 850, 640, 240, WT("your") - 0.1, TOTAL + 1, bob=5)
        fw(fr, 230, 330, 280, WT("your") - 0.1, n=2, gap=0.9)

def frame(t):
    fr = scene(t)
    characters(fr, t); labels(fr, t)
    C.caption(fr, t)
    return fr.convert("RGB")

class Sfx(KID.Sfx):
    def sig(s, kind, d=None):
        if kind == "fw":                              # a soft whistle up, then a sparkly crackle (child-friendly, not loud)
            SR = s.SR; up = s.T(0.35); f = 600 + 1400 * up / 0.35; ph = 2 * np.pi * np.cumsum(f) / SR
            w = 0.04 * np.sin(ph) * np.minimum(1, up / 0.05)
            cr = np.zeros(int(0.7 * SR), np.float32); r = np.random.default_rng(int(s.r.integers(1e6)))
            for k in r.uniform(0, 0.55, 40):
                i = int(k * SR); L_ = min(int(0.012 * SR), len(cr) - i); cr[i:i + L_] += r.uniform(0.02, 0.06) * r.standard_normal(L_) * np.exp(-np.arange(L_) / SR * 300)
            cr *= np.exp(-np.arange(len(cr)) / SR * 3)
            return np.concatenate([w, cr]).astype(np.float32)
        return super().sig(kind, d)

def audio():
    s = Sfx(TOTAL)
    s.add("pop2", 0.0, 0.8); s.add("boing", 0.5, 0.4); s.add("pop2", WT("Look") - 0.1, 0.7)
    s.add("pop2", WT("Our") - 0.1, 0.9); s.add("wobble", WT("spins"), 0.4, d=2.0); s.add("whoosh", WT("spins") - 0.3, 0.4, d=3.0)
    s.add("whoosh", WT("As"), 0.35, d=4.0); s.add("ding", WT("midnight"), 0.6)
    s.add("pop2", WT("So") - 0.1, 0.7); s.add("boing", WT("It", 2), 0.4); s.add("whoosh", WT("travels!") - 0.1, 0.6, d=1.8)
    s.add("twinkle", WT("first", 2) - 0.1, 0.9)
    for k in (0.3, 1.3, 2.3): s.add("fw", WT("Kiritimati,") + k, 0.8)
    s.add("whoosh", T_ROLL0, 0.4, d=1.6)
    for w in ("Zealand,", "Australia,", "Asia,", "Africa,", "Europe!"): s.add("fw", WT(w) - 0.05, 0.7)
    for k in (0.0, 0.6, 1.2, 1.9, 2.5): s.add("fw", WT("Hour") + k, 0.6)
    s.add("fw", WT("Americas") + 0.3, 0.7); s.add("fw", WT("party.") + 0.1, 0.6)
    s.add("whoosh", WT("But") - 0.1, 0.35, d=1.6); s.add("slideup", WT("zigzag") - 0.2, 0.15, d=1.2); s.add("pop2", WT("Cross") - 0.1, 0.7)
    s.add("ding", WT("jumps") - 0.05, 0.6); s.add("twinkle", WT("day!"), 0.8)
    s.add("whoosh", WT("Samoa") - 1.0, 0.4, d=1.2); s.add("pop2", WT("Samoa") + 0.1, 0.7); s.add("pop2", WT("American") - 0.05, 0.7)
    s.add("fw", WT("cheers", 2), 0.8); s.add("boing", WT("almost", 2), 0.4)
    s.add("fw", WT("whole", 2) + 0.4, 0.8); s.add("twinkle", WT("later!"), 0.8)
    s.add("whoosh", WT("And", 4) - 0.2, 0.4, d=1.6); s.add("pop2", WT("Two") + 0.1, 0.7); s.add("pop2", WT("seabirds") - 0.1, 0.8)
    s.add("fw", WT("seabirds") + 0.3, 0.6); s.add("fw", WT("watch.") - 0.5, 0.5)
    s.add("whoosh", WT("watch.", end=True) - 0.2, 0.45, d=2.0); s.add("slideup", WT("takes") - 0.1, 0.35, d=1.2); s.add("spin", WT("more") - 0.1, 0.2, d=1.5)
    for k in (0.3, 1.0, 1.8, 2.6): s.add("fw", WT("first", 4) + k, 0.5)
    s.add("pop2", WT("So", 3) - 0.15, 0.8); s.add("fw", WT("your") - 0.1, 0.8); s.add("twinkle", WT("turn?"), 0.9)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "yeni_yil")

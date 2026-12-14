# The first, flat-map version of this story (rejected: "haritalar ekranda düz bir şekilde kalıyor"). Kept for reference; story.py is the globe version.
"""Ç8 "Who Says Happy New Year First?". Kids' style (lms/cocuk.py) on the Python engine. Facts and sources: metin.txt.

The map is one long strip from lon -200 to 220 so midnight can roll west without a jump: the Pacific shows at both
ends (the engine draws shifted copies of the land). Every point gets its "New Year longitude" e: east of the date line
it is its normal (negative) longitude, west of it (Asia, Oceania, Samoa, Kiribati's Line Islands) longitude + 360 when
needed. The New Year front L(t) moves from +202.6 (Kiritimati) down to -177 (Baker Island); everything with e >= L is
celebrating (warm light), the rest is still night. Near the Pacific the light stops exactly at the zigzag date line.

python story.py              -> out/yeni_yil.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py deneme       -> test clip (0 .. "But here's the funny part") -> out/yeni_yil_deneme.mp4
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr
from lms.cocuk import put, icon, sparkles, bubble, tag, arrow, waves, CANDY

C.setup_map(-200.0, 220.0, 74.0, -58.0, K=20.0); KID.enable()
S = C.Story(HERE); TOTAL = S.total
_WT = S.WT
def WT(w, n=1, end=False): return _WT(w, n, end)
def WE(w, n=1): return _WT(w, n, end=True)
END = WT("But") - 0.15

# ------------------------------------------------------------------ places (strip longitudes)
KIRI = (202.6, 1.9)                 # Kiritimati (-157.4)
SAMOA = (-171.85, -13.85)           # Upolu (left-hand copy of the Pacific: the camera keeps going west)
ASAM = (-170.7, -14.3)              # Tutuila
BAKER = (-176.48, 0.19)             # Baker Island
HOWL = (-176.62, 0.81)              # Howland Island
NZ, AUS, ASIA, AFR, EUR, AMER = (174.0, -41.0), (134.0, -25.0), (100.0, 32.0), (22.0, 5.0), (12.0, 48.0), (-90.0, 20.0)

# the date line (right-hand Pacific copy, lon + 360 east of 180): pockets keep Baker and Howland east of it,
# Kiribati's Phoenix and Line Islands west of it, and the line runs between Samoa and American Samoa
DL = [(180, 90), (180, 68), (191, 67), (191, 65.5), (170, 52), (180, 47.5), (180, -1.0), (191, -1.0), (191, 6.0), (210, 6.0),
      (210, -11.5), (188.75, -11.5), (188.75, -15.5), (187.5, -16.5), (187.5, -45), (180, -52), (180, -90)]
WEST_P = np.array(DL + [(60, -90), (60, 90)], float)
def in_west(x, y):
    """even-odd ray casting over the WEST polygon (arrays)"""
    ins = np.zeros(len(x), bool); P = WEST_P; n = len(P)
    for i in range(n):
        x0, y0 = P[i]; x1, y1 = P[(i + 1) % n]
        if y0 == y1: continue
        c = ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        ins ^= c
    return ins

# ------------------------------------------------------------------ the New Year front: L(t) in strip longitude
LK = [(0.0, 999), (WT("Kiritimati,") - 0.05, 999), (WT("Kiritimati,") - 0.04, 211.0), (WT("Kiritimati,") + 0.75, 201.5), (WT("Then") - 0.2, 190.0),
      (WT("Zealand,"), 176.0), (WT("Australia,"), 154.0), (WT("Asia,"), 128.0), (WT("Africa,"), 45.0), (WT("Europe!"), 10.0),
      (WT("Hour"), -5.0), (WT("Then", 2), -25.0), (WT("Americas"), -60.0), (WT("party."), -120.0), (WT("Line."), -150.0),
      (WT("almost", 2) - 0.3, -160.0), (WT("whole", 2) - 0.1, -168.0), (WT("whole", 2) + 0.4, -172.0),
      (WT("Howland.") + 0.2, -175.6), (WT("seabirds") - 0.1, -177.4), (WT("seabirds") + 0.5, -181.0), (TOTAL + 1, -181.0)]
def L(t):
    for (a, la), (b, lb) in zip(LK, LK[1:]):
        if a <= t <= b:
            if la > 900 or lb > 900: return 999.0 if t < b else lb
            return la + (lb - la) * ease((t - a) / max(1e-6, b - a))
    return LK[-1][1]
def e_of(lon, lat):
    """New Year longitude of strip points (arrays)"""
    p = np.mod(lon + 180.0, 360.0) + 180.0 - 360.0       # true longitude in [-180, 180)
    p = np.mod(p, 360.0)                                    # 0..360
    e = np.where(p < 150, p, p - 360.0)
    band = (p >= 150) & (p <= 230)
    if band.any():
        west = in_west(p[band], lat[band])
        e[band] = np.where(west, p[band], p[band] - 360.0)
    return e
def lit_at(lon, lat, t): return e_of(np.array([lon], float), np.array([lat], float))[0] >= L(t)

def night(fr, t):
    """still-night parts navy, celebrating parts warm; a gold glow along the front"""
    cam = C.NOW["cam"]; gw, gh = W // 8, H // 8; lt = L(t)
    ys, xs = np.mgrid[0:gh, 0:gw].astype(np.float64); xs = (xs + 0.5) * 8; ys = (ys + 0.5) * 8
    dr = cam.f[None, None, :] + ((xs - W / 2) / C.F)[..., None] * cam.r - ((ys - H / 2) / C.F)[..., None] * cam.u
    tt = -cam.C[2] / dr[..., 2]; mu = cam.C[0] + tt * dr[..., 0]; mv = cam.C[1] + tt * dr[..., 1]
    lon = mu / C.MAP["K"] + C.MAP["LON0"]; my = C.MAP["MTOP"] - mv / C.MAP["K"]
    lat = np.degrees(2 * np.arctan(np.exp(np.radians(my))) - np.pi / 2)
    e = e_of(lon.ravel(), lat.ravel()).reshape(gh, gw)
    lit = (e >= lt).astype(np.float32)
    sig = 26.0 / (cam.s * C.MAP["K"])                          # the golden front is about 26 px wide at any zoom
    vis = max(1 - ease((t - WT("whole", 2) - 0.6) / 0.4), ease((t - WT("Howland.")) / 0.3)) * ease((t - WT("Kiritimati,") + 0.05) / 0.4)
    vis *= 1 - ease((t - WT("seabirds") - 0.5) / 0.5)
    glow = np.exp(-((e - lt) / sig) ** 2) * (lt < 900) * vis
    up = lambda a, r: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r)), np.float32)[..., None] / 255
    m, g = up(lit, 6), up(np.clip(glow, 0, 1), 10)
    a = np.asarray(fr.convert("RGB"), np.float32)
    lum = a.mean(axis=2, keepdims=True)
    dark = 0.45 * a + 0.55 * (lum * np.array([0.42, 0.46, 0.78], np.float32) + np.array([18, 22, 52], np.float32))
    warm = np.minimum(255, a * np.array([1.04, 1.0, 0.9], np.float32) + np.array([10, 6, 0], np.float32))
    out = dark * (1 - m) + warm * m
    out = out * (1 - 0.6 * g) + g * 0.6 * np.array([255, 200, 90], np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

# ------------------------------------------------------------------ camera
K = C.K
START = (120.0, 12.0, 300.0)
KIRI_V = (KIRI[0], KIRI[1] - 0.6, 8.0)
PAC = (-175.0, -10.0, 70.0)
SAM_V = (-171.05, -14.1, 4.2)
BAK_V = (-176.55, 0.45, 2.9)
ALL = (10.0, 8.0, 390.0)
def mv(t0, d, a, b, mode="ease"): return [K(t0, a, "lin"), K(t0 + d, b, mode)]
C.KEYS[:] = [K(0.0, (START[0], START[1], START[2] * 1.06), "lin"), K(2.4, START, "ease"),
    *mv(WT("travels!") - 0.1, 1.8, START, KIRI_V), K(WT("Then") - 0.25, KIRI_V, "lin"),
    K(WT("Zealand,") - 0.1, (181.0, -28.0, 75.0), "ease"), K(WT("Australia,") - 0.1, (140.0, -22.0, 80.0), "ease"),
    K(WT("Asia,") - 0.1, (105.0, 22.0, 95.0), "ease"), K(WT("Africa,") - 0.1, (30.0, 10.0, 100.0), "ease"),
    K(WT("Europe!") - 0.1, (15.0, 38.0, 95.0), "ease"), K(WT("Hour") + 0.4, (40.0, 15.0, 230.0), "ease"),
    K(WT("Then", 2) - 0.2, (40.0, 15.0, 230.0), "lin"), K(WT("Americas") + 0.2, (-80.0, 12.0, 120.0), "ease"),
    K(WT("But") - 0.1, (-80.0, 12.0, 120.0), "lin"), K(WT("There's") + 0.4, PAC, "ease"),
    K(WT("Samoa") - 1.0, PAC, "lin"), K(WT("Samoa") + 0.2, SAM_V, "ease"),
    K(WT("And", 4) - 0.2, SAM_V, "lin"), K(WT("Two") - 0.1, BAK_V, "ease"),
    K(WT("watch.", end=True) - 0.2, BAK_V, "lin"), K(WT("watch.", end=True) + 0.35, (-176.5, 5.0, 60.0), "ease"), K(WT("first", 4) + 0.25, ALL, "ease"), K(TOTAL + 5, ALL, "lin")]
C.LIVE["punches"] = [WT("travels!"), WT("Europe!"), WT("day!"), WT("later!")]
SEA = [(150, 20), (170, -30), (200, 10), (210, -20), (60, -20), (80, 5), (-30, 20), (-20, -25), (-130, 10), (-150, -30), (0, -40)]

# ------------------------------------------------------------------ helpers
def fw(fr, x, y, h, t0, n=3, gap=1.25, t1=1e9):
    """a firework that pops in, blooms and fades, n times"""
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
def fw_at(fr, cam, lon, lat, h, t, dy=-150, n=3, seed=0):
    """fireworks over a place, starting when the front reaches it"""
    t0 = lit_time(lon, lat)
    if t0 is None or t < t0: return
    x, y = scr(cam, lon, lat)
    if -200 < x < W + 200 and -200 < y < H + 200: fw(fr, x + 40 * math.sin(seed), y + dy, h, t0 + 0.1, n=n)
_LT = {}
def lit_time(lon, lat):
    key = (round(lon, 2), round(lat, 2))
    if key not in _LT:
        e = e_of(np.array([lon], float), np.array([lat], float))[0]; _LT[key] = None
        for i in range(int(TOTAL * 20)):
            if L(i / 20) <= e: _LT[key] = i / 20; break
    return _LT[key]
def date_card(fr, x, y, h, top, num, t0, t1=1e9, flip=0.0):
    """the tear-off calendar with a month and a day written on it"""
    p = icon(fr, "calendar", x, y, h, t0, t1, bob=3)
    if p is None or C.NOW["t"] < t0 + 0.15: return
    d = ImageDraw.Draw(fr); k = min(1, eback((C.NOW["t"] - t0) / 0.3))
    d.text((x - h * 0.08, y - h * 0.08), top, font=C.nunito(int(h * 0.15 * k)), fill=(214, 70, 92), anchor="mm")
    d.text((x - h * 0.08, y + h * 0.13), num, font=C.nunito(int(h * 0.30 * k)), fill=KID.PLUM, anchor="mm")
def dateline(fr, cam, t, t0, a=1.0):
    p = ease((t - t0) / 1.2)
    if p <= 0: return
    P = [scr(cam, lo - 360.0, la) for lo, la in DL]
    seg = np.r_[0, np.cumsum([math.hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in zip(P, P[1:])])]; total = seg[-1] * p
    d = ImageDraw.Draw(fr); col = CANDY["yellow"] + (int(255 * a),)
    for (x0, y0), (x1, y1), s0, s1 in zip(P, P[1:], seg, seg[1:]):
        if s0 >= total: break
        u = min(1, (total - s0) / max(1e-6, s1 - s0)); n = max(1, int((s1 - s0) / 30))
        for i in range(n):
            v0, v1 = i / n, min((i + 0.55) / n, u)
            if v0 >= u: break
            d.line([(x0 + (x1 - x0) * v0, y0 + (y1 - y0) * v0), (x0 + (x1 - x0) * v1, y0 + (y1 - y0) * v1)], fill=col, width=10)
def tag_w(text, size): return ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=C.nunito(size)) + 64
def safe_x(x, y, text, size):
    w = tag_w(text, size); return min(x, 920 - w / 2) if y + size > 950 else min(x, W - 24 - w / 2)
def glow(t, a, b, fade=0.25): return ease((t - a) / fade) * (1 - ease((t - b) / fade))

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    waves(fr, cam, t, SEA)
    fr = night(fr, t)
    if WT("zigzag") - 0.3 <= t < WT("Two") + 0.3:
        dateline(fr, cam, t, WT("zigzag") - 0.2, a=1 - ease((t - WT("Two")) / 0.3))
    return fr

ROLL = [("Zealand,", "NEW ZEALAND", NZ), ("Australia,", "AUSTRALIA", AUS), ("Asia,", "ASIA", ASIA), ("Africa,", "AFRICA", AFR), ("Europe!", "EUROPE", EUR)]
def labels(fr, t):
    cam = C.NOW["cam"]
    if WT("Kiritimati,") - 0.05 <= t < WT("Then") - 0.3:
        x, y = scr(cam, *KIRI); tag(fr, x, y + 120, "KIRITIMATI", "yellow", t - WT("Kiritimati,") + 0.05, size=58, out=WT("Then") - 0.55 - WT("Kiritimati,"))
    for i, (w, txt, pl) in enumerate(ROLL):
        t0 = (WT("New", 3) if i == 0 else WT(w)) - 0.05; t1 = max(t0 + 1.7, WT("Hour") + 0.3 if i == 4 else 0)
        if t0 <= t < t1 + 0.3:
            x, y = scr(cam, *pl); y = min(max(y + 110, 300), 1250); x = safe_x(max(x, 230), y, txt, 58)
            tag(fr, x, y, txt, "yellow", t - t0, size=58, out=t1 - t0)
    if WT("Americas") - 0.1 <= t < WT("But") - 0.1: tag(fr, W / 2, 400, "THE AMERICAS", "yellow", t - WT("Americas") + 0.1, size=66, out=WT("But") - 0.35 - WT("Americas"))
    if WT("International") - 0.1 <= t < WT("Samoa") - 0.9:
        tag(fr, W / 2, 400, "INTERNATIONAL DATE LINE", "yellow", t - WT("International") + 0.1, size=52, out=WT("Samoa") - 1.15 - WT("International"))
    if WT("Samoa") + 0.1 <= t < WT("And", 4) - 0.2:
        x, y = scr(cam, *SAMOA); tag(fr, x - 40, y + 150, "SAMOA", "mint", t - WT("Samoa") - 0.1, size=50)
        x, y = scr(cam, *ASAM); dlx = scr(cam, -171.25, -14.3)[0]
        tag(fr, max(dlx + tag_w("AMERICAN SAMOA", 36) / 2 + 14, safe_x(x + 30, y + 230, "AMERICAN SAMOA", 36)), y + 230, "AMERICAN SAMOA", "coral", t - WT("American") - 0.05, size=36)
    if WT("Baker") - 0.1 <= t < WT("watch.", end=True) - 0.3:
        x, y = scr(cam, *BAKER); tag(fr, x, y + 120, "BAKER", "mint", t - WT("Baker") + 0.1, size=48)
    if WT("Howland.") - 0.1 <= t < WT("watch.", end=True) - 0.3:
        x, y = scr(cam, *HOWL); tag(fr, x - 230, y - 40, "HOWLAND", "mint", t - WT("Howland.") + 0.1, size=48)

def characters(fr, t):
    cam = C.NOW["cam"]
    # hook: who says it first?
    p = put(fr, "bear_horn", [W / 2 - 210, 1330], 0, 0, 380, 0.0, WT("Look") - 0.1, leave="swap")
    if p and t >= 0.5: bubble(fr, p[0] + 110, p[1] + 10, "?", t - 0.5, size=90, out=WT("Look") - 0.65)
    put(fr, "bear_point", [W / 2 - 230, 1330], 0, 0, 370, WT("Look") - 0.1, WT("Our") - 0.1, enter="swap", leave="swap")
    # the Earth spins like a merry-go-round
    if WT("Our") - 0.1 <= t < WT("As") + 0.2:
        icon(fr, "globe", W / 2, 800, 560, WT("Our") - 0.1, WT("As"), rock=10.0)
        k = glow(t, WT("spins") - 0.1, WT("As"), 0.3)
        if k > 0:
            for sx in (-1, 1):
                a0 = math.radians(200 if sx < 0 else -20) + t * 2.2 * sx
                arrow(fr, (W / 2 + 330 * math.cos(a0), 800 + 120 * math.sin(a0)), (W / 2 + 330 * math.cos(a0 + 0.9 * sx), 800 + 120 * math.sin(a0 + 0.9 * sx)), CANDY["white"], prog=k, w=18, head=44)
    put(fr, "bear_amazed", [190, 1340], 0, 0, 300, WT("Our") - 0.1, WT("As") - 0.1, enter="swap", leave="swap")
    # midnight sweeps across the world: the moon crosses the sky, the clock strikes twelve
    if WT("As") - 0.1 <= t < WT("So") + 0.2:
        u = ease((t - WT("As")) / (WT("another.") - WT("As") + 0.4))
        icon(fr, "moon", W + 120 - (W + 240) * u, 330 + 60 * math.sin(u * math.pi) * -1, 230, WT("As") - 0.1, WT("So"), bob=4)
        icon(fr, "clock", W / 2, 820, 340, WT("midnight") - 0.1, WT("So") - 0.1, rock=8.0 if t < WT("midnight") + 0.8 else 0.0)
    put(fr, "bear_yawn", [190, 1340], 0, 0, 300, WT("As") - 0.1, WT("So") - 0.1, enter="swap", leave="swap")
    # not everywhere at once... it travels!
    put(fr, "bear_puzzled", [W / 2, 1330], 0, 0, 380, WT("So") - 0.1, WT("It", 2) - 0.1, enter="swap", leave="swap")
    put(fr, "bear_jump", [W / 2, 1330], 0, 0, 390, WT("It", 2) - 0.1, (WT("very") - 0.25) - 0.2, enter="swap", hop=10)
    if WT("travels!") - 0.1 <= t < (WT("very") - 0.25) + 0.2:
        arrow(fr, (W - 120, 520), (120, 520), CANDY["yellow"], prog=ease((t - WT("travels!") + 0.1) / 0.6), w=26, head=64)
    # Kiritimati: the very first cheers (the island sprite marks the tiny atoll from the moment the camera lands)
    if WT("travels!") + 1.2 <= t < WT("Then") + 0.4:
        x, y = scr(cam, *KIRI); icon(fr, "island", x, y - 30, 220, WT("travels!") + 1.2, WT("Then") + 0.3, bob=2)
    if WT("Kiritimati,") - 0.6 <= t < WT("Then") + 0.4:
        x, y = scr(cam, *KIRI)
        put(fr, "kidA_cheer", [x, y + 20], 0, 0, 300, WT("Kiritimati,") + 0.2, WT("Then") + 0.3, hop=8)
        fw(fr, x - 220, y - 520, 300, WT("Kiritimati,") + 0.3, n=4, gap=1.0); fw(fr, x + 230, y - 430, 240, WT("Kiritimati,") + 0.8, n=3, gap=1.1)
        if t >= WT("first", 2) - 0.1: sparkles(fr, x, y - 330, t - WT("first", 2) + 0.1, n=10, r=200)
    # midnight rolls west: fireworks wherever the front has been
    if WT("Then") - 0.3 <= t < WT("But") + 0.3:
        for i, (lo, la) in enumerate([NZ, AUS, (151, -34), ASIA, (116, 40), (139.7, 35.7), (77, 28), AFR, (31, 30), (28, -26), EUR, (2.3, 48.9), (-0.1, 51.5),
                                      (-43, -22), (-74, 40.7), (-99, 19.4), (-118, 34), (-58, -34.6), (-79, 43.7)]):
            fw_at(fr, cam, lo, la, 230 if cam.s > 0.3 else 170, t, n=2, seed=i)
    # hour after hour: a wave of fireworks all over the lit half of the world
    if WT("Hour") - 0.1 <= t < WT("Americas") + 0.5:
        for i, (lo, la) in enumerate([(100, 30), (60, 45), (30, 0), (10, 20), (70, 15), (120, 50), (25, 55), (-5, 40), (45, 30), (90, 60), (15, -15), (130, 0)]):
            x, y = scr(cam, lo, la); fw(fr, x, y - 60, 170, WT("Hour") + 0.22 * i, n=3, gap=1.0, t1=WT("Americas"))
    put(fr, "bear_horn", [180, 1350], 0, 0, 280, WT("Hour") - 0.1, WT("Then", 2) - 0.1)
    put(fr, "bear_thumbs", [180, 1350], 0, 0, 280, WT("Then", 2) - 0.1, WT("But") - 0.1, enter="swap", leave="swap")
    # the funny part: the zigzag line, the calendar jumps a whole day
    put(fr, "bear_puzzled", [180, 1350], 0, 0, 290, WT("But") - 0.1, WT("Cross") - 0.1, enter="swap", leave="swap")
    put(fr, "bear_amazed", [180, 1350], 0, 0, 290, WT("Cross") - 0.1, WT("Samoa") - 0.9, enter="swap")
    if WT("Cross") - 0.1 <= t < WT("Samoa") - 0.9:
        flip = WT("jumps") - 0.05
        date_card(fr, W / 2 + 120, 760, 330, "DEC" if t < flip else "JAN", "31" if t < flip else "1", WT("Cross") - 0.1, WT("Samoa") - 1.0)
        if t >= flip: sparkles(fr, W / 2 + 120, 700, t - flip, n=10, r=220)
    # Samoa and American Samoa: close neighbours, a whole day apart
    if WT("Samoa") - 0.2 <= t < WT("And", 4) - 0.1:
        sx, sy = scr(cam, *SAMOA); ax, ay = scr(cam, *ASAM)
        put(fr, "kidA_wave", [sx - 30, sy + 30], 0, 0, 260, WT("Samoa") + 0.1, WT("So", 2) - 0.1, leave="swap")
        put(fr, "kidA_cheer", [sx - 30, sy + 30], 0, 0, 260, WT("So", 2) - 0.1, WT("And", 4) - 0.2, enter="swap", hop=8)
        put(fr, "kidB_wave", [ax + 10, ay + 20], 0, 0, 260, WT("American") - 0.05, WT("American", 2) - 0.1, flip=False, leave="swap")
        put(fr, "kidB_shock", [ax + 10, ay + 20], 0, 0, 260, WT("American", 2) - 0.1, WT("whole", 2) + 0.4, enter="swap", leave="swap")
        put(fr, "kidB_wave", [ax + 10, ay + 20], 0, 0, 260, WT("whole", 2) + 0.4, WT("And", 4) - 0.2, enter="swap", hop=8)
        if WT("cheers", 2) - 0.1 <= t:
            date_card(fr, sx - 60, sy - 430, 230, "JAN", "1", WT("cheers", 2) - 0.1, WT("And", 4) - 0.3)
            fw(fr, sx + 10, sy - 640, 230, WT("cheers", 2), n=4, gap=1.2)
        if WT("almost", 2) - 0.1 <= t:
            flip = WT("whole", 2) + 0.35
            date_card(fr, ax + 40, ay - 420, 230, "DEC" if t < flip else "JAN", "31" if t < flip else "1", WT("almost", 2) - 0.1, WT("And", 4) - 0.3)
            if t >= flip: fw(fr, ax + 60, ay - 640, 230, flip, n=3, gap=1.1)
    # the very last place: two empty islands, only seabirds
    if WT("And", 4) - 0.2 <= t < WT("From", 2) + 0.3:
        bx, by = scr(cam, *BAKER); hx, hy = scr(cam, *HOWL)
        OFF = WT("watch.", end=True) - 0.3                          # everything leaves before the camera pulls back
        icon(fr, "island", hx, hy, 170, WT("Two") + 0.1, OFF, bob=2)
        icon(fr, "island", bx, by, 170, WT("Two") + 0.3, OFF, bob=2)
        put(fr, "bird_group", [hx + 10, hy - 40], 0, 0, 200, WT("seabirds") - 0.1, OFF, hop=5)
        put(fr, "bird_cheer", [bx + 10, by - 40], 0, 0, 190, WT("seabirds") + 0.05, OFF, hop=6)
        if t < WT("seabirds") - 0.1: icon(fr, "moon", W - 220, 330, 200, WT("very", 2) - 0.1, WT("seabirds") - 0.3, bob=4)
        fw(fr, bx - 260, by - 470, 220, WT("seabirds") + 0.3, n=1); fw(fr, hx + 270, hy - 420, 200, WT("watch.") - 0.5, n=1)
    # first cheer to last: more than a day
    if WT("From", 2) - 0.1 <= t:
        k0 = WT("first", 4)
        xk, yk = scr(cam, *KIRI); xb, yb = scr(cam, *BAKER)      # the last place: the left-hand copy, a whole trip later
        xk, xb = min(xk, 850), max(xb, 110)
        if t >= k0:
            icon(fr, "kidA_cheer", xk, yk - 90, 150, k0, WT("So", 3) - 0.1, bob=3)
            icon(fr, "bird_cheer", xb, yb - 80, 140, WT("last,", 3) - 0.1, WT("So", 3) - 0.1, bob=3)
        if WT("takes") - 0.1 <= t < WT("So", 3) - 0.1:
            arrow(fr, (xk - 60, yk - 230), (xb + 60, yk - 230), CANDY["yellow"], prog=ease((t - WT("takes") + 0.1) / 1.6), w=20, head=50)
            icon(fr, "clock", W / 2, 560, 220, WT("more") - 0.1, WT("So", 3) - 0.1, spin=-360.0 if t < WT("world!") + 0.4 else 0.0, bob=0)
    # so when is it YOUR turn?
    if WT("So", 3) - 0.15 <= t:
        p = put(fr, "bear_point", [W / 2 - 60, 1330], 0, 0, 400, WT("So", 3) - 0.15, TOTAL + 1, enter="drop")
        if p and t >= WT("turn?") - 0.1: bubble(fr, p[0] + 140, p[1] + 10, "?", t - WT("turn?") + 0.1, size=90)
        icon(fr, "balloons", 170, 820, 300, WT("when") - 0.1, TOTAL + 1, bob=8)
        icon(fr, "confetti", W - 190, 760, 260, WT("your") - 0.1, TOTAL + 1, bob=5)
        fw(fr, W / 2 + 200, 420, 300, WT("your") - 0.1, n=2, gap=0.9)

def frame(t):
    fr = scene(t)
    characters(fr, t); labels(fr, t)
    return C.finish(fr, t)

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
    s.add("pop2", WT("Our") - 0.1, 0.9); s.add("wobble", WT("spins"), 0.4, d=2.0)
    s.add("whoosh", WT("As"), 0.35, d=4.0); s.add("ding", WT("midnight"), 0.6)
    s.add("pop2", WT("So") - 0.1, 0.7); s.add("boing", WT("It", 2), 0.4); s.add("whoosh", WT("travels!") - 0.1, 0.6, d=1.8)
    s.add("twinkle", WT("first", 2) - 0.1, 0.9)
    for k in (0.3, 1.3, 2.3): s.add("fw", WT("Kiritimati,") + k, 0.8)
    s.add("whoosh", WT("Then") - 0.2, 0.4, d=1.6)
    for w in ("Zealand,", "Australia,", "Asia,", "Africa,", "Europe!"): s.add("fw", WT(w) - 0.05, 0.7)
    for k in (0.0, 0.6, 1.2, 1.9, 2.5): s.add("fw", WT("Hour") + k, 0.6)
    s.add("whoosh", WT("Then", 2) - 0.2, 0.4, d=1.2); s.add("fw", WT("Americas") + 0.3, 0.7); s.add("fw", WT("party.") + 0.1, 0.6)
    s.add("whoosh", WT("But") - 0.1, 0.35, d=1.6); s.add("slideup", WT("zigzag") - 0.2, 0.15, d=1.2); s.add("pop2", WT("Cross") - 0.1, 0.7)
    s.add("ding", WT("jumps") - 0.05, 0.6); s.add("twinkle", WT("day!"), 0.8)
    s.add("whoosh", WT("Samoa") - 1.0, 0.4, d=1.2); s.add("pop2", WT("Samoa") + 0.1, 0.7); s.add("pop2", WT("American") - 0.05, 0.7)
    s.add("fw", WT("cheers", 2), 0.8); s.add("boing", WT("almost", 2), 0.4)
    s.add("fw", WT("whole", 2) + 0.4, 0.8); s.add("twinkle", WT("later!"), 0.8)
    s.add("whoosh", WT("And", 4) - 0.2, 0.4, d=1.6); s.add("pop2", WT("Two") + 0.1, 0.7); s.add("pop2", WT("seabirds") - 0.1, 0.8)
    s.add("fw", WT("seabirds") + 0.3, 0.6); s.add("fw", WT("watch.") - 0.5, 0.5)
    s.add("whoosh", WT("From", 2) - 0.15, 0.45, d=2.0); s.add("slideup", WT("takes") - 0.1, 0.35, d=1.2); s.add("spin", WT("more") - 0.1, 0.2, d=1.5)
    s.add("pop2", WT("So", 3) - 0.15, 0.8); s.add("fw", WT("your") - 0.1, 0.8); s.add("twinkle", WT("turn?"), 0.9)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    if sys.argv[1:2] == ["deneme"]:
        import subprocess
        N = int(END * C.FPS); cut = [round(N * i / 4) for i in range(5)]; parts = [os.path.join(S.out, f"_d{i}.mp4") for i in range(4)]
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "parca", str(cut[i]), str(cut[i + 1]), parts[i]]) for i in range(4)]
        if any(p.wait() for p in ps): raise SystemExit("a part failed")
        sp, mp = audio(); wav = C.mix_audio(S, sp, mp, os.path.join(S.out, "_ses.wav"))
        lst = os.path.join(S.out, "_l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(S.out, "yeni_yil_deneme.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"afade=t=out:st={END - 0.4}:d=0.4", "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", out], check=True)
        for p in parts + [lst]: os.remove(p)
        print(out)
    else:
        C.main(S, frame, audio, "yeni_yil")

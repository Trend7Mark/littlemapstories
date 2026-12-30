"""Why Won't the Ukraine War End? One Region (Donbas). Vertical (1080x1920) for YouTube Shorts and Instagram Reels, burned captions without a box.
PLAKA=<plates: dunya ukrayna donbas> python short.py kare t1 t2 ... | kapak | video out.mp4 | sure.   Sound: ../iran_savasi/ses.py konu=<this folder>
Neutral: every claim carries its speaker. Borders are the internationally recognised ones (Crimea in Ukraine).
The front line (geo.json, araclar in geo_yap.py) is approximate and says so on screen: about 20 % of Donetsk region is left to Ukraine."""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "iran_savasi")); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
import story as S
from story import Track, who, onmap, ship, strike, blast, line, label, country, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, BLUE, RED
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); B.SPR[0] = os.path.join(HERE, "sprites"); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
import shapely
GEO = {k: B.geo(shapely.geometry.shape(v)) for k, v in json.load(open(os.path.join(HERE, "geo.json"))).items()}   # Crimea inside Ukraine; Left / Taken = approximate front line
_G = functools.lru_cache(None)(S.G); G = S.G = lambda n: GEO.get(n) or _G(n)
S.NEAR = ("Ukraine", "Russia", "Belarus", "Poland", "Moldova", "Romania", "Slovakia", "Hungary", "Bulgaria", "Turkey", "Georgia", "Lithuania", "Latvia"); borders = S.borders
def load(): B.load(PLAKA, ["dunya", "ukrayna", "donbas"])
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(37.4, 48.4, 7, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(HERE, "words.json"))); S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at; TALK = WD[-1][1]; TOTAL = TALK + 2.4
# ---------------------------------------------------------------- captions, as in the Hasidic summary
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if (w[2][-1] in ".,?!" and w[2] != "2026,") or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
    return o + ([c] if c else [])
PH = phrases(); CAPW, CAPG = (252, 249, 240), (246, 200, 96)
@functools.lru_cache(400)
def letters(txt, size, col):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(B.ROOT, "fonts", B.FONTS["osw"] + ".ttf"), size); im = Image.new("L", (int(f.getlength(txt, features=B.FT)) + len(txt) + 60, int(size * 1.5) + 48), 0); d = ImageDraw.Draw(im); x = 24
    for ch in txt: d.text((x, 24), ch, font=f, fill=255, features=B.FT); x += f.getlength(ch, features=B.FT) + 1
    m = np.asarray(im).astype(np.float32) / 255; o = cv2.GaussianBlur(np.roll(m, 3, 0), (0, 0), 2.5) * .95; return np.dstack([m[..., None] * np.array(col, np.float32) + (o * (1 - m))[..., None] * np.array((18, 16, 15), np.float32), m + o * (1 - m)]).astype(np.float32)
def caption(f, t):
    for i, p in reversed(list(enumerate(PH))):
        e = min(PH[i + 1][0][0] if i + 1 < len(PH) else p[-1][1] + .5, p[-1][1] + .5)
        if p[0][0] - .04 <= t < e:
            ws = [B.text(w[2], 82, CREAM, "osw", 1)[1] for w in p]; x = W / 2 - (sum(ws) + 20 * (len(p) - 1)) / 2
            for w, l in zip(p, ws): f.blit(letters(w[2], 82, CAPG if w[0] - .03 <= t < w[1] + .12 else CAPW), x - 24, 1400 - 24); x += l + 20
            return
def top(f, k, h=780):
    if k > 0: f.a[:h] = (f.a[:h] * (1 - .66 * k * np.clip(1 - np.arange(h) / h, 0, 1) ** .8)[:, None, None]).astype(np.uint8)
def title(f, t, t0, t1, a, b="", y=215, s=112, sb=44, band=True, col=CREAM):
    k = fade(t, t0, t1, .35, .3); band and top(f, k); f.text(W / 2, y, a, s, k, col, "play", "m"); b and f.text(W / 2, y + s * 1.34, b, sb, k, GOLD, "osw", "m", 4)
def two(f, t, t0, t1, a, b, y=215, s=100): k = fade(t, t0, t1, .35, .3); top(f, k); f.text(W / 2, y, a, s, k, CREAM, "play", "m"); f.text(W / 2, y + s * 1.2, b, s, k, GOLD, "play", "m")
def more(f, t, t0): k = ease((t - t0) / .5); f.rule(W / 2 - 120 * k, 1590, 240 * k, k); f.text(W / 2, 1610, "FOLLOW FOR MORE MAP STORIES", 42, k, CREAM, "osw", "m", 3)
KRA, SLO, DRU, KYI, DNI, KHA = (37.56, 48.74), (37.62, 48.87), (37.53, 48.62), (30.52, 50.45), (35.04, 48.46), (36.23, 49.99)
UA, RUS, GO = (62, 128, 196), (206, 74, 48), (246, 190, 62)
a0, a1, a2, a3, a4, a5, a6 = [at(p) for p in ("Look at one region", "This is the Donbas", "Fighting began", "In 2022", "Today", "Moscow claims", "What is left")]
b1, b2, b3, b4, b5 = [at(p) for p in ("Russia says there", "Ukraine refuses", "It says these cities", "American envoys", "Ukraine fears")]
c1, c2, c3, c4, c5, c6, c7, c8 = [at(p) for p in ("People pay", "The UN", "Sloviansk and Kramatorsk had", "By November", "This winter", "After Christmas", "As 2026", "And one corner")]
def path(P, u):
    P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 200); k = np.ones(15) / 15; s = [np.convolve(np.pad(np.interp(q, d, P[:, i]), 7, mode="edge"), k, "valid") for i in (0, 1)]; return float(np.interp(u * d[-1], q, s[0])), float(np.interp(u * d[-1], q, s[1]))
def trail(f, P, a, u1=1.0, col=GOLD, w=6, u0=0.0):
    if a > .01 and u1 > u0 + .001: q = np.array([S.N(*path(P, u)) for u in np.linspace(u0, u1, 80)]); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(np.clip(f.c.nn(q), -4000, 6000) * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4); f.over(m, col, a)
def ukraine(f, a=.3): f.fill(G("Ukraine"), UA, a * 1.6, .95, 3)
def held(f, k=1.0, a=.52): f.fill(G("Taken"), RUS, a * k, .8, 3); f.fill(G("Left"), UA, (a + .12) * k, .95, 4)
def front(f, a=1.0): f.outline(GEO["Left"], (255, 236, 190), .9 * a, 4)
def approx(f, a): f.text(W / 2, 1335, "APPROXIMATE FRONT LINE", 32, a, CREAM, "osw", "m", 3)
def arrow(f, P, u, col=RUS, w=16, a=.95):
    if u < .03 or a < .02: return
    trail(f, P, a, u, col, w); p, q = f.c.xy(*path(P, u)), f.c.xy(*path(P, max(0, u - .06))); n = np.arctan2(p[1] - q[1], p[0] - q[0]); r = w * 2.7
    f.over(cv2.fillPoly(np.zeros((H, W), np.uint8), [np.int32([(p[0] + r * np.cos(n + d), p[1] + r * np.sin(n + d)) for d in (0, 2.2, -2.2)])], 255, cv2.LINE_AA), col, a)
def hatch(f, g, col, a, t):
    if a < .02: return
    m = np.zeros((H, W), np.uint8); R = B.rings(f.c, g); R and cv2.fillPoly(m, R, 255, cv2.LINE_AA, 4); y, x = np.mgrid[0:H, 0:W]; s = ((x + y + t * 26) % 46 < 20).astype(np.uint8); f.over(m, col, .22 * a); f.over(cv2.GaussianBlur(m * s, (3, 3), 0), col, .8 * a); f.outline(g, col, a, 5)
def snow(f, t, a, n=150):
    r = np.random.default_rng(5); X, Y, V, Z = r.random(n) * W, r.random(n) * H, 60 + 110 * r.random(n), r.integers(3, 8, n); m = np.zeros((H, W), np.uint8)
    for x, y, v, z in zip(X, Y, V, Z): cv2.circle(m, (int((x + 26 * np.sin(t * .8 + y)) % W), int((y + v * t) % H)), int(z), 255, -1, cv2.LINE_AA)
    f.over(cv2.GaussianBlur(m, (0, 0), 1.6), (250, 250, 250), .62 * a)
KA = Track((-1, (31.5, 48.9, 23, 20)), (a0 - .5, (32.0, 48.9, 21.5, 20)), (a0 + 1.1, (38.0, 48.5, 8.6, 20)), (a1 + .4, (38.1, 48.45, 7.6, 20)))
def v0(t):
    f = Frame(KA(t)); borders(f, .5); ukraine(f); n = ease((a0 + .3 - t) / .4); m = ease((t - a0 - .3) / .4); f.fill(G("Donbas"), GO, .5 + .22 * m, .95, 4)
    two(f, t, -2, a0 + .1, "Why won't this", "war end?", s=128); two(f, t, a0 + .25, a1 + .1, "Look at", "one region", s=122); country(f, (30.6, 49.0), "Ukraine", 84, n); country(f, (40.2, 53.2), "Russia", 76, n)
    for i, p in enumerate(((37.3, 48.5), (36.0, 47.4), (38.3, 49.2))): blast(f, t, *f.c.xy(*p), .2 + .75 * i, 170, a0 + .4)
    return f
KB = Track((a1 - .5, (38.3, 48.6, 7.0, 20)), (a2 + .4, (38.3, 48.6, 6.2, 20)))
def v1(t):
    f = Frame(KB(t)); borders(f, .5); ukraine(f, .22); f.fill(G("Donetsk"), GO, .66, .95, 4); f.fill(G("Luhansk"), (226, 122, 48), .66, .95, 4); title(f, t, a1 + .05, at("A land of") + .02, "The Donbas", "DONETSK AND LUHANSK REGIONS", s=134, sb=48); title(f, t, at("A land of") + .12, a2 + .3, "Coal and steel", "THE INDUSTRIAL EAST OF UKRAINE", s=124, sb=46)
    z = ease((at("A land of") + .1 - t) / .3); q = ease((t - at("Donetsk and") + .1) / .35) * z; country(f, (37.75, 47.95), "Donetsk", 72, q); country(f, (39.05, 49.05), "Luhansk", 72, ease((t - at("Luhansk in") + .1) / .35) * z); who(f, t, "coal_mine", 255, 1330, 440, at("coal") - .2); who(f, t, "steel_works", 830, 1330, 430, at("heavy") - .15); who(f, t, "donbas_miner", 540, 1330, 420, at("A land of")); return f
KC = Track((a2 - .5, (38.1, 48.5, 7.6, 20)), (a3 - .3, (37.9, 48.5, 8.4, 20)), (a3 + 1.2, (32.6, 48.6, 21.5, 20)), (a4 + .4, (32.4, 48.6, 22.5, 20)))
IN = (((31.0, 53.4), (30.6, 52.0), (30.4, 50.9)), ((37.8, 51.6), (36.8, 50.7), (36.2, 50.15)), ((40.6, 49.4), (39.4, 49.0), (38.3, 48.7)), ((34.3, 45.4), (34.0, 46.4), (33.0, 46.9)))
def v2(t):
    f = Frame(KC(t)); borders(f, .5); ukraine(f, .30); f.fill(G("Donbas"), GO, .6, .95, 4); title(f, t, a2 + .05, a3 + .05, "2014", "FIGHTING BEGINS IN THE DONBAS", s=150, sb=48); title(f, t, a3 + .15, a4 + .3, "2022", "RUSSIA'S FULL-SCALE INVASION", s=150, sb=50, col=(248, 176, 140)); n = ease((t - a3 - .6) / .4)
    country(f, (30.4, 48.7), "Ukraine", 80, n); country(f, (40.4, 53.6), "Russia", 76, n); country(f, (38.2, 48.35), "Donbas", 72, 1 - ease((t - a3) / .3))
    for i, p in enumerate(((37.35, 47.6), (39.3, 48.95), (37.75, 49.35))): blast(f, t, *f.c.xy(*p), a2 + .5 + .5 * i, 170, a3 + .2)
    for i, P in enumerate(IN): arrow(f, P, ease((t - at("launched") - .1 * i + .25) / 1.0) if t > a3 else 0, RUS, 15)
    for i, p in enumerate(((30.5, 50.45), (36.23, 49.95), (32.6, 46.65))): blast(f, t, *f.c.xy(*p), at("full-scale") + .35 * i, 120, a4 + .3)
    return f
KD = Track((a4 - .5, (38.1, 48.5, 6.6, 18)), (a6 + .4, (38.0, 48.5, 6.0, 18)))
def v3(t):
    f = Frame(KD(t)); borders(f, .5); ukraine(f, .22); e = at("about eighty"); held(f, ease((t - a4) / .5)); front(f, ease((t - a4 - .3) / .5)); title(f, t, a4 + .05, e - .1, "Almost all", "OF LUHANSK IS HELD BY RUSSIA", s=134, sb=50); title(f, t, e, a5 + .02, "About 80%", "OF DONETSK IS HELD BY RUSSIA", s=134, sb=50); two(f, t, a5 + .1, a6 + .3, "Moscow claims", "even more", s=118)
    country(f, (38.95, 49.0), "Luhansk", 66, 1); country(f, (37.95, 47.75), "Donetsk", 66, 1); x, y = f.c.xy(37.42, 48.72); f.glow(x, y, 200, (150, 205, 255), .35 * ease((t - a5) / .4)); approx(f, ease((t - a4 - .6) / .5)); who(f, t, "soldier_brown", 890, 1290, 380, a4 + .3, flip=True); return f
KE = Track((a6 - .5, (37.75, 48.6, 3.8, 18)), (at("But on it") + .6, (37.5, 48.68, 2.3, 18)), (b1 + .4, (37.5, 48.68, 2.05, 18)))
def v4(t):
    f = Frame(KE(t)); borders(f, .5); ukraine(f, .2); held(f, 1, .5); front(f); o = at("But on it"); two(f, t, a6 + .05, o + .05, "What is left", "looks small", s=122); title(f, t, o + .15, b1 + .3, "The fortress belt", "UKRAINE'S LAST STRONG LINE HERE", s=110, sb=46)
    for i, (p, n, w_) in enumerate(((SLO, "Sloviansk", "stand Sloviansk"), (KRA, "Kramatorsk", "Kramatorsk and"), (DRU, "Druzhkivka", "Druzhkivka"))): f.pin(*p, t, at(w_) + (.35 if i == 0 else -.1), n, "", "r", 1, 62, GOLD)
    x, y = f.c.xy(*KRA); who(f, t, "fortress_tower", x - 215, y + 150, 330, at("Ukraine's fortress") - .1, shadow=False)
    approx(f, 1); return f
def says(f, t, rows):
    for y, h, l, t0 in rows: k = ease((t - t0) / .4); f.text(W / 2, y, h, 56, k, GOLD, "play", "m"); f.text(W / 2, y + 78, l, 64, k, CREAM, "play", "m")
def cap2(f, t, x, y, n, s, t0): k = ease((t - t0) / .4); f.text(x, y - 6, n, 45, k, CREAM, "play", "m"); f.text(x, y + 52, s, 33, k, GOLD, "osw", "m", 2)
def v5(t):
    f = Dark(t); says(f, t, ((190, "Russia:", "no peace without all", b1 + .1), (452, "Ukraine:", "we refuse.", b2 + .05))); f.text(W / 2, 346, "of the Donbas.", 64, ease((t - b1 - .3) / .4), CREAM, "play", "m"); who(f, t, "vladimir_putin", 290, 1290, 640, b1 - .1); who(f, t, "volodymyr_zelensky", 800, 1290, 640, b2 - .1); cap2(f, t, 290, 1296, "Vladimir Putin", "PRESIDENT OF RUSSIA", b1 + .2); cap2(f, t, 800, 1296, "Volodymyr Zelensky", "PRESIDENT OF UKRAINE", b2 + .1); return f
KG = Track((b3 - .5, (36.6, 49.0, 6.2, 18)), (b4 + .4, (35.9, 49.0, 7.4, 18)))
def v6(t):
    f = Frame(KG(t)); borders(f, .5); ukraine(f, .28); held(f, 1, .48); front(f); title(f, t, b3 + .05, b4 + .3, "Ukraine's reason", "THESE CITIES GUARD THE WAY WEST", s=116, sb=46); u = ease((t - at("guard") + .1) / 1.2)
    arrow(f, ((37.45, 48.7), (36.4, 48.62), (35.25, 48.5)), u, GOLD, 13); arrow(f, ((37.55, 48.95), (37.0, 49.45), (36.4, 49.88)), u, GOLD, 13); f.pin(*DNI, t, b3 + .2, "Dnipro", "", "l", 1, 56); f.pin(*KHA, t, b3 + .35, "Kharkiv", "", "l", 1, 56); x, y = f.c.xy(*KRA); f.glow(x, y, 150, GOLD, .4); who(f, t, "fortress_tower", x, y + 70, 190, b3 - .1, shadow=False); return f
KI = Track((b4 - .5, (37.5, 48.62, 3.6, 18)), (c1 + .4, (37.5, 48.62, 3.2, 18)))
def v7(t):
    f = Frame(KI(t)); borders(f, .5); ukraine(f, .2); held(f, 1, .46); front(f); z = at("a demilitarized"); title(f, t, b4 + .05, b5 + .02, "A middle way?", "US IDEA: A DEMILITARIZED ZONE", s=122, sb=48); two(f, t, b5 + .1, c1 + .3, "Ukraine fears", "a forced exit", s=118); hatch(f, GEO["Left"], (255, 214, 96), ease((t - z + .1) / .5), t)
    e = b5 - .05; who(f, t, "steve_witkoff", 215, 1330, 430, b4 - .1, e); who(f, t, "jared_kushner", 425, 1330, 430, b4 + .15, e); k = ease((t - b4 - .3) / .4) * ease((e - t) / .3); f.text(600, 1185, "Steve Witkoff,", 44, k, CREAM, "play", "l"); f.text(600, 1240, "Jared Kushner", 44, k, CREAM, "play", "l"); f.text(600, 1300, "US ENVOYS", 34, k, GOLD, "osw", "l", 2)
    u = ease((t - at("make its") + .2) / 1.4); who(f, t, "volodymyr_zelensky", 215, 1330, 470, b5)
    for i in range(2): x, y = f.c.xy(37.42 - .22 * i, 48.62); who(f, t, "soldier_green", x - 215 * u, y + 130 + 34 * i - 250 * u, 250, b5 + .1 + .12 * i, flip=True)
    return f
def v8(t):
    f = Dark(t); f.a = (f.a * .82).astype(np.uint8); k = fade(t, c2 + .1, c3 + .05, .5, .3); f.text(W / 2, 220, "More than 18,000", 108, k, CREAM, "play", "m"); f.text(W / 2, 365, "civilians killed", 88, k, CREAM, "play", "m"); f.text(W / 2, 495, "CONFIRMED BY THE UN", 44, k, GOLD, "osw", "m", 4); who(f, t, "candle_woman", W / 2, 1330, 700, c1 - .1, c3 + .1)
    k = fade(t, c3 + .15, c5 + .3, .4, .3); f.text(W / 2, 200, "Sloviansk + Kramatorsk", 72, k, GOLD, "play", "m"); f.text(W / 2, 300, "320,000", 128, k * (1 - .62 * ease((t - c4) / .4)), CREAM, "play", "m"); f.text(W / 2, 455, "37,000", 150, ease((t - at("37,000") + .15) / .35) * k, (248, 176, 140), "play", "m"); f.text(W / 2, 640, "PEOPLE LEFT, NOVEMBER 2026", 40, ease((t - at("37,000") - .1) / .35) * k, CREAM, "osw", "m", 3)
    who(f, t, "apartment_damaged", 270, 1330, 560, c3); who(f, t, "ukrainian_family", 720 + 9 * (t - c3), 1330, 540, c3 + .2); return f
KK = Track((c6 - .5, (34.6, 49.1, 15.5, 20)), (c7 + .4, (34.6, 49.1, 14.5, 20)))
def v9(t):
    f = Dark(t); title(f, t, c5 + .05, c6 + .3, "A holiday pause", "BOTH SIDES AGREED", s=122, sb=50, band=False); who(f, t, "soldier_green", 300, 1330, 700, c5 - .1); who(f, t, "soldier_brown", 780, 1330, 700, c5 + .05, flip=True); snow(f, t, 1); return f
def v10(t):
    f = Frame(KK(t)); borders(f, .5); ukraine(f, .3); held(f, 1, .5); two(f, t, c6 + .05, c7 + .3, "Then the attacks", "began again", s=112); country(f, (32.0, 48.75), "Ukraine", 74, 1); country(f, (39.6, 52.6), "Russia", 70, 1); f.pin(*KYI, t, c6 - .2, "", "", "l", 1, 54); country(f, (29.2, 51.0), "Kyiv", 58, 1)
    for i, (a, b, n) in enumerate((((37.6, 52.6), KYI, "missile"), ((38.4, 51.8), KHA, "drone_top"), ((39.2, 52.2), KYI, "drone_top"))): strike(f, t, a, b, c6 - .2 + .3 * i, 1.0, RUS, n, .14, h=60 if n == "drone_top" else 38)
    strike(f, t, (34.8, 50.5), (36.9, 51.75), c6 + .5, .9, UA, "drone_top", -.14, h=60)      # both sides attack again
    for i, p in enumerate(((37.75, 48.55), (36.4, 47.75), (37.2, 48.3))): blast(f, t, *f.c.xy(*p), c6 + .3 + .4 * i, 90, c7 + .3)
    snow(f, t, .5); return f
o1 = at("On independent"); KM = Track((c7 - .5, (38.1, 48.5, 6.6, 18)), (c8 - .2, (38.0, 48.5, 6.2, 18)), (c8 + 1.6, (37.45, 48.62, 3.3, 18)), (TOTAL + 1, (37.45, 48.62, 3.0, 18)))
def v11(t):
    f = Frame(KM(t)); borders(f, .5); ukraine(f, .22); held(f); m = ease((t - c8 - .3) / .5); front(f); f.outline(GEO["Left"], (255, 236, 190), .5 * ease((t - o1) / .3) * (1 - m) * (.5 + .5 * np.sin(t * 5)), 9); title(f, t, c7 + .05, o1 + .02, "No peace deal", "AS 2026 ENDS", s=126, sb=52); title(f, t, o1 + .1, c8 + .02, "The front", "BARELY MOVED ALL YEAR", s=134, sb=50); two(f, t, c8 + .12, 99, "One corner", "of one region", s=122)
    k = 1 - ease((t - c8) / .4); country(f, (38.95, 49.0), "Luhansk", 66, k); country(f, (37.95, 47.75), "Donetsk", 66, k); approx(f, k); x, y = f.c.xy(37.42, 48.72); f.glow(x, y, 340, (150, 205, 255), .55 * m * (1 + .18 * np.sin(t * 4))); f.fill(G("Left"), UA, .3 * m, .95, 4)
    x, y = f.c.xy(37.4, 48.72); who(f, t, "fortress_tower", x, y + 130, 300, c8 + .5, shadow=False)
    e = at("still stands"); f.band(ease((t - e) / .5), 1380); more(f, t, e + .3); return f
SHOTS = [(0, v0), (a1, v1), (a2, v2), (a4, v3), (a6, v4), (b1, v5), (b3, v6), (b4, v7), (c1, v8), (c5, v9), (c6, v10), (c7, v11)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def beds(put):
    """quiet war beds for ses.py; returns the stretches where the voice is alone"""
    put("siren", c6, -40, 4.0, 2, pan=-.3, i=.6, o=1.5); put("zirhli", a3 + .3, -36, 3.2, i=.5, o=1.2); return [(c1 - .1, c5 - .1)]
def cover(k="C"):
    """approved Iran cover style with a battle scene: burning block, armour from both sides, missiles, two leaders on their own side of the map"""
    import kapak_savas as KS, kapak as K
    KS.HERE = HERE; KS.S.iran = lambda f, a, col: (f.fill(G("Ukraine"), UA, a * .5, .9, 3), f.fill(G("Donbas"), col, a, .95, 4), S.borders(f, .35))
    a, c = KS.ground((38.0, 47.5, 8.4)); yy = np.arange(H, dtype=np.float32)[:, None, None]
    def put(n, x, y, h, flip=0, tint=None, k=1.0):
        nonlocal a; e = KS.sprite(n, h).copy(); e = e[:, ::-1] if flip else e
        if tint: e = np.dstack([e[..., :3] * np.float32(tint), e[..., 3:]])
        a = KS.over(a, KS.place(e, x - e.shape[1] / 2, y - e.shape[0]), k)
    def boom(x, y, z): nonlocal a; a = KS.glow(a, x, y - z * .4, z * .85, .5); put("smoke_column", x + z * .2, y - z * .3, z * 1.3, k=.85); put("blast_flash", x, y, z, k=1.05)
    boom(215, 905, 210); boom(880, 890, 230); a = KS.glow(a, 540, 900, 260, .5); put("smoke_column", 610, 800, 260, k=.8); put("apartment_damaged", 540, 1105, 430); boom(640, 860, 150)
    for p, q, b, u in (((33.6, 49.9), (37.0, 48.7), .14, .82), ((42.5, 50.0), (39.3, 48.8), -.14, .80)): a = KS.missile(a, c, p, q, b, u)
    put("armored_vehicle", 205, 1135, 205, 1); put("armored_vehicle", 875, 1135, 205, 0, (1.0, .74, .62)); boom(405, 1120, 120); boom(690, 1125, 105)
    a = np.clip(a, 0, 255) * (1 - .74 * np.clip((740 - yy) / 260, 0, 1) ** .8)
    for n, X in (("zelensky_angry", 262), ("putin_angry", 818)):       # they stare at each other
        e = KS.sprite(n, 800); g = KS.place(e, X - e.shape[1] / 2, 1150); m = g[..., 3:] / 255; a = a * (1 - .6 * cv2.GaussianBlur(m, (0, 0), 30)[..., None]) + cv2.GaussianBlur(m, (0, 0), 9)[..., None] * KS.OR * .42; a = KS.over(a, g)
    a = K.words(np.clip(a, 0, 255), "WHY WON'T THE", 930, 372); return np.clip(K.words(a, "UKRAINE WAR END?", 930, 512), 0, 255).astype(np.uint8)
def frame(t):
    if t < .09: return cover()                    # three frames: YouTube and Instagram take the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g_ = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g_.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g_ = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g_.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "sure": print(round(TOTAL, 1), [round(a, 1) for a, _ in SHOTS]); sys.exit()
    if m != "video": load()
    if m == "kapak":
        for k in sys.argv[2:] or ["C"]: cv2.imwrite(f"{OUT}/kapak_{k}.jpg", cover(k)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    if m == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(f"{OUT}/s_{t:05.2f}.jpg", frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if m == "parca":
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m == "video":
        from concurrent.futures import ThreadPoolExecutor
        o = sys.argv[2]; d = o + "_p"; os.makedirs(d, exist_ok=True); n = round(TOTAL * FPS); e = [n * i // 8 for i in range(9)]
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(e[i]), str(e[i + 1]), f"{d}/{i}.mp4"], check=True), range(8)))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i}.mp4'\n" for i in range(8)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)

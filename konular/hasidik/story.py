"""Who Are Hasidic Jews? The Map Behind the Names. Five-minute HORIZONTAL documentary (1920x1080), engine lms/belgesel.py.
python story.py kare 3.2 41 ...   -> out/kare_<t>.jpg     |  python story.py video [t0 t1] [out.mp4]  (4 processes)
Plates: $PLAKA folder (araclar/belgesel). Section on the war: only the map and town names, no characters, no effects."""
import os, sys, json, math, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2
from shapely.geometry import Polygon, box
import shapely, lms.belgesel as B
from lms.belgesel import W, H, FPS, GOLD, CREAM, INK, RUST, ease, eout, fade, cl, Cam, Frame, zoom_path
B.SPR[0] = os.path.join(HERE, "sprites"); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
WD = json.load(open(os.path.join(HERE, "words.json"))); LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]
def at(phrase, n=1, end=False):
    """start (or end) time of the n-th occurrence of a spoken phrase"""
    q = ["".join(c for c in w.lower() if c.isalnum()) for w in phrase.split()]
    for i in range(len(LOW) - len(q) + 1):
        if LOW[i:i + len(q)] == q:
            n -= 1
            if n == 0: return WD[i + len(q) - 1][1] if end else WD[i][0]
    raise KeyError(phrase)
LK = at("So where does your towns"); TE = LK - .85; TOTAL = LK + 15.0        # TE: closing card, long enough for YouTube's end screen (5-20 s)
# ------------------------------------------------------------------ places and shapes
WIL, CRH, BOP = (-73.957, 40.708), (-73.943, 40.669), (-73.990, 40.634)
SATU, LYUB, BOBO, BELZ, SKV = (22.88, 47.79), (30.97, 54.84), (20.948, 49.708), (24.007, 50.383), (29.683, 49.733)
MEDZ, VIL, UMAN, NSQ, KJ, NYC = (27.41, 49.44), (25.28, 54.687), (30.22, 48.75), (-74.029, 41.140), (-74.168, 41.342), (-73.96, 40.68)
@functools.lru_cache(None)
def G(name):
    if name == "GAL": return B.geo(Polygon([(18.9, 49.5), (19.1, 50.05), (19.9, 50.15), (20.6, 50.2), (21.4, 50.55), (21.85, 50.65), (22.3, 50.5), (23.1, 50.4), (23.8, 50.5), (24.3, 50.55), (24.7, 50.35), (25.2, 50.1), (25.7, 49.95), (26.2, 49.6), (26.2, 48.6), (26.6, 48.4), (26.2, 48.0), (25.6, 47.7), (25, 47.7), (24.6, 47.9), (23.5, 48.6), (22.6, 49.1), (22, 49.2), (21, 49.4), (20.1, 49.2), (19.4, 49.6)]))
    if name == "AH":
        g = [B.country(n) for n in ("Austria", "Hungary", "Slovakia", "Slovenia", "Croatia", "Bosnia and Herzegovina")] + [B.country("Czechia") if "Czechia" in B._poly()[0] else B.country("Czech Republic")]
        gal = shapely.transform(G("GAL")[0], lambda c: np.stack([c[:, 0] * 360 - 180, np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * c[:, 1]))))], -1))
        tr = Polygon([(20.2, 46.2), (21.4, 44.9), (22.5, 45.4), (24.5, 45.5), (25.5, 45.4), (26.3, 45.7), (26, 46.6), (25.6, 47.3), (25, 47.8), (24.4, 48.3), (22.4, 49.1), (21.5, 48.0)])
        return B.geo(shapely.union_all([x.buffer(.03) for x in g] + [gal, tr]))
    if name == "PL39": return B.geo(Polygon([(18.4, 54.8), (18.6, 54.4), (18.9, 53.9), (19.2, 53.6), (19.8, 53.2), (20.7, 53.3), (21.6, 53.5), (22.1, 53.6), (22.6, 54), (22.8, 54.35), (23.3, 54.25), (24, 54), (24.3, 54.3), (24.9, 54.6), (25.2, 55), (25.9, 55.2), (26.6, 55.7), (27.6, 55.8), (27.9, 55.2), (27.1, 54.6), (26.7, 54.1), (26.7, 53.5), (27.1, 53.1), (27.5, 52.4), (27.2, 51.7), (27, 51), (26.3, 50.3), (26.2, 49.8), (26.2, 48.6), (25.3, 48.3), (24.9, 47.75), (24.4, 48.1), (23.5, 48.6), (22.6, 49.1), (22, 49.2), (21, 49.4), (20.1, 49.2), (19.4, 49.6), (18.8, 49.7), (18.5, 50), (18.8, 50.4), (18.4, 50.9), (18.2, 51.2), (17.2, 51.6), (16.4, 51.9), (15.9, 52.3), (16, 52.8), (17, 53.2), (17.2, 53.7), (17.4, 54.1), (17.9, 54.5), (18.2, 54.8)]).buffer(-.12).buffer(.12))
    return B.geo(B.country(name))
EU = ["Poland", "Ukraine", "Belarus", "Lithuania", "Latvia", "Estonia", "Russia", "Romania", "Hungary", "Slovakia", "Moldova", "Germany", "Austria", "Bulgaria", "Republic of Serbia", "Serbia", "Croatia", "Czechia", "Czech Republic", "Slovenia", "Bosnia and Herzegovina"]
def borders(f, a=.55, col=(36, 33, 29)):
    for n in EU:
        if n in B._poly()[0]: f.outline(G(n), col, a, 1)
# ------------------------------------------------------------------ helpers
class Track:
    """camera keys (t, (lon, lat, span, tilt)); eased van Wijk zooms between them, a slow creep in the holds"""
    def __init__(s, *k): s.k = k
    def __call__(s, t):
        k = s.k
        if t <= k[0][0]: return Cam(*k[0][1])
        for (a, p), (b, q) in zip(k, k[1:]):
            if t < b:
                u = (t - a) / (b - a); d = abs(math.log(q[2] / p[2])) + 2 * math.hypot(q[0] - p[0], q[1] - p[1]) / max(p[2], q[2]); return Cam(*zoom_path(p, q, ease(u) if d > .35 else u))
        return Cam(*k[-1][1])
@functools.lru_cache(1)
def _dark():
    f = B.ground(Cam(22.5, 49.4, 21, 0)); a = cv2.resize(f, (2240, 1260), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur(a, (0, 0), 5).astype(np.float32); g = a.mean(2, keepdims=True); a = np.clip((g - 128) * 1.5 + 112, 0, 255); return (a * np.array((.50, .48, .46), np.float32)).astype(np.uint8)
@functools.lru_cache(1)
def _pool():
    y, x = np.mgrid[0:H, 0:W]; return (.50 + .92 * np.exp(-(((x - W / 2) / 760) ** 2 + ((y - H * .50) / 430) ** 2)))[..., None].astype(np.float32)
MOTE = np.random.default_rng(8).random((46, 5))
class Dark(Frame):
    """a quiet studio backdrop: the same relief in the dark, drifting slowly under a pool of warm light, with dust"""
    def __init__(s, t=0.0):
        s.c = None; u = (t % 40) / 40; M = np.float32([[1, 0, -40 - 220 * u], [0, 1, -60 - 60 * u]]); s.a = np.clip(cv2.warpAffine(_dark(), M, (W, H)) * _pool(), 0, 255).astype(np.uint8)
        for a, b, c, d, e in MOTE: x = (a * W + t * (8 + 14 * c)) % W; y = (b * H - t * (5 + 9 * d)) % H; s.glow(x, y, 3 + 5 * e, (255, 220, 160), .16 + .22 * e * (.5 + .5 * math.sin(t * .9 + a * 20)))
def chapter(f, t, t0, t1, big, small, x=110, y=838):
    k = fade(t, t0, t1, .7, .5)
    if k <= 0: return
    if f.c is not None: f.band(k)
    f.rule(x, y - 26, 90 * eout((t - t0) / .8), k); f.text(x, y - 16, big, 74, k); f.text(x + 3, y + 88, small, 30, k, GOLD, "osw", "l", 3)
def note(f, t, t0, t1, txt, x=W / 2, y=930, size=46, col=CREAM, font="gar", anchor="m"):
    f.text(x, y, txt, size, fade(t, t0, t1, .5, .4), col, font, anchor)
def who(f, t, name, x, y, h, t0, t1=1e9, flip=False):
    k = ease((t - t0) / .55) * ease((t1 - t) / .45)
    f.sprite(name, x, y, h, k, flip, t, up=(1 - eout((t - t0) / .7)) * 16)
def onmap(f, t, name, lon, lat, h, t0, t1=1e9, dx=0, dy=0, flip=False):
    x, y = f.c.xy(lon, lat); who(f, t, name, x + dx, y + dy, h, t0, t1, flip)
# ------------------------------------------------------------------ shots
T1 = at("These are Hasidic"); T2 = at("But the real story"); T3 = at("First who are they"); T4 = at("The word Hasid"); T5 = at("And the story starts"); T6 = at("And now the names"); T7 = at("Belz")
T8 = at("When a rebbe died"); T9 = at("Meanwhile the borders"); T10 = at("Then came the Second"); T11 = at("In Brooklyn they started"); T12 = at("One group came from"); T13 = at("They brought a language"); T14 = at("In one village near")
T15 = at("Now about those hats"); T16 = at("Many married women"); T17 = at("But they don't agree"); T18 = at("So how many Hasidim"); T19 = at("And every Jewish New"); T20 = at("So back to Brooklyn"); TL = at("In 1772")
A1, A2, A3 = 0.0, at("In Crown Heights"), at("And in Borough Park"); AO = at("So how did the names")
CA = Track((-1, (-73.970, 40.676, .262, 30)), (AO - 1.0, (-73.968, 40.673, .250, 30)), (T1 - .3, (25.4, 51.4, 25, 24)))
def sA(t):
    c = CA(t); f = Frame(c); near = ease((.62 - c.span) / .28)
    if near > 0:
        for p, n, t0, t1 in ((WIL, "Williamsburg", -2, A2), (CRH, "Crown Heights", A2, A3), (BOP, "Borough Park", A3, AO - .9)): chapter(f, t, t0, t1, n, "BROOKLYN, NEW YORK")
        for p, n, s, t0, sp, dx, side in ((WIL, "SATMAR", "SATU MARE, ROMANIA", -2, "satmar_man", 0, "r"), (CRH, "LUBAVITCH", "LYUBAVICHI, RUSSIA", A2 + .1, "lubavitch_man", 0, "r"), (BOP, "BOBOV", "BOBOWA, POLAND", A3 + .1, "bobov_man", 0, "r")):
            x, y = c.xy(*p); f.pin(*p, t, t0, n, s, side, near, 58); c.span < .44 and who(f, t, sp, x + (-100 if side == "r" else 100), y + 62, 262, t0, AO - .35, side == "l")
    p = ease((t - AO - .2) / (T1 - AO - .2))
    if t > AO:
        for a, b in ((WIL, SATU), (CRH, LYUB), (BOP, BOBO)): f.route(a, b, p, bend=.10, w=5)
        for q, n, s, side in ((SATU, "Satu Mare", "ROMANIA", "r"), (LYUB, "Lyubavichi", "RUSSIA", "l"), (BOBO, "Bobowa", "POLAND", "l")): f.pin(*q, t, T1 - 1.5, n, s, side)
    return f
CB = Track((T2 - .5, (25.4, 51.2, 25, 24)), (T3 + .5, (25.4, 51.2, 22.5, 24)))
def sB(t):
    f = Dark(t)
    for i, (n, h) in enumerate((("satmar_man", 560), ("lubavitch_man", 545), ("rebbe_seated", 520), ("bobov_man", 565), ("woman_scarf", 530))):
        t0 = (T1 + .05 + .16 * i) if n != "rebbe_seated" else at("and the big fur hats") - .1
        who(f, t, n, 290 + 335 * i, 900 if n != "rebbe_seated" else 868, h, t0)
    return f
def sB2(t):
    f = Frame(CB(t), dim=.30, sat=.7); borders(f, .3); k = ease((t - T2 - .1) / .7)
    for q in (SATU, LYUB, BOBO, BELZ, SKV, MEDZ, UMAN): x, y = f.c.xy(*q); f.dot(x, y, k * (.15 if 350 < y < 660 and abs(x - W / 2) < 760 else .9), t=t, t0=T2 + .1)
    f.text(W / 2, 372, "Who Are Hasidic Jews?", 124, k, CREAM, "play", "m"); f.rule(W / 2 - 170 * eout((t - T2 - .3) / .9), 560, 340 * eout((t - T2 - .3) / .9), k); f.text(W / 2, 584, "THE MAP BEHIND THE NAMES", 46, ease((t - T2 - .5) / .7), GOLD, "osw", "m", 7); return f
def ring(f, x, y, r, col, a, k):
    if k <= 0: return
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * 16), int(y * 16)), int(r * eout(k) * 16), 255, -1, cv2.LINE_AA, 4); f.over(m, col, a * ease(k)); m[:] = 0; cv2.circle(m, (int(x * 16), int(y * 16)), int(r * eout(k) * 16), 255, 3, cv2.LINE_AA, 4); f.over(m, tuple(min(255, int(v * 1.5 + 30)) for v in col), .9 * ease(k))
def sC(t):
    f = Dark(t); a, b, c = at("The big one"), at("Inside it Orthodox"), at("And inside that"); m = at("But most Jews"); e = at("So Hasidic Jews are")
    ring(f, 640, 540, 455, (58, 78, 92), .55, (t - a) / .9); ring(f, 640, 640, 330, (92, 100, 88), .62, (t - b) / .9); ring(f, 640, 762, 185, (168, 132, 78), .85, (t - c) / .9)
    f.text(640, 128, "Jewish people", 50, ease((t - a - .3) / .5), anchor="m"); f.text(640, 350, "Orthodox Jews", 44, ease((t - b - .3) / .5), anchor="m"); f.text(640, 726, "Hasidim", 54, ease((t - c - .3) / .5), anchor="m")
    k1 = fade(t, b + 1.6, c, .5, .4); f.text(1200, 150, "Orthodox", 72, k1); f.text(1203, 256, "follow the religious laws closely", 46, k1, GOLD, "gar")
    who(f, t, "scholar_book", 1480, 930, 540, b + 1.8, c + .1); k2 = fade(t, c + .5, m, .5, .4); f.text(1200, 150, "Hasidim", 72, k2); f.text(1203, 256, "one part of Orthodox Judaism", 46, k2, GOLD, "gar"); who(f, t, "satmar_man", 1480, 930, 540, c + .5, m)
    k3 = ease((t - m) / .6); f.text(1200, 440, "Most Jews", 72, k3); f.text(1200, 540, "are not Hasidic", 72, k3, GOLD)
    q = at("First who are they"); f.text(W / 2, 440, "Who are they?", 104, fade(t, q, a - .2, .5, .4), anchor="m"); return f
def sD(t):
    f = Dark(t); k = ease((t - T4 - .15) / .6); f.text(1010, 330, "Hasid", 190, k); f.rule(1018, 596, 200 * eout((t - T4 - .5) / .9), k); f.text(1014, 622, "“a pious person”", 74, ease((t - at("a pious person")) / .5), GOLD, "gar"); who(f, t, "grandpa_smile", 660, 930, 660, T4 + .1); return f
PR = [at("With prayer"), at("With joy"), at("With a song"), at("Even with a dance")]; TS = at("But the ban"); SC = at("Scholars came"); OR = at("Ordinary people"); SR = at("Some rabbis did not")
CE = Track((T5 - .6, (25.0, 50.4, 24, 24)), (T5 + 3.6, (27.3, 49.75, 7.2, 30)), (SR - .3, (27.6, 49.78, 6.6, 30)), (TL + .1, (25.9, 54.35, 7.6, 28)), (TS - .1, (25.7, 54.4, 7.2, 28)), (TS + 2.4, (25.4, 49.5, 27, 20)), (T6 + .5, (25.3, 49.5, 26, 20)))
def sE(t):
    f = Frame(CE(t)); borders(f, .4 * ease((f.c.span - 5) / 12) + .12); g = ease((t - T5 - 1.6) / 1.2) * ease((SR + 1.0 - t) / .8); f.outline(G("Ukraine"), GOLD, .55 * g, 2); [f.pin(*q, t, T5 + 1.2, n, "", "r", .75 * ease((SR + .4 - t) / .5), 30) for q, n in (((30.52, 50.45), "Kyiv"), ((24.03, 49.84), "Lviv"))]
    f.pin(*MEDZ, t, T5 + 2.2, "Medzhybizh", "TODAY'S WESTERN UKRAINE", "l" if t < SR else "r", 1, 46, t1=SC); chapter(f, t, at("in the 1700s"), at("You can get"), "The 1700s", "WHERE THE STORY BEGINS")
    onmap(f, t, "healer_teach", *MEDZ, 400, at("A healer"), SR + .1, 150, 90); note(f, t, at("known as") - .1, at("You can get"), "A healer and mystic, known as the Baal Shem Tov", 1180, 900, 52)
    k = fade(t, at("You can get"), SC - .1, .6, .4); f.band(k); f.text(110, 790, "Closer to God in everyday life", 56, k); f.rule(112, 776, 90, k)
    for i, (p, w) in enumerate(zip(PR, ("prayer", "joy", "song", "dance"))): f.text(112 + i * 205, 872, w, 56, ease((t - p) / .3) * k, GOLD, "gar")
    onmap(f, t, "villager_joy", *MEDZ, 330, PR[2] - .1, PR[3], 480, 120); onmap(f, t, "villager_dance", *MEDZ, 330, PR[3], SR, 480, 120)
    onmap(f, t, "scholar_book", *MEDZ, 370, SC, SR, 780, 60); onmap(f, t, "traveler_man", *MEDZ, 330, OR, SR + .1, -160, 250); onmap(f, t, "woman_scarf", *MEDZ, 330, OR + .2, SR + .1, -330, 210)
    f.pin(*VIL, t, TL + .5, "Vilna", "TODAY VILNIUS, LITHUANIA", "r", 1, 52, t1=TS + 1.7); onmap(f, t, "rabbi_stern", *VIL, 400, SR + .2, TS + .2, -190, 120); k = fade(t, TL + .2, TS - .1, .5, .5); f.band(k * .7); f.text(1400, 700, "1772", 190, k, GOLD); f.text(1408, 930, "THE NEW MOVEMENT IS BANNED", 30, k, CREAM, "osw", "l", 2)
    s = at("Ukraine Belarus and"); L = (("Ukraine", "Ukraine", (31.3, 49.6), at("Ukraine Belarus and")), ("Belarus", "Belarus", (28.3, 53.4), at("Belarus and Poland")), ("Poland", "Poland", (19.2, 52.2), at("Poland and on to")), ("Hungary", "Hungary", (19.4, 47.1), at("Hungary and Romania")), ("Romania", "Romania", (25.2, 45.9), at("Romania And now")))
    for n, l, p, t0 in L: f.fill(G(n), (178, 152, 106), .29 * ease((t - t0) / .7), .7, 2)
    if t > TS:
        for i, (n, l, p, t0) in enumerate(L): f.route(MEDZ, p, ease((t - TS - .5 - i * .15) / 2.2), bend=.12, w=4, col=CREAM, al=.95 * (1 - ease((t - t0) / .7)))
    for n, l, p, t0 in L: x, y = f.c.xy(*p); f.text(x, y - 36, l, 50, ease((t - t0) / .7), anchor="m")
    return f
TR = at("People traveled"); AD = at("ask for advice"); MG = at("And many groups")
CF = Track((T6 - .5, (24.3, 50.2, 9, 30)), (T7 + .4, (24.1, 50.3, 6.6, 32)))
def sF(t):
    f = Frame(CF(t), sat=.92); borders(f, .3); x, y = f.c.xy(*BELZ); note(f, t, T6 + .1, T6 + 1.9, "And now, the names", W / 2, 180, 88, CREAM, "play")
    who(f, t, "rebbe_seated", x + 40, y + 190, 430, at("Hasidim gathered") + .3); k = fade(t, at("called rebbes") - .1, MG - .2); f.text(x + 270, y - 250, "rebbe", 96, k); f.text(x + 273, y - 122, "the leader of a Hasidic group", 54, k, CREAM, "gar")
    p = cl((t - TR) / 4.6); who(f, t, "horse_wagon", 120 + 420 * p, y + 330, 190, TR - .1); who(f, t, "traveler_man", 1800 - 470 * p, y + 330, 300, TR + .2, flip=True); who(f, t, "satmar_man", x - 300, y + 160, 330, at("sit at his table") - .4)
    f.pin(*BELZ, t, MG + .6, "a town, a name", "", "l", 0); note(f, t, MG + .3, T7 - .1, "The town gave the group its name", W / 2, 960, 58); return f
CG = Track((T7 - .5, (24.6, 51.0, 28.5, 18)), (T8 + .5, (24.8, 51.0, 27, 18)))
NM = ((BELZ, "Belz", "Belz", at("That's Belz"), T7), (BOBO, "Bobowa", "Bobov", at("was Bobov"), at("In Yiddish Bobowa")), (LYUB, "Lyubavichi", "Lubavitch", at("was Lubavitch"), at("Lyubavichi in Russia")), (SATU, "Satu Mare", "Satmar", at("was Satmar"), at("And Satu Mare")))
def sG(t):
    f = Frame(CG(t), dim=.10, sat=.85); borders(f, .4)
    for (q, a, b, tb, ta), side, ctry in zip(NM, "rllr", ("UKRAINE", "POLAND", "RUSSIA", "ROMANIA")):
        f.pin(*q, t, ta, a, ctry, side, 1, 50); x, y = f.c.xy(*q); k = ease((t - tb) / .4); s = 1 if side == "r" else -1; f.text(x + 26 * s, y + 30, b, 78, k, GOLD, "play", "l" if s > 0 else "r", up=(1 - k) * 14)
    k = ease((t - T7) / .5); f.band(k * .6); f.text(110, 850, "TODAY'S NAME", 28, k, CREAM, "osw", "l", 2); f.text(110, 892, "NAME IN YIDDISH", 28, k, GOLD, "osw", "l", 2); return f
def sH(t):
    f = Dark(t); a = T8; b = at("a son or a"); c = at("And sometimes"); d = at("and one group became two"); k = 1 - ease((t - c) / .5)
    who(f, t, "rebbe_seated", 560, 860, 520, a, c + .3); who(f, t, "bobov_man", 1290, 860, 520, b, c + .3); f.rule(770, 610, 300 * eout((t - b) / .7), k, GOLD, 4); f.text(560, 890, "rebbe", 48, k, GOLD, "gar", "m"); f.text(1290, 890, "son or son-in-law", 48, k * ease((t - b) / .5), GOLD, "gar", "m")
    if t > c:
        q = ease((t - c - .2) / .5); s = ease((t - d + .3) / 1.0); P = ((-1, "satmar_man"), (0, "boy_talk"), (1, "bobov_man"))
        for g in (-1, 1):
            for i, n in enumerate(("satmar_man", "traveler_man", "grandpa_smile") if g < 0 else ("bobov_man", "scholar_book", "lubavitch_man")): f.sprite(n, 960 + g * (165 + 170 * i + 170 * s), 800, 400, q, g > 0, t)
        f.text(960, 880, "one group", 54, q * ease(1 - 2 * s), CREAM, "gar", "m"); f.text(960, 880, "two groups", 54, ease(2 * s - 1), CREAM, "gar", "m"); f.rule(959, 420, 3, s * .8, GOLD, 420)
    return f
CI = Track((T9 - .5, (24.0, 50.2, 15.5, 22)), (T10 + .5, (24.0, 50.35, 12.5, 22)))
def sI(t):
    f = Frame(CI(t), sat=.9); a, b, c, d = at("Belz was in Austria"), at("Then in Poland"), at("Today it's in Ukraine"), at("The town never"); k = ease((t - c) / .5); borders(f, .5 * k)
    ka, kb = fade(t, a, b + .15, .4, .4), fade(t, b, c + .15, .4, .4); f.fill(G("AH"), (182, 152, 98), .40 * ka, .55, 2, 3); f.fill(G("PL39"), (158, 96, 80), .42 * kb, .55, 2, 3); f.fill(G("Ukraine"), (108, 128, 138), .32 * k, .8, 2)
    f.band(1.0); f.pin(*BELZ, t, T9 - .3, "Belz", "", "r", 1, 76)
    for n, s, u in (("Austria", "UNTIL 1918", fade(t, a, b, .4, .3)), ("Poland", "BETWEEN THE WARS", fade(t, b + .02, c, .4, .3)), ("Ukraine", "TODAY", fade(t, c + .02, d, .4, .3))): f.text(110, 760, n, 120, u); f.text(116, 912, s, 34, u, GOLD, "osw", "l", 3)
    f.text(110, 780, "The town never moved.", 92, ease((t - d - .05) / .5)); f.text(1810, 1010, "HISTORICAL BORDERS SIMPLIFIED", 18, .75 * max(ka, kb), CREAM, "osw", "r", 1); return f
LIGHTS = [(p[0], p[1]) for p in np.random.default_rng(12).normal((24.6, 50.7), (3.7, 2.3), (260, 2)) if 45.8 < p[1] < 56 and 17 < p[0] < 32.5 and not (p[1] < 47 and p[0] > 30)][:190]
NAMES = [("Belz", *BELZ), ("Bobowa", *BOBO), ("Satu Mare", *SATU), ("Skvyra", *SKV), ("Lyubavichi", *LYUB), ("Vilna", *VIL), ("Vyzhnytsia", 25.19, 48.25), ("Ger", 21.24, 52.03), ("Aleksandrów", 19.3, 51.82), ("Chernobyl", 30.22, 51.27), ("Karlin", 26.1, 52.11), ("Medzhybizh", *MEDZ)]
SX = at("murdered six million"); MH = at("Most of Europe's Hasidim"); HU = at("Hundreds of communities"); ES = at("Some people had"); SU = at("Some survived"); L40 = at("The Lubavitch rebbe reached"); S46 = at("The Satmar rebbe survived")
CJ = Track((T10 - .5, (24.6, 50.8, 20, 18)), (ES, (24.6, 50.8, 17.5, 18)), (L40 + .8, (-21, 49.5, 122, 18)), (T11 + .5, (-22, 49, 117, 18)))
def sJ(t):
    e = ease((t - T10) / 2.2); b = ease((t - ES) / 2.5); f = Frame(CJ(t), dim=.60 * e - .16 * b, sat=1 - .82 * e + .32 * b); wide = ease((f.c.span - 26) / 20)
    for i, (x, y) in enumerate(LIGHTS):
        r = (i * 37 % len(LIGHTS)) / len(LIGHTS); off = SX + r * (ES - 1.2 - SX); k = ease((t - T10 - .6) / 1.2) * (1 - ease((t - off) / 1.4) * (0 if r > .94 else 1)); X, Y = f.c.xy(x, y); k *= 1 - (Y > 850) * (1 - wide); f.glow(X, Y, 26 - 14 * wide, (255, 206, 130), .8 * k); f.glow(X, Y, 6, (255, 244, 214), .9 * k)
    for i, (n, x, y) in enumerate(NAMES):
        k = ease((t - T10 - .5 - i * .1) / .9) * (1 - .80 * ease((t - HU - i * .22) / 1.3)) * (1 - ease((t - ES) / .8)); X, Y = f.c.xy(x, y); k *= Y < 830; f.text(X, Y - 46, n, 34, k, CREAM, "gar", "m")
    f.text(W / 2, 905, "Six million Jews were murdered", 58, fade(t, SX - .1, MH - .1, .8, .6), CREAM, "play", "m"); f.text(W / 2, 905, "Most of Europe's Hasidim were among them", 58, fade(t, MH, HU - .1, .8, .6), CREAM, "play", "m"); f.text(W / 2, 905, "Many groups never came back", 58, fade(t, HU + 2.2, ES, .8, .5), CREAM, "play", "m")
    a, c = at("in 1940"), at("in 1946"); f.route((21.0, 52.2), NYC, ease((t - L40 - .3) / (a - L40)), bend=.16, w=4); f.route(SATU, NYC, ease((t - S46 - .4) / (c - S46)), bend=.02, w=4, col=(226, 150, 96)); x, y = f.c.xy(*NYC); f.dot(x, y, ease((t - L40 - .3) / .5), t=t, t0=L40 + .3); f.text(x - 20, y + 24, "New York", 52, ease((t - L40 - .5) / .5))
    f.text(1010, 262, "1940", 84, ease((t - a + .1) / .4), GOLD, "play", "m"); f.text(1010, 366, "THE LUBAVITCH REBBE", 28, ease((t - a + .1) / .4), CREAM, "osw", "m", 2); f.text(1010, 700, "1946", 84, ease((t - c + .1) / .4), (190, 134, 104), "play", "m"); f.text(1010, 804, "THE SATMAR REBBE", 28, ease((t - c + .1) / .4), CREAM, "osw", "m", 2); return f
CK = Track((T11 - .5, (-73.970, 40.684, .27, 32)), (T12 + .5, (-73.966, 40.681, .240, 32)))
def sK(t):
    f = Frame(CK(t), sat=.94); n = at("And the names of their towns"); r = at("They brought their traditions")
    chapter(f, t, T11 + .1, r, "Starting again", "BROOKLYN, AFTER THE WAR"); X, Y = f.c.xy(*CRH)
    who(f, t, "house_brooklyn", X + 130, Y + 60, 330, T11 + .5, n); who(f, t, "house_brooklyn", X + 330, Y + 100, 350, T11 + .8, n); who(f, t, "family_arrive", X - 170, Y + 190, 400, T11 + .2, at("their songs") + .1); who(f, t, "man_suitcase", X + 590, Y + 200, 370, T11 + 1.0, n)
    f.band(fade(t, r, n)); who(f, t, "men_dance", X - 190, Y + 190, 330, at("their songs"), n)
    for w, x in (("traditions", 420), ("songs", 960), ("memories", 1500)): f.text(x, 925, w, 58, fade(t, at("their " + w), n + .1, .35), GOLD, "gar", "m")
    for i, (p, m, s, side) in enumerate(((WIL, "Satmar", "FROM SATU MARE", "r"), (CRH, "Lubavitch", "FROM LYUBAVICHI", "r"), (BOP, "Bobov", "FROM BOBOWA", "l"))): f.pin(*p, t, n + .1 + i * .35, m, s, side, 1, 64)
    return f
NS5 = at("In the 1950s"); WC = at("They wanted to call"); TY = at("But the village says"); WR = at("a typist got"); NSQT = at("New Square")
CL = Track((T12 - .5, (28.2, 49.7, 12, 24)), (NS5 - .2, (29.3, 49.72, 7, 26)), (NS5 + 3.5, (-73.95, 40.97, 1.45, 28)), (WC + .6, (-73.97, 40.98, 1.32, 28)))
def sL(t):
    f = Frame(CL(t)); borders(f, .3); f.outline(G("Ukraine"), GOLD, .8 * (1 - ease((t - NS5) / .8)), 2); f.pin(30.52, 50.45, t, T12, "Kyiv", "", "r", .8, 32, t1=NS5 + .6); f.pin(*SKV, t, T12 + 1.2, "Skvyra", "UKRAINE", "r", 1, 64, t1=NS5 + 1.0); k = ease((t - at("called Skvyra") - .2) / .4) * (1 - ease((t - NS5) / .5)); x, y = f.c.xy(*SKV); f.text(x + 26, y + 26, "in Yiddish, Skvir", 48, k, GOLD, "gar")
    if t > NS5: f.route(SKV, NSQ, ease((t - NS5) / 2.9), bend=.10); f.pin(-73.97, 40.75, t, NS5 + 3.0, "New York City", "", "r", 1, 44); f.pin(*NSQ, t, at("north of New York") , "a new village", "1950s", "r", 1, 56)
    return f
def sL2(t):
    f = Dark(t); q = ease((t - TY) / .5) * (1 - ease((t - at("And that's why") + .1) / .5)); g = 1 - q
    f.sprite("road_sign", 960, 960, 760, g * ease((t - WC) / .5), t=0, shadow=False)
    f.text(960, 300, "NEW SKVIR", 92, ease((t - at("New Skvir") + .1) / .3) * (1 - ease((t - TY) / .4)), (250, 250, 244), "osw", "m", 4); f.text(960, 300, "NEW SQUARE", 92, ease((t - NSQT) / .25), (250, 250, 244), "osw", "m", 4)
    f.sprite("typist", 960, 930, 640, q * (1 - ease((t - at("got it wrong") - .1) / .3)), t=t); f.sprite("typist_oops", 960, 930, 640, q * ease((t - at("got it wrong") - .1) / .3), t=t); note(f, t, TY + .3, at("And that's why") - .1, "the village's own story", 960, 960, 46, GOLD); return f
CM = Track((T13 - .5, (17.5, 50.5, 34, 20)), (T14 + .5, (19.5, 50.5, 29, 20))); YI = at("Yiddish"); GE = at("mostly out of"); HE = at("with Hebrew and"); LE = at("and it's written"); TM = at("more than ten million"); TD = at("Today many of the")
def sM(t):
    f = Frame(CM(t), dim=.22, sat=.75); borders(f, .35); f.fill(G("Germany"), (178, 152, 106), .36 * ease((t - GE) / .6) * (1 - ease((t - TM + .8) / .6)), .7, 2); big = 1 - ease((t - TM + .7) / .5)
    for n in ("Poland", "Ukraine", "Belarus", "Russia", "Slovakia"): f.fill(G(n), (154, 98, 84), .33 * ease((t - at("Slavic words")) / .6) * big, .5, 2)
    f.text(1370, 150, "Yiddish", 150, ease((t - YI) / .4) * big, CREAM, "play", "m"); f.text(1370, 340, "ייִדיש", 150, ease((t - LE) / .5) * big, GOLD, "heb", "m"); f.text(1370, 540, "“YIDDISH”, IN HEBREW LETTERS", 26, ease((t - LE - .3) / .5) * big, CREAM, "osw", "m", 2)
    x, y = f.c.xy(10.2, 51); f.text(x, y - 40, "German", 60, ease((t - GE) / .5) * big, anchor="m"); f.text(1370, 690, "+ Slavic words", 48, ease((t - at("Slavic words")) / .5) * big, CREAM, "play", "m"); f.text(1370, 610, "+ Hebrew words", 48, ease((t - HE) / .5) * big, CREAM, "play", "m")
    k = fade(t, TM - .1, TD + .1); f.text(W / 2, 330, "10 million +", 190, k, GOLD, "play", "m"); f.text(W / 2, 590, "Yiddish speakers before the war", 60, k, CREAM, "gar", "m")
    who(f, t, "boy_talk", 760, 930, 520, TD); who(f, t, "girl_talk", 1160, 930, 510, TD + .2); note(f, t, TD + 1.2, T14, "Today, many of the children who grow up speaking it are Hasidic", W / 2, 180, 52); return f
CN = Track((T14 - .5, (-74.0, 41.08, 1.5, 30)), (T14 + 3.0, (-74.06, 41.27, .72, 32)), (T15 + .5, (-74.05, 41.28, .62, 32))); KJT = at("Kiryas Joel"); NT = at("nine in ten"); HF = at("And half the people")
def sN(t):
    f = Frame(CN(t), dim=.14 * ease((t - NT) / .6)); f.pin(-73.97, 40.75, t, T14, "New York City", "", "r", 1, 44); f.pin(*KJ, t, KJT, "Kiryas Joel", "NEW YORK STATE", "l", 1, 62)
    for i in range(10):
        k = ease((t - NT - i * .07) / .3); x = 1130 + 64 * i; m = np.zeros((H, W), np.uint8)
        if k > 0: cv2.circle(m, (x * 16, 420 * 16), int(24 * k * 16), 255, -1, cv2.LINE_AA, 4); f.over(m, GOLD if i < 9 else (120, 112, 104), .95 * k)
    k = ease((t - NT) / .5); f.text(1106, 230, "9 in 10", 104, k, GOLD); f.text(1108, 466, "speak Yiddish at home", 48, k, CREAM, "gar"); k = ease((t - HF) / .5); f.text(1106, 590, "Half", 104, k, GOLD); f.text(1108, 736, "are under fifteen", 48, k, CREAM, "gar"); who(f, t, "boy_talk", 1560, 850, 260, HF + .2); who(f, t, "girl_talk", 1730, 850, 255, HF + .4); return f
SH = at("is called a shtreimel"); MA = at("In many groups married"); TU = at("Not on a normal"); WH = at("Where does it"); FU = at("Fur hats were once"); FC = at("Fashion changed"); TH = at("The hat became"); US = at("And there's no single"); TA = at("Some groups wear"); LU = at("Lubavitch men don't"); CLU = at("So sometimes")
def sO(t):
    f = Dark(t); a = T15
    if t < WH + .5:
        who(f, t, "fur_hat", 960, 700, 420, a + .1, MA); f.text(960, 770, "shtreimel", 100, fade(t, SH + .3, MA), CREAM, "play", "m"); who(f, t, "hat_shtreimel", 620, 900, 700, MA, TU + .1); k = fade(t, at("on the Sabbath"), TU + .1); f.text(1080, 390, "On the Sabbath", 78, k); f.text(1080, 500, "and holidays", 78, k * ease((t - at("and on holidays")) / .4)); k = fade(t, MA + .2, TU + .1); f.text(1083, 340, "MARRIED MEN, IN MANY GROUPS", 28, k, GOLD, "osw", "l", 2)
        who(f, t, "satmar_man", 700, 930, 640, TU, WH + .2); f.text(1040, 470, "A normal Tuesday", 82, fade(t, TU + .1, WH + .2))
    k = fade(t, WH, FU, .5, .4); f.text(960, 420, "Where does it come from?", 88, k, CREAM, "play", "m"); f.text(960, 560, "Nobody knows for sure", 58, k * ease((t - at("Nobody knows")) / .4), GOLD, "gar", "m")
    who(f, t, "hat_noble", 640, 900, 660, FU, US + .1); k = fade(t, FU + .2, FC); f.text(1060, 420, "Once in fashion", 82, k); f.text(1063, 540, "across Eastern Europe", 54, k, GOLD, "gar"); who(f, t, "hat_shtreimel", 1290, 900, 660, FC + .3, US + .1); f.rule(870, 600, 180 * eout((t - FC - .1) / .6), fade(t, FC, US), GOLD, 4); 
    k = fade(t, FC, US); f.text(640, 910, "a fashion", 64, k, CREAM, "gar", "m"); f.text(1290, 910, "a tradition", 64, fade(t, TH, US), GOLD, "gar", "m")
    for n, x, h, t0, l, s in (("hat_shtreimel", 430, 560, US, "Shtreimel", "MANY GROUPS"), ("hat_spodik", 960, 640, TA - .1, "Spodik", "SOME GROUPS"), ("hat_fedora", 1490, 560, LU - .1, "Fedora", "LUBAVITCH")): who(f, t, n, x, 800, h, t0); k = ease((t - t0 - .3) / .4); f.text(x, 820, l, 60, k, CREAM, "play", "m"); f.text(x, 912, s, 28, k, GOLD, "osw", "m", 3)
    note(f, t, CLU, T16, "A hat can be a clue to the town", 960, 60, 60); return f
FA = at("And in most groups")
def sP(t):
    f = Dark(t); who(f, t, "mother_wig", 660, 900, 620, T16, FA); who(f, t, "woman_scarf", 1260, 900, 600, at("or a scarf") - .4, FA); f.text(660, 915, "a wig", 58, fade(t, at("a wig"), FA), GOLD, "gar", "m"); f.text(1260, 915, "a scarf", 58, fade(t, at("a scarf"), FA), GOLD, "gar", "m")
    f.text(W / 2, 150, "Life turns around", 76, fade(t, FA + .15, at("But they don't agree"), .5, .4), CREAM, "play", "m")
    for n, x, h, w in (("family_arrive", 330, 0, "family"), ("grandpa_smile", 330, 520, "family"), ("scholar_book", 760, 520, "prayer"), ("boy_talk", 1130, 430, "school"), ("neighbors_help", 1560, 450, "neighbors")):
        if h: t0 = at(w + (" prayer" if w == "family" else " school" if w == "prayer" else " and helping" if w == "school" else "")); who(f, t, n, x, 850, h, t0 - .1); f.text(x, 875, w, 56, ease((t - t0) / .4), GOLD, "gar", "m")
    return f
DO = at("Lubavitch does the"); AW = at("all over the world"); CITY = [(-0.1, 51.5), (2.35, 48.85), (37.6, 55.75), (13.4, 52.5), (28.0, -26.2), (-46.6, -23.5), (-58.4, -34.6), (151.2, -33.9), (77.2, 28.6), (100.5, 13.75), (139.7, 35.7), (34.8, 32.0), (-118.2, 34.0), (-99.1, 19.4), (-79.4, 43.7), (30.5, 50.45), (116.4, 39.9), (18.4, -33.9), (-74.1, 4.7)]
CQ = Track((DO - .5, (-40, 38, 120, 8)), (AW + 1.8, (12, 22, 316, 0)), (T18 + .5, (12, 22, 308, 0)))
def sQ(t):
    f = Dark(t); 
    for i, n in enumerate(("satmar_man", "woman_scarf", "grandpa_smile", "boy_talk")): who(f, t, n, 560 + 265 * i, 830, 500 if n != "boy_talk" else 400, T17 + .1 + i * .12)
    note(f, t, at("Some groups prefer"), DO, "Some keep to themselves", 960, 890, 60); return f
def sQ2(t):
    f = Frame(CQ(t), sat=.9)
    for i, p in enumerate(CITY): u = ease((t - at("It sends families") - i * .10) / 1.6); f.route(NYC, p, u, bend=.10, w=3, al=.8); x, y = f.c.xy(*p); f.glow(x, y, 16, GOLD, .55 * ease((u - .95) / .05)) if u > .95 else None
    f.pin(*NYC, t, DO, "Lubavitch", "BROOKLYN", "r", 1, 54, t1=AW); who(f, t, "young_couple", 330, 1000, 340, at("It sends families")); return f
IS, UST, OTH = at("Nearly half were"), at("About four in ten"), at("And there are communities"); HP = at("hundred and thirty thousand"); ILS, MON, LON, ANT = (34.9, 31.6), (-73.57, 45.5), (-0.12, 51.5), (4.4, 51.2)
CR = Track((T18 - .5, (-30, 41, 152, 12)), (T19 + .5, (-30, 41, 144, 12)))
def sR(t):
    f = Frame(CR(t), sat=.85, dim=.08); k = 1 - ease((t - IS + .1) / .5); f.text(960, 330, "about 130,000", 170, ease((t - HP + .3) / .5) * k, GOLD, "play", "m"); f.text(960, 565, "Hasidic households worldwide (2016 study)", 54, ease((t - HP) / .5) * k, CREAM, "gar", "m"); note(f, t, T18 + .1, HP - .1, "How many Hasidim are there?", 960, 440, 84, CREAM, "play")
    for p, a, b, t0, side, r in ((ILS, "Nearly half", "ISRAEL", IS, "l", 210), ((-90, 38.5), "About 4 in 10", "UNITED STATES", UST, "r", 200)): x, y = f.c.xy(*p); u = ease((t - t0) / .7); f.glow(x, y, r * .55 * u + 2, GOLD, .32 * u); f.pin(*p, t, t0, a, b, side, 1, 72)
    f.pin(*LON, t, at("in London"), "London", "", "l", 1, 44); f.pin(*ANT, t, at("Antwerp"), "Antwerp", "", "r", 1, 44); f.pin(*MON, t, at("and Montreal") + .1, "Montreal", "", "r", 1, 44); return f
UM = at("to a city called Uman"); PG = at("They pray at"); EV = at("Even during the war"); OV = at("they came overland")
CS = Track((T19 - .5, (10, 46, 60, 18)), (UM + 1.0, (28.6, 48.9, 17, 26)), (T20 + .5, (27.8, 49.0, 14.5, 26)))
def sS(t):
    f = Frame(CS(t)); borders(f, .4); f.outline(G("Ukraine"), GOLD, .8 * ease((t - at("go back to")) / .6), 2)
    for i, p in enumerate((ILS, (2.3, 48.8), (-.1, 51.5), NYC, (4.4, 51.2))): f.route(p, UMAN, ease((t - T19 - .6 - .15 * i) / 4.2), bend=.10, w=4, al=1 - ease((t - EV) / .8))
    f.pin(*UMAN, t, UM, "Uman", "UKRAINE", "r", 1, 72); x, y = f.c.xy(*UMAN); chapter(f, t, T19 + .3, UM + .4, "Every Jewish New Year", "TENS OF THOUSANDS OF PILGRIMS")
    f.band(fade(t, PG, EV)); f.text(W / 2, 930, "The grave of a rebbe who died in 1810", 58, fade(t, PG + .2, EV), CREAM, "gar", "m"); 
    for i, (p, n) in enumerate((((21.9, 50.0), "Poland"), ((26.3, 47.8), "Romania"), ((28.8, 47.2), "Moldova"))): f.route(p, UMAN, ease((t - OV + .3 - .1 * i) / 1.1), bend=.03, w=6, col=(190, 134, 104)); X, Y = f.c.xy(*p); f.text(X + (18 if n == "Moldova" else -14), Y - 26, n, 40, ease((t - OV + .2 - .15 * i) / .4), CREAM, "play", "l" if n == "Moldova" else "r")
    who(f, t, "pilgrim_walk", x - 440 + 10 * (t - UM), y + 330, 330, UM + .4, OV + 9); who(f, t, "scholar_book", x + 330, y + 290, 330, PG); who(f, t, "satmar_man", x + 560, y + 330, 340, PG + .2); chapter(f, t, EV + .1, T20, "No flights", "SINCE 2022, PILGRIMS CROSS BY LAND"); return f
E1, E2, E3, E4, E5 = at("A city in Romania", 2), at("A village in Russia", 2), at("A small town in Poland", 2), at("An ocean away"), at("And so are the names")
CT = Track((T20 - .5, (-73.970, 40.684, .27, 32)), (E1 - 1.15, (-73.967, 40.682, .25, 32)), (E1 + .55, (-19, 50.0, 122, 18)), (E4 + .8, (-19, 50.0, 117, 18)), (E5 - .5, (-73.968, 40.683, .258, 30)), (TE + 1, (-73.966, 40.681, .240, 30)))
def sT(t):
    f = Frame(CT(t)); far = ease((f.c.span - 8) / 30); near = ease((.62 - f.c.span) / .28)
    for a, b, t0, n, c, side in ((WIL, SATU, E1, "Satu Mare", "ROMANIA", "d"), (CRH, LYUB, E2, "Lyubavichi", "RUSSIA", "l"), (BOP, BOBO, E3, "Bobowa", "POLAND", "l")):
        if t > t0: f.route(b, a, ease((t - t0 - .1) / 1.5), bend=.09, w=4, al=far); f.pin(*b, t, t0 + .1, n, c, side, far, 46)
    X, Y = f.c.xy(-73.9, 40.7); f.text(X + 4, Y + 24, "Brooklyn", 56, far * ease((t - E1 - .3) / .5))
    for p, m, s, sp, side, t0 in ((WIL, "Satmar", "SATU MARE, ROMANIA", "satmar_man", "r", E5), (CRH, "Lubavitch", "LYUBAVICHI, RUSSIA", "lubavitch_man", "r", E5 + .3), (BOP, "Bobov", "BOBOWA, POLAND", "bobov_man", "l", E5 + .6)):
        t0 = T20 - .3 if t < E4 else t0; x, y = f.c.xy(*p); f.pin(*p, t, t0, m, s if t > E4 else "", side, near, 66); k = near * ease((.44 - f.c.span) / .14) * ease((t - t0) / .5); f.sprite(sp, x + (-100 if side == "r" else 100), y + 62, 268, k, side == "l", t)
    return f
CU = Track((TE - .5, (25.6, 50.6, 27, 20)), (TOTAL + 1, (25.6, 51.1, 23, 20)))
def slot(f, x, y, r, a, col=GOLD, th=3, fill=(18, 17, 16)):
    if a <= .01: return
    x0, y0, x1, y1 = f.roi(x - r - 6, y - r - 6, x + r + 6, y + r + 6); q = f.a[y0:y1, x0:x1]; o = q.copy(); c = (int((x - x0) * 16), int((y - y0) * 16)); cv2.circle(o, c, int(r * 16), fill, -1, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - .62 * a, o, .62 * a, 0); o = q.copy(); cv2.circle(o, c, int(r * 16), col, th, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def panel(f, x, y, w, h, a, col=GOLD, th=3, fill=(18, 17, 16), al=.62):
    if a <= .01: return
    q = f.a[y - 6:y + h + 6, x - 6:x + w + 6]; o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), fill, -1); q[:] = cv2.addWeighted(q, 1 - al * a, o, al * a, 0); o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), col, th, cv2.LINE_AA); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def sU(t):
    """closing card: like, subscribe, comment on their words; an empty 16:9 frame and a circle wait for YouTube's own end screen elements"""
    f = Frame(CU(t), dim=.42, sat=.75); borders(f, .25)
    for i, q in enumerate((SATU, LYUB, BOBO, BELZ, SKV, MEDZ, UMAN)): x, y = f.c.xy(*q); f.glow(x, y, 26, (255, 214, 140), .5 + .2 * math.sin(t * 1.3 + i))
    a = ease((t - TE - .3) / .8); f.text(130, 92, "Thank you for watching", 76, a); f.rule(133, 204, 170 * eout((t - TE - .4) / .9), a)
    b = ease((t - TE - .8) / .8); f.text(130, 262, "WATCH NEXT", 38, b, GOLD, "osw", "l", 5); panel(f, 130, 330, 896, 504, b)
    f.text(1450, 262, "SUBSCRIBE", 38, b, GOLD, "osw", "m", 5); slot(f, 1450, 500, 165, b)
    cm, lk, sb = LK + 3.3, LK + 4.3, LK + 5.3
    for x, n, w, t0 in ((1230, "ikon_yorum", "Comment", cm), (1450, "ikon_begen", "Like", lk), (1670, "ikon_zil", "Subscribe", sb)):
        k = ease((t - TE - 1.0) / .7); h = ease((t - t0) / .25); p = 1 + .28 * h * math.exp(-max(0, t - t0) * 3.2); f.glow(x, 760, 120, (235, 205, 150), .22 * h * math.exp(-max(0, t - t0 - .3) * .9)); f.sprite(n, x, 760 + 48 * p, 96 * p, k * (.55 + .45 * h), shadow=False); f.text(x, 822, w, 40, k * (.6 + .4 * h), CREAM, "gar", "m")
    f.text(W / 2, 925, "Where does your town's name come from?", 58, ease((t - LK - .5) / .7), CREAM, "gar", "m"); return f
SHOTS = [(0, sA), (T1 - .05, sB), (T2 - .1, sB2), (T3 - .1, sC), (T4 - .1, sD), (T5 - .15, sE), (T6 - .1, sF), (T7 - .1, sG), (T8 - .15, sH), (T9 - .1, sI), (T10 - .15, sJ), (T11 - .15, sK), (T12 - .15, sL), (WC - .15, sL2), (T13 - .1, sM), (T14 - .1, sN), (T15 - .1, sO), (T16 - .1, sP), (T17 - .1, sQ), (DO - .1, sQ2), (T18 - .1, sR), (T19 - .15, sS), (T20 - .15, sT), (TE - .1, sU)]
DIS = .30        # half length of a dissolve
def frame(t):
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
    o = f.finish(t); e = ease((TOTAL - t) / .5); return o if e >= 1 else (o * e).astype(np.uint8)
def load(): B.load(PLAKA, ["dunya", "atlantik", "avrupa", "dogu", "deu", "nyc", "ny2", "brooklyn"])
if __name__ == "__main__":
    if sys.argv[1] != "video": load()
    if sys.argv[1] == "parca":      # one worker: raw frames a..b into a silent h264 part
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if len(sys.argv) > 5 else "medium", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if sys.argv[1] == "video":      # video t0 t1 out.mp4 : parts in 4 processes, then voice + sfx (out/ses.wav)
        t0, t1, o = float(sys.argv[2]), min(TOTAL, float(sys.argv[3])), sys.argv[4]; a, b = round(t0 * FPS), round(t1 * FPS); n = max(4, (b - a) // 450); e = [a + (b - a) * i // n for i in range(n + 1)]; d = o + "_p"; os.makedirs(d, exist_ok=True); Q = [(i, e[i], e[i + 1]) for i in range(n)]
        from concurrent.futures import ThreadPoolExecutor
        def job(q):
            f = f"{d}/{q[0]:03d}.mp4"
            if not os.path.exists(f + ".ok"): subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(q[1]), str(q[2]), f], check=True); open(f + ".ok", "w").close()
        with ThreadPoolExecutor(4) as ex: list(ex.map(job, Q))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i:03d}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", o], check=True)
    if sys.argv[1] == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(os.path.join(OUT, f"kare_{t:06.2f}.jpg"), frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])

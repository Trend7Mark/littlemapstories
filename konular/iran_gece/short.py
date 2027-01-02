"""İran, yeniden (Iran again), 2 January 2027. Vertical (1080x1920) Turkish Reels for the user's own account; opens and closes with the New Year's Eve film (ayni_gece).
PLAKA=<plates: dunya orta amerika iran> python short.py kare t1 t2 ... | video out.mp4 | sure.   Sound: ../iran_savasi/ses.py konu=<this folder>
Every claim carries its speaker on screen (KAYNAKLAR.md).  The fate of Mojtaba Khamenei is NOT confirmed: the film never says he is dead."""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "iran_savasi")); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920; B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR")      # cuts with ğ ş İ
import story as S
from story import Track, who, onmap, ship, strike, blast, line, label, country, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, BLUE, RED
W, H, FPS = 1080, 1920, 30; DIL = os.environ.get("DIL", "tr"); EK = "" if DIL == "tr" else "_" + DIL; FA = DIL == "fa"; OUT = os.path.join(HERE, "out", *([DIL] if EK else [])); os.makedirs(OUT, exist_ok=True); B.SPR[0] = os.path.join(HERE, "sprites"); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
import shapely
SPLIT = {"Gaza": lambda: S.shapely_parts("Palestine", lambda q: q.centroid.x < 34.7), "West Bank": lambda: S.shapely_parts("Palestine", lambda q: q.centroid.x >= 34.7), "SOM": lambda: B.geo(shapely.union_all([B.country("Somalia").buffer(.03), B.country("Somaliland").buffer(.03)]).buffer(-.03))}
S.shapely_parts = lambda n, ok: B.geo(shapely.geometry.MultiPolygon([q for q in getattr(B.country(n), "geoms", [B.country(n)]) if ok(q)]))
_G = functools.lru_cache(None)(S.G); _P = functools.lru_cache(None)(lambda n: SPLIT[n]()); G = S.G = lambda n: _P(n) if n in SPLIT else _G(n)
WAR = ("Palestine", "Lebanon", "Yemen", "SOM", "Sudan", "Nigeria", "Iran", "Syria", "Cuba"); WEST = ("United States of America", "United Kingdom", "France", "Germany", "Italy")
S.NEAR = tuple(dict.fromkeys(S.NEAR + ("Sudan", "South Sudan", "Ethiopia", "Eritrea", "Djibouti", "Kenya", "Somalia", "Chad", "Libya", "Niger", "Nigeria", "Benin", "Cameroon", "Uganda", "Burkina Faso", "Ghana", "Togo", "Mali", "Algeria", "Tunisia", "Morocco",
    "United States of America", "Canada", "Mexico", "Cuba", "Haiti", "Jamaica", "United Kingdom", "Ireland", "France", "Germany", "Italy", "Spain", "Portugal", "Belgium", "Netherlands", "Denmark", "Poland", "Czechia", "Austria", "Switzerland", "Greece", "Cyprus", "Malaysia", "Indonesia", "India", "China", "Myanmar", "Thailand", "Vietnam")))
def _ok(n):
    try: G(n); return True
    except Exception: print("no country", n); return False
S.NEAR = tuple(n for n in S.NEAR if _ok(n)); borders = S.borders
def load(): B.load(PLAKA, ["dunya", "amerika", "orta", "iran"])
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(37.4, 48.4, 7, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(HERE, f"words{EK}.json"))); SPOKEN = {w[2] for w in WD}; S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at; TALK = WD[-1][1]; TOTAL = TALK + 3.0
# ---------------------------------------------------------------- captions, as in the Hasidic summary
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if (w[2][-1] in ".,?!،؟:") or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
    return o + ([c] if c else [])
PH = phrases(); CAPW, CAPG = (252, 249, 240), (246, 200, 96)
@functools.lru_cache(400)
def letters(txt, size, col):
    if FA: a, w = _text(txt, int(size * 1.06), col, "osw", 0); return a
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(B.ROOT, "fonts", B.FONTS["osw"] + ".ttf"), size); im = Image.new("L", (int(f.getlength(txt, features=B.FT)) + len(txt) + 60, int(size * 1.5) + 48), 0); d = ImageDraw.Draw(im); x = 24
    for ch in txt: d.text((x, 24), ch, font=f, fill=255, features=B.FT); x += f.getlength(ch, features=B.FT) + 1
    m = np.asarray(im).astype(np.float32) / 255; o = cv2.GaussianBlur(np.roll(m, 3, 0), (0, 0), 2.5) * .95; return np.dstack([m[..., None] * np.array(col, np.float32) + (o * (1 - m))[..., None] * np.array((18, 16, 15), np.float32), m + o * (1 - m)]).astype(np.float32)
def caption(f, t):
    for i, p in reversed(list(enumerate(PH))):
        e = min(PH[i + 1][0][0] if i + 1 < len(PH) else p[-1][1] + .5, p[-1][1] + .5)
        if p[0][0] - .04 <= t < e:
            ws = [B.text(w[2], 82, CREAM, "osw", 1)[1] for w in p]; x = W / 2 - (sum(ws) + 20 * (len(p) - 1)) / 2
            if FA:                               # read from the right
                x = W / 2 + (sum(ws) + 20 * (len(p) - 1)) / 2
                for w, l in zip(p, ws): f.blit(letters(w[2], 82, CAPG if w[0] - .03 <= t < w[1] + .12 else CAPW), x - l - B.PAD, 1384 - B.PAD); x -= l + 20
                return
            for w, l in zip(p, ws): f.blit(letters(w[2], 82, CAPG if w[0] - .03 <= t < w[1] + .12 else CAPW), x - 24, 1400 - 24); x += l + 20
            return
def top(f, k, h=780):
    if k > 0: f.a[:h] = (f.a[:h] * (1 - .66 * k * np.clip(1 - np.arange(h) / h, 0, 1) ** .8)[:, None, None]).astype(np.uint8)
def fit(s, size, font, w=1000, track=0):
    while size > 30 and B.text(s, size, CREAM, font, track)[1] > w: size -= 2
    return size
def title(f, t, t0, t1, a, b="", y=205, s=150, sb=46, band=True, col=CREAM):
    k = fade(t, t0, t1, .35, .3); s = fit(a, s, "play"); band and top(f, k); f.text(W / 2, y, a, s, k, col, "play", "m"); b and f.text(W / 2, y + s * 1.34, b, fit(b, sb, "osw", 980, 4), k, GOLD, "osw", "m", 4)
USA, UK, FRA, DEU, ITA = (-98.0, 39.3), (-1.6, 52.6), (2.4, 46.7), (10.2, 51.0), (12.4, 42.8)
FIRE, WARM, UKC, FRC, ITC = (214, 72, 44), (240, 186, 74), (206, 92, 92), (84, 132, 206), (104, 168, 110)
def edges(f):
    """the terrain ends at 79 N and 66 S: fade the map into deep blue before that"""
    y = np.arange(H, dtype=np.float32); n, s = f.c.xy(f.c.lon, 76.5)[1], f.c.xy(f.c.lon, -62)[1]; k = np.clip((n + 170 - y) / 170, 0, 1) + np.clip((y - s + 170) / 170, 0, 1); k = np.clip(k, 0, 1); k = (k * k * (3 - 2 * k))[:, None, None]; f.a = (f.a * (1 - k) + np.array((9, 34, 62), np.float32) * k).astype(np.uint8)
def war(f, n, k, a=.62): f.fill(G(n), FIRE, a * k, .95, 4)
def dim(f, k):                                   # night over the warring half of the world
    if k > 0: f.a = (f.a * (1 - k) + f.a * np.array((.52, .60, .82), np.float32) * k).astype(np.uint8)
def smoke(f, t, x, y, h, t0, a=.9): f.sprite("smoke_column", x + 5 * np.sin(t * .7 + x), y, h * (1 + .03 * np.sin(t * .9 + x)), a * ease((t - t0) / .9), t=t, shadow=False); f.glow(x, y - 12, h * .32, (255, 140, 60), .34 * ease((t - t0) / .9) * (1 + .2 * np.sin(t * 9 + x)))
def fireworks(f, t, spots, t0, r=150, t1=1e9):
    """round bursts that open, fall a little and fade; seeded, so every frame can be drawn alone"""
    for i, (x, y, c, d) in enumerate(spots):
        u = t - t0 - d
        if u < 0 or t > t1 + .4: continue
        P = 2.3; n = int(u // P); u -= n * P; q = np.random.default_rng(100 * i + n); x_, y_ = x + q.uniform(-60, 60), y + q.uniform(-40, 40); k = eout(u / .9); a = ease(u / .08) * (1 - ease((u - .7) / 1.1)) * ease((t1 - t) / .4)
        if a < .02: continue
        m = np.zeros((H, W), np.uint8)
        for j in range(54):
            z = 2 * np.pi * j / 54 * (1 if j < 54 else 1) + n + q.uniform(-.05, .05); v = r * ((.86, 1.0, .5)[j % 3] + q.uniform(-.06, .06)); p, o = [(x_ + v * g_ * np.cos(z), y_ + v * g_ * np.sin(z) + 70 * u * u * g_) for g_ in (k, max(0, k - .42 * (1 - u / P)))]
            cv2.line(m, tuple(int(e * 8) for e in o), tuple(int(e * 8) for e in p), 255, 2, cv2.LINE_AA, 3); cv2.circle(m, tuple(int(e * 8) for e in p), 26, 255, -1, cv2.LINE_AA, 3)
        f.glow(x_, y_, r * 1.1, c, .42 * a); f.over(cv2.GaussianBlur(m, (0, 0), 7), c, .7 * a); f.over(m, tuple(int(e * .5 + 127) for e in c), a)
def half(f, t, t0, split):
    """the two halves of the same night: lights above, fire below"""
    y = np.arange(860, dtype=np.float32)[:, None, None] / 860; g = f.a[:860].astype(np.float32).mean(2, keepdims=True) / 60; f.a[:860] = np.clip(g * (np.array((44, 26, 40), np.float32) * (1 - y) + np.array((128, 70, 30), np.float32) * y), 0, 255).astype(np.uint8); k = ease((t - split) / .35); f.a[860:] = (f.a[860:] * (.55 + .35 * k)).astype(np.uint8)
FW = ((170, 560, (255, 196, 84), 0), (915, 520, (120, 200, 255), .7), (880, 640, (255, 130, 110), 1.5), (200, 690, (190, 230, 130), 1.9))
def top_works(f, t, t0, r): low_ = f.a[858:].copy(); fireworks(f, t, FW, t0, r); f.a[858:] = low_      # the sparks stay in the upper half
def shot(cam, land, t0, t1, big, sub, body, tilt=18, s=170):
    """a warring country: night, its shape in fire, one name, one sourced line"""
    def v(t):
        f = Frame(cam(t)); dim(f, 1); borders(f, .45); [war(f, n, ease((t - t0 + .2) / .5)) for n in land]; body(f, t)
        for (b_, s_, a, b) in big if isinstance(big, list) else [(big, sub, t0, t1)]: title(f, t, a, b, b_, s_, s=s)
        return f
    return v
def fly(a, b, p, q, t0=.0): return Track((a - .5, p), (b + .4, q))
q1 = at("Birileri canını"); n0 = at("Bir gece sonra"); n1 = at("Ama bunlar havai"); v0 = at("Amerika ve İsrail"); c0 = at("Tahran Meşhed"); c1 = at("Meşhed İsfahan"); c2 = at("İsfahan Tebriz"); c3 = at("Tebriz İran"); k0 = at("İran Kızılayı'na"); m0 = at("Meşhed'deki hedef"); m1 = at("Trump ölmüş"); m2 = at("İran ise bunu")
p0 = at("Peki neden"); p1 = at("Kongre'nin Demokrat"); r0 = at("İran saatler"); r1 = at("İsrail'e ve"); r2 = at("Amerikan üslerinin"); o0 = at("İran basınına"); o1 = at("Bender Abbas'ta"); i0 = at("Peki İslam"); i1 = at("İslam İşbirliği"); i2 = at("Arap Birliği"); i3 = at("İran'a düşen"); j0 = at("Malezya gibi"); j1 = at("Ama çoğu"); j2 = at("O bir yaşındaki")
d0 = at("Amerika'da Demokratlar"); d1 = at("3 Ocak'ta"); d2 = at("Savaşı durduracak"); d3 = at("Ama Trump"); y0 = at("Yeni yıldan"); y1 = at("Bu harita"); y2 = at("Daha ikinci"); z0 = at("Birileri gökyüzüne bakıp kutladı"); z1 = at("Birileri gökyüzüne bakıp saklandı"); END = TALK + .25
TEH, MES, ISF, TEB, BND = (51.4, 35.7), (59.6, 36.3), (51.67, 32.65), (46.3, 38.08), (56.27, 27.19); SKY = (150, 200, 240)
def night(f, k=1): dim(f, k); borders(f, .45)
def spot(f, t, p, s, t0, size=58, dy=0):           # a city: a dot and its name above it
    k = ease((t - t0 + .05) / .3); x, y = f.c.xy(*p); f.glow(x, y, 30, (255, 220, 150), .8 * k); f.text(x, y - size * 1.55 + dy, s, size, k, CREAM, "play", "m", 1)
def sA(t):                                         # the split screen of "Aynı Gece"
    f = Dark(t); half(f, t, 0, q1); top_works(f, t, -.9, 140); f.glow(W / 2, 760, 420, WARM, .38); who(f, t, "new_year_crowd", W / 2, 836, 400, -1); f.rule(60, 858, 960, 1, GOLD, 4); title(f, t, -1, n0 + .3, "Yılbaşı gecesi", "31 ARALIK 2026", y=175, s=120, sb=46, band=False)
    k = ease((t - q1 + .15) / .45); smoke(f, t, 180, 1240, 330, -2); smoke(f, t, 900, 1250, 300, -2); who(f, t, "syria_ruins", 250, 1335, 330, -2); who(f, t, "gaza_family", 720, 1340, 400, -2); f.a[862:] = (f.a[862:] * (.42 + .58 * k)).astype(np.uint8)
    [blast(f, t, x, y, q1 + d, 150, n0 + .3) for x, y, d in ((880, 1060, .3), (170, 1020, 1.0), (520, 1010, 1.7))]; return f
KN = Track((n0 - .5, (53.2, 31.6, 27, 18)), (v0 + .4, (53.2, 31.4, 24, 18)))
def sN(t):                                         # lights over Iran: for two seconds they could be fireworks
    f = Frame(KN(t)); night(f, 1); war(f, "Iran", ease((t - n1 + .15) / .4)); w = [(*f.c.xy(*p), c, d) for p, c, d in ((TEH, (255, 196, 84), 0), (ISF, (255, 170, 96), .5), (MES, (255, 214, 130), .9))]; t < n1 + .5 and fireworks(f, t, w, n0 + .35, 120, n1 - .05)
    [blast(f, t, *f.c.xy(*p), n1 + d, 210, v0 + .3) for p, d in ((TEH, 0), (ISF, .35), (MES, .7), (TEB, 1.1), (BND, 1.5))]; [smoke(f, t, *f.c.xy(*p), 250, n1 + d + .3) for p, d in ((TEH, 0), (ISF, .35), (MES, .7))]
    title(f, t, n0 + .05, n1 - .02, "Bir gece sonra", "2 OCAK 2027 · İRAN", s=130); title(f, t, n1 + .02, v0 + .2, "Havai fişek değil", s=120); who(f, t, "azadi_tower", 270, 1335, 400, n0 + .1); who(f, t, "iran_family", 800, 1335, 460, n1 + .1); return f
KV = Track((v0 - .5, (50.0, 30.6, 31, 18)), (c0 - .1, (53.0, 32.6, 25, 18)), (k0 + .4, (53.2, 32.4, 23.5, 18)))
def sV(t):
    f = Frame(KV(t)); night(f); war(f, "Iran", 1)
    for a, b, d, th, h_, bd in (((36.0, 31.6), TEH, .0, "jet_top", 92, .15), ((58.8, 21.6), BND, .25, "missile", 46, -.1), ((36.2, 31.0), ISF, .5, "missile", 46, .12), ((60.0, 22.0), MES, .7, "jet_top", 92, -.1)): strike(f, t, a, b, v0 + d, 1.15, SKY, th, bd, h=h_)
    [smoke(f, t, *f.c.xy(*p), 230, v0 + 1.3 + d) for p, d in ((TEH, 0), (ISF, .4), (MES, .6))]; [(blast(f, t, *f.c.xy(*p), s, 170, k0 + .3), spot(f, t, p, n, s, dy=dy)) for p, n, s, dy in ((TEH, "Tahran", c0, 0), (MES, "Meşhed", c1, 0), (ISF, "İsfahan", c2, 0), (TEB, "Tebriz", c3, 0))]
    title(f, t, v0 + .05, k0 + .1, "Yeniden saldırı", "AMERİKA VE İSRAİL · 2 OCAK 2027", s=124); return f
KK = Track((k0 - .5, (53.4, 31.6, 25, 18)), (m0 + .4, (53.4, 31.4, 22.5, 18)))
def sK(t):
    f = Frame(KK(t)); night(f); war(f, "Iran", 1, .62 + .14 * np.sin((t - k0) * 3)); pts = (TEH, MES, ISF, TEB, BND, (48.7, 31.3), (52.5, 29.6), (47.1, 34.3), (57.1, 30.3))
    [smoke(f, t, *f.c.xy(*p), 170, k0 + .12 * i) for i, p in enumerate(pts)]; [blast(f, t, *f.c.xy(*p), k0 + .5 + .55 * i, 130, m0 + .2) for i, p in enumerate((pts[5], pts[3], pts[7], pts[6], pts[2]))]
    title(f, t, k0 + .05, m0 + .1, "27'den fazla eyalet", "TOPLAM 31 EYALET · İRAN KIZILAYI", s=112); who(f, t, "iran_family", W / 2, 1335, 430, k0 + .1); return f
KM = Track((m0 - .5, (58.6, 34.6, 15, 18)), (p0 + .4, (58.8, 34.2, 11.5, 18)))
def sM(t):
    f = Frame(KM(t)); night(f); war(f, "Iran", 1); x, y = f.c.xy(*MES); strike(f, t, (52.6, 32.8), MES, m0 - .3, 1.0, SKY, "jet_top", .14, h=110); blast(f, t, x, y, m0 + .75, 230, p0); smoke(f, t, x, y, 300, m0 + .9); f.glow(x, y, 30, (255, 220, 150), .8); f.text(x - 30, y + 34, "Meşhed", 60, ease((t - m0) / .3), CREAM, "play", "m", 1)
    who(f, t, "mojtaba_khamenei", 330, 1340, 520, m0 + .3); who(f, t, "trump", 790, 1340, 500, m1 - .05)
    title(f, t, m0 + .05, m1 - .02, "Mücteba Hamaney", "İSRAİL: HEDEF OYDU", s=116); title(f, t, m1 + .05, p0 + .1, "Yaşıyor mu?", "DOĞRULANMADI · 2 OCAK 2027", s=130); return f
def sP(t):
    f = Dark(t); f.glow(W / 2, 950, 560, WARM, .22); who(f, t, "trump", W / 2 - 215 * ease((t - p0 - .9) / .6), 1335, 640, p0 + .05, p1 + .1); who(f, t, "document_pen", 760, 1250, 430, p0 + 1.3, p1 + .1); who(f, t, "document_pen", W / 2, 1335, 470, p1 + .05); f.text(W / 2, 480, "?", 300, ease((t - p1 - .5) / .4), RED, "play", "m")
    title(f, t, p0 + .05, p1 - .02, "Neden şimdi?", "TRUMP: SUİKAST PLANLARI VE KİMYASAL SİLAH", s=130, band=False); title(f, t, p1 + .05, r0 + .15, "Kongre'den itiraz", "JIM HIMES: YAKIN TEHDİT KANITI GÖRMEDİM", s=112, band=False); return f
KR = Track((r0 - .5, (46.6, 27.6, 35, 16)), (o0 + .4, (46.4, 27.4, 31, 16)))
GULF = (("Saudi Arabia", "S. Arabistan", (45.0, 24.0), (47.3, 24.2)), ("Kuwait", "Kuveyt", (44.8, 29.3), (47.6, 29.3)), ("Qatar", "Katar", (49.6, 26.6), (51.3, 25.3)), ("United Arab Emirates", "BAE", (54.4, 22.2), (54.5, 24.4)))
def sR(t):
    f = Frame(KR(t)); night(f); war(f, "Iran", 1, .5); f.fill(G("Israel"), (120, 184, 226), .85 * ease((t - r1 + .2) / .3), .95, 5); k = ease((t - r2 + .1) / .4); [f.fill(G(n), WARM, .5 * k, .95, 3) for n, *_ in GULF]
    [strike(f, t, a, (34.9 + .2 * (i % 2), 31.9 - .5 * (i % 2)), r0 + .5 + .5 * i, 1.3, RED, "missile", .2 - .04 * i, h=46) for i, a in enumerate(((47.0, 34.3), (48.6, 33.4), (46.4, 35.2)))]
    [strike(f, t, a, g_[3], r2 + .05 + .35 * i, 1.0, RED, "missile", .14, h=42) for i, (a, g_) in enumerate(zip(((50.8, 30.0), (49.6, 31.0), (52.5, 29.0), (55.0, 28.0)), GULF))]
    country(f, (34.0, 30.2), "İsrail", 50, ease((t - r1 + .1) / .3)); country(f, (54.0, 32.6), "İran", 64, 1); [country(f, g_[2], g_[1], 44, k) for g_ in GULF]
    title(f, t, r0 + .05, o0 + .1, "İran'ın karşılığı", "HEDEF: İSRAİL VE KÖRFEZ'DEKİ AMERİKAN ÜSLERİ", s=120); return f
KO = Track((o0 - .5, (54.6, 30.0, 20, 18)), (o1, (55.6, 27.4, 11, 18)), (i0 + .4, (55.9, 26.3, 7.4, 18)))
def sO(t):
    f = Frame(KO(t)); night(f); war(f, "Iran", 1, .45); x, y = f.c.xy(*BND); f.glow(x, y, 90, (255, 190, 110), .6 * ease((t - o1) / .5)); spot(f, t, BND, "Bender Abbas", o1, 62)
    title(f, t, o0 + .05, o1 - .02, "Onlarca ölü", "İRAN BASINI · RESMÎ TOPLAM AÇIKLANMADI", s=130); title(f, t, o1 + .05, i0 + .1, "1 yaşında", "İRAN DEVLET TELEVİZYONU", s=140); who(f, t, "candle_woman", 330, 1340, 500, o0 + .2); who(f, t, "memorial", 760, 1335, 330, o1 + .1); return f
ARAB = ("Saudi Arabia", "Kuwait", "Qatar", "United Arab Emirates", "Oman", "Yemen", "Iraq", "Jordan", "Syria", "Lebanon", "Egypt", "Sudan", "Bahrain")
KI = Track((i0 - .5, (43.5, 24.8, 41, 14)), (i3 - .2, (44.5, 25.6, 38, 14)), (j0 + .3, (52.0, 29.6, 29, 16)))
def sI(t):
    f = Frame(KI(t)); night(f); k = ease((t - i2 + .1) / .4); [f.fill(G(n), (104, 158, 140), .55 * k, .95, 3) for n in ARAB if _ok(n)]; war(f, "Iran", 1, .5 + .2 * ease((t - i3) / .4))
    for p, n, s in (((39.2, 21.5), "Cidde · İİT", i1), ((31.25, 30.05), "Kahire · Arap Birliği", i2)):
        x, y = f.c.xy(*p); q = ease((t - s + .05) / .3) * (1 - ease((t - i3 + .2) / .3)); f.glow(x, y, 34, (255, 226, 160), .9 * q); f.text(max(x, 290), y - 86, n, 46, q, CREAM, "play", "m", 1)
    [blast(f, t, *f.c.xy(*p), i3 + .1 + .6 * i, 170, j0 + .2) for i, p in enumerate((TEH, ISF, MES, TEB))]; [smoke(f, t, *f.c.xy(*p), 230, i3 + .2 + .5 * i) for i, p in enumerate((TEH, ISF, MES))]
    title(f, t, i0 + .05, i1 - .02, "İslam ülkeleri ne yaptı?", s=92); title(f, t, i1 + .05, i3 - .02, "İran kınandı", "İSLAM İŞBİRLİĞİ TEŞKİLATI VE ARAP BİRLİĞİ", s=124); title(f, t, i3 + .05, j0 + .1, "Bombalara kınama yok", "AYNI İKİ AÇIKLAMADA", s=100); who(f, t, "iran_family", W / 2, 1335, 430, i3 + .1); return f
KJ = Track((j0 - .5, (101, 7, 46, 8)), (j1 - .25, (99, 8, 52, 8)), (j1 + .9, (48.5, 25.0, 34, 14)), (j2 + .4, (48.5, 24.9, 32, 14)))
def sJ(t):
    f = Frame(KJ(t)); night(f); f.fill(G("Malaysia"), (110, 190, 130), .85 * ease((t - j0 + .2) / .4) * (1 - ease((t - j1) / .5)), .95, 5); t < j1 + .5 and country(f, (106, 9.5), "Malezya", 66, 1 - ease((t - j1) / .4)); k = ease((t - j1 - .5) / .5); war(f, "Iran", k, .5)
    for i, p in enumerate(((47.3, 24.2), (47.7, 29.3), (51.3, 25.3), (54.5, 24.4), (36.4, 31.3))):      # each one keeps to its own sky
        x, y = f.c.xy(*p); q = k * ease((t - j1 - .6 - .14 * i) / .3); r = int(66 + 5 * np.sin(t * 3 + i)); m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (int(x), int(y)), (r, r), 0, 180, 360, 255, 7, cv2.LINE_AA); q > .01 and (f.over(cv2.GaussianBlur(m, (0, 0), 8), SKY, .8 * q), f.over(m, (226, 240, 250), q)); f.glow(x, y, 22, SKY, .8 * q)
    title(f, t, j0 + .05, j1 - .02, "Malezya karşı çıktı", "SALDIRIYI AÇIKÇA KINADI", s=108); title(f, t, j1 + .05, j2 + .1, "Kendi göğü", "ÇOĞU YALNIZCA KENDİNİ SAVUNDU", s=130); return f
KS = Track((j2 - .5, (56.2, 26.4, 8.4, 18)), (d0 + .4, (56.2, 26.0, 6.6, 18)))
def sS(t):
    f = Frame(KS(t)); dim(f, 1); dim(f, .6); borders(f, .35); x, y = f.c.xy(*BND); f.glow(x, y, 110, (255, 196, 120), .55 + .08 * np.sin(t * 5)); title(f, t, j2 + .05, d0 + .1, "Sahipsiz gökyüzü", "BENDER ABBAS", s=118); who(f, t, "memorial", W / 2, 1335, 420, j2 + .05); return f
KD = Track((d0 - .5, (-92, 33, 62, 10)), (d3, (-84, 34, 46, 12)), (y0 + .4, (-82, 34, 42, 12)))
def sD(t):
    f = Frame(KD(t)); dim(f, .7); borders(f, .35); f.fill(G("United States of America"), (92, 138, 206), .62, .95, 4); x, y = f.c.xy(-77, 38.9); f.glow(x, y, 50, (255, 236, 190), .9); f.text(x, y - 88, "Washington", 50, 1, CREAM, "play", "m", 1)
    who(f, t, "us_delegate", 300, 1335, 520, d0 + .05); who(f, t, "document_pen", 750, 1300, 370, d2 + .05, d3 + .15); who(f, t, "trump", 770, 1340, 520, d3 - .02)
    title(f, t, d0 + .05, d1 - .02, "Savaşı bitirmek istiyorlar", "DEMOKRATLAR · ABD KONGRESİ", s=96); title(f, t, d1 + .05, d2 - .02, "3 Ocak", "KONGRE'DE ÇOĞUNLUK DEMOKRATLARA GEÇİYOR", s=150); title(f, t, d2 + .05, d3 - .02, "Oylama sözü", "SAVAŞI DURDURACAK YASA · HENÜZ OYLANMADI", s=128); title(f, t, d3 + .05, y0 + .1, "Trump veto edebilir", "AŞMAK İÇİN ÜÇTE İKİ OY GEREKİR", s=108); return f
KY = Track((y0 - .5, (30, 26, 82, 12)), (y2 - .2, (31, 26, 78, 12)), (z0 + .3, (48, 31, 42, 16)))
def sY(t):                                         # the map of the New Year's Eve film
    f = Frame(KY(t)); edges(f); dim(f, .85); borders(f, .35); [war(f, n, 1, .62) for n in WAR if n not in ("Cuba", "Iran")]; b = ease((t - y2 + .05) / .3); war(f, "Iran", 1, .62 + .25 * b * (.7 + .3 * np.sin(t * 8)))
    for i, p in enumerate(((36.0, 32.4), (45, 15.5), (46, 4), (30, 15), (8, 9.5), (53, 33), (38.8, 35))): x, y = f.c.xy(*p); smoke(f, t, x, y, 170, y0 + .08 * i, .85)
    [blast(f, t, *f.c.xy(*p), y2 + .05 + .35 * i, 120, z0 + .2) for i, p in enumerate((TEH, ISF, MES, TEB, BND))]; title(f, t, y0 + .05, y2 - .02, "Bu harita kısalsın", "31 ARALIK'TAKİ TEK DİLEĞİMİZ", s=112); title(f, t, y2 + .05, z0 + .1, "Yeniden yandı", "YILIN İKİNCİ GÜNÜ", s=124); return f
def sZ(t):
    f = Dark(t); half(f, t, z0, z1); top_works(f, t, z0 - .6, 150); f.glow(W / 2, 760, 420, WARM, .38); who(f, t, "new_year_crowd", W / 2, 836, 400, z0 - .2); f.rule(60, 858, 960, 1, GOLD, 4); k = ease((t - z1 + .1) / .4); title(f, t, z0 + .05, 999, "Kutladı", y=175, s=130, band=False)
    smoke(f, t, 180, 1240, 330, z0 - 2); smoke(f, t, 905, 1250, 300, z0 - 2); who(f, t, "syria_ruins", 250, 1335, 330, z0 - .2); who(f, t, "iran_family", 760, 1345, 340, z0 - .1); f.a[862:] = (f.a[862:] * (.42 + .58 * k)).astype(np.uint8); [blast(f, t, x, y, z1 + d, 170, END + .3) for x, y, d in ((880, 1060, .1), (160, 1030, .7), (470, 1010, 1.3))]; f.text(W / 2, 868, "Saklandı", 92, k, (248, 160, 120), "play", "m"); return f
def sT(t):                                         # the smoke tree of the New Year's Eve film, with one name left burning
    f = Dark(t); k = ease((t - END) / .7); g = .8 + .2 * np.sin(t * 5); f.glow(W / 2, 1050, 520, (255, 110, 50), .42 * k); f.sprite("smoke_tree", W / 2 + 3 * np.sin(t * .8), 1330, 930 * (1 + .008 * np.sin(t * 1.1)), k, t=t, shadow=False); f.glow(W / 2, 960, 210, (255, 150, 70), .5 * k * g); f.text(W / 2, 890, "İran", 150, k, CREAM, "play", "m"); title(f, t, END + .1, 999, "Bu harita kısalsın", "BİLGİLER: 2 OCAK 2027 İTİBARIYLA", y=170, s=104, sb=42, band=False); return f
SHOTS = [(0, sA), (n0, sN), (v0, sV), (k0, sK), (m0, sM), (p0, sP), (r0, sR), (o0, sO), (i0, sI), (j0, sJ), (j2, sS), (d0, sD), (y0, sY), (z0, sZ), (END, sT)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def beds(put):
    """quiet war beds for ses.py; returns the stretches where the voice is alone"""
    put("fisek", .05, -29, q1 + .3, o=1.0); put("fisek", n0 + .3, -31, n1 - n0 - .3, i=.2, o=.3); put("fisek", z0 - .2, -29, z1 - z0 + .3, o=.6)
    put("bombardiman", q1 + .2, -33, 2.4, o=1.0); put("bombardiman", k0 + .2, -33, 4.5, i=.4, o=1.4); put("siren", r0 + .3, -36, 5.0, 1.5, i=.8, o=1.8); put("yangin", m1, -35, 4.0, 1.5, i=.8, o=1.5); put("bombardiman", y2 + .2, -33, 2.6, o=1.2); put("yangin", END, -33, 3.0, 1.5, i=.5, o=1.5)
    return [(o0 - .1, i3 - .1), (j0, d3)]
def frame(t):
    if t < .09: import kapak_iran as KP; return KP.cover("A")      # three frames: Instagram takes the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g_ = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g_.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g_ = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g_.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "sure": print(round(TOTAL, 1), [round(a, 1) for a, _ in SHOTS]); sys.exit()
    if m != "video": load()
    if m == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(f"{OUT}/s_{t:05.2f}.jpg", frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if m == "parca":
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m == "video":
        from concurrent.futures import ThreadPoolExecutor
        o = sys.argv[2]; d = o + "_p"; os.makedirs(d, exist_ok=True); n = round(TOTAL * FPS); e = [n * i // 16 for i in range(17)]
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(e[i]), str(e[i + 1]), f"{d}/{i}.mp4"], check=True), range(16)))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i}.mp4'\n" for i in range(16)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
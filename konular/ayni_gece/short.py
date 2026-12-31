"""Aynı Gece (The Same Night), 31 December 2026. Vertical (1080x1920) Turkish Reels, just under three minutes, burned captions without a box.
PLAKA=<plates: dunya orta afrika amerika avrupa iran yemen kuba havana> python short.py kare t1 t2 ... | video out.mp4 | sure.   Sound: ../iran_savasi/ses.py konu=<this folder>
Every number carries its source on screen (KAYNAKLAR.md). The West is named, and the film also says that it is not the only one responsible."""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "iran_savasi")); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920; B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR")      # cuts with ğ ş İ
import story as S
from story import Track, who, onmap, ship, strike, blast, line, label, country, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, BLUE, RED
W, H, FPS = 1080, 1920, 30; DIL = os.environ.get("DIL", "tr"); EK = "" if DIL == "tr" else "_" + DIL; FA = DIL == "fa"; OUT = os.path.join(HERE, "out", *([DIL] if EK else [])); os.makedirs(OUT, exist_ok=True); B.SPR[0] = os.path.join(HERE, "sprites"); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
import shapely
if EK:                                           # the same film in another language: diller.py turns the Turkish anchors and screen texts into it
    import diller; AT, TX = diller.tablo(DIL); _text = B.text; TRV = set(TX.values())
    if FA: B.FONTS.update(play="Vazirmatn-Bold", osw="Vazirmatn-Bold", gar="Vazirmatn-Bold")
    def text_(txt, size, col, font, track):
        if txt not in TX and txt not in TRV and any(c.isalpha() for c in txt) and txt not in SPOKEN: raise KeyError("no translation: " + txt)
        return _text(TX.get(txt, txt), int(size * (.84 if font == "play" else 1.06)) if FA else size, col, font, 0 if FA else track)
    B.text = text_
SPLIT = {"Gaza": lambda: S.shapely_parts("Palestine", lambda q: q.centroid.x < 34.7), "West Bank": lambda: S.shapely_parts("Palestine", lambda q: q.centroid.x >= 34.7), "SOM": lambda: B.geo(shapely.union_all([B.country("Somalia").buffer(.03), B.country("Somaliland").buffer(.03)]).buffer(-.03))}
S.shapely_parts = lambda n, ok: B.geo(shapely.geometry.MultiPolygon([q for q in getattr(B.country(n), "geoms", [B.country(n)]) if ok(q)]))
_G = functools.lru_cache(None)(S.G); _P = functools.lru_cache(None)(lambda n: SPLIT[n]()); G = S.G = lambda n: _P(n) if n in SPLIT else _G(n)
WAR = ("Palestine", "Lebanon", "Yemen", "SOM", "Sudan", "Nigeria", "Iran", "Syria", "Cuba"); WEST = ("United States of America", "United Kingdom", "France", "Germany", "Italy")
S.NEAR = tuple(dict.fromkeys(S.NEAR + ("Sudan", "South Sudan", "Ethiopia", "Eritrea", "Djibouti", "Kenya", "Somalia", "Chad", "Libya", "Niger", "Nigeria", "Benin", "Cameroon", "Uganda", "Burkina Faso", "Ghana", "Togo", "Mali", "Algeria", "Tunisia", "Morocco",
    "United States of America", "Canada", "Mexico", "Cuba", "Haiti", "Jamaica", "United Kingdom", "Ireland", "France", "Germany", "Italy", "Spain", "Portugal", "Belgium", "Netherlands", "Denmark", "Poland", "Czechia", "Austria", "Switzerland", "Greece", "Cyprus")))
def _ok(n):
    try: G(n); return True
    except Exception: print("no country", n); return False
S.NEAR = tuple(n for n in S.NEAR if _ok(n)); borders = S.borders
def load(): B.load(PLAKA, ["dunya", "amerika", "avrupa", "afrika", "orta", "kuba", "iran", "yemen", "havana"])
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(37.4, 48.4, 7, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(HERE, f"words{EK}.json"))); SPOKEN = {w[2] for w in WD}; S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = (lambda p, *a: S.at(AT[p], *a)) if EK else S.at; TALK = WD[-1][1]; TOTAL = TALK + 3.0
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
s0b = at("Diğer yarısı"); g0 = at("Gazze'de yaklaşık"); g1 = at("İsrail'in son beş"); l0 = at("Lübnan'a bu"); y0 = at("Yemen'de yirmi"); y1 = at("Geçen yılki Amerikan"); so0 = at("Somali'de üç"); so1 = at("Amerika bu yıl"); su0 = at("Sudan'da savaş"); su1 = at("Uluslararası Af")
n0 = at("Nijerya'da bu"); n1 = at("Geçen yıl Noel'de"); i0 = at("İran'da savaş"); i1 = at("Amerika ve İsrail'in"); sy0 = at("Suriye'de milyonlar"); sy1 = at("Bu ülkeyi yıllarca"); c0 = at("Ve Küba"); w0 = at("Şimdi haritanın"); w1 = at("Amerika ve Batı"); w2 = at("sofralar kuruluyor"); w3 = at("hediyeler açılıyor")
a0 = at("Dünyadaki silah"); a1 = at("İlk beşte"); h0 = at("Peki yardım"); h1 = at("Almanya da üçte"); b0 = at("Bir de eski"); b1 = at("Suriye'yi ve Lübnan'ı"); b2 = at("Somali'yi İngiltere"); b3 = at("Bugünkü sınırların"); r0 = at("Bu savaşların tek"); r1 = at("Ama Batı bu"); e0 = at("Aynı gece"); t0_ = at("Şu ağaca"); t1_ = at("Işıkları Batı'da"); t2_ = at("Dumanı buradan"); z0 = at("Yeni yıldan"); z1 = at("Seneye bu")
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
def sA(t):
    f = Dark(t); half(f, t, 0, s0b); top_works(f, t, -.9, 135); f.glow(W / 2, 760, 420, WARM, .38); who(f, t, "new_year_crowd", W / 2, 836, 400, -1); f.rule(60, 858, 960, 1, GOLD, 4); title(f, t, -1, g0 + .3, "Geri sayım", "DÜNYANIN BİR YARISI", y=175, s=120, sb=46, band=False)
    k = ease((t - s0b + .15) / .45); smoke(f, t, 180, 1240, 330, -2); smoke(f, t, 900, 1250, 300, -2); who(f, t, "syria_ruins", 250, 1335, 330, -2); who(f, t, "gaza_family", 720, 1340, 400, -2); f.a[862:] = (f.a[862:] * (.42 + .58 * k)).astype(np.uint8)
    [blast(f, t, x, y, s0b + d, 150, g0 + .3) for x, y, d in ((880, 1060, .35), (170, 1020, 1.1), (520, 1010, 1.9))]; return f
def shot(cam, land, t0, t1, big, sub, body, tilt=18, s=170):
    """a warring country: night, its shape in fire, one name, one sourced line"""
    def v(t):
        f = Frame(cam(t)); dim(f, 1); borders(f, .45); [war(f, n, ease((t - t0 + .2) / .5)) for n in land]; body(f, t)
        for (b_, s_, a, b) in big if isinstance(big, list) else [(big, sub, t0, t1)]: title(f, t, a, b, b_, s_, s=s)
        return f
    return v
def fly(a, b, p, q, t0=.0): return Track((a - .5, p), (b + .4, q))
def bG(f, t): f.fill(G("West Bank"), FIRE, .22, .6, 3); smoke(f, t, *f.c.xy(34.44, 31.47), 270, g0 + .3); smoke(f, t, *f.c.xy(34.30, 31.33), 220, g0 + .6); who(f, t, "gaza_tents", 320, 1335, 440, g0 + .1); who(f, t, "gaza_family", 790, 1335, 480, g0 + .45); blast(f, t, *f.c.xy(34.50, 31.53), g0 + 1.0, 130, g1 + .3); blast(f, t, *f.c.xy(34.37, 31.40), g0 + 3.4, 120, g1 + .3)
sG = shot(fly(g0, g1, (34.62, 31.13, 2.6, 18), (34.52, 31.17, 1.9, 18)), ("Gaza",), g0, g1 + .1, "Gazze", "1,4 MİLYON İNSAN ÇADIR VE BARINAKLARDA · BM", bG)
KS_ = Track((g1 - .5, (-23, 25, 134, 8)), (l0 + .4, (-22, 26, 128, 8))); ISR = (34.9, 31.6)
def sS(t):
    f = Frame(KS_(t)); edges(f); borders(f, .35); u = at("Amerika ve Almanya"); f.fill(G("Israel"), (120, 184, 226), .8, .95, 5); f.fill(G("United States of America"), WARM, .62 * ease((t - u + .1) / .4), .9, 3); f.fill(G("Germany"), WARM, .75 * ease((t - at("Almanya") + .15) / .4), .95, 4); war(f, "Palestine", 1)
    title(f, t, g1 + .05, u - .05, "İsrail'in silahları", "BÜYÜK SİLAH İTHALATI, 2021-2025", s=118); title(f, t, u + .02, l0 + .3, "%68 ve %31", "AMERİKA VE ALMANYA · SIPRI", s=160); s = u - .1
    for p, b, d in (((-77, 38.9), .22, 0), ((10.2, 50.5), .12, .55)): f.route(p, ISR, ease((t - s - d) / 1.3), GOLD, .95, b, 6)
    for p, b, d in (((-77, 38.9), .22, 0), ((10.2, 50.5), .12, .55), ((-77, 38.9), .22, 1.5)):
        q = cl((t - s - d) / 2.2)
        if 0 < q < 1: (x, y), an = S.bez(f.c, p, ISR, ease(q), b); S.turned(f, "cargo_plane", x, y, 62, an, ease(q / .1) * ease((1 - q) / .1))
    x, y = f.c.xy(*ISR); f.glow(x, y, 90, (255, 170, 90), .5); f.text(min(x, 900), y + 26, "İsrail", 50, 1, CREAM, "play", "m"); who(f, t, "sealed_crates", 190, 1330, 330, g1 + .1); return f
def bL(f, t): who(f, t, "beirut_block", 280, 1335, 460, l0 + .05); who(f, t, "lebanon_family", 790, 1335, 460, l0 + .4); smoke(f, t, *f.c.xy(35.56, 33.80), 300, l0 + .8); [blast(f, t, *f.c.xy(*p), l0 + d, 190, y0 + .3) for p, d in (((35.5, 33.87), .55), ((35.35, 33.35), 1.2), ((35.85, 34.43), 1.9), ((35.45, 33.55), 3.3))]
sL = shot(fly(l0, y0, (35.9, 33.55, 3.6, 18), (35.9, 33.5, 3.1, 18)), ("Lebanon",), l0, y0 + .1, "Lübnan", "290 BİN KİŞİ EVİNDEN UZAKTA · BM, ARALIK 2026", bL)
def bY(f, t):
    who(f, t, "sanaa_houses", 285, 1335, 440, y0 + .05, y1 + .1); who(f, t, "yemen_family", 790, 1335, 460, y0 + .4, y1 + .1); smoke(f, t, 540, 1000, 330, y0 + .6)
    if t > y1 - .3: onmap(f, t, "destroyer", (48.6, 12.35), 170, y1 - .1, dy=30); [strike(f, t, a, b, y1 + .3 + .75 * i, 1.1, (150, 200, 240), "missile", bd, h=44) for i, (a, b, bd) in enumerate((((48.3, 12.9), (42.95, 15.1), .16), ((48.3, 12.9), (44.2, 15.35), .14), ((48.3, 12.9), (43.75, 16.95), .12), ((48.3, 12.9), (45.3, 14.0), .18)))]
sY = shot(fly(y0, so0, (46.3, 14.4, 15.5, 18), (45.6, 14.3, 13.2, 18)), ("Yemen",), y0, so0 + .1, [("Yemen", "22 MİLYON İNSAN YARDIMA MUHTAÇ · BM", y0, y1 + .05), ("153 sivil öldü", "2025 ABD SALDIRILARI · PENTAGON RAPORU", y1 + .1, so0 + .1)], "", bY)
def bSo(f, t):
    if t > so1 - .3: [strike(f, t, a, b, so1 + .1 + .6 * i, 1.0, (150, 200, 240), "missile", bd, h=44) for i, (a, b, bd) in enumerate((((53.6, 9.5), (49.3, 10.2), .12), ((53.2, 5.5), (46.6, 5.4), .14), ((53.4, 9.0), (48.4, 9.2), .1), ((53.5, 7.2), (47.3, 7.4), .1)))]
    who(f, t, "somali_camp", 300, 1335, 440, so0 + .05); who(f, t, "somali_mother", 810, 1335, 470, so0 + .4)
sSo = shot(fly(so0, su0, (46.6, 3.4, 18.5, 16), (46.4, 3.2, 16.5, 16)), ("SOM",), so0, su0 + .1, [("Somali", "3,3 MİLYON İNSAN ÜLKESİNDE EVSİZ · BM", so0, so1 + .05), ("100+ saldırı", "ABD'NİN 2026'DA SOMALİ'YE SALDIRILARI", so1 + .1, su0 + .1)], "", bSo)
def bSu(f, t):
    who(f, t, "sudan_houses", 285, 1335, 430, su0 + .05, su1 + .1); smoke(f, t, *f.c.xy(25.4, 14.0), 320, su0 + .3); smoke(f, t, *f.c.xy(32.5, 15.8), 280, su0 + .7); who(f, t, "sudan_family", 740 + 16 * (t - su0), 1335, 470, su0 + .35, su1 + .1); [blast(f, t, *f.c.xy(*p), su0 + d, 120, su1 + .2) for p, d in (((32.5, 15.6), .9), ((25.3, 13.6), 1.9), ((30.2, 13.2), 3.0))]
    if t > su1 - .3: who(f, t, "armored_vehicle", W / 2, 1320, 470, su1 - .05)
sSu = shot(fly(su0, n0, (30.2, 13.2, 23, 18), (30.0, 13.0, 20, 18)), ("Sudan",), su0, n0 + .1, [("Sudan", "SAVAŞ NİSAN 2023'TEN BERİ SÜRÜYOR", su0, su1 + .05), ("Fransız yapımı", "ZIRHLILARDAKİ SAVUNMA SİSTEMİ · AF ÖRGÜTÜ", su1 + .1, n0 + .1)], "", bSu)
def bN(f, t):
    who(f, t, "nigeria_village", 285, 1335, 420, n0 + .05, n1 + .15); who(f, t, "nigerian_family", 800, 1335, 470, n0 + .4); (t < n1 + .2) and smoke(f, t, 180, 1100, 330, n0 + .5, .9 * ease((n1 + .15 - t) / .4)); blast(f, t, *f.c.xy(9.2, 9.6), n0 + 1.2, 120, n1 + .2)
    if t > n1 - .3: onmap(f, t, "destroyer", (4.4, 3.3), 190, n1 + .05, dy=40); [strike(f, t, (4.4, 4.0), b, n1 + .35 + .5 * i, 1.4, (150, 200, 240), "missile", bd, h=46) for i, (b, bd) in enumerate((((5.0, 13.2), -.12), ((4.4, 12.6), -.16), ((5.7, 12.8), -.08)))]
sN = shot(fly(n0, i0, (8.4, 7.6, 17.5, 16), (8.3, 7.5, 15.5, 16)), ("Nigeria",), n0, i0 + .1, [("Nijerya", "KÖYLERE SİLAHLI SALDIRILAR · ARALIK 2026", n0, n1 + .05), ("Noel günü füzeler", "ABD SALDIRISI, SOKOTO · 25 ARALIK 2025", n1 + .1, i0 + .1)], "", bN)
def bI(f, t):
    who(f, t, "azadi_tower", 270, 1335, 400, i0 + .05, i1 + .1); who(f, t, "iran_family", 800, 1335, 460, i0 + .3, i1 + .1); [strike(f, t, a, b, i1 - .55 + .35 * j, 1.1, (150, 200, 240), th, .15, h=h_) for j, (a, b, th, h_) in enumerate((((35.5, 32.3), (51.4, 35.7), "jet_top", 84), ((35.4, 30.2), (51.7, 32.65), "missile", 46), ((36, 31.4), (47.1, 34.3), "missile", 46)))]
    who(f, t, "trump", 300, 1340, 520, i1 - .05); who(f, t, "netanyahu", 780, 1340, 520, i1 + .25); smoke(f, t, 540, 900, 300, i0 + .4)
sI = shot(fly(i0, sy0, (50.8, 30.6, 31, 18), (50.6, 30.4, 28, 18)), ("Iran",), i0, sy0 + .1, [("İran", "SAVAŞ 10 AYDIR SÜRÜYOR", i0, i1 + .05), ("28 Şubat 2026", "AMERİKA VE İSRAİL SALDIRDI", i1 + .1, sy0 + .1)], "", bI)
def bSy(f, t):
    who(f, t, "syria_ruins", 290, 1335, 440, sy0 + .3); who(f, t, "syria_return", 760 - 14 * min(t - sy0, 6), 1335, 420, sy0 + .05, sy1 + .1)
    if t > sy1 - .3:
        for i, (a, b) in enumerate((((44.6, 37.6), (34.4, 34.2)), ((33.6, 36.9), (43.4, 34.3)), ((45.0, 35.6), (35.0, 36.4)))):
            q = cl((t - sy1 - .3 - .9 * i) / 2.4)
            if 0 < q < 1: (x, y), an = S.bez(f.c, a, b, q, .06); S.turned(f, "jet_top", x, y, 130, an + 90, ease(q / .1) * ease((1 - q) / .1))
        [blast(f, t, *f.c.xy(*p), sy1 + d, 130, c0 + .2) for p, d in (((37.2, 36.2), 1.0), ((38.9, 35.9), 1.9), ((40.2, 35.3), 2.8), ((36.7, 34.8), 3.7))]; smoke(f, t, *f.c.xy(39.6, 35.0), 300, sy1 + .8)
sSy = shot(fly(sy0, c0, (39.0, 34.0, 10.5, 18), (38.9, 33.9, 9.2, 18)), ("Syria",), sy0, c0 + .1, [("Suriye", "4 MİLYONA YAKIN KİŞİ DÖNDÜ · BM", sy0, sy1 + .05), ("Yıllarca bombalandı", "KENDİ YÖNETİMİ VE YABANCI UÇAKLAR", sy1 + .1, c0 + .1)], "", bSy)
def bC(f, t): who(f, t, "havana_block", 280, 1335, 420, c0 + .05); who(f, t, "cuban_family", 800, 1335, 460, c0 + .35); smoke(f, t, *f.c.xy(-82.3, 23.0), 330, c0 + 1.6); [strike(f, t, a, (-82.33, 23.1), c0 + d, 1.0, (150, 200, 240), th, b, h=h_) for a, d, th, b, h_ in (((-80.6, 25.2), .35, "jet_top", .1, 96), ((-84.6, 25.2), .9, "missile", -.1, 46))]
sC = shot(fly(c0, w0, (-81.6, 22.0, 9.6, 18), (-81.7, 22.0, 8.6, 18)), ("Cuba",), c0, w0 + .2, "Küba", "HAVANA'YA ABD SALDIRISI · 28 ARALIK 2026", bC)
KW = Track((w0 - .5, (-79.0, 24.0, 14, 18)), (w1 - .1, (-56, 30, 146, 8)), (a0 + .4, (-55, 30, 140, 8)))
LIGHTS = ((-74, 40.7), (-87.6, 41.9), (-118.2, 34.1), (-95.4, 29.8), (-80.2, 25.8), (-122.4, 37.8), (-104.9, 39.7), (-84.4, 33.7), (-77, 38.9), (-.1, 51.5), (2.35, 48.9), (13.4, 52.5), (11.6, 48.1), (12.5, 41.9), (9.2, 45.5), (4.9, 52.4), (-3.7, 40.4), (-3.2, 55.9))
def lights(f, t, k):
    for i, p in enumerate(LIGHTS): x, y = f.c.xy(*p); a = k * (.75 + .25 * np.sin(t * 5 + i * 2.1)); f.glow(x, y, 46, (255, 206, 110), .8 * a); f.glow(x, y, 13, (255, 246, 214), a)
def west(f, k, a=.6): [f.fill(G(n), WARM, a * k, .95, 3) for n in WEST]
def sW(t):
    f = Frame(KW(t)); edges(f); dim(f, .75); borders(f, .35); k = ease((t - w1 + .4) / .6); west(f, k); lights(f, t, k); fireworks(f, t, ((250, 560, (255, 196, 84), 0), (860, 520, (120, 200, 255), .5), (560, 640, (255, 130, 110), 1.1)), w1 + .2, 110)
    title(f, t, w0 + .05, w1 - .02, "Haritanın öbür tarafı", s=110); title(f, t, w1 + .05, a0 + .1, "Amerika ve Batı", "31 ARALIK GECESİ", s=140)
    who(f, t, "western_home", 235, 1335, 400, at("Işıklar yanıyor") - .1); who(f, t, "western_family", 600, 1335, 400, w2 - .1); who(f, t, "gift_boxes", 905, 1335, 270, w3 - .1); return f
KA = Track((a0 - .5, (-50, 28, 142, 8)), (h0 + .4, (-48, 28, 136, 8)))
def sR(t):
    f = Frame(KA(t)); edges(f); borders(f, .35); k = ease((t - a1) / .4); f.fill(G("United States of America"), WARM, .72, .95, 4); f.fill(G("France"), WARM, .75 * k, .95, 4); f.fill(G("Germany"), WARM, .75 * ease((t - at("Almanya da var") + .1) / .4), .95, 4)
    title(f, t, a0 + .05, a1 + .02, "%42", "ABD'NİN DÜNYA SİLAH İHRACATINDAKİ PAYI", s=220); title(f, t, a1 + .08, h0 + .1, "İlk beşte üç Batılı", "ABD, FRANSA, ALMANYA · SIPRI 2021-2025", s=118); X, Y = f.c.xy(*USA)
    for i, b in enumerate(((34, 30), (47, 27), (44, 38), (19, 50))):
        q = cl((t - a0 - .4 - .6 * i) / 3.0); f.route((-80, 37), b, ease((t - a0 - .4 - .6 * i) / 1.8), GOLD, .8, .2, 4)
        if 0 < q < 1: (x, y), an = S.bez(f.c, (-80, 37), b, ease(q), .2); S.turned(f, "cargo_plane", x, y, 66, an if abs(an) < 90 else an, ease(q / .08) * ease((1 - q) / .08))
    [who(f, t, "sealed_crates", 170 + 175 * i, 1335, 300, a0 + .1 + .22 * i) for i in range(3)]; g_ = lambda n, p, k_: country(f, p, n, 54, k_); g_("Amerika", USA, 1); g_("Fransa", (-5.0, 43.0), k); g_("Almanya", (4.5, 56.5), ease((t - at("Almanya da var") + .1) / .4)); return f
def sH(t):
    f = Dark(t); title(f, t, h0 + .05, b0 + .3, "Peki yardım?", "İNSANİ YARDIM, 2025'TE BİR YILDAKİ DEĞİŞİM", s=140, sb=42, band=False); who(f, t, "empty_aid_box", W / 2, 1340, 400, h0 + .1); p = at("yarıdan fazla")
    for y, n, v, s, t0 in ((500, "Amerika", 55, "−%55", at("Amerika insani")), (690, "Almanya", 36, "−%36", h1)):
        k = ease((t - t0 + .1) / .4); u = ease((t - (p if v == 55 else h1 + .3) + .2) / 1.0); f.text(990 if FA else 90, y - 6, n, 60, k, CREAM, "play", "r" if FA else "l"); f.text(90 if FA else 990, y - 14, s, 74, k * u, (248, 176, 140), "play", "l" if FA else "r"); f.rule(90, y + 92, 900, .28 * k, CREAM, 26); f.rule(90 + 9 * v * u * FA, y + 92, 900 - 9 * v * u, k, WARM, 26)
    f.text(W / 2, 846, "KAYNAK: GLOBAL HUMANITARIAN ASSISTANCE 2026", 32, ease((t - h0 - .8) / .5), CREAM, "osw", "m", 2); return f
KB = Track((b0 - .5, (27, 17, 62, 14)), (r0 + .4, (27, 17, 58, 14)))
def sB(t):
    f = Frame(KB(t)); borders(f, .45); [f.fill(G(n), c, .75 * ease((t - at(w) + .15) / .35), .95, 4) for n, c, w in (("Palestine", UKC, "Filistin'i Sudan'ı"), ("Israel", UKC, "Filistin'i Sudan'ı"), ("Sudan", UKC, "Sudan'ı ve"), ("Nigeria", UKC, "Nijerya'yı İngiltere"), ("Syria", FRC, "Suriye'yi ve Lübnan'ı"), ("Lebanon", FRC, "Lübnan'ı Fransa"), ("Somaliland", UKC, "Somali'yi İngiltere"), ("Somalia", ITC, "İtalya paylaştı"))]
    title(f, t, b0 + .05, b3 + .02, "Eski haritalar", "BU TOPRAKLARI KİM YÖNETTİ?", s=130); title(f, t, b3 + .08, r0 + .2, "Masada çizilen sınırlar", "20. YÜZYILIN BAŞI", s=104)
    for i, (n, c, w) in enumerate((("İNGİLTERE", UKC, "Nijerya'yı İngiltere"), ("FRANSA", FRC, "Lübnan'ı Fransa"), ("İTALYA", ITC, "İtalya paylaştı"))): k = ease((t - at(w)) / .4); f.rule(70, 520 + 62 * i, 46, k, c, 30); f.text(134, 508 + 62 * i, n, 42, k, CREAM, "osw", "l", 2)
    [country(f, p, n, 46, ease((t - at(w)) / .4) * (1 - ease((t - b3 + .3) / .3) if n == "Sudan" else 1)) for n, p, w in (("Sudan", (30, 14), "Sudan'ı ve"), ("Nijerya", (8.2, 8.4), "Nijerya'yı İngiltere"), ("Filistin", (30.0, 31.4), "Filistin'i Sudan'ı"), ("Suriye", (40.6, 35.2), "Suriye'yi ve Lübnan'ı"), ("Somali", (48.5, 3.0), "Somali'yi İngiltere"))]
    who(f, t, "border_table", W / 2, 1340, 430, b3 - .3); return f
KR = Track((r0 - .5, (22, 27, 84, 12)), (e0 + .4, (21, 28, 80, 12)))
def sD(t):
    f = Frame(KR(t)); edges(f); dim(f, .8); borders(f, .35); [war(f, n, 1, .7) for n in WAR if n != "Cuba"]; k = ease((t - r1 + .1) / .5); west(f, k, .7); lights(f, t, k); title(f, t, r0 + .05, r1 + .02, "Tek sorumlu Batı değil", "YEREL GÜÇLER VE BÖLGE ÜLKELERİ DE VAR", s=106, sb=44); title(f, t, r1 + .08, e0 + .2, "Seyirci", "BATI, BU HİKÂYENİN SEYİRCİSİ", s=140)
    for i, p in enumerate(((36.0, 32.4), (45, 15.5), (46, 4), (30, 15), (8, 9.5), (53, 33), (38.8, 35))): x, y = f.c.xy(*p); smoke(f, t, x, y, 170, r0 + .1 * i, .85)
    return f
def sE(t):
    f = Dark(t); half(f, t, e0, e0); v, m = at("Birinde havai"), at("Diğerinde bomba"); top_works(f, t, v - .5, 150); f.glow(W / 2, 760, 420, WARM, .38); who(f, t, "new_year_crowd", W / 2, 836, 400, e0 - .2); f.rule(60, 858, 960, 1, GOLD, 4); title(f, t, e0 + .02, v - .02, "Aynı gece", "AYNI GÖKYÜZÜ", y=175, s=130, band=False); title(f, t, v + .02, t0_ + .2, "Havai fişek", y=175, s=130, band=False)
    [blast(f, t, x, y, m + d, 210, t0_ + .3) for x, y, d in ((150, 1010, 0), (560, 1190, .35), (440, 1060, .75))]; who(f, t, "syria_ruins", 270, 1335, 360, e0 - .2); who(f, t, "nigerian_family", 830, 1340, 350, e0 - .1); smoke(f, t, 180, 1230, 330, e0); k = ease((t - m) / .35); f.text(W / 2, 880, "Bomba", 104, k, (248, 160, 120), "play", "m"); return f
NAMES = ("Gazze", "Suriye", "Lübnan", "İran", "Yemen", "Sudan", "Somali", "Nijerya", "Küba"); TH, TY = 930, 1330      # tree height and foot
def more(f, t, t0): k = ease((t - t0) / .5); f.rule(W / 2 - 120 * k, 1590, 240 * k, k); f.text(W / 2, 1610, "DAHA FAZLA HARİTA HİKÂYESİ İÇİN TAKİP ET", 40, k, CREAM, "osw", "m", 3)
def low(f, t, a, b, s_): title(f, t, a, b, s_, y=170, s=112, band=False)
def sT(t):
    f = Dark(t); s = ease((t - t2_ + .1) / 1.1); q = 1 - ease((t - z1 - .4) / 2.6); g = ease((t - t1_ + .2) / .5) * (1 - s); f.glow(W / 2, 860, 620, WARM, .20 + .22 * g); f.glow(W / 2, 1050, 520, (255, 110, 50), .42 * s * (.4 + .6 * q))
    if s < 1: f.sprite("festive_tree", W / 2, TY, TH, ease((t - t0_ + .2) / .5) * (1 - s), t=t, shadow=False)
    if s > 0: f.sprite("smoke_tree", W / 2 + 3 * np.sin(t * .8), TY, TH * (1 + .008 * np.sin(t * 1.1)), s * (.25 + .75 * q), t=t, shadow=False)
    if g > 0:
        for i in range(26): z = np.random.default_rng(i); v = z.random(); x = W / 2 + (z.random() - .5) * 640 * (v * .9 + .08); f.glow(x, 470 + 800 * v, 30, (255, 224, 140), .85 * g * (.5 + .5 * np.sin(t * 6 + i * 1.7)))
    who(f, t, "gift_boxes", 165, 1350, 220, t0_ + .2, t2_ + .5); who(f, t, "gift_boxes", 925, 1350, 220, t0_ + .3, t2_ + .5, flip=True)
    for i, n in enumerate(NAMES):               # the names leave the smoke one by one at the wish
        k = ease((t - t2_ - .3 - .07 * i) / .3) * (1 - ease((t - z1 - .5 - .24 * i) / .45)); f.text(W / 2, 545 + 80 * i, n, 60, k, CREAM, "play", "m", up=60 * ease((t - z1 - .5 - .24 * i) / .6))
    low(f, t, t1_ - .1, t2_ - .02, "Işıkları Batı'da"); low(f, t, t2_ + .05, z0 + .05, "Dumanı burada"); title(f, t, z0 + .12, 999, "Seneye daha kısa olsun", "31 ARALIK 2026", y=150, s=96, sb=42, band=False); more(f, t, TALK + .3); return f
SHOTS = [(0, sA), (g0, sG), (g1, sS), (l0, sL), (y0, sY), (so0, sSo), (su0, sSu), (n0, sN), (i0, sI), (sy0, sSy), (c0, sC), (w0, sW), (a0, sR), (h0, sH), (b0, sB), (r0, sD), (e0, sE), (t0_, sT)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def beds(put):
    """quiet war beds for ses.py; returns the stretches where the voice is alone"""
    v = at("Birinde havai"); put("fisek", .05, -29, s0b + .3, o=1.0); put("fisek", w1 + .1, -31, a0 - w1, i=.4, o=1.4); put("fisek", v - .3, -28, at("Diğerinde bomba") - v + .5, o=.6)
    put("bombardiman", s0b + .3, -33, 3.0, o=1.2); put("siren", l0 + .2, -36, 4.5, 1.5, i=.8, o=1.8); put("yangin", su0 + .4, -35, 4.5, 1.5, i=.8, o=1.5); put("yangin", n0 + .3, -35, 4.0, 1.5, i=.8, o=1.5); put("bombardiman", sy1 + .6, -33, 3.4, o=1.4); put("zirhli", su1 - .1, -35, 3.2, i=.5, o=1.2)
    return [(h0 - .1, r0 - .1)]
def frame(t):
    if t < .09: import kapak_gece as KP; return KP.cover("A", DIL)      # three frames: Instagram takes the cover from the video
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

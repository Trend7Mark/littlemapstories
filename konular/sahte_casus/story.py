"""The Spy Who Wasn't There (WW2 double agent). Everything he invents is drawn as a pale blue ghost."""

import math, os, sys
from collections import Counter
from contextlib import contextmanager
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import lms.core as C

S = C.Story(HERE)
counts = Counter()
T = []   # T[i] = start of the i-th narrated word
for _, _, word in S.words:
    counts[C.norm(word)] += 1
    T.append(S.WT(word, counts[C.norm(word)]))
assert [S.words[i][2] for i in (83, 84, 85, 86, 87)] == ["He'd", 'been', 'inventing', 'helpers,', 'too.']
del T[87], T[84]   # 'been' and 'too.' came with a later re-take; the scene numbers below skip them
OUTRO = max(C.sf.info(S.voice).duration, S.words[-1][1] + 0.55)
TOTAL = S.total = math.ceil((OUTRO + 1.4) * C.FPS) / C.FPS
C.CAP_Y = 1420
C.TILT = 0
V = C.V
V.LANDC = (236, 211, 160)
V.PAL = [V.LANDC]
V.GREEN = np.array(V.LANDC, np.float32)
V.DEEP[:] = (30, 96, 134)
V.SHAL[:] = (54, 138, 168)
V.FOAM[:] = (90, 166, 186)
V.INKC[:] = (34, 64, 86)
V.INKW = (3, 2)
C.LIVE.update(on=True, punches=[T[9], T[42], T[63], T[76], T[97], T[133], T[148], T[164], T[189]], mood=dict(saturation=0.95))
C.setup_map(-30, 34, 64, 28)
geo = V.countries(["Germany", "United Kingdom", "France", "Belgium", "Netherlands", "Portugal", "Poland", "Russia", "Luxembourg", "Denmark", "Norway", "Austria", "Czechia"])
geo["France"] = geo["France"].intersection(box(-6, 42, 8.4, 52))   # occupied mainland; Corsica was free by 1944
# Germany in its 1937 borders: Pomerania, Silesia and East Prussia (plus Austria, annexed 1938; hand-traced, good to about 10 km) cut from today's shapes
EAST = Polygon([(14, 54.9), (17.95, 54.9), (17.95, 54.6), (17.6, 54.1), (17.35, 53.9), (17.4, 53.5), (16.95, 53.45), (17, 53.1), (16.3, 53), (15.9, 52.75), (15.75, 52.4), (15.65, 52.2),
                (16, 51.9), (16.4, 51.85), (16.6, 51.6), (17.3, 51.6), (17.75, 51.2), (18.15, 51.15), (18.2, 50.95), (18.6, 50.85), (18.75, 50.5), (18.6, 50.2), (18.4, 49.9), (17, 49.9), (14, 50.6)])
PRUSSIA = Polygon([(19.25, 54.35), (19.4, 54), (19.2, 53.75), (19.9, 53.2), (20.9, 53.4), (21.6, 53.5), (22.7, 53.9), (22.9, 54.4), (22.9, 55.3), (19.2, 55.3)])
DE = unary_union([geo["Germany"].buffer(0.02), geo["Poland"].intersection(EAST).buffer(0.02), geo["Poland"].union(geo["Russia"].intersection(box(19, 54, 23, 56))).intersection(PRUSSIA).buffer(0.02), geo["Austria"].buffer(0.02)]).buffer(-0.02)
OCC = unary_union([geo[k].buffer(0.01) for k in ("Belgium", "Netherlands", "Luxembourg", "Denmark", "Norway", "Czechia")] + [geo["Poland"].difference(DE.buffer(0.03))])
# occupied zone of France until November 1942: north of the demarcation line and the Atlantic coast (hand-traced)
ZONE = Polygon([(6.1, 46.3), (5.5, 47.05), (4.85, 46.8), (3.3, 46.55), (2.1, 47.2), (1.0, 47.1), (0.6, 46.5), (0.4, 45.7), (-0.25, 44.55), (-0.4, 43.9), (-1.2, 43), (-6, 43), (-6, 52), (9, 52), (9, 46.3)])
FR42, FR44 = unary_union([OCC, geo["France"].intersection(ZONE).buffer(0.01)]), unary_union([OCC, geo["France"].buffer(0.01)])
UK = geo["United Kingdom"]
BRICK, PINK, GREEN, GHOST = (206, 78, 62), (222, 134, 106), (92, 178, 104), (150, 205, 235)
Y, W, I = C.YEL, C.CREAM, C.INK
LON, LIS, BER, MAD = (-0.12, 51.5), (-9.14, 38.72), (13.4, 52.5), (-3.7, 40.4)
GLA, SWA, MALTA = (-4.25, 55.86), (-3.94, 51.62), (14.45, 35.9)
NOR, CAL, DOV = (-0.55, 49.33), (1.86, 50.93), (1.25, 51.1)


def vw(lon, lat, y, span):
    """a view of `span` degrees centred on lon where `lat` sits at screen height y"""
    return lon, float(V.imerc(float(V.merc(lat)) + (y - 960) * span / 1080)), span


def at(view, x, y):
    """lon/lat of a screen point in a resting view"""
    p = 1080 / view[2]
    return view[0] + (x - 540) / p, float(V.imerc(float(V.merc(view[1])) - (y - 960) / p))


hook = vw(-5.0, 38.72, 1305, 23)
wide = vw(1.5, 51.5, 640, 31)
last = vw(2.0, 38.72, 1305, 28)
lisb = vw(-9.0, 38.72, 1190, 5)
scot = vw(-4.2, 55.86, 1010, 7.5)
med = vw(1.0, 35.9, 1170, 37)
lond = vw(-0.4, 51.5, 1130, 7)
brit = vw(-3.0, 51.62, 1235, 13.4)
chan = vw(0.35, 50.1, 860, 5.6)
kent = vw(1.35, 51.0, 980, 2.9)
VIEWS = [
    (0, hook), (T[10] - 0.1, hook), (T[11] + 0.25, wide), (T[19] + 0.35, wide), (T[21] + 0.2, lisb), (T[24] + 0.2, lisb), (T[26] + 0.05, wide),
    (T[29] - 0.1, wide), (T[31] + 0.05, scot), (T[45] + 0.1, scot), (T[46] + 0.3, wide), (T[49] - 0.1, wide), (T[51] + 0.1, med),
    (T[64] - 0.1, med), (T[65] + 0.35, lond), (T[82] - 0.1, lond), (T[84] + 0.2, brit), (T[102] - 0.05, brit), (T[103] + 0.35, wide),
    (T[107] - 0.1, wide), (T[109] - 0.4, chan), (T[125] - 0.05, chan), (T[127] + 0.2, kent), (T[141] - 0.1, kent), (T[143] + 0.1, wide),
    (T[148] - 0.45, wide), (T[149] + 0.2, chan), (T[190] - 0.15, chan), (T[191] + 0.35, last), (TOTAL, last),
]
C.KEYS = []
for (t0, a), (t1, b) in zip(VIEWS, VIEWS[1:]):
    for u in np.linspace(0, 1, 60 if a != b else 1, endpoint=False):
        z = C.ease(u)
        span = a[2] * (b[2] / a[2]) ** z
        k = (span - a[2]) / (b[2] - a[2]) if abs(a[2] / b[2] - 1) > 0.05 else z
        C.KEYS.append((t0 + u * (t1 - t0), *(x + (y - x) * k for x, y in zip(a[:2], b[:2])), span, "lin"))
C.KEYS.append((TOTAL + 9, *last, "lin"))

CONVOY = [(-14.5, 44.5), (-13, 41), (-11.5, 37.5), (-7.5, 35.9), (-5.6, 35.95), (-2, 36.3), (3, 37.8), (8, 38.1), (11.6, 36.9), (13.6, 36.1)]
EXTRA = [(-2.6, 57.0), (-5.6, 57.0), (-3.0, 54.72), (-1.7, 55.0), (-6.9, 54.4), (-2.6, 53.95), (-1.4, 54.1), (-4.0, 53.0), (-2.6, 53.1), (-1.2, 53.2), (-4.6, 54.85), (-3.0, 52.3),
         (-1.8, 52.3), (-1.0, 52.6), (-2.6, 51.72), (-1.6, 51.72), (-0.7, 53.75), (-2.5, 50.95), (-2.0, 50.95), (-1.4, 50.95)]
CROWD = ["fake_lady", "fake_sailor", "fake_waiter", "fake_docker"]


@lru_cache(64)
def ghost_img(name, h):
    im = C.spr(name)
    im = im.resize((max(2, int(h * im.width / im.height)), max(2, h)), Image.LANCZOS)
    a = im.getchannel("A")
    g = im.convert("L")
    tint = Image.merge("RGB", [g.point(lambda v, c=c: int(c * (0.42 + 0.62 * v / 255)) if c * (0.42 + 0.62 * v / 255) < 255 else 255) for c in GHOST])
    pad = 14
    big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad))
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5))
    out = Image.new("RGBA", big.size, (240, 250, 255, 0))
    out.putalpha(rim.point(lambda v: int(v * 0.85)))
    body = Image.new("RGBA", big.size)
    body.paste(tint, (pad, pad))
    body.putalpha(big.point(lambda v: int(v * 0.86)))
    return Image.alpha_composite(out, body)


def frame(t, audit=False):
    if audit:
        C.REG.clear()
        fr = Image.new("RGBA", (1080, 1920))
        cam = C.camera(t)
        C.NOW.update(t=t, cam=cam)
    else:
        fr = C.base(t)
        cam = C.NOW["cam"]
    d = ImageDraw.Draw(fr)

    def xy(p):
        return C.scr(cam, *p)

    def during(i, j, a=0.0, b=0.0):
        return T[i] + a <= t < T[j] + b

    def ramp(t0, dur=0.35):
        return C.ease((t - t0) / dur)

    def out(t1, dur=0.3):
        return C.ease((t1 - t) / dur)

    @contextmanager
    def opacity(alpha):
        before = fr.copy() if alpha < 1 and not audit else None
        yield
        if before is not None:
            fr.paste(Image.blend(before, fr, C.cl(alpha)))

    def label(x, y, s, size, c=W, t0=None):
        k = 1 if t0 is None else C.eback((t - t0) / 0.3)
        if k < 0.05:
            return
        room = 2 * min(x, 1080 - x) - 90 - size // 6   # never wider than the screen
        size = min(size, int(size * room / C.nunito(size).getlength(s))) if s else size
        opts = dict(font=C.nunito(int(size * k)), anchor="mm", stroke_width=max(5, size // 12))
        d.text((x, y), s, c, stroke_fill=I, **opts)
        C.reg("bigtext", d.textbbox((x, y), s, **opts), s)

    def pin(p, s, size, dy, c=W, dx=0, t0=None):
        if t0 is not None and t < t0:
            return
        x, y = xy(p)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), Y, I, 5)
        label(x + dx, y + dy, s, size, c, t0)

    def lisbon(k, c):
        x, y = xy(LIS)
        d.ellipse((x - 17, y - 17, x + 17, y + 17), Y, I, 6)
        label(x + 215, y, "LISBON", int(84 * k), c)

    def dashed(a, b, u, c=W, bend=90, w=11, head=True):
        """a growing dashed arc between two screen points"""
        if u <= 0:
            return
        q = [(a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v - bend * math.sin(math.pi * v)) for v in np.linspace(0, C.cl(u), 64)]
        for wd, col in ((w + 8, I), (w, c)):
            for j in range(0, 62, 5):
                d.line(q[j:j + 4], col, wd, joint="curve")
        if head and u > 0.15:
            (x0, y0), (x1, y1) = q[-7], q[-1]
            g = math.atan2(y1 - y0, x1 - x0)
            tri = [(x1 + r * math.cos(g + e), y1 + r * math.sin(g + e)) for r, e in ((30, 0), (30, 2.4), (30, -2.4))]
            d.polygon(tri, c, I, 5)

    def ghost(name, x, y, h, t0, t1=1e9, key=""):
        """an invented person or thing: pops in, sways, bursts into puffs at t1"""
        if not t0 - 0.02 <= t < t1 + 0.55:
            return None
        if t >= t1:
            u = (t - t1) / 0.55
            for j in range(9):
                g = j * 0.698 + len(key)
                r = h * (0.14 + 0.05 * (j % 3)) * (1 - u) + 2
                px, py = x + math.cos(g) * h * (0.12 + 0.42 * u), y - h * 0.45 + math.sin(g) * h * (0.2 + 0.36 * u)
                d.ellipse((px - r, py - r, px + r, py + r), (238, 248, 255), (150, 190, 215), 4)
            return None
        k = C.eback((t - t0) / 0.35)
        if k < 0.06:
            return None
        im = ghost_img(name, int(h))
        q = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.BILINEAR)
        yy = y - q.height + 14 + 6 * math.sin(t * 2.6 + x)
        C.paste(fr, q, x - q.width / 2, yy)
        C.reg("sprite", (x - q.width * 0.42, yy + 14, x + q.width * 0.42, y), name)
        return x, yy + 14

    def letter(x, y, s, a=0):
        q = Image.new("RGBA", (150, 104))
        e = ImageDraw.Draw(q)
        e.rounded_rectangle((5, 5, 145, 99), 10, (252, 242, 214), I, 7)
        e.line((8, 10, 75, 60, 142, 10), I, 6, joint="curve")
        e.ellipse((62, 46, 88, 72), (196, 60, 44), I, 4)
        q = q.resize((int(150 * s), int(104 * s)), Image.LANCZOS).rotate(a, Image.BICUBIC, expand=True)
        C.paste(fr, q, x - q.width / 2, y - q.height / 2)

    def fly(a, b, t0, t1, bend=160, s=0.8, coin=False):
        u = (t - t0) / (t1 - t0)
        if 0 <= u <= 1:
            v = C.ease(u)
            x, y = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v - bend * math.sin(math.pi * v)
            if coin:
                r = 25
                d.ellipse((x - r, y - r, x + r, y + r), (250, 200, 70), I, 6)
                d.ellipse((x - r + 11, y - r + 11, x + r - 11, y + r - 11), None, (190, 130, 30), 4)
            else:
                letter(x, y, s, 16 * math.sin(t * 6 + t0))

    # ---------------------------------------------------------------- ground
    if not audit:
        C.fill(fr, cam, FR42 if t < T[106] else FR44, PINK, 0.84)   # the change falls in the zoom to the Channel
        C.fill(fr, cam, DE, BRICK, 0.88)
        C.fill(fr, cam, UK, GREEN, 0.8)
        d = ImageDraw.Draw(fr)

    # ---------------------------------------------------------------- 0 hook: a spy in London, sitting in Lisbon
    if t < T[10]:
        with opacity(out(T[10])):
            label(540, 245, "SPY IN LONDON?", 150, Y)
            x, y = xy(LON)
            pin(LON, "LONDON", 60, 4, W, 140)
            ghost("spy_radio", x - 95, y + 25, 140, -1, T[7] - 0.15, "l")
            C.put(fr, "spy_write", [205, 1345], 0, 0, 500, -1, T[10])
            C.bubble(fr, 330, 838, "Hello from London!", 1, size=58)
            lisbon(1 + 0.3 * C.eback((t - T[8]) / 0.35) if t > T[8] else 1, Y if t > T[8] else W)
    # ---------------------------------------------------------------- 1 sent to Britain, went to Portugal
    if during(10, 21, 0.25, 0.1):
        with opacity(ramp(T[10] + 0.25, 0.25) * out(T[21] + 0.1)):
            g, l, m, p = xy((9.5, 49.6)), xy(LON), xy(MAD), xy(LIS)
            C.put(fr, "ger_read" if t < T[13] else "ger_pay", [xy((10.4, 48.6))[0], xy((10.4, 48.6))[1]], 0, 0, 330, T[10] + 0.3, T[17] - 0.1)
            dashed((g[0] - 110, g[1] - 120), (l[0] + 25, l[1] - 5), (t - T[12]) / 0.8, W, 120)
            pin(LON, "BRITAIN", 78, -80, W, -60, T[14])
            if t >= T[16]:
                u = C.ease((t - T[16]) / (T[20] - T[16]))
                dashed(m, p, u, Y, 40)
                label(max(p[0] + 60, 285), p[1] - 370, "PORTUGAL", 84, Y, T[19])
                C.put(fr, "spy_walk", [m[0] + (p[0] + 50 - m[0]) * u, m[1] + (p[1] + 25 - m[1]) * u], 0, 0, 330, T[16] - 0.15, T[21] - 0.05, flip=True)
    # ---------------------------------------------------------------- 2 guidebook
    if during(20, 27, 0.4, 0.1):
        with opacity(out(T[24] + 0.4, 0.25)):
            C.put(fr, "spy_book", [340, 1340], 0, 0, 640, T[21] + 0.1, T[24] + 0.1)
            C.put(fr, "guidebook", [800, 1000], 0, 0, 430, T[22], T[24] + 0.1)
            label(800, 1070, "GUIDEBOOK", 78, Y, T[23])
    if during(24, 29, 0, 0.1):
        a, b = xy((-8.4, 40)), xy(BER)
        if t > T[25] + 0.1:
            with opacity(ramp(T[25] + 0.1, 0.25) * out(T[29])):
                C.put(fr, "spy_write", [215, 1345], 0, 0, 380, T[25] + 0.1, T[29] - 0.1)
                C.put(fr, "ger_read", list(xy((10.6, 48.6))), 0, 0, 330, T[25] + 0.15, T[29] - 0.1)
                label(540, 330, "ALL MADE UP", 150, Y, T[26])
                for j in range(4):
                    fly((345, 1180), (715, 800), T[25] + 0.2 + j * 0.2, T[25] + 0.9 + j * 0.2)
    # ---------------------------------------------------------------- 3 wine in Glasgow
    if during(29, 46, 0.3, 0):
        with opacity(ramp(T[29] + 0.3, 0.3) * out(T[45] + 0.1)):
            pin(GLA, "GLASGOW", 92, 78, W, 0, T[30])
            if t < T[42] - 0.05:
                k = C.eback((t - T[31]) / 0.3) * out(T[42], 0.15)
                if k > 0.05:
                    q = Image.new("RGBA", (860, 330))
                    e = ImageDraw.Draw(q)
                    e.rounded_rectangle((8, 8, 852, 322), 24, (252, 242, 214), I, 9)
                    for n, (s, i) in enumerate((("Men here would do", 33), ("ANYTHING", 36), ("for a liter of wine.", 38))):
                        if t >= T[i] - 0.05:
                            e.text((430, 72 + 94 * n), s, (196, 60, 44) if n == 1 else I, font=C.nunito(88 if n == 1 else 68), anchor="mm")
                    q = q.resize((int(860 * k), int(330 * k)), Image.LANCZOS).rotate(3, Image.BICUBIC, expand=True)
                    C.paste(fr, q, 540 - q.width / 2, 450 - q.height / 2)
                    C.reg("paper", (110, 285, 970, 615), "letter")
            C.put(fr, "wine", [760, 1010], 0, 0, 300 + 100 * C.ease((t - T[42]) / 0.25), T[41] - 0.15, T[45] - 0.05)
            if t >= T[42]:
                label(540, 330, "WINE?!", 230, Y, T[42])
                label(540, 520, "IN SCOTLAND?!", 130, W, T[43])
                p = C.put(fr, "uk_tea", [330, 1010], 0, 0, 380, T[42], T[45] - 0.05)
    if during(45, 50, 0.2, 0):
        with opacity(ramp(T[45] + 0.2, 0.25) * out(T[49] + 0.1)):
            p = C.put(fr, "ger_read", list(xy((10.4, 48.0))), 0, 0, 430, T[46], T[49])
            if p:
                C.bubble(fr, p[0] - 60, p[1], "Excellent work!", t - T[46] - 0.35, size=74)
    # ---------------------------------------------------------------- 4 the convoy that never sailed
    if during(50, 65, 0, 0):
        with opacity(ramp(T[50], 0.3) * out(T[64] + 0.1)):
            pts, arc = C._route(cam, CONVOY, True)
            head = 0.3 + 0.68 * C.cl((t - T[51]) / (T[57] - T[51]))
            for j in range(4):
                u = head - 0.15 * j
                if u > 0:
                    q, _ = C._sample(pts, arc, arc[-1] * u)
                    ghost("cargo_ship", q[0], q[1] + 28, 74, T[51] + 0.12 * j, T[57] + 0.25 + 0.14 * j, "c" * j)
            pin(MALTA, "MALTA", 80, 72, W, -40, T[56] - 0.1)
            label(540, 330, "CONVOY" if t < T[57] + 0.2 else "WHERE IS IT?", 170 if t < T[57] + 0.2 else 140, Y, T[53] if t < T[57] + 0.2 else T[61])
            for j, (x, y, i) in enumerate(((-14.2, 41.5, 58), (4.4, 38.6, 59), (12.3, 38.9, 61))):
                x, y = xy((x, y))
                w = 25 * math.sin((t - T[i]) * 1.7 + j)
                p = C.put(fr, "navy_ship", [x + w, y], 0, 0, 140, T[i], T[64], flip=math.cos((t - T[i]) * 1.7 + j) < 0)
                if p and t > T[62]:
                    label(p[0], p[1] - 40, "?", 110, Y, T[62] + 0.1 * j)
    # ---------------------------------------------------------------- 5 London, for real
    if during(64, 83, 0.3, 0.1):
        with opacity(ramp(T[64] + 0.3, 0.3) * out(T[83])):
            if t < T[78] - 0.05:
                pin(LON, "LONDON", 100, 92, W if t < T[74] else Y)
            p = C.put(fr, "brit_letter", [790, 1090], 0, 0, 520, T[64] + 0.3, T[67] - 0.25)
            C.put(fr, "brit_shake", [790, 1090], 0, 0, 520, T[67], T[78] - 0.3)
            if p and t < T[67] - 0.1:
                C.bubble(fr, p[0] - 120, p[1], "Who IS this guy?", t - T[65], size=64)
            u = C.ease((t - T[69]) / (T[73] - T[69] + 0.1))
            if t >= T[69]:
                x, y = -160 + 510 * u, 1500 - 400 * u
                if u < 1:
                    C.put(fr, "spy_walk", [x, y], 0, 0, 480, T[69] - 0.3, T[78] - 0.3)
                else:
                    p = C.put(fr, "spy_hush", [350, 1100], 0, 0, 490, T[69] - 0.5, T[78] - 0.3)
                    if p:
                        with opacity(out(T[78] - 0.1, 0.25)):
                            C.bubble(fr, 330, 592, "Hello from London!", t - T[74], size=62)
                            label(540, 330, "FOR REAL!", 170, Y, T[75])
            if t >= T[78]:
                k = 1 + 0.75 * C.ease((t - T[80]) / (T[82] - T[80] + 0.3))
                label(540, 400, "THE LIE", int(130 * k), Y, T[80])
    # ---------------------------------------------------------------- 6 helpers who don't exist
    if T[78] <= t < T[102] + 0.3:   # one spy all the way: big at first, small on London once the camera is out
        u, l = C.ease((t - T[82] + 0.1) / (T[84] - T[82] + 0.3)), xy(LON)
        C.put(fr, "spy_radio", [540 + (l[0] + 60 - 540) * u, 1340 + (l[1] + 90 - 1340) * u], 0, 0, 640 - 340 * u, T[78] + 0.05, T[102] - 0.05)
    if during(83, 103):
        with opacity(ramp(T[83], 0.25)):
            end = T[101]

            sx, sy = xy(GLA)
            wx, wy = xy(SWA)
            if t >= T[93]:
                n = len(EXTRA)
                for j, p in sorted(enumerate(EXTRA), key=lambda e: -e[1][1]):
                    x, y = xy(p)
                    ghost(CROWD[j % 4], x, y + 40, 112, T[93] + (T[97] - T[93]) * j / n, end + 0.05 * (j % 6), "e" * j)
            p = ghost("fake_waiter", sx, sy + 10, 210, T[86], end, "g")
            q = ghost("fake_docker", wx + 10, wy + 10, 210, T[89], end + 0.12, "sw")
            if t < end:
                label(sx, sy + 45, "GLASGOW", 62, W, T[88])
                label(wx - 75, wy + 45, "SWANSEA", 62, W, T[91])
            if t >= T[92] and t < T[98]:
                label(540, 330, f"{int(2 + 18 * C.ease((t - T[92]) / (T[97] - T[92])))}" + ("+" if t > T[97] else "") + " HELPERS", 150, Y, T[92])
            elif t >= T[98]:
                label(540, 330, "0 REAL ONES" if t >= T[101] else "HOW MANY REAL?", 140, Y, T[98] if t < T[101] else T[101])
    # ---------------------------------------------------------------- 7 paid anyway
    if during(102, 108, 0.3, -0.1):
        with opacity(ramp(T[102] + 0.3, 0.25) * out(T[108] - 0.1)):
            a = C.put(fr, "ger_pay", list(xy((10.8, 48.6))), 0, 0, 340, T[102] + 0.25, T[107] - 0.1)
            b = C.put(fr, "spy_hush", list(xy((-1.6, 50.9))), 0, 0, 300, T[102] + 0.35, T[107] - 0.1)
            for j in range(9):
                fly((760, 660), (500, 610), T[104] - 0.1 + 0.15 * j, T[104] + 0.5 + 0.15 * j, 90, coin=True)
            label(540, 330, "PAID ANYWAY", 150, Y, T[104])
    # ---------------------------------------------------------------- 8 1944, the Channel
    if during(107, 126, 0.6, 0.2):
        with opacity(ramp(T[107] + 0.6, 0.3) * out(T[125] + 0.1)):
            label(540, 310, "1944", 210, Y, T[108])
            n, c, v = xy(NOR), xy(CAL), xy(DOV)
            C.put(fr, "uk_thumb", [xy((-1.6, 51))[0], 640 + 120], 0, 0, 300, T[110], T[125])
            C.put(fr, "us_point", [xy((-0.7, 51))[0], 640 + 120], 0, 0, 300, T[110] + 0.12, T[125])
            dashed((n[0] - 60, 775), (n[0] - 10, n[1] - 45), (t - T[114]) / 0.6, GREEN, 0, 16)
            pin(NOR, "NORMANDY", 86, 72, W, 0, T[116] - 0.05)
            if t >= T[119]:
                dashed(v, c, (t - T[119]) / 0.7, Y, 24, 14)
            pin(CAL, "CALAIS", 100, 80, Y, 20, T[123])
    # ---------------------------------------------------------------- 9 the fake army
    if during(125, 142, 0.2, 0.1):
        with opacity(ramp(T[125] + 0.3, 0.3) * out(T[141] - 0.05)):
            pin(CAL, "CALAIS", 92, 78, W, 20)
            label(540, 320, "FAKE ARMY", 170, Y, T[127])
            for j, (n, x, y) in enumerate((("us_point", 150, 760), ("uk_thumb", 330, 800), ("us_cheer", 510, 840))):
                ghost(n, x, y, 270, T[128] + 0.14 * j, T[133] + 0.5, n)
            for n, x, y, h, i, z in (("fake_boat", 640, 850, 140, 134, 0), ("fake_boat", 250, 1120, 120, 134, 0.2), ("tent_empty", 135, 840, 165, 136, 0), ("tent_empty", 385, 935, 165, 136, 0.2), ("radio_set", 370, 735, 230, 138, 0)):
                ghost(n, x, y, h, T[i] + z, 1e9, n)
            for i, tx in ((134, "FAKE BOATS"), (136, "FAKE CAMPS"), (138, "FAKE RADIO")):
                if T[i] <= t < T[i] + 0.85 + (i == 138) * 0.6:
                    label(540, 1290, tx, 120, W, T[i])
    # ---------------------------------------------------------------- 10 he reports all of it
    if during(141, 149, 0.3, -0.3):
        with opacity(ramp(T[141] + 0.35, 0.25) * out(T[148] - 0.15)):
            p = C.put(fr, "spy_radio", list(xy((-1.4, 50.7))), 0, 0, 330, T[142], T[148] - 0.2)
            if p:
                C.bubble(fr, p[0] + 30, p[1], "Huge army here!", t - T[144], size=64)
            C.put(fr, "ger_read", list(xy((10.8, 48.6))), 0, 0, 330, T[142] + 0.1, T[148] - 0.2)
            for j in range(3):   # radio waves from the case towards Germany
                u = ((t - T[143]) * 1.1 + j / 3) % 1
                if t > T[143]:
                    cx, cy, q = xy((-1.4, 50.7))[0] + 95, xy((-1.4, 50.7))[1] - 170, 40 + 170 * u
                    d.arc((cx - q, cy - q, cx + q, cy + q), -38, 38, I, 17)
                    d.arc((cx - q + 4, cy - q + 4, cx + q - 4, cy + q - 4), -37, 37, Y, 9)
    # ---------------------------------------------------------------- 11 June 6, Normandy; the biggest lie
    if during(148, 190, 0.25, 0.15):
        with opacity(ramp(T[148] + 0.25, 0.3) * out(T[190] + 0.1)):
            n, c, v = xy(NOR), xy(CAL), xy(DOV)
            if t < T[155]:
                label(540, 310, "JUNE 6", 210, Y, T[148] + 0.1)
            if t < T[153]:
                pin(NOR, "NORMANDY", 78, 215, W)
            elif t < T[190] - 0.2:
                label(n[0], n[1] + 215, "NORMANDY", 78)
            for j, (dx, i) in enumerate(((-30, 150), (110, 151), (250, 152))):
                u = C.ease((t - T[i]) / 1.2)
                if t >= T[i]:
                    C.put(fr, "landing_craft", [n[0] + dx, n[1] - 310 + (185 - 45 * (j == 1)) * u], 0, 0, 76, T[i], T[155])
            C.put(fr, "us_wade", [n[0], n[1] + 135], 0, 0, 215, T[153], T[157] - 0.2)
            C.put(fr, "us_point", [n[0], n[1] + 135], 0, 0, 215, T[157] + 0.05, T[190])
            C.put(fr, "us_cheer", [n[0] + 165, n[1] + 135], 0, 0, 210, T[154], T[190])
            if t < T[157]:
                C.put(fr, "para_float", [n[0] - 185, n[1] + 45 * (t - T[151])], 0, 0, 220, T[151], T[156], shadow=False)
            if during(155, 174):
                C.put(fr, "spy_radio", [250, 740], 0, 0, 400, T[156], T[163] - 0.25)
                p = C.put(fr, "spy_hush", [250, 740], 0, 0, 400, T[163], T[174] - 0.1)
                if p and t >= T[164]:
                    C.bubble(fr, 330, p[1] - 5, "Normandy's a trick!" if t < T[168] else "The real one? Calais!", t - T[164] if t < T[168] else t - T[168], size=64)
                if t < T[164]:
                    label(700, 330, "THE BIGGEST LIE", 78, Y, T[162])
            pin(CAL, "CALAIS", 92, 78, Y, 20)
            if t >= T[168]:
                for j in range(3):
                    ghost("fake_boat", v[0] - 300 + 120 * j + 10 * math.sin(t + j), v[1] - 25 + 30 * (j % 2) - 25 * (j == 2), 76, T[168] + 0.12 * j, T[187] + 0.12 * j, "b" * j)
                if t < T[187]:
                    dashed((v[0] - 10, v[1] + 30), (c[0] - 25, c[1] - 25), (t - T[170]) / 0.8, GHOST, 10, 16)
            C.put(fr, "ger_shock", [930, 1100], 0, 0, 280, T[171], T[174] - 0.2)
            for j, (x, y, i) in enumerate(((800, 990, 175), (965, 1105, 176))):
                C.put(fr, "ger_tank", [x + 260 * (1 - C.ease((t - T[i]) / 0.7)), y], 0, 0, 132, T[i], T[190])
            C.put(fr, "ger_look", [800, 1230], 0, 0, 215, T[178], T[182] - 0.25)
            C.put(fr, "ger_sleep", [800, 1230], 0, 0, 215, T[182], T[190])
            if during(181, 187):
                k = C.eback((t - T[181]) / 0.3) * out(T[187], 0.2)
                g = (t - T[181]) * 3.2
                if k > 0.05:
                    for z in (2, 1, 0):
                        d.rounded_rectangle((60 - 6 * z, 230 + 10 * z, 340 - 6 * z, 510 + 10 * z), 20, (252, 242, 214), I, 7)
                    d.rectangle((63, 233, 337, 300), (196, 60, 44))
                    d.text((200, 267), "WEEK", W, font=C.nunito(52), anchor="mm")
                    d.text((200, 405), "?" * (1 + int(g) % 3), I, font=C.nunito(130), anchor="mm")
                    C.reg("paper", (48, 230, 345, 535), "calendar")
                label(690, 330, "WAITING...", 104, Y, T[181])
            if t >= T[187]:
                label(540, 330, "NO ARMY", 180, Y, T[188])
    # ---------------------------------------------------------------- 12 two medals, same spy, same lies
    if T[190] + 0.35 <= t < OUTRO:
        with opacity(ramp(T[190] + 0.35, 0.25) * out(OUTRO, 0.2)):
            p = C.put(fr, "spy_medal1" if t < T[196] else "spy_medals", [540, 1345], 0, 0, 680, T[190] + 0.4)
            if t < T[201]:
                label(540, 300, "MEDAL 1: GERMANY", 104, W if t >= T[195] else Y, T[191])
                label(540, 430, "MEDAL 2: BRITAIN", 104, Y, T[196])
            else:
                label(540, 330, "SAME SPY" if t < T[203] else "SAME LIES", 170, Y, T[201] if t < T[203] else T[203])

    if not audit:
        fr = C.atmos(fr, t)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


def audio():
    s = C.Sfx(TOTAL)
    for i in (8, 14, 19, 23, 30, 31, 41, 43, 46, 53, 56, 58, 59, 61, 65, 74, 86, 89, 108, 110, 116, 124, 134, 136, 138, 144, 153, 154, 164, 171, 178, 191, 196, 203):
        s.add("pop", T[i], 0.3)
    for i in (10, 25, 45, 49, 64, 83, 102, 141, 190):
        s.add("whoosh", T[i], 0.4)
    for j in range(11):
        s.add("pop", T[93] + (T[97] - T[93]) * j / 11, 0.2)
    for at in (T[7] - 0.15, T[57] + 0.35, T[101] + 0.1, T[187] + 0.1):   # an invented thing bursts
        s.add("splash", at, 0.24)
        s.add("boing", at, 0.1)
    s.add("scratch", T[31], 0.2, d=0.9)
    s.add("ding", T[42], 0.4)
    s.add("ding", T[76], 0.4)
    s.add("waves", T[50], 0.45, T[64] - T[50])
    for j in range(8):
        s.add("ding", T[104] + 0.4 + 0.15 * j, 0.12)
    for at in np.concatenate([np.arange(T[78], T[83], 0.13), np.arange(T[143], T[147], 0.13), np.arange(T[159], T[163], 0.13)]):   # telegraph key
        if int(at * 97) % 3:
            s.add("tick", at, 0.4, d=0.05)
    s.add("waves", T[148], 0.4, T[164] - T[148])
    s.add("gunfire", T[151], 0.12, d=T[156] - T[151])
    for j, u in enumerate((0.2, 1.0, 1.7, 2.4)):
        s.add("boom", T[150] + u, [0.2, 0.14, 0.18, 0.12][j])
    s.add("rumble", T[175], 0.35, d=T[180] - T[175])
    s.add("ding", T[194], 0.4)
    s.add("ding", T[199], 0.45)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"), style="none")


if __name__ == "__main__":
    C.main(S, (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame, audio, "sahte_casus")

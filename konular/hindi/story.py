"""Why Is a Turkey Called Turkey? The bird is sent from country to country with its suitcase; everybody points at somebody else."""

import math, os, sys
from collections import Counter
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw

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
OUTRO = max(C.sf.info(S.voice).duration, S.words[-1][1] + 1.1)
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
C.LIVE.update(on=True, punches=[T[11], T[26], T[46], T[59], T[76], T[117], T[142], T[152], T[158]], mood=dict(saturation=0.95))
C.setup_map(-150, 150, 84, -66, K=60)
OTTO = ["Turkey", "Syria", "Lebanon", "Israel", "Palestine", "Egypt", "Greece", "Bulgaria"]   # held by the Ottomans in the later 1500s
geo = V.countries(["United Kingdom", "Netherlands", "India", "Malaysia", "Mexico", "Spain", "Portugal", "Peru", "United States of America"] + OTTO)
geo["Netherlands"] = geo["Netherlands"].intersection(box(3, 50, 8, 54))
# England without Scotland, Wales and Northern Ireland (inner borders hand-traced, good to about 10 km)
geo["England"] = geo["United Kingdom"].intersection(Polygon([(-7, 49.5), (-7, 51.3), (-5, 51.3), (-3.2, 51.33), (-2.75, 51.55), (-2.66, 51.65), (-2.7, 51.85), (-3.05, 51.95), (-3.1, 52.1), (-3.0, 52.35),
    (-3.05, 52.5), (-3.15, 52.6), (-3.05, 52.78), (-3.12, 52.9), (-2.93, 52.97), (-2.92, 53.18), (-3.12, 53.27), (-3.3, 53.45), (-4, 54), (-4, 54.75), (-3.4, 54.93), (-3.06, 54.99), (-2.86, 55.1), (-2.65, 55.24),
    (-2.35, 55.37), (-2.2, 55.45), (-2.34, 55.63), (-2.03, 55.8), (-1.8, 55.9), (3, 55.9), (3, 49.5)]))
geo["Ottoman"] = unary_union([geo[k].buffer(0.03) for k in OTTO])
RED, TEAL, ORANGE, PURPLE, GREEN, GOLD = (212, 84, 66), (64, 176, 150), (240, 136, 48), (168, 120, 200), (92, 178, 104), (240, 184, 62)
Y, W, I = C.YEL, C.CREAM, C.INK
ARROW = (232, 70, 50)
ENG, TUR, IND, NED, MAL = (-1.4, 52.4), (35.0, 39.0), (78.5, 22.5), (5.4, 52.2), (102.2, 4.3)
CALI, MEX, SPA, POR, PER, VIR = (75.78, 11.25), (-101.5, 23.0), (-4.5, 40.0), (-8.2, 39.6), (-75.0, -10.0), (-77.5, 37.4)


def vw(lon, lat, y, span):
    """a view of `span` degrees centred on lon where `lat` sits at screen height y"""
    return lon, float(V.imerc(float(V.merc(lat)) + (y - 960) * span / 1080)), span


hook = vw(18.0, 39.0, 1180, 58)
tin = vw(56.0, 39.0, 915, 76)
old = vw(54.0, 4.3, 1190, 126)
dut = vw(41.0, 11.25, 1200, 96)
mex = vw(-100.0, 23.0, 1130, 44)
atl = vw(-46.0, 20.0, 1110, 124)
guin = vw(20.0, 52.4, 640, 78)
engl = vw(-2.0, 52.4, 1150, 19)
back = vw(-43.0, 37.4, 1130, 106)
port = vw(-42.0, 39.6, 660, 98)
last = vw(-84.0, -10.0, 1210, 78)
VIEWS = [
    (0, hook), (T[6] - 0.1, hook), (T[7] + 0.45, tin), (T[27] - 0.15, tin), (T[28] + 0.2, old), (T[33] - 0.1, old), (T[35] + 0.25, dut),
    (T[47] - 0.15, dut), (T[48] + 0.2, old), (T[58] - 0.1, old), (T[59] + 0.15, mex), (T[77] - 0.1, mex), (T[79] + 0.3, atl), (T[87] - 0.15, atl), (T[88] + 0.4, guin),
    (T[118] - 0.15, guin), (T[119] + 0.35, engl), (T[132] - 0.15, engl), (T[133] + 0.15, back), (T[147] - 0.15, back), (T[148] + 0.35, port),
    (T[153] - 0.25, port), (T[154] + 0.4, last), (TOTAL, last),
]
C.KEYS = []
for (t0, a), (t1, b) in zip(VIEWS, VIEWS[1:]):
    for u in np.linspace(0, 1, 60 if a != b else 1, endpoint=False):
        z = C.ease(u)
        span = a[2] * (b[2] / a[2]) ** z
        k = (span - a[2]) / (b[2] - a[2]) if abs(a[2] / b[2] - 1) > 0.05 else z
        C.KEYS.append((t0 + u * (t1 - t0), *(x + (y - x) * k for x, y in zip(a[:2], b[:2])), span, "lin"))
C.KEYS.append((TOTAL + 9, *last, "lin"))

TO_SPAIN = [(-96.0, 19.5), (-90, 23), (-82, 24.3), (-78, 27.5), (-62, 33), (-40, 37), (-20, 37.5), (-9.5, 36.3), (-6.6, 36.6)]
TO_AMERICA = [(-21, 48.5), (-26, 47.5), (-36, 45), (-52, 41), (-68, 37.5), (-75.2, 36.9)]
FOWL = [(26.0, 12.0), (32.5, 20), (31.5, 29.5), (33.5, 36.5), (28.5, 40.5), (18, 45.5), (8, 49.5), (0.3, 51.5)]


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

    def xy(p, dx=0, dy=0):
        x, y = C.scr(cam, *p)
        return [x + dx, y + dy]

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

    def label(x, y, s, size, c=W, t0=None, font=C.nunito):
        k = 1 if t0 is None else C.eback((t - t0) / 0.3)
        if k < 0.05:
            return
        room = 2 * min(x, 1080 - x) - 90 - size // 6   # never wider than the screen
        size = min(size, int(size * room / font(size).getlength(s)))
        opts = dict(font=font(int(size * k)), anchor="mm", stroke_width=max(5, size // 12))
        d.text((x, y), s, c, stroke_fill=I, **opts)
        C.reg("bigtext", d.textbbox((x, y), s, **opts), s)

    def pin(p, s, size, dx, dy, c=W, t0=None):
        if t0 is None or t >= t0:
            x, y = xy(p)
            d.ellipse((x - 14, y - 14, x + 14, y + 14), Y, I, 5)
            label(x + dx, y + dy, s, size, c, t0)

    def arc(a, b, u, bend):
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - bend * math.sin(math.pi * u)

    def dashed(a, b, u, c=W, bend=90, w=13):
        """a growing dashed arc between two screen points"""
        if u <= 0:
            return
        q = [arc(a, b, v, bend) for v in np.linspace(0, C.ease(u), 64)]
        for wd, col in ((w + 9, I), (w, c)):
            for j in range(0, 62, 5):
                d.line(q[j:j + 4], col, wd, joint="curve")
        if u > 0.15:
            (x0, y0), (x1, y1) = q[-7], q[-1]
            g = math.atan2(y1 - y0, x1 - x0)
            d.polygon([(x1 + 36 * math.cos(g + e), y1 + 36 * math.sin(g + e)) for e in (0, 2.4, -2.4)], c, I, 5)

    def tagged(x, y, h, s, t0, t1=1e9, sway=0.0):
        """the luggage tag with a name on it; (x, y) is the top of its string"""
        if not t0 <= t < t1:
            return
        k = C.eback((t - t0) / 0.35)
        if k < 0.06:
            return
        f = C.nunito(int(h * 0.6) * 2)
        n = int(f.getlength(s)) + int(h * 1.75)
        im = Image.new("RGBA", (n + 2 * h, 2 * h + 20))   # drawn at double size
        e = ImageDraw.Draw(im)
        m, c = h + 10, int(h * 0.42)
        for wd, col in ((22, I), (10, (196, 60, 44))):
            e.arc((8, m - 34, 2 * h + 60, m + 60), 180, 330, col, wd)
        e.polygon([(2 * h, m - c), (2 * h + c, 10), (n + 2 * h - 10, 10), (n + 2 * h - 10, 2 * h + 10), (2 * h + c, 2 * h + 10), (2 * h, m + c)], (252, 240, 210), I, 12)
        e.ellipse((2 * h + 24, m - 20, 2 * h + 64, m + 20), (196, 60, 44), I, 8)
        e.text((2 * h + 84 + (n - 104) / 2, m), s, I, font=f, anchor="mm")
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.BILINEAR).rotate(-6 + 3 * math.sin(t * 2.2) + sway, Image.BICUBIC, expand=True)
        C.paste(fr, im, x, y - im.height / 2)
        C.reg("tag", (x, y - im.height * 0.4, x + im.width, y + im.height * 0.4), s)

    def walk(a, b, t0, t1, h, bend=0, name="turkey_walk", flip=False):
        """the bird travels between two screen points, hopping"""
        if t0 - 0.05 <= t < t1 + 0.3:
            x, y = arc(a, b, C.ease((t - t0) / (t1 - t0)), bend)
            hop = abs(math.sin((t - t0) * 9)) * 16 * (t < t1)
            return C.put(fr, name, [x, y - hop], 0, 0, h, t0, t1, flip=flip)

    def sail(P, name, t0, t1, h, end=1e9):
        """a ship on a smoothed route, with foam; returns its position"""
        path, arc_ = C._route(cam, P, True)
        u = C.ease((t - t0) / (t1 - t0))
        C.march_path(fr, cam, P, (250, 244, 226), u, 9, 0, False)
        (x, y), _ = C._sample(path, arc_, min(arc_[-1] * u, arc_[-1] - 1e-6))
        y += 5 * math.sin(t * 2.6)
        C.put(fr, name, [x, y + 24], 0, 0, h, t0 - 0.25, end, shadow=False)
        C.put(fr, "turkey_crate", [x + 4, y - 0.2 * h], 0, 0, int(h * 0.62), t0 - 0.15, end, shadow=False)
        return x, y

    # ---------------------------------------------------------------- ground
    def land(k, col, t0, t1=1e9, a=0.86):
        q = min(1 if t0 <= 0 else ramp(t0, 0.3), out(t1 + 0.3, 0.3))
        if q > 0.02:
            C.fill(fr, cam, geo[k], col, a * q)

    if not audit:
        land("England", PURPLE, 0, T[27])
        land("Ottoman", RED, T[107], T[118], 0.62)
        land("Turkey", RED, 0, T[58])
        land("Turkey", RED, T[107], T[118])
        land("India", TEAL, T[11], T[58])
        land("Malaysia", GOLD, T[27], T[58])
        land("Netherlands", ORANGE, T[27], T[58])
        land("Mexico", GREEN, T[58], T[87])
        land("Spain", GOLD, T[79], T[87])
        land("England", PURPLE, T[47], T[58])
        land("England", PURPLE, T[88], T[147])
        land("United States of America", GOLD, T[137], T[147])
        land("Portugal", PURPLE, T[147])
        land("Peru", RED, T[151])
        land("Mexico", GREEN, T[153])
    d = ImageDraw.Draw(fr)

    # ---------------------------------------------------------------- 1 English blames Turkey (first frame = cover)
    if t < T[6] + 0.3:
        with opacity(out(T[6] + 0.15, 0.25)):
            e, u = xy(ENG), xy(TUR)
            label(540, 300, "WHY “TURKEY”?", 150, Y)
            C.put(fr, "en_idea", [e[0] + 15, e[1] + 40], 0, 0, 430, -1)
            C.put(fr, "turkey_shock" if t < T[4] else "turkey_shrug", [u[0] - 25, u[1] + 60], 0, 0, 470 if t < T[4] else 385, -1)
            dashed((e[0] + 170, e[1] - 60), (u[0] - 210, u[1] - 175), 1 if t < 0.6 else 0.35 + 0.65 * C.cl((t * 1.6) % 1.6), ARROW, 60)
            label(u[0] - 25, u[1] + 125, "TURKEY", 92, W)
            label(max(e[0] + 15, 190), e[1] + 95, "ENGLAND", 66, W)
    # ---------------------------------------------------------------- 2 in Turkey: hindi, from India; 3 in India: turkey
    if T[7] + 0.1 <= t < T[27] + 0.2:
        with opacity(out(T[27] + 0.05, 0.25)):
            u, n = xy(TUR), xy(IND)
            C.put(fr, "tr_point", [u[0] - 20, u[1] + 50], 0, 0, 430, T[7] + 0.2, T[25] - 0.2)
            C.put(fr, "tr_shrug", [u[0] - 20, u[1] + 50], 0, 0, 430, T[25] + 0.1)
            label(u[0] - 5, u[1] + 115, "TÜRKİYE", 76, W)
            if t < T[14]:
                label(540, 260, "“HINDI”", 180, Y, T[11])
                label(540, 405, "= FROM INDIA", 92, W, T[12])
            dashed((u[0] + 185, u[1] - 190), (n[0] - 40, n[1] - 325 if t >= T[17] else n[1] - 60), (t - T[11]) / 0.6, ARROW, 70) if t < T[19] else None
            if t >= T[13] - 0.1:
                label(n[0], n[1] + 105 + 60 * ramp(T[18] - 0.2, 0.3), "INDIA", 84, W, T[13])
            walk((u[0] + 190, u[1] + 60), (n[0] - 10, n[1] + 40), T[14], T[17] + 0.25, 300)
            if T[14] <= t < T[18]:
                label(540, 310, "FROM INDIA?", 140, W, T[15])
            C.put(fr, "in_laugh", [n[0], n[1] + 110], 0, 0, 410, T[18], T[21] - 0.2)
            q = C.put(fr, "in_point", [n[0], n[1] + 110], 0, 0, 410, T[21] + 0.1, flip=True)
            if T[18] <= t < T[20]:
                label(540, 310, "NOPE!", 200, Y, T[18])
            if t >= T[21]:
                label(540, 235, "टर्की", 150, W, T[21], C.devanagari)
                label(540, 395, "= “TURKEY”", 120, Y, T[26])
                dashed((n[0] - 190, n[1] - 95), (u[0] + 175, u[1] + 20), (t - T[25]) / 0.55, ARROW, -70)
            C.put(fr, "turkey_shrug", [520, 1330], 0, 0, 290, T[22])
    # ---------------------------------------------------------------- 4 Malay: a Dutch chicken
    if T[28] <= t < T[33] + 0.2:
        with opacity(out(T[33] + 0.05, 0.25)):
            m, n = xy(MAL), xy(NED)
            C.put(fr, "my_point", [m[0] - 30, m[1] + 95], 0, 0, 430, T[28] + 0.05, flip=True)
            label(m[0] - 40, m[1] + 145, "MALAYSIA", 72, W, T[28] + 0.2)
            label(540, 300, "DUTCH CHICKEN?!", 140, Y, T[31])
            label(540, 430, "“AYAM BELANDA”", 88, W, T[29])
            pin(NED, "NETHERLANDS", 62, 170, -52, W, T[31])
            dashed((m[0] - 220, m[1] - 180), (n[0] + 40, n[1] + 30), (t - T[30]) / 0.6, ARROW, 60)
            walk((m[0] - 250, m[1] - 20), (n[0] + 215, n[1] + 330), T[31], T[33] + 0.1, 280, 40, flip=True)
    # ---------------------------------------------------------------- 5 the Dutch: kalkoen, from Calicut, in India. Again!
    if T[35] <= t < T[47] + 0.2:
        with opacity(out(T[47] + 0.05, 0.25)):
            n, c = xy(NED), xy(CALI)
            C.put(fr, "nl_point", [n[0] + 40, n[1] + 65], 0, 0, 340, T[35] + 0.1)
            label(n[0] + 105, n[1] + 125, "NETHERLANDS", 66, W)
            if t < T[45]:
                label(540, 240, "“KALKOEN”", 150, Y, T[39])
            else:
                label(640, 240, "INDIA", 160, W, T[45])
                label(640, 400, "AGAIN!", 160, Y, T[46])
            dashed((n[0] + 205, n[1] - 95), (c[0] - 35, c[1] - 45), (t - T[40]) / 0.9, ARROW, 60)
            pin(CALI, "CALICUT", 92, -40, 80, Y if t < T[45] else W, T[41])
            walk((n[0] + 420, n[1] + 330), (c[0] - 330, c[1] - 90), T[36], T[44], 290)
            C.put(fr, "turkey_sulk", [c[0] - 330, c[1] - 90], 0, 0, 300, T[44] + 0.25)
            C.put(fr, "in_laugh", [c[0] + 25, c[1] - 35], 0, 0, 380, T[45] + 0.1)
    # ---------------------------------------------------------------- 6 everybody points at somebody else; where is it from?
    if T[47] + 0.4 <= t < T[58] + 0.25:
        with opacity(out(T[58] + 0.1, 0.25)):
            e, n, u, i, m = (xy(p) for p in (ENG, NED, TUR, IND, MAL))
            P = dict(en=[95, e[1] - 25], nl=[n[0] + 200, n[1] - 45], tr=[u[0] + 5, u[1] + 85], ind=[i[0] + 40, i[1] + 40], my=[m[0] - 20, m[1] + 130])
            for j, (a, b, bd) in enumerate((((P["en"][0] + 85, P["en"][1] - 60), (P["tr"][0] - 100, P["tr"][1] - 90), -40), ((P["tr"][0] + 105, P["tr"][1] - 125), (P["ind"][0] - 125, P["ind"][1] - 165), 45),
                                           ((P["ind"][0] - 115, P["ind"][1] - 65), (P["tr"][0] + 95, P["tr"][1] - 25), -45), ((P["nl"][0] + 110, P["nl"][1] - 110), (P["ind"][0] - 40, P["ind"][1] - 290), 70),
                                           ((P["my"][0] - 115, P["my"][1] - 130), (n[0] + 22, n[1] + 55), -330))):
                dashed(a, b, (t - T[49] - 0.1 * j) / 0.6, ARROW, bd, 10) if t < T[53] else None
            for j, (nm, k, fl) in enumerate((("en_idea", "en", False), ("nl_point", "nl", False), ("tr_point", "tr", False), ("in_point", "ind", True), ("my_point", "my", True))):
                C.put(fr, nm, P[k], 0, 0, 255, T[47] + 0.45 + 0.13 * j, flip=fl)
            C.put(fr, "turkey_shrug", [310, 1320], 0, 0, 400, T[53])
            if t < T[53]:
                label(540, 290, "NOT ME. THEM!", 140, Y, T[50])
            else:
                label(540, 290, "SO... WHERE FROM?", 140, Y, T[54])
    # ---------------------------------------------------------------- 7 Mexico, raised there long before; guajolote
    if T[59] <= t < T[77] + 0.2:
        with opacity(out(T[77] + 0.05, 0.25)):
            m = xy(MEX)
            if t < T[60]:
                label(540, 330, "MEXICO!", 220, Y, T[59])
            elif t < T[69]:
                label(540, 290, "RAISED HERE", 150, W, T[63])
                label(540, 440, "LONG BEFORE EUROPEANS", 70, Y, T[65])
            else:
                label(540, 290, "“GUAJOLOTE”", 160, Y, T[76])
                label(540, 420, "ITS OLD NAME", 84, W, T[73])
            C.put(fr, "turkey_happy", [m[0] + 40, m[1] + 120], 0, 0, 560, T[59] + 0.05, T[60] - 0.1)
            C.put(fr, "mx_farmer", [m[0] - 180, m[1] + 120], 0, 0, 540, T[60] + 0.15, T[69] - 0.2)
            C.put(fr, "mx_proud", [m[0] - 170, m[1] + 120], 0, 0, 540, T[69] + 0.1)
            C.put(fr, "turkey_proud", [m[0] + 210, m[1] + 120], 0, 0, 420, T[61] + 0.1)
            label(m[0] + 10, m[1] + 185, "MEXICO", 88, W, T[60])
    # ---------------------------------------------------------------- 8 Spanish ships to Europe
    if T[78] + 0.1 <= t < T[87] + 0.2:
        with opacity(ramp(T[78] + 0.1, 0.25) * out(T[87] + 0.05, 0.25)):
            label(540, 330, "1500s", 210, Y, T[79])
            pin(SPA, "SPAIN", 80, -20, 130, W, T[80])
            label(xy(MEX)[0] + 60, xy(MEX)[1] + 75, "MEXICO", 62, W)
            sail(TO_SPAIN, "es_ship", T[80], T[86] + 0.3, 290)
    # ---------------------------------------------------------------- 9 best guess: the guinea fowl came through Turkish lands
    if T[88] + 0.3 <= t < T[118] + 0.2:
        with opacity(ramp(T[88] + 0.3, 0.2) * out(T[118] + 0.05, 0.25)):
            e, a, u = xy(ENG), xy(FOWL[0]), xy(TUR)
            if t < T[93]:
                label(540, 235, "THE BEST GUESS", 130, Y, T[90])
            elif T[104] <= t < T[112]:
                label(540, 235, "GUINEA FOWL", 150, Y, T[105])
            C.put(fr, "en_puzzled", [e[0], e[1] + 45], 0, 0, 330, T[92], T[112] - 0.2)
            q = C.put(fr, "en_idea", [e[0], e[1] + 45], 0, 0, 330, T[112] + 0.1)
            label(*xy((3, 21)), "AFRICA", 110, W, T[103]) if T[103] <= t else None
            label(u[0] + 60, u[1] + 62, "TURKISH LANDS", 76, W, T[110]) if T[110] <= t else None
            k = C.ease((t - T[107]) / (T[112] - T[107] + 0.2))
            path, arc_ = C._route(cam, FOWL, True)
            if t >= T[107]:
                C.march_path(fr, cam, FOWL, (250, 244, 226), k, 11, 0, False)
            (x, y), _ = C._sample(path, arc_, min(arc_[-1] * k, arc_[-1] - 1e-6))
            hop = abs(math.sin(t * 9)) * 16 * (0 < k < 1)
            C.put(fr, "guinea_fowl", [x + 175 * k, y + 20 - hop + 25 * k], 0, 0, 330 - 60 * k, T[97])
            if q and t >= T[113]:
                C.bubble(fr, 330, q[1], "It's a turkey!", t - T[114], size=70)
            tagged(x + 175 + 70, y - 70, 92, "TURKEY", T[117])
    # ---------------------------------------------------------------- 10 the big American bird gets the same name
    if T[119] + 0.1 <= t < T[132] + 0.2:
        with opacity(ramp(T[119] + 0.1, 0.25) * out(T[132] + 0.05, 0.25)):
            C.put(fr, "guinea_fowl", [190, 1290], 0, 0, 300, T[119] + 0.1)
            C.put(fr, "en_puzzled", [455, 1290], 0, 0, 520, T[119] + 0.25, T[126] - 0.2)
            C.put(fr, "en_idea", [455, 1290], 0, 0, 520, T[126] + 0.1)
            x = 835 + 460 * (1 - C.eout((t - T[120]) / 0.7))
            if t >= T[120]:
                C.put(fr, "turkey_proud", [x, 1300], 0, 0, 500, T[120] - 0.4)
            label(540, 330, "BIG AMERICAN BIRD", 130, W, T[120]) if t < T[126] else label(540, 330, "SAME NAME!", 180, Y, T[130])
            tagged(30, 925, 60, "TURKEY", T[119] + 0.3)
            tagged(600, 715, 88, "TURKEY", T[127])
    # ---------------------------------------------------------------- 11 back across the ocean
    if T[133] <= t < T[147] + 0.2:
        with opacity(ramp(T[133], 0.25) * out(T[147] + 0.05, 0.25)):
            e, v = xy(ENG), xy(VIR)
            C.put(fr, "settler_push", [e[0] - 35, e[1] + 20], 0, 0, 310, T[133] + 0.1, T[138])
            if t >= T[134]:
                sail(TO_AMERICA, "en_ship", T[134] + 0.3, T[141] + 0.2, 270, T[141] + 0.25)
            C.put(fr, "turkey_sulk", [v[0] - 15, v[1] + 20], 0, 0, 390, T[141] + 0.35)
            label(540, 330, "TO AMERICA!", 170, Y, T[142]) if t < T[143] else label(540, 330, "STILL “TURKEY”", 160, Y, T[143])
            tagged(v[0] + 120, v[1] - 150, 120, "TURKEY", T[146])
    # ---------------------------------------------------------------- 12 Portuguese: peru
    if T[148] + 0.1 <= t < T[153] + 0.1:
        with opacity(ramp(T[148] + 0.1, 0.2) * out(T[153] - 0.05, 0.2)):
            p, r = xy(POR), xy(PER)
            C.put(fr, "pt_point", [p[0] - 40, p[1] + 60], 0, 0, 340, T[148] + 0.3)
            label(p[0] - 60, p[1] + 125, "PORTUGAL", 74, W, T[149])
            dashed((p[0] - 175, p[1] - 150), (r[0] + 60, r[1] - 60), (t - T[150]) / 0.8, ARROW, 60)
            label(540, 230, "“PERU”", 180, Y, T[152])
            C.put(fr, "turkey_shrug", [r[0] + 30, r[1] + 20], 0, 0, 330, T[152] - 0.1)
            label(r[0] + 60, r[1] + 80, "PERU", 84, W, T[152])
    # ---------------------------------------------------------------- 13 right side of the ocean, wrong country
    if T[153] + 0.15 <= t < OUTRO:
        with opacity(ramp(T[153] + 0.15, 0.2) * out(OUTRO, 0.2)):
            r, m = xy(PER), xy(MEX)
            C.put(fr, "turkey_shrug" if t < T[158] else "turkey_sulk", [r[0] + 10, r[1] + 20], 0, 0, 380, T[153])
            label(r[0] + 20, r[1] + 85, "PERU", 92, W)
            q = C.put(fr, "mx_proud", [m[0] + 5, m[1] + 45], 0, 0, 340, T[156])
            label(m[0] + 40, m[1] + 105, "MEXICO", 78, W, T[156])
            label(540, 240, "RIGHT SIDE", 180, W, T[153]) if t < T[158] else label(540, 240, "WRONG COUNTRY", 150, Y, T[158])
            if q and t >= T[159] + 0.35:
                C.bubble(fr, q[0] + 60, q[1], "Over here!", t - T[159] - 0.35, size=64)

    if not audit:
        fr = C.atmos(fr, t)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


def audio():
    s = C.Sfx(TOTAL)
    for i in (4, 11, 12, 18, 21, 29, 31, 35, 39, 41, 45, 51, 54, 60, 61, 63, 65, 69, 80, 90, 92, 97, 103, 105, 110, 112, 126, 130, 134, 146, 148, 149, 156):
        s.add("pop", T[i], 0.3)
    for j in range(5):
        s.add("pop", T[47] + 0.45 + 0.13 * j, 0.22)
    for i in (6, 27, 33, 47, 58, 77, 87, 118, 132, 147, 153):
        s.add("whoosh", T[i], 0.4)
    for i in (26, 59, 76, 117, 127, 152):
        s.add("ding", T[i], 0.4)
    for i in (46, 86, 143, 158):
        s.add("boing", T[i], 0.3)
    s.add("thud", T[120] + 0.55, 0.35)
    for a, b in ((14, 17), (31, 33), (36, 44), (107, 112)):   # little feet
        for at in np.arange(T[a], T[b], 0.35):
            s.add("tick", at, 0.3, d=0.05)
    s.add("waves", T[79], 0.4, T[87] - T[79])
    s.add("waves", T[133], 0.4, T[142] - T[133])
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"), style="none")


if __name__ == "__main__":
    C.main(S, (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame, audio, "hindi")

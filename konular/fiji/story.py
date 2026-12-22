"""Why Do People in Fiji Speak Hindi? North-up Mercator; Fiji sits across the 180 line, so its parts are shifted east."""

import math, os, sys
from collections import Counter
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw
from shapely.affinity import translate
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
import lms.core as C

S = C.Story(HERE)
counts = Counter()
T = []   # T[i] = start of the i-th narrated word
for _, _, word in S.words:
    counts[C.norm(word)] += 1
    T.append(S.WT(word, counts[C.norm(word)]))
OUTRO = max(C.sf.info(S.voice).duration, S.words[-1][1] + 0.55)
TOTAL = S.total = math.ceil((OUTRO + 1.4) * C.FPS) / C.FPS
C.CAP_Y = 1420
C.TILT = 0
V = C.V
V.LANDC = (233, 206, 152)
V.PAL = [V.LANDC]
V.GREEN = np.array(V.LANDC, np.float32)
V.DEEP[:] = (34, 98, 128)
V.SHAL[:] = (56, 134, 158)
V.FOAM[:] = (84, 158, 176)
V.INKC[:] = (32, 74, 92)
V.INKW = (3, 2)
C.LIVE.update(on=True, punches=[T[11], T[30], T[69], T[84], T[130], T[146], T[151]], mood=dict(saturation=0.9))

C.setup_map(20, 260, 70, -66, exclude=[(-400, 400, -84, -60)])
geo = V.countries(["Fiji", "India", "Pakistan", "Bangladesh"])
FJ = unary_union([translate(g, 360) if g.bounds[0] < 0 else g for g in geo["Fiji"].geoms])
IND = geo["India"]
RAJ = unary_union([IND.buffer(0.02), geo["Pakistan"].buffer(0.02), geo["Bangladesh"].buffer(0.02)])   # British-ruled India, 1870s (outline simplified)
GREEN, CORAL, SAFFRON, PINK = (118, 182, 72), (232, 104, 78), (240, 160, 62), (222, 96, 110)
Y, W, I = C.YEL, C.CREAM, C.INK
SUVA, CALC, DELHI = (178.3, -17.8), (88.36, 22.57), (79, 22)

hook = (178.35, -18.2, 5.4)
world = (128, 0, 150)
voy = (128, -8, 150)
cane = (177.98, -17.80, 1.0)
vill = (178.02, -17.80, 1.12)
bay = (86.5, 18.5, 22)
india = (82.9, 21.7, 13)
VIEWS = [
    (0, hook), (T[10] - 0.15, hook), (T[12] + 0.25, world), (T[36] - 0.1, world), (T[38] + 0.1, cane), (T[42] - 0.15, cane), (T[43] + 0.35, vill),
    (T[55] - 0.1, vill), (T[57] + 0.1, bay), (T[63] - 0.05, bay), (T[65] + 0.25, voy), (T[78] - 0.2, voy), (T[79] + 0.4, cane),
    (T[97] - 0.2, cane), (T[98] + 0.5, world), (T[106] - 0.1, world), (T[107] + 0.45, hook), (T[110] - 0.15, hook), (T[112] + 0.2, india),
    (T[121] - 0.2, india), (T[123] + 0.15, cane), (T[155] - 0.1, cane), (T[156] + 0.4, hook), (TOTAL, hook),
]
C.KEYS = []
for (t0, a), (t1, b) in zip(VIEWS, VIEWS[1:]):
    for u in np.linspace(0, 1, 60 if a != b else 1, endpoint=False):
        z = C.ease(u)
        span = a[2] * (b[2] / a[2]) ** z
        k = (span - a[2]) / (b[2] - a[2]) if abs(a[2] / b[2] - 1) > 0.05 else z
        C.KEYS.append((t0 + u * (t1 - t0), *(x + (y - x) * k for x, y in zip(a[:2], b[:2])), span, "lin"))
C.KEYS.append((TOTAL + 9, *hook, "lin"))


def at(view, x, y):
    """lon/lat of a screen point in a resting view"""
    p = 1080 / view[2]
    my = float(V.merc(view[1])) - (y - 960) / p
    return view[0] + (x - 540) / p, float(V.imerc(my))


# sailing ships: down the Bay of Bengal, east on the southern westerlies, up past Tasmania (schematic)
VOYAGE = [(88.6, 20.8), (88, 8), (84, -8), (86, -26), (98, -42), (120, -51), (143, -54), (158, -48), (168, -36), (175.5, -24), (177.6, -18.6)]
START = 0.13   # the ship first appears in open water, south of the Bengal coast
HOME = [(177.5, -16), (165, -4), (146, 6), (125, 13), (108, 16), (95, 18), (88.8, 20)]
CANES = [(150, 890, 290, 38), (930, 880, 290, 38.25), (340, 800, 260, 38.5), (740, 790, 260, 38.75), (540, 830, 275, 39), (80, 1110, 330, 39.3), (1000, 1110, 330, 39.6)]


def tw(i):
    """time at a fractional word index"""
    j = int(i)
    return T[j] + (T[j + 1] - T[j]) * (i - j)


def frame(t, audit=False):
    if audit:
        C.REG.clear()
        fr = Image.new("RGBA", (1080, 1920))
        cam = C.camera(t)
        C.NOW.update(t=t, cam=cam)
    else:
        fr = C.base(t)
        cam = C.NOW["cam"]
    span = C.W / (cam.s * C.MAP["K"])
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
        opts = dict(font=C.nunito(int(size * k)), anchor="mm", stroke_width=max(5, size // 12))
        d.text((x, y), s, c, stroke_fill=I, **opts)
        C.reg("bigtext", d.textbbox((x, y), s, **opts), s)

    def along(path, u):
        pts, arc = C._route(cam, path)
        p, _ = C._sample(pts, arc, arc[-1] * C.cl(u))
        return tuple(p)

    def ship(p, h, flip=False):
        x, y = p
        img = C.spr("ship")
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        img = img.rotate(2.5 * math.sin(t * 2.6), Image.BICUBIC, expand=True)
        C.sprite_at(fr, img, x, y + h * 0.12 + 4 * math.sin(t * 3.1), h, False, label="ship")

    def pin(p, s, size, dy, c=W, dx=0):
        x, y = xy(p)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), Y, I, 5)
        label(x + dx, y + dy, s, size, c)

    def paper(x, y, h, t0, t1, tilt=-4, five=False):
        """the contract"""
        k = C.eback((t - t0) / 0.35) * C.ease((t1 - t) / 0.25)
        if k < 0.05:
            return
        w = int(h * 0.8)
        q = Image.new("RGBA", (w, h))
        dq = ImageDraw.Draw(q)
        dq.rounded_rectangle((6, 6, w - 6, h - 6), 14, (250, 238, 206), I, 8)
        dq.text((w / 2, h * 0.17), "AGREEMENT", I, font=C.nunito(int(w * 0.135)), anchor="mm")
        dq.line((w * 0.12, h * 0.26, w * 0.88, h * 0.26), (150, 110, 78), 6)
        for j, e in enumerate((0.88, 0.8, 0.86)):
            dq.line((w * 0.12, h * (0.34 + 0.07 * j), w * e, h * (0.34 + 0.07 * j)), (196, 170, 130), 8)
        if five:
            z = C.eback((t - T[85]) / 0.3)
            if z > 0.05:
                dq.text((w / 2, h * 0.65), "5 YEARS", (196, 60, 44), font=C.nunito(int(w * 0.19 * z)), anchor="mm")
        else:
            dq.text((w / 2, h * 0.65), "5 YEARS", (196, 60, 44), font=C.nunito(int(w * 0.19)), anchor="mm")
        dq.line((w * 0.14, h * 0.86, w * 0.5, h * 0.86), I, 5)
        dq.ellipse((w * 0.7, h * 0.78, w * 0.86, h * 0.78 + w * 0.16), (186, 52, 44), I, 5)
        q = q.resize((max(2, int(w * k)), max(2, int(h * k))), Image.LANCZOS).rotate(tilt + 1.2 * math.sin(t * 2), Image.BICUBIC, expand=True)
        C.paste(fr, q, x - q.width / 2, y - q.height / 2)
        C.reg("paper", (x - w * k / 2, y - h * k / 2, x + w * k / 2, y + h * k / 2), "paper")

    def years(n, y, t0, t1, size):
        """a row of n year tiles that fill between t0 and t1"""
        gap = 14
        x0 = 540 - (n * size + (n - 1) * gap) / 2
        for j in range(n):
            x = x0 + j * (size + gap)
            on = t >= t0 + (t1 - t0) * j / max(1, n - 1)
            d.rounded_rectangle((x, y, x + size, y + size), 14, Y if on else (250, 238, 206), I, 6)
            d.text((x + size / 2, y + size / 2), str(j + 1), I if on else (170, 150, 128), font=C.nunito(int(size * 0.56)), anchor="mm")
        C.reg("years", (x0, y, x0 + n * (size + gap) - gap, y + size), "years")

    def canes(t0, t1):
        for x, y, h, w in sorted(CANES, key=lambda c: c[1]):
            C.put(fr, "cane", at(cane, x, y), 0, 0, h, t0 if t0 is not None else tw(w), t1)

    # ---------------------------------------------------------------- ground
    if not audit:
        british = ramp(T[31] - 0.1, 0.4) * out(T[36], 0.4)
        raj = ramp(T[31] - 0.1, 0.4) * out(T[36] + 0.65, 0.35)
        C.fill(fr, cam, FJ, GREEN, 0.84)
        if span > 8:
            C.fill(fr, cam, IND if t < T[31] else RAJ, SAFFRON, 0.8 * (1 - raj) if t >= T[10] - 0.2 else 0)
            if raj > 0:
                C.fill(fr, cam, RAJ, PINK, 0.85 * raj)   # India keeps its colour until it has left the screen
            if british > 0:
                C.fill(fr, cam, FJ, PINK, 0.85 * british)
        d = ImageDraw.Draw(fr)

    if span > 100:
        x, y = xy(SUVA)
        q = 24 + 5 * math.sin(t * 7)
        d.ellipse((x - q, y - q, x + q, y + q), None, Y, 8)

    # ---------------------------------------------------------------- 0 hook: Hindi in the Pacific
    if t < T[10]:
        with opacity(out(T[10])):
            if t < T[7]:
                label(540, 275, "HINDI", 210, Y)
                label(540, 455, "IN THE PACIFIC?", 122)
                label(760, 740, "FIJI", 84)
            else:
                label(540, 330, "FIJI", 250, Y, T[7] - 0.05)
            hop = 15 * abs(math.sin(5 * t)) * (t < T[3])
            C.sprite_at(fr, C.spr("now_woman"), 250, 1350, 540, label="now_woman")
            C.sprite_at(fr, C.spr("now_boy"), 640, 1350 - hop, 430, label="now_boy")
            C.bubble(fr, 250, 812, "नमस्ते!", 1, size=92, font=C.devanagari)
            C.flag(fr, 780, 1350, "fj", 2.0)
    # ---------------------------------------------------------------- 1 India is all the way over there
    if during(10, 24, 0.5, 0.1):
        with opacity(ramp(T[10] + 0.5, 0.2) * out(T[24] + 0.1)):
            f, i = xy(SUVA), xy(DELHI)
            label(f[0] - 10, f[1] + 85, "FIJI", 74, W)
            if t >= T[11]:
                label(i[0] + 5, i[1] - 205, "INDIA", 92, Y, T[11])
                C.flag(fr, i[0] - 25, i[1] + 20, "in", 1.5)
            u = C.ease((t - T[12]) / (T[17] - T[12]))
            if t >= T[12]:
                arc = [(f[0] + (i[0] - f[0]) * v, f[1] + (i[1] - f[1]) * v - 70 * math.sin(math.pi * v)) for v in np.linspace(0, max(0.02, u), 70)]
                for j in range(0, len(arc) - 1, 4):
                    d.line(arc[j:j + 3], W, 10, joint="curve")
            if t >= T[17]:
                n = 10000 * C.eout((t - T[17]) / (T[20] - T[17]))
                label(540, 330, f"{int(round(n, -2)):,} KM" + ("+" if n > 9990 else ""), 150, Y)
    # ---------------------------------------------------------------- 2 what carried it? sugar
    if during(24, 31, 0, 0):
        with opacity(ramp(T[24], 0.2) * out(T[31], 0.25)):
            f, i = xy(SUVA), xy(CALC)
            if t < T[30]:
                u = C.ease((t - T[25]) / (T[29] - T[25] + 0.2))
                x, y = i[0] + (f[0] - i[0]) * u, i[1] + (f[1] - i[1]) * u + 60 * math.sin(math.pi * u)
                label(300, 1200, "?", 230, Y, T[24])
                f = C.devanagari(int(100 * C.eback((t - T[24]) / 0.3)) + 1)
                d.text((x, y), "हिन्दी", W, font=f, anchor="mm", stroke_width=9, stroke_fill=I)
            else:
                label(540, 330, "SUGAR", 230, Y, T[30])
                C.put(fr, "sugar", [540, 1230], 0, 0, 560, T[30] - 0.05, T[31] - 0.1)
    # ---------------------------------------------------------------- 3 Britain ruled both; plantations
    if during(31, 37):
        with opacity(ramp(T[31], 0.2) * out(T[36] + 0.2)):
            f, i = xy(SUVA), xy(DELHI)
            C.flag(fr, i[0] - 25, i[1] + 15, "uk", 1.9 * C.eback((t - T[32]) / 0.3))
            C.flag(fr, f[0], f[1], "uk", 1.9 * C.eback((t - T[33]) / 0.3))
            label(i[0] + 10, i[1] + 130, "INDIA", 72)
            label(f[0] - 10, f[1] + 85, "FIJI", 74)
            label(540, 330, "BRITISH RULE", 126, Y, T[32])
    if during(36, 43, 0.5, 0.2):
        canes(None, T[42] - 0.1)
        p = C.put(fr, "merchant", at(cane, 540, 1345), 0, 0, 500, T[37], T[42] - 0.1)
        if p and T[38] <= t < T[42] - 0.1:
            C.bubble(fr, p[0], p[1] + 5, "More sugar!", t - T[38], size=66)
    # ---------------------------------------------------------------- 4 the governor: Fijians stay in their villages
    if during(42, 56, 0.1, 0.1):
        end = T[55] - 0.05
        for x, y, h, w in ((640, 690, 205, 43.6), (820, 720, 215, 43.9), (960, 830, 240, 44.3)):
            C.put(fr, "bure", at(vill, x, y), 0, 0, h, tw(w), end)
        C.put(fr, "governor", at(vill, 260, 1350), 0, 0, 540, T[42] + 0.15, end)
        C.put(fr, "fijian", at(vill, 770, 1350), 0, 0, 470, T[47] - 0.05, end)
        if during(48, 55, 0, -0.1):
            with opacity(out(T[55] - 0.1, 0.25)):
                C.bubble(fr, 260, 812, "Stay in your villages.", t - T[48], size=48)
    # ---------------------------------------------------------------- 5 workers from India
    if during(56, 65, 0.3, 0.3):
        end = T[63] - 0.05
        with opacity(ramp(T[56] + 0.4, 0.25) * out(T[63] + 0.15)):
            label(330, 420, "INDIA", 150, Y)
            pin(CALC, "CALCUTTA", 62, -62)
        C.put(fr, "w_paper", at(bay, 190, 1340), 0, 0, 480, T[58] - 0.1, end)
        C.put(fr, "w_bundle", at(bay, 440, 1340), 0, 0, 460, T[59] - 0.05, end)
        if t >= T[61]:
            with opacity(ramp(T[61], 0.25)):
                h = 420 - 260 * C.ease((t - T[63]) / (T[65] - T[63]))
                a, b = at(bay, 800, 1130), C._sample(*C._route(cam, VOYAGE), C._route(cam, VOYAGE)[1][-1] * START)[0]
                z = C.ease((t - T[63]) / (T[65] - T[63]))
                if t < T[65] + 0.27:
                    ship(xy((a[0] + (b[0] - a[0]) * z, a[1] + (b[1] - a[1]) * z)), h)
    # ---------------------------------------------------------------- 6 1879: more than two months at sea
    if during(65, 79, 0.25, 0):
        with opacity(out(T[78] + 0.05)):
            u = START + (1 - START) * C.cl((t - T[66]) / (T[77] - T[66]))
            if not audit:
                C.march_path(fr, cam, VOYAGE, W, max(0.02, u), 7, dash_phase=-t * 40, arrow=False)
            i, f = xy(CALC), xy(SUVA)
            ship(xy(along(VOYAGE, u)), 160)
            d.ellipse((i[0] - 11, i[1] - 11, i[0] + 11, i[1] + 11), Y, I, 5)
            label(i[0] + 150, i[1] - 55, "CALCUTTA", 54)
            label(f[0] - 15, f[1] - 75 - 130 * C.ease((u - 0.72) / 0.12), "FIJI", 66)
            label(540, 300, f"DAY {1 + int(round(71 * (u - START) / (1 - START)))}", 190, Y)   # the count follows the ship
            if t >= T[69] - 0.1:
                label(540, 460, "1879", 120, W, T[69] - 0.1)
    # ---------------------------------------------------------------- 7 the agreement
    if during(79, 98, 0, 0.1):
        end = T[97] - 0.35
        canes(T[79] + 0.3, end)
        paper(730, 860, 560, T[83] - 0.05, T[89] - 0.1, 5, five=True)
        C.put(fr, "w_paper", at(cane, 270, 1350), 0, 0, 520, T[79] + 0.4, T[89] - 0.15)
        # -------------------------------------------------------- 8 long days, brutal work
        if t >= T[88]:
            u = C.cl((t - T[89]) / (T[96] + 0.4 - T[89]))
            with opacity(ramp(T[89], 0.3) * out(end + 0.1)):
                x, y = 110 + 860 * u, 420 - 150 * math.sin(math.pi * u)
                for j in range(12):
                    a = j * math.pi / 6 + t * 0.5
                    d.line((x + 84 * math.cos(a), y + 84 * math.sin(a), x + 122 * math.cos(a), y + 122 * math.sin(a)), I, 20)
                    d.line((x + 86 * math.cos(a), y + 86 * math.sin(a), x + 119 * math.cos(a), y + 119 * math.sin(a)), (255, 178, 60), 11)
                d.ellipse((x - 72, y - 72, x + 72, y + 72), (255, 204, 74), I, 7)
            walk = 60 * C.cl((t - T[89]) / 4)
            C.put(fr, "w_cane", at(cane, 300, 1345), walk, 0, 540, T[89], end)
            C.put(fr, "w_tired", at(cane, 790, 1345), 0, 0, 400, T[93], end)
    # ---------------------------------------------------------------- 9 a free trip home? after ten years
    if during(98, 107, 0.4, 0):
        with opacity(ramp(T[98] + 0.4, 0.2) * out(T[106] + 0.15)):
            i, f = xy(CALC), xy(SUVA)
            label(i[0] - 25, i[1] - 95, "INDIA", 72)
            label(f[0] + 55, f[1] - 70, "FIJI", 74)
            if not audit:
                C.march_path(fr, cam, HOME, W, ramp(T[99], 0.9), 7, dash_phase=-t * 40, arrow=False)
            if t < T[102]:
                label(540, 330, "FREE TRIP HOME?", 104, W, T[99])
            else:
                label(540, 280, "ONLY AFTER 10 YEARS", 76, Y, T[102])
                years(10, 370, T[102] + 0.1, T[105], 76)
            C.sprite_at(fr, C.spr("w_bundle"), f[0] + 95, f[1] + 230, 230 * C.eback((t - T[100]) / 0.35), label="w_bundle")
    if during(106, 111, 0.4, 0.4):
        end = T[110] - 0.15
        for n, x, h, w in (("w_paper", 190, 450, 107), ("w_bundle", 440, 440, 107.4), ("w_cane", 730, 460, 108)):
            C.put(fr, n, at(hook, x, 1350), 0, 0, h, max(tw(w) - 0.15, T[107] + 0.35), end - 0.2)
        with opacity(ramp(T[107] + 0.35, 0.25) * out(end + 0.05)):
            u = C.ease((t - T[107]) / (T[110] + 0.3 - T[107]))
            ship(xy(at(hook, 430 - 330 * u, 560 - 40 * u)), 300 - 60 * u, flip=True)
    # ---------------------------------------------------------------- 10 many places, many ways of speaking
    if during(111, 123, 0.3, 0):
        end = T[121] - 0.2
        with opacity(ramp(T[111] + 0.4, 0.2) * out(end + 0.1)):
            for (p, s, c, (dx, dy)), w in zip(TONGUES, (113, 114, 115, 116)):
                x, y = xy(p)
                if t >= T[w]:
                    d.line((x, y, x + dx, y + dy), I, 9)
                    d.ellipse((x - 17, y - 17, x + 17, y + 17), c, I, 6)
                    C.tag(fr, x + dx, y + dy, s, c, t - T[w], size=56)
        C.put(fr, "talk_m", at(india, 170, 1345), 0, 0, 440, T[117] - 0.1, end - 0.2)
        C.put(fr, "talk_w", at(india, 470, 1345), 0, 0, 430, T[118], end - 0.2)
    # ---------------------------------------------------------------- 11 mixed into Fiji Hindi
    if during(122, 133, 0.3, 0.1):
        end = T[132] - 0.1
        canes(T[122] + 0.35, T[154] + 0.2)
        for j, ((_, s, c, _), (x0, y0)) in enumerate(zip(TONGUES, ((250, 420), (830, 420), (250, 640), (830, 640)))):
            if t < T[130] - 0.05:
                u = C.ease((t - T[126]) / (T[130] - 0.02 - T[126]))
                ang = 5.5 * u
                x, y = (x0 - 540) * (1 - u), (y0 - 530) * (1 - u)
                x, y = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)
                C.tag(fr, 540 + x, 530 + y, s, c, t - T[123] - 0.1 * j, size=int(56 - 14 * u))
        if t >= T[130] - 0.05:
            with opacity(out(end + 0.15)):
                C.bubble(fr, 540, 690, "FIJI HINDI", t - T[130] + 0.05, burst=True, size=112)
    if during(122, 133, 0.3, 0.1):
        C.put(fr, "talk_m", at(cane, 250, 1350), 0, 0, 500, T[124], T[132] - 0.1)
        C.put(fr, "talk_w", at(cane, 820, 1350), 0, 0, 480, T[124] + 0.15, T[132] - 0.1)
    # ---------------------------------------------------------------- 12 agreement -> girmit
    if during(132, 151, 0.05, 0):
        paper(540, 960, 600, T[133], T[138], -4)
        if t >= T[137] + 0.1:
            with opacity(ramp(T[137] + 0.1, 0.25) * out(T[151] - 0.05, 0.25)):
                f = C.nunito(150)
                src, dst = "AGREEMENT", "GIRMIT"
                xs = lambda s, z: [540 - C.nunito(z).getlength(s) / 2 + C.nunito(z).getlength(s[:k]) + C.nunito(z).getlength(s[k]) / 2 for k in range(len(s))]
                a, b = xs(src, 150), xs(dst, 250)
                keep = {1: 0, 2: 2, 5: 3, 8: 5}
                gone, move = C.ease((t - T[139]) / 0.7), C.ease((t - T[142]) / (T[145] - T[142]))
                for k, ch in enumerate(src):
                    if k in keep:
                        z = int(150 + 100 * move)
                        d.text((a[k] + (b[keep[k]] - a[k]) * move, 620), ch, Y if t >= T[139] else W, font=C.nunito(z), anchor="mm", stroke_width=14, stroke_fill=I)
                    elif gone < 1:
                        z = max(2, int(150 * (1 - gone)))
                        d.text((a[k], 620 + 160 * gone), ch, W, font=C.nunito(z), anchor="mm", stroke_width=max(2, int(13 * (1 - gone))), stroke_fill=I)
                z = C.eback((t - T[146] + 0.12) / 0.3)
                if z > 0.05:
                    for k in (1, 4):
                        d.text((b[k], 620), "I", Y, font=C.nunito(int(250 * z)), anchor="mm", stroke_width=14, stroke_fill=I)
                C.reg("bigtext", (110, 500, 970, 740), "word")
    if during(136, 156, 0, 0.3):
        C.put(fr, "talk_m", at(cane, 215, 1350), 0, 0, 500, T[137], T[155] - 0.05)
        C.put(fr, "talk_w", at(cane, 850, 1350), 0, 0, 480, T[137] + 0.25, T[155] - 0.05)
    # ---------------------------------------------------------------- 13 the girmitiyas
    if during(147, 156, 0, 0.3):
        end = T[155] - 0.05
        C.put(fr, "w_cane", at(cane, 545, 1350), 0, 0, 500, T[147] + 0.1, end)
        with opacity(out(end + 0.2)):
            label(540, 330, "GIRMITIYAS", 158, Y, T[151])
            label(540, 480, "THE AGREEMENT PEOPLE", 76, W, T[153])
    # ---------------------------------------------------------------- 14 still spoken today
    if T[155] + 0.3 <= t < OUTRO:
        paper(540, 760 - 260 * C.ease((t - T[157]) / 1.2), 480, T[155] + 0.35, T[159] + 0.35, -4 + 14 * C.ease((t - T[157]) / 1.2))
        with opacity(out(OUTRO, 0.25)):
            C.put(fr, "now_grandpa", at(hook, 165, 1350), 0, 0, 480, T[160] - 0.1)
            C.put(fr, "now_woman", at(hook, 415, 1350), 0, 0, 520, T[161] - 0.05)
            C.put(fr, "now_boy", at(hook, 665, 1350), 0, 0, 430, T[163] - 0.1)
            if t >= T[163]:
                C.flag(fr, 790, 1350, "fj", 2.0 * C.eback((t - T[163]) / 0.35))
            if t >= T[164]:
                C.bubble(fr, 415, 830, "नमस्ते!", t - T[164], size=92, font=C.devanagari)
            label(540, 275, "HINDI", 210, Y, T[163])
            label(540, 455, "IN THE PACIFIC!", 122, W, T[164])

    if not audit:
        fr = C.atmos(fr, t)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


# the North Indian varieties behind Fiji Hindi: place, name, colour, label offset in the India close-up
TONGUES = [((80.9, 26.8), "AWADHI", (196, 78, 60), (-90, -100)), ((84.3, 25.8), "BHOJPURI", (52, 118, 160), (40, 105)),
           ((86.2, 26.3), "MAITHILI", (120, 84, 150), (40, -105)), ((81.4, 24.4), "BAGHELI", (58, 128, 84), (-70, 100))]


def audio():
    s = C.Sfx(TOTAL)
    for i in (9, 11, 24, 32, 33, 38, 39, 44, 47, 48, 58, 59, 69, 79, 85, 93, 99, 102, 113, 114, 115, 116, 123, 133, 147, 148, 149, 150, 151, 153, 160, 161, 163, 164):
        s.add("pop", T[i], 0.3)
    s.add("ding", T[30], 0.35)
    s.add("waves", T[61], 0.5, T[78] - T[61])
    s.add("whoosh", T[126], 0.5)
    s.add("ding", T[130], 0.35)
    s.add("ding", T[146], 0.4)
    s.add("whoosh", T[157], 0.35)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"), style="none")


if __name__ == "__main__":
    C.main(S, (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame, audio, "fiji")

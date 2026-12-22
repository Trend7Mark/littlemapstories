"""Why Was There a Filipino Village in Louisiana? North-up Mercator; Census coast patch for the Louisiana close-ups."""

import json, math, os, sys
from collections import Counter
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape, Point, box, LineString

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
C.LIVE.update(on=True, punches=[T[25], T[58], T[95], T[173], T[184], T[214]], mood=dict(saturation=0.9))
C.FLAGS["ph"] = dict(stripes=[(0, 56, 168), (206, 17, 38)], tri=(255, 255, 255), sun=(252, 209, 22))


def load(name):
    with open(os.path.join(HERE, "veri", name)) as f:
        return shape(json.load(f)).buffer(0)


patch = load("kiyi.geojson")
LA = load("louisiana.geojson")
# New Orleans -> Lake Pontchartrain -> the Rigolets strait -> Lake Borgne -> Saint Malo
SAIL = [(-90.07, 30.04), (-89.97, 30.14), (-89.88, 30.175), (-89.80, 30.18), (-89.72, 30.165), (-89.62, 30.13), (-89.56, 30.07), (-89.565, 30.002)]
RIGOLETS = LineString(SAIL[3:6]).buffer(0.008)   # a real strait, about 1 km wide; the state outline counts it as land
patch, LA = patch.difference(RIGOLETS), LA.difference(RIGOLETS)
C.setup_map(-125, 160, 84, -72, exclude=[(-400, 400, -84, -60)], patches=[(-92.6, -87.4, 28.4, 31.4, patch, "United States of America")])
geo = V.countries(["Philippines", "Spain"])
PH, ES = geo["Philippines"], geo["Spain"].intersection(box(-10, 35.5, 5, 44))
GREEN, CORAL, GOLD = (128, 178, 92), (232, 104, 78), (240, 176, 52)
Y, W, I = C.YEL, C.CREAM, C.INK

MALO, NOLA, MANV = (-89.597, 29.878), (-90.07, 29.96), (-89.976, 29.428)
hook = (-90.3, 30.35, 5.2)
delta = (-89.82, 29.93, 1.15)
malo = (-89.6, 29.875, 0.34)
world = (24, 12, 262)
phil = (122, 12, 24)
lost = (-89.74, 29.66, 0.34)
gulf = (-89.9, 29.4, 1.9)
manv = (-89.976, 29.43, 0.34)
both = (-89.80, 29.62, 1.15)
VIEWS = [
    (0, hook), (T[5] - 0.25, hook), (T[7] - 0.1, delta), (T[17] - 0.1, delta), (T[20] + 0.35, malo),
    (T[38] + 0.15, malo), (T[41], lost), (T[46], lost), (T[50], malo), (T[59], malo), (T[62] + 0.1, world), (T[63] - 0.1, world), (T[65] + 0.25, phil),
    (T[71] + 0.45, phil), (T[74] - 0.1, world), (T[88] + 0.2, world), (T[91] + 0.1, gulf),
    (T[100] + 0.35, gulf), (T[101] + 0.1, delta), (T[111] + 0.35, delta), (T[114], world),
    (T[119] + 0.3, world), (T[122] + 0.6, malo), (T[134] + 0.2, malo), (T[138], both), (T[139] + 0.35, both), (T[142], manv),
    (T[175] + 0.35, manv), (T[177] + 0.1, both), (T[192] + 0.7, both), (T[197], hook), (TOTAL, hook),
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


# Manila -> Sunda Strait -> Cape of Good Hope -> Atlantic -> Gulf of Mexico
OCEAN = [(119.5, 13.5), (110, 4), (104, -8), (80, -20), (50, -32), (20, -39), (0, -25), (-25, 0), (-55, 17), (-74, 23), (-83, 24.5), (-89, 28.3)]
HOUSES = [  # name, screen spot in the malo view, height, flip, word that pops it
    ("house_big", 530, 1010, 430, False, 21), ("house_big", 185, 985, 325, True, 22), ("house_porch", 860, 965, 270, False, 23),
    ("house_porch", 300, 640, 215, True, 24), ("house_big", 745, 640, 250, False, 25)]
rng = np.random.default_rng(4)


def tufts(center, n, dx, dy):
    out = []
    while len(out) < n:
        p = (center[0] + rng.uniform(-dx, dx), center[1] + rng.uniform(-dy, dy))
        if LA.contains(Point(p).buffer(0.002)):
            out.append((*p, rng.uniform(0.75, 1.3), rng.uniform(0, 6)))
    return sorted(out, key=lambda p: -p[1])


def land_with_lakes(fr, cam, col, a):
    """Louisiana's fill with its lakes left open (C.fill draws outer rings only)"""
    m = Image.new("L", (C.W, C.H), 0)
    dm = ImageDraw.Draw(m)
    G = C._simpl(id(LA), 2 ** math.floor(math.log2(max(1e-4, 0.8 / (cam.s * C.MAP["K"])))))
    G = G.intersection(C.view_box(cam))
    for g in getattr(G, "geoms", [G]):
        if g.geom_type == "Polygon":
            q = C.clip_ring(cam, np.array(g.exterior.coords))
            if len(q) > 2:
                dm.polygon(q, fill=int(255 * a))
            for hole in g.interiors:
                q = C.clip_ring(cam, np.array(hole.coords))
                if len(q) > 2:
                    dm.polygon(q, fill=0)
    fr.paste(Image.new("RGBA", fr.size, col + (255,)), (0, 0), m)


C._GEOMS[id(LA)] = LA
REEDS = tufts(MALO, 90, 0.22, 0.32) + tufts(MANV, 60, 0.22, 0.32) + tufts(lost[:2], 60, 0.2, 0.3)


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

    def place(p, s, size=52, dx=0, dy=-52, c=W):
        x, y = xy(p)
        d.ellipse((x - 15, y - 15, x + 15, y + 15), Y, I, 5)
        label(x + dx, y + dy, s, size, c)

    def along(path, u):
        route = C._route(cam, path)
        pts, arc = route
        p, _ = C._sample(pts, arc, arc[-1] * C.cl(u))
        return tuple(p)

    def boat(name, p, h, flip=False):
        x, y = xy(p)
        img = C.spr(name)
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        img = img.rotate(2.5 * math.sin(t * 2.6), Image.BICUBIC, expand=True)
        C.sprite_at(fr, img, x, y + h * 0.12 + 4 * math.sin(t * 3.1), h, False, label=name)
        return x, y

    def wave_line(path, prog, col=Y, w=8):
        if not audit:
            C.march_path(fr, cam, path, col, prog, w, dash_phase=-t * 60, arrow=False)

    # ---------------------------------------------------------------- ground
    if not audit:
        glow = max((math.sin(math.pi * C.cl((t - T[i]) / 0.7)) for i in (3, 206)), default=0)
        land_with_lakes(fr, cam, tuple(int(a + (b - a) * 0.55 * glow) for a, b in zip((118, 182, 72), (214, 226, 96))), 0.84)
        if span > 8:
            C.fill(fr, cam, PH, CORAL, 0.8)
            if during(74, 89):
                C.fill(fr, cam, ES, GOLD, 0.8)
                if t >= T[75]:
                    C.fill(fr, cam, PH, GOLD, 0.85 * ramp(T[75], 0.4))
        if span < 1.1:
            a = C.ease((1.1 - span) / 0.7)
            lay = Image.new("RGBA", fr.size)
            dl = ImageDraw.Draw(lay)
            for lon, lat, s, ph in REEDS:
                x, y = xy((lon, lat))
                if -40 < x < 1120 and -40 < y < 1960:
                    s *= 0.34 / span * 34
                    sway = 0.12 * math.sin(t * 1.7 + ph)
                    for k in (-0.55, -0.2, 0.15, 0.5):
                        tip = (x + (k + sway) * s, y - s * (1.25 - abs(k) * 0.7))
                        dl.line((x + k * s * 0.35, y, *tip), (58, 98, 48, int(230 * a)), max(2, int(s * 0.13)))
            fr.alpha_composite(lay)
        d = ImageDraw.Draw(fr)

    # ---------------------------------------------------------------- 0 hook: Filipinos in Louisiana
    if t < T[5] + 0.1:
        with opacity(C.ease((T[5] + 0.1 - t) / 0.3)):
            label(540, 285, "FILIPINOS", 158, Y)
            label(540, 445, "IN LOUISIANA?", 124)
            x, y = xy(MALO)
            hop = 16 * abs(math.sin(5 * t)) * (t < T[2])
            C.sprite_at(fr, C.spr("house_big"), x + 75, y + 95, 430, label="house_big")
            C.sprite_at(fr, C.spr("fis_wave" if t < T[3] else "fis_proud"), x - 235, y + 175 - hop, 440, label="fis")
            C.flag(fr, x - 480, y + 150, "ph", 2.0)
    # ---------------------------------------------------------------- 1 the reporter sails out
    if during(5, 14):
        C.bigtext(fr, "1883", t - T[6], T[14] - T[6], 330, 210, Y)
    if during(7, 20, 0, 0.1):
        with opacity(ramp(T[7], 0.25) * C.ease((T[20] + 0.1 - t) / 0.3)):
            if t < T[17] + 0.1:
                place(NOLA, "NEW ORLEANS", 54, 30, 62)
            u = C.ease((t - T[9]) / (T[18] - T[9]))
            wave_line(SAIL, max(0.02, u), W)
            boat("rep_boat", along(SAIL, u), 270)
    # ---------------------------------------------------------------- 2 the village on stilts
    if during(17, 60, 0.3, 0.3):
        big = C.cl((t - T[26]) / 0.3) * C.cl((T[34] - t) / 0.3)
        gone = T[45] - 0.25 if t < T[55] else T[59]
        back = T[55] - 0.1 if t >= T[45] else None
        for i, (n, x, y, h, fl, w) in enumerate(HOUSES):
            if i == 0:
                h *= 1 + 0.13 * big
            C.put(fr, n, at(malo, x, y), 0, 0, h, back if back else T[w] - 0.05, gone, flip=fl)
    if during(21, 27, 0.2, 0.2):
        C.put(fr, "rep_wow", at(malo, 250, 1330), 0, 0, 300, T[21] + 0.3, T[26])
        C.put(fr, "fis_wave", at(malo, 800, 1330), 0, 0, 310, T[25], T[26])
    if during(33, 36):
        C.put(fr, "crane", at(malo, 800, 1345), 0, 0, 370, T[33], T[35] - 0.1)
    if during(35, 46):
        with opacity(C.ease((T[39] + 0.3 - t) / 0.3)):
            for i, s, x, y in ((35, "NO POLICE", 540, 205), (37, "NO MAIL", 540, 325)):
                if T[i] <= t < T[39] + 0.3:
                    label(x, y, s, 106, Y if i == 35 else W, T[i])
        p = C.put(fr, "tax_lost", at(lost, 420, 1130), 90 * C.ease((t - T[41]) / 1.2), 0, 430, T[40] - 0.2, T[45] - 0.1)
        if p:
            C.bubble(fr, p[0] + 40, p[1] + 5, "Hello…?", t - T[42], size=66)
    # window with a screen, mosquitoes outside
    if during(45, 55, -0.05, 0.1):
        k = C.eback((t - T[45]) / 0.35) * C.ease((T[55] + 0.1 - t) / 0.25)
        if k > 0.05:
            q = Image.new("RGBA", (760, 760))
            dq = ImageDraw.Draw(q)
            dq.rounded_rectangle((20, 20, 740, 740), 30, (116, 78, 48), I, 9)
            dq.rectangle((90, 90, 670, 670), (72, 58, 66), I, 7)
            head = C.spr("fis_proud").resize((560, int(560 * 552 / 341)), Image.LANCZOS)
            hx, hy = 100, 170 + int(6 * math.sin(t * 3))
            q.alpha_composite(head.crop((0, 0, 560, 667 - hy)), (hx, hy))
            m = C.cl((t - T[49] + 0.1) / 0.45)
            if m > 0:
                net = Image.new("RGBA", q.size)
                dn = ImageDraw.Draw(net)
                end = 94 + int(574 * m)
                for v in range(94, 668, 24):
                    dn.line((v, 94, v, end), (236, 240, 236, 205), 4)
                    if v < end:
                        dn.line((94, v, 668, v), (236, 240, 236, 205), 4)
                q.alpha_composite(net)
            q = q.resize((max(2, int(760 * k)),) * 2, Image.LANCZOS)
            C.paste(fr, q, 510 - q.width / 2, 800 - q.height / 2)
            C.reg("window", (510 - 380 * k, 800 - 380 * k, 510 + 380 * k, 800 + 380 * k), "window")
        for i, (x, y, h, w) in enumerate(((225, 395, 250, 50), (800, 420, 290, 51), (170, 1190, 260, 52), (815, 1200, 250, 52), (520, 330, 220, 53))):
            tt = t - T[w]
            if tt > 0:
                bonk = 26 * abs(math.sin(5 * t + i * 1.3))
                sx = 1 if x < 510 else -1
                C.put(fr, "mosquito", [x + sx * bonk, y + 16 * math.sin(9 * t + i)], 0, 0, h, T[w], T[55] - 0.15, flip=x < 510, shadow=False)
    if during(56, 60, 0, 0.3):
        p = C.put(fr, "fis_net", at(malo, 430, 1345), 0, 0, 340, T[56], T[59])
        if T[58] <= t < T[59]:
            with opacity(C.ease((T[59] - t) / 0.2)):
                label(540, 300, "FULL NET!", 140, Y, T[58])
    # ---------------------------------------------------------------- 3 from the Philippines?
    if during(62, 65, 0, 0.1):
        with opacity(ramp(T[62] + 0.1, 0.2) * C.ease((T[65] + 0.1 - t) / 0.3)):
            a, b = xy(MALO), xy((122, 13))
            for p in (a, b):
                r = 22 + 8 * math.sin(t * 9)
                d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), None, Y, 9)
            label(540, 1150, "?", 260, Y)
    if during(65, 73):
        with opacity(C.ease((T[72] + 0.1 - t) / 0.3)):
            label(540, 300, "PHILIPPINES", 134, Y, T[65])
        C.put(fr, "fis_shock", at(phil, 255, 1060), 0, 0, 380, T[66], T[69] - 0.1)
        if during(69, 72, 0, 0.3):
            with opacity(C.ease((T[72] + 0.3 - t) / 0.35)):
                boat("ship_spain", along([(121, 9.5), (112, 6)], C.ease((t - T[69]) / 1.8)), 330 * C.eback((t - T[69]) / 0.35))
    # ---------------------------------------------------------------- 4 Spain's ships and their crews (whole route, one view)
    if during(73, 90, 0.4, 0):
        with opacity(ramp(T[73] + 0.4, 0.3) * C.ease((T[90] - t) / 0.3)):
            with opacity(C.ease((T[81] - t) / 0.3)):
                if t < T[81]:
                    x, y = xy((-4, 40))
                    label(x - 125, y - 10, "SPAIN", 62, Y)
                    C.flag(fr, x, y + 4, "es", 1.4)
            with opacity(C.ease((T[79] - t) / 0.3)):
                if t < T[79]:
                    x, y = xy((122, 13))
                    label(x - 95, y - 190, "PHILIPPINES", 54, W)
            u = C.ease((t - T[76]) / (T[90] - 0.15 - T[76]))
            if t >= T[75] and not audit:
                C.march_path(fr, cam, OCEAN, W, 1, 6, dash_phase=-t * 40, arrow=False)
            h = 150 + 150 * C.ease((t - T[77]) / 1.0)
            x, y = boat("ship_crew", along(OCEAN, u), h * (1 - 0.45 * C.ease((u - 0.72) / 0.28)))
            if t >= T[88]:
                x, y = xy(MALO)
                r = 26 + 9 * math.sin(t * 9)
                d.ellipse((x - r, y - r, x + r, y + r), None, Y, 9)
    # ---------------------------------------------------------------- 5 they walk off
    if during(90, 101, 0, 0.2):
        with opacity(ramp(T[90] + 0.45, 0.3) * C.ease((T[101] + 0.1 - t) / 0.3)):
            place(NOLA, "NEW ORLEANS", 54, -10, -62)
            away = C.ease((t - T[97]) / 1.3)
            boat("ship_spain", (-89.62 + 1.6 * away, 28.98 - 0.1 * away), 400, flip=t >= T[97])
            step = C.cl((t - T[94]) / 1.5)
            x, y = xy((-90.12 - 0.24 * step, 29.2 + 0.03 * step))
            if t >= T[91]:
                hop = 13 * abs(math.sin(9 * t)) * (0 < step < 1)
                C.sprite_at(fr, C.spr("sail_sneak"), x, y - hop, 330 * C.eback((t - T[91]) / 0.35), label="sail_sneak")
                if t >= T[97]:
                    C.bubble(fr, x + 20, y - 325, "Bye!", t - T[97], size=62)
    # ---------------------------------------------------------------- 6 fishing, selling in New Orleans
    if during(101, 112, 0, 0):
        with opacity(ramp(T[101], 0.25) * C.ease((T[112] - t) / 0.3)):
            place(NOLA, "NEW ORLEANS", 54, 30, 62, Y if t >= T[110] else W)
            place(MALO, "", 10)
            u = C.ease((t - T[105]) / (T[111] - T[105]))
            if t >= T[105]:
                wave_line(SAIL[::-1], max(0.02, u), Y)
            boat("lugger", along(SAIL[::-1], u), 270, flip=t >= T[105])
            C.put(fr, "fis_net", MALO, 70, 325, 310, T[102], T[112])
    # ---------------------------------------------------------------- 7 money home, friends back
    if during(113, 122, 0, 0.1):
        with opacity(ramp(T[113] + 0.1, 0.2) * C.ease((T[121] + 0.1 - t) / 0.3)):
            a, b = xy(MALO), xy((121, 14))
            out = C.ease((t - T[114]) / (T[117] - T[114]))
            home = C.ease((t - T[118]) / (T[121] + 0.2 - T[118]))

            def arc(u):
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 330 * math.sin(math.pi * u)
            pts = [arc(v) for v in np.linspace(0, max(0.01, out), 60)]
            for j in range(0, len(pts) - 1, 4):
                d.line(pts[j:j + 3], W, 9, joint="curve")
            label(b[0] - 60, b[1] + 118, "HOME", 66, Y)
            if t < T[118]:
                x, y = arc(out)
                e = Image.new("RGBA", (130, 92))
                de = ImageDraw.Draw(e)
                de.rounded_rectangle((4, 4, 126, 88), 9, W, I, 6)
                de.line([(8, 10), (65, 52), (122, 10)], I, 6)
                de.ellipse((50, 38, 80, 68), (206, 60, 48), I, 4)
                e = e.rotate(12 * math.sin(t * 8), Image.BICUBIC, expand=True)
                C.paste(fr, e, x - e.width / 2, y - e.height / 2)
            else:
                if not audit:
                    C.march_path(fr, cam, OCEAN, Y, 1, 6, dash_phase=-t * 40, arrow=False)
                boat("ship_crew", along(OCEAN, home), 150 + 85 * C.ease(home * 4))
            if t < T[119] + 0.3:
                C.sprite_at(fr, C.spr("sail_letter"), 235, 1290, 400 * C.eback((t - T[113]) / 0.35), True, C.ease((T[119] + 0.3 - t) / 0.3), label="sail_letter")
    # ---------------------------------------------------------------- 8 one friend, another, a village
    if during(122, 136, 0, 0.2):
        for i, (n, x, y, h, fl, w) in enumerate(HOUSES):
            t0 = T[122] + 0.15 if i == 0 else T[126] + 0.16 * i
            C.put(fr, n, at(malo, x, y), 0, 0, h, t0, T[134] + 0.2, flip=fl)
        C.put(fr, "sail_welcome", at(malo, 235, 1340), 0, 0, 300, T[122] + 0.35, T[134] + 0.2)
        C.put(fr, "sail_trunk", at(malo, 530, 1340), 130 * (1 - C.ease((t - T[123] + 0.2) / 0.6)), 0, 295, T[123] - 0.1, T[134] + 0.2)
        C.put(fr, "fis_wave", at(malo, 800, 1340), 130 * (1 - C.ease((t - T[125] + 0.1) / 0.6)), 0, 300, T[125] - 0.05, T[134] + 0.2)
        if during(132, 135, 0, 0.1):
            label(540, 270, "SAINT MALO", 142, Y, T[132])
    # ---------------------------------------------------------------- 9 Manila Village: dance the shrimp
    if during(136, 142, 0, 0.1):
        with opacity(ramp(T[136], 0.25) * C.ease((T[140] + 0.2 - t) / 0.3)):
            x, y = xy(MALO)
            C.sprite_at(fr, C.spr("house_big"), x, y + 60, 280, label="house_big")
            label(x, y - 270, "SAINT MALO", 58)
            if t >= T[138]:
                x, y = xy(MANV)
                r = 34 + 12 * math.sin(t * 9)
                d.ellipse((x - r, y - r, x + r, y + r), None, Y, 10)
                C.sprite_at(fr, C.spr("house_porch"), x, y + 60, 260 * C.eback((t - T[139]) / 0.35) * (t >= T[139]), label="house_porch")
    if during(140, 177, 0.2, 0):
        end = T[175] + 0.35
        with opacity(C.ease((end + 0.25 - t) / 0.25)):
            if t < T[158]:
                label(540, 265, "MANILA VILLAGE", 104, Y, T[143])
            C.put(fr, "house_porch", at(manv, 235, 690), 0, 0, 270, T[140] + 0.25, end)
            C.put(fr, "house_big", at(manv, 830, 690), 0, 0, 310, T[141] + 0.1, end, flip=True)
            k = C.eback((t - T[150]) / 0.4)
            if k > 0.05:   # drying platform (a deck seen from above at an angle)
                w, h = 455 * k, 250 * k
                cx, cy = 520, 1010
                q = lambda u, v: (cx + (u * w) * (1 + 0.13 * v), cy + v * h)
                deck = [q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)]
                for px in np.linspace(-0.92, 0.92, 7):
                    x, y = q(px, 1)
                    d.line((x, y, x, y + 58 * k), I, 22)
                    d.line((x, y, x, y + 55 * k), (120, 82, 50), 12)
                d.polygon(deck, (196, 146, 92), I, 8)
                for v in np.linspace(-1, 1, 11)[1:-1]:
                    d.line((*q(-1, v), *q(1, v)), (158, 112, 68), 4)
                f = ramp(T[153], 0.4) * C.ease((T[158] + 0.2 - t) / 0.3)
                if f > 0.02:   # football field lines
                    with opacity(f):
                        d.polygon([q(-0.95, -0.9), q(0.95, -0.9), q(0.95, 0.9), q(-0.95, 0.9)], (92, 158, 78), W, 7)
                        for u in np.linspace(-0.95, 0.95, 13)[1:-1]:
                            d.line((*q(u, -0.9), *q(u, 0.9)), W, 6)
                        label(cx, cy, "1 FOOTBALL FIELD", 82, Y)
                C.reg("deck", (cx - w, cy - h, cx + w, cy - h + 4), "deck")
                g = np.random.default_rng(9)
                small = C.spr("shrimp")
                jump = during(172, 176)
                if f < 0.5:
                    for j in range(26):   # drying shrimp
                        u, v = g.uniform(-0.88, 0.88), g.uniform(-0.8, 0.85)
                        x, y = q(u, v)
                        y -= 34 * abs(math.sin(7.5 * t + j)) * jump
                        im = small.resize((44, 66), Image.LANCZOS).rotate(g.uniform(0, 360), Image.BICUBIC, expand=True)
                        C.paste(fr, im, x - im.width / 2, y - im.height / 2)
            if during(158, 166, 0, 0.1):
                p = C.put(fr, "shrimp", [520, 1130], 0, 0, 430, T[159], T[166] - 0.1, shadow=False)
                if p:
                    C.bubble(fr, p[0] + 20, p[1] + 5, "My shell?!", t - T[164], size=58)
            if t >= T[166]:
                beat = int((t - T[172]) / 0.28) if t >= T[172] else 0
                bounce = 30 * abs(math.sin(math.pi * (t - T[172]) / 0.28)) if t >= T[172] else 0
                for j, (n, x, y, w0) in enumerate((("dance_a", 235, 1150, 166), ("dance_c", 520, 1240, 168), ("dance_b", 800, 1150, 169))):
                    name = n if n == "dance_c" else ("dance_a" if (beat + j) % 2 == 0 else "dance_b")
                    C.put(fr, name, [x, y - bounce], 0, 0, 400, T[w0], end, flip=n == "dance_c" and beat % 2 == 1)
                if during(166, 172):
                    label(540, 265, "CLOTH ON FEET", 104, Y, T[169])
                elif t >= T[173]:
                    label(540, 265, "SHRIMP DANCE!", 108, Y, T[173])
    # ---------------------------------------------------------------- 10 the storms
    if during(176, 194, 0.3, 0):
        with opacity(ramp(T[176] + 0.3, 0.3) * C.ease((T[192] + 0.8 - t) / 0.3)):
            swept = C.cl((t - T[191]) / 0.85)
            for p, n, s, h, lx, ly in ((MALO, "house_big", "SAINT MALO", 330, 0, -300), (MANV, "house_porch", "MANILA VILLAGE", 280, 0, 95)):
                x, y = xy(p)
                y += 60
                rise = C.ease((t - T[178]) / 0.4) * C.ease((T[182] - t) / 0.4)
                for q in (-0.28, -0.1, 0.1, 0.28):   # what is left: bare pilings
                    if swept > 0:
                        d.line((x + q * h, y, x + q * h, y - 58 - 14 * math.sin(q * 40)), I, 20)
                        d.line((x + q * h, y, x + q * h, y - 55 - 14 * math.sin(q * 40)), (124, 92, 62), 10)
                if swept < 1:
                    img = C.spr(n)
                    shake = 5 * math.sin(t * 31) if T[184] <= t else 0
                    ang = 2 * shake * 0.4 - 55 * swept * swept
                    img = img.rotate(ang, Image.BICUBIC, expand=True)
                    C.sprite_at(fr, img, x + shake - 420 * swept ** 2, y - 260 * swept ** 2, h * img.height / C.spr(n).height,
                                swept == 0, 1 - swept ** 2, label=n)
                if rise > 0.02 and not audit:
                    lay = Image.new("RGBA", fr.size)
                    dl = ImageDraw.Draw(lay)
                    top = y - 75 * rise
                    pts = [(x + v, top + 8 * math.sin(v / 22 + t * 6)) for v in range(-190, 191, 10)]
                    low = [(x + 190 * math.cos(v), top + 8 * math.sin(190 * math.cos(v) / 22 + t * 6) + (y + 34 - top) * math.sin(v)) for v in np.linspace(0, math.pi, 40)]
                    dl.polygon(pts + low, (52, 136, 172, 190))
                    dl.line(pts, (226, 244, 246, 230), 7)
                    fr.alpha_composite(lay)
                if t < T[185] + 0.1:
                    label(x + lx, y + ly - 60, s, 58)
            for i0, (x0, y0), (x1, y1) in ((184, (1250, 1500), (690, 1060)), (187, (1250, 700), (520, 760))):
                u = (t - T[i0] + 0.15) / 0.8
                if u > 0:
                    k = C.eout(u)
                    leave = C.ease((t - T[191]) / 1.2)
                    C.sprite_at(fr, C.spr("storm"), x0 + (x1 - x0) * k - 900 * leave + 14 * math.sin(t * 5 + i0),
                                y0 + (y1 - y0) * k + 230 - 260 * leave, 430 + 25 * math.sin(t * 7), False, label="storm")
    # ---------------------------------------------------------------- 11 descendants, the ending
    if T[196] <= t < OUTRO + 0.25:
        with opacity(C.ease((OUTRO + 0.25 - t) / 0.25)):
            x, y = xy(MALO)
            if during(208, 212):
                C.sprite_at(fr, C.spr("house_big"), x - 60, y - 235, 330, False, 0.62 * ramp(T[208] - 0.1, 0.2) * C.ease((T[211] + 0.5 - t) / 0.5), label="ghost")
            show = [("now_grandpa", -235, 200, 420, 197), ("now_woman", 70, 200, 410, 199)]
            for n, dx, dy, h, w in show:
                hop = 14 * abs(math.sin(5 * t)) if t >= T[212] else 0
                C.put(fr, n, MALO, dx, dy - hop, h, T[w] - 0.05)
            if t >= T[203]:
                C.flag(fr, x - 480, y + 180, "ph", 2.0 * C.eback((t - T[203]) / 0.35))
            if during(203, 208):
                label(540, 285, "STILL HERE", 150, Y, T[203])
            if t >= T[213]:
                label(540, 285, "FILIPINOS", 158, Y, T[213])
                label(540, 445, "IN LOUISIANA!", 124, W, T[214])

    if not audit:
        fr = C.atmos(fr, t)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


def audio():
    s = C.Sfx(TOTAL)
    for i in (21, 22, 23, 24, 25, 33, 35, 37, 41, 56, 65, 69, 79, 91, 102, 123, 125, 127, 132, 139, 143, 150, 159, 166, 168, 169, 199, 202, 213):
        s.add("pop", T[i], 0.3)
    s.add("waves", T[7], 0.5, 3.2)
    s.add("ding", T[116], 0.35)
    for k in range(6):
        s.add("thud", T[172] + 0.28 * k, 0.28)
    s.add("wind", T[183], 1.6, T[192] + 0.8 - T[183])
    s.add("whoosh", T[191], 1.0)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"), style="none")


if __name__ == "__main__":
    C.main(S, (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame, audio, "st_malo")

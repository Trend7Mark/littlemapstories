"""Why Does the Train Sail Across Lake Van? Coordinates in longitude, latitude."""

import json, math, os, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
import lms.core as C

S = C.Story(HERE)
WT = S.WT
OUTRO = C.sf.info(S.voice).duration + 0.25
TOTAL = S.total = math.ceil((OUTRO + C.OUTRO_DURATION) * C.FPS) / C.FPS
C.CAP_Y = 1420
V = C.V
V.STORY = {
    "Turkey": (218, 185, 125),
    "Iran": (184, 121, 179),
    "Iraq": (144, 187, 113),
    "Syria": (205, 150, 124),
    "Armenia": (132, 194, 159),
}
V.PAL = [(139, 180, 111), (202, 155, 125), (174, 182, 109)]
V.BORDER = 0.75
V.DEEP[:] = (49, 111, 179)
V.SHAL[:] = (68, 146, 193)
C.setup_map(15, 66, 60, 13)
C.LIVE.update(on=False, mood=lambda t: dict(saturation=0.91 if 35.4 < t < 43.8 else 1))
A, B, D = (39.8, 38.1, 19), (42.97, 38.63, 1.65), (42.30, 38.48, 0.42)
views = [
    (0, B),
    (3, B),
    (4, A),
    (6.65, A),
    (7.75, D),
    (10.3, D),
    (11.45, B),
    (22.45, B),
    (23.65, D),
    (25.35, D),
    (26.55, B),
    (34.95, B),
    (36.2, A),
    (37.85, A),
    (39, B),
    (45, B),
    (46.4, D),
    (49.45, D),
    (50.3, B),
    (51.4, B),
    (52.38, A),
    (52.98, A),
    (53.4, B),
    (TOTAL, B),
]
# Interpolate centres with span to keep the lake in frame through large zooms.
C.KEYS = []
for (a, v), (b, w) in zip(views, views[1:]):
    for u in np.linspace(0, 1, 61, endpoint=False) if v != w else [0]:
        z = C.ease(u)
        span = v[2] * (w[2] / v[2]) ** z
        k = (span - v[2]) / (w[2] - v[2]) if v != w else 0
        C.KEYS.append(
            (a + u * (b - a), *(x + (y - x) * k for x, y in zip(v, w)), "lin")
        )
C.KEYS.append((TOTAL, *B, "lin"))
with open(os.path.join(HERE, "veri", "van_golu.geojson")) as src:
    lake = json.load(src)["geometry"]["coordinates"][0]
T, E = lake[88], lake[257]
south = lake[88:49:-1]
west = [
    (32.86, 39.93),
    (35.5, 38.73),
    (37, 39.7),
    (38.3, 38.36),
    (39.23, 38.68),
    (40.52, 38.75),
    (41.5, 38.75),
    (42.05, 38.52),
    (42.2, 38.50),
    T,
]
east = [
    E,
    (43.48, 38.5),
    (43.7, 38.66),
    (44.33, 38.45),
    (44.65, 38.55),
    (45.96, 38.21),
    (46.3, 38.08),
]
route = [T, (42.63, 38.63), (43, 38.58), E]
# Geographic relief, painted behind the water and foreground action.
ridges = [
    (42.26, 38.61, 100),
    (42.19, 38.72, 68),
    (42.32, 38.76, 72),
    (42.49, 38.84, 64),
    (42.68, 38.87, 94),
    (42.84, 38.89, 63),
    (43.01, 38.99, 104),
    (43.51, 38.73, 93),
    (43.64, 38.65, 67),
    (43.69, 38.38, 85),
    (43.46, 38.17, 66),
    (43.23, 38.20, 95),
    (43.05, 38.18, 73),
    (42.89, 38.23, 74),
    (42.73, 38.21, 76),
    (42.57, 38.21, 94),
    (42.40, 38.23, 72),
    (42.25, 38.27, 86),
    (42.15, 38.32, 70),
    (42.20, 38.54, 40),
    (42.14, 38.56, 49),
    (42.41, 38.41, 40),
    (42.46, 38.40, 49),
    (42.38, 38.36, 45),
]


def terrain(fr, cam):
    scale = (C.scr(cam, 43, 38)[0] - C.scr(cam, 42, 38)[0]) / 655
    if scale < 0.24:
        return
    snow = C.spr("mtn_snow")
    for lon, lat, size in ridges:
        x, y = C.scr(cam, lon, lat)
        if size <= 54 and scale < 1.6:
            continue
        h = min(132, int(size * scale**0.72))
        w = int(h * snow.width / snow.height)
        if x < -w or x > 1080 + w or y > 1390 or y - h < 470:
            continue
        shadow = Image.new("RGBA", (2 * w, h))
        brush = ImageDraw.Draw(shadow)
        for i in range(24):
            r = w * (0.94 - i * 0.025)
            brush.ellipse(
                (w - r, h * 0.5 - r * 0.28, w + r, h * 0.5 + r * 0.28),
                (113, 65, 39, 3 * i),
            )
        C.paste(fr, shadow, x - w * 0.93, y - h * 0.55)
        C.paste(fr, snow.resize((w, h), Image.LANCZOS), x - w / 2, y - h)


oops, another, drop = map(WT, ["Oops", "Another", "There"])
count = WT("fifty") - 0.96
titles = [
    (-0.34, 3.4, "A TRAIN", "ON A BOAT?"),
    (3.8, 6.9, "TURKEY TO IRAN", "FOLLOW THE RAILS"),
    (7.5, 10.45, "TATVAN", "END OF THE LINE?"),
    (12.8, 16.8, "WHY NOT GO", "AROUND IT?"),
    (21.6, 23.4, "NO EASY PASS", "TOO COSTLY"),
    (23.45, 25.55, "CHEAPER OPTION", "FLOAT THE RAILS"),
    (25.68, 29.5, "2018", "ENTERED SERVICE"),
    (29.55, 32.35, "EACH FERRY", "137 m"),
    (35.45, 38.25, "TWO GIANTS", "NO SEA?"),
    (38.4, 41.55, "RIVERS FLOW IN", "NONE FLOW OUT"),
    (41.7, 43.78, "LAKE VAN", "NO WAY OUT"),
    (43.88, 46.35, "SO HOW DID THEY", "GET IN?"),
    (46.46, 49.94, "BUILT RIGHT HERE", "TATVAN SHIPYARD"),
    (50.1, 53.1, "NEXT STOP", "IRAN"),
    (53.24, 55.7, "THE FERRY?", "BACK FOR MORE!"),
    (55.78, OUTRO, "WHAT MAP MYSTERY", "SHOULD WE SOLVE NEXT?"),
]


@lru_cache(None)
def ground(v):
    return V.ground(C.Cam(*v))


def deck(offset):
    # Open the cargo bay of the supplied ferry and slide the consist along its rails.
    hull = C.spr("ferry_happy").copy()
    bay = Image.new("L", (379, 240))
    ImageDraw.Draw(bay).polygon(
        [(27, 119), (270, 119), (284, 143), (265, 176), (27, 176)], 255
    )
    cars = Image.new("RGBA", hull.size, (225, 212, 183, 255))
    draw = ImageDraw.Draw(cars)
    for x in (65, 149, 232):
        draw.rectangle((x, 119, x + 8, 175), "#916445")
    draw.line((27, 174, 267, 174), C.INK, 4)
    for i, n in enumerate(("wagon_box", "wagon_tank", "wagon_box")):
        C.paste(cars, C.spr(n).resize((80, 44)), 30 + i * 83 + offset, 128)
    return Image.composite(cars, hull, bay)


def frame(t, audit=False):
    C.REG.clear()
    cam = C.camera(t)
    C.NOW.update(t=t, cam=cam)
    fixed = next(
        (v for (a, v), (b, w) in zip(views, views[1:]) if a <= t < b and v == w), None
    )
    fr = (
        Image.new("RGBA", (1080, 1920))
        if audit
        else C.grade(ground(fixed) if fixed else V.ground(cam), C.LIVE["mood"](t))
    )
    d = ImageDraw.Draw(fr)

    def xy(p):
        return C.scr(cam, *p)

    def art(name, x, y, h, flip=False):
        im = C.spr(name)
        C.sprite_at(fr, ImageOps.mirror(im) if flip else im, x, y, h, False, label=name)

    def label(x, y, txt, size=52, col=C.CREAM):
        kw = dict(font=C.nunito(size), anchor="mm", stroke_width=5)
        d.text((x, y), txt, fill=col, stroke_fill=C.INK, **kw)
        C.reg("label", d.textbbox((x, y), txt, **kw), txt)

    def ramp(a, b):
        return C.ease((t - a) / (b - a))

    def boat(x, y, h, back=False, sad=False):
        y += 7 * math.sin(5 * t)
        for i in range(3):
            u = (t * 1.6 + i / 3) % 1
            dx = (1 if back else -1) * h * (0.5 + 0.4 * u)
            d.line((x + dx, y - 10 + i * 8, x + dx * 0.65, y - 10 + i * 8), "white", 5)
        if sad:
            art("ferry_sad", x, y, h, back)
        else:
            offset = 0
            if 22.95 <= t < 25.6:
                offset = -252 * (1 - ramp(23.42, 25.25))
            if 49.12 <= t < 50 or back:
                offset = 280
            if 50 <= t < 51.8:
                offset = 280 * ramp(50.52, 51.7)
            hull = deck(offset)
            C.sprite_at(
                fr,
                ImageOps.mirror(hull) if back else hull,
                x,
                y,
                h,
                False,
                label="ferry",
            )

    if not audit:
        terrain(fr, cam)
    shore = list(map(xy, lake))
    d.polygon(shore, (35, 222, 209))
    wide = xy(E)[0] - xy(T)[0] < 240
    d.line(shore, (23, 88, 103), 1 if wide else 6, joint="curve")
    if not wide:
        d.line(shore, (176, 255, 231), 2)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=["drv_wave", "cap_salute", "wrk_proud"])
        return fr.convert("RGB")
    for a, b, k, m in titles:
        if a < t < b:
            C.headline(fr, k, m, t - a, b - a, 280)
    tx, ty = xy(T)
    ex, ey = xy(E)
    if t >= 3.65:
        if 7.55 < t < 10.45 or 23.25 < t < 25.55 or 46.44 < t < 49.6:
            d.rounded_rectangle(
                (tx - 250, ty - 19, tx + 12, ty + 34), 9, "#b87842", C.INK, 5
            )
            for i in range(10):
                d.line((tx - 24 * i, ty - 16, tx - 24 * i, ty + 30), C.INK, 3)
        if not 35.4 <= t < 38.47:
            C.march_path(fr, cam, west, C.RED, ramp(3.68, 6.6), 9, 0, False)
        C.march_path(
            fr, cam, east, C.RED, ramp(51.3, 52.78) if 50 < t < 53 else 1, 8, 0, False
        )
        for x, y in [(tx, ty), (ex, ey)]:
            C.dot(fr, x, y, 3 if wide else 10)
    if t < 3.5 or 55.45 <= t:
        x = 400 + 78 * t if t < 3.5 else 350 + 90 * (t - 55.45)
        boat(x, 1010, 162)
        art("cap_salute", 858, 1260, 157)
        label(425, 1106, "LAKE VAN")
        C.swarm(
            fr,
            cam,
            [(42.17, 39.03), (43.65, 39.1)],
            "gull",
            3,
            t if t < 3.5 else t - 55.45,
            0.38,
            0.2,
            0.22,
            2,
        )
    elif t < 7.45 or 51.8 <= t < 53.4:
        end = t > 50
        if fixed == A:
            label(350, 776, "TURKEY")
            label(848, 1123, "IRAN", 58, C.YEL)
            label(418, 611, "BLACK SEA", 35)
            if end:
                label(794, 826, "KAPIKÖY", 36)
        path, arc = C._route(cam, east if end else west, screen=True)
        dist = arc[-1] * (ramp(51.45, 52.92) if end else ramp(3.72, 6.65))
        for i, n in enumerate(["loco", "wagon_box", "wagon_tank", "wagon_flat"]):
            spacing = 55 if end else 91
            if dist >= i * spacing:
                p, _ = C._sample(path, arc, dist - i * spacing)
                art(n, *p, 27 if end else 44)
    elif t < 10.65:
        label(535, 1110, "TATVAN")
        art("drv_point" if t < 9 else "drv_shock", 485, 750, 295)
        x = 285 + 126 * ramp(7.55, 9.9)
        for i, n in enumerate(["loco", "wagon_tank", "wagon_box"]):
            art(n, x - i * 193, ty, 98)
    elif t < 22.95:
        if t < 16.95:
            C.tag(fr, 632, 897, "LAKE VAN", C.YEL, t - WT("Lake", 2), 56)
            art("van_cat", 795, 1200, 163)
            art("drv_shock", 218, 813, 282)
        if t >= WT("Grab"):
            p = np.array(list(map(xy, south)))
            arc = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
            length = arc[18] * ramp(15.9, oops) + (arc[-1] - arc[18]) * ramp(
                17.62, another
            )
            tip, j = C._sample(p, arc, length)
            if t < 22.5:
                trace = [tuple(q) for q in p[: j + 1]] + [tuple(tip)]
                d.line(trace, "#fff1bc", 20, joint="curve")
                d.line(trace, "#393541", 12, joint="curve")
            x, y = tip
            if t < drop:
                art(
                    "pencil",
                    x + 100,
                    y + 2 - 85 * math.sin(math.pi * ramp(oops, 17.62)),
                    195,
                )
            elif t < 21.25:
                u = (t - drop) / 1.19
                im = C.spr("pencil").resize((200, 192)).rotate(-760 * u, expand=True)
                C.sprite_at(
                    fr,
                    im,
                    x + 100 - 1000 * u,
                    y - 96 + im.height / 2 - 370 * math.sin(math.pi * u) + 640 * u**2,
                    im.height,
                    False,
                    label="pencil",
                )
            for a, n, x in [(oops, "mtn_face", 237), (another, "mtn_snow", 441)]:
                if t >= a:
                    art(n, x, 1268, 171 * C.eback(min(1, (t - a) / 0.35)))
            if t > 21.3:
                for j in range(3):
                    for i in range(round((4 + j * 3) * ramp(21.3, 22.35))):
                        x = 725 + j * 63
                        y = 1265 - i * 14
                        d.ellipse((x, y, x + 62, y + 22), C.YEL, C.INK, 3)
    elif t < 25.6:
        boat(727, 1025, 245)
        art("drv_point", 477, 798, 248)
        art("loco", 126, ty, 94)
        for i, n in enumerate(["wagon_box", "wagon_tank"]):
            if t < 24.33 + i * 0.91:
                art(n, 379 - i * 115 + 115 * max(0, t - 23.42) / 0.91, ty, 59)
        label(467, 1185, "TATVAN")
    elif t < 35.4:
        for i, (x, n) in enumerate(
            [(272, "SULTAN ALPARSLAN"), (675, "İDRİS-İ BİTLİSİ")]
        ):
            if i and t < WT("two"):
                continue
            boat(x, 1047, 156)
            label(x, 1112, n, 34)
        if 29.55 < t < 32.4:
            for i in range(round(21 * ramp(29.55, 30.85))):
                x = 110 + i * 19.5
                d.line((x, 573, x, 573 - (40 if i % 5 == 0 else 20)), C.INK, 5)
                if i:
                    d.line((x - 20, 573, x, 573), C.INK, 5)
        if t >= 32.4:
            label(540, 230, "UP TO")
            C.counter(fr, 540, 355, 0, 50, t - count, 0.96, size=144)
            label(540, 493, "WAGONS EACH", 59)
    elif t < 38.47:
        for target, barrier in [
            ((38, 41.65), (40.65, 40.22)),
            ((34.5, 36.15), (38.2, 37.36)),
        ]:
            start = np.array(xy((42.95, 38.65)))
            end = np.array(xy(target))
            for u in np.linspace(0.09, 1, 20):
                if u <= ramp(35.55, 36.96):
                    x, y = start + (end - start) * u
                    d.ellipse((x - 6, y - 6, x + 6, y + 6), C.CREAM, C.INK, 2)
            x, y = xy(barrier)
            art("mtn_snow", x, y + 49, 102)
        x, y = xy((42.95, 38.65))
        d.ellipse((x - 48, y - 39, x + 48, y + 39), outline=C.CREAM, width=3)
        art("ferry_sad", x, y + 10, 37)
        label(394, 631, "BLACK SEA", 44)
        label(244, 1172, "MEDITERRANEAN", 39)
    elif t < 46.43:
        if t < 43.8:
            for path in [
                [(42.18, 38.94), (42.39, 38.81), (42.58, 38.66)],
                [(43.61, 39.13), (43.5, 38.99), (43.31, 38.94)],
                [(43.6, 38.34), (43.42, 38.42), (43.24, 38.5)],
            ]:
                C.march_path(
                    fr, cam, path, (40, 110, 217), ramp(38.48, 39.8), 11, t * 54
                )
            boat(
                534 + 58 * math.sin(t * 3),
                976 + 27 * math.cos(t * 3),
                160,
                math.cos(t * 3) < 0,
                True,
            )
            art("cap_shrug", 324, 1225, 223)
        else:
            boat(634 - 212 * ramp(44.45, 46.4), 993, 160, sad=True)
            art("cap_binoc", 270, 1220, 165)
    elif t < 50:
        if t < 49.12:
            d.rounded_rectangle((435, 994, 920, 1080), 25, "#80513d", C.INK, 5)
            d.rectangle((446, 1066 - 60 * ramp(48.45, 49.12), 908, 1070), "#23ded1")
            art("ferry_build", 680, 1052, 285)
            art("wrk_weld" if t < 47.97 else "wrk_hammer", 161, 1150, 261)
            if t < 47.65:
                y = 594 + 206 * ramp(46.46, 47.65)
                d.line((749, 740, 749, y), C.INK, 4)
                d.rounded_rectangle((695, y, 803, y + 33), 6, "#7898a1", C.INK, 4)
            for i in range(15):
                a = i * 2.4
                r = 88 * ((t * 3 + i * 0.23) % 1)
                x = 427 + math.cos(a) * r
                y = 963 + math.sin(a) * r
                d.ellipse((x - 6, y - 6, x + 6, y + 6), C.YEL if i % 2 else "white")
        else:
            art("wrk_proud", 161, 1150, 261)
            boat(636 + 153 * ramp(49.12, 50), 1000, 240)
            label(417, 1240, "TATVAN")
    elif t < 51.8:
        C.march_path(fr, cam, route, C.YEL, ramp(50, 51), 7, t * 38)
        boat(ex - 159, ey + 26, 158)
        label(823, 1130, "VAN PIER", 42)
        for i, n in enumerate(["wagon_box", "wagon_tank"]):
            if t >= 50.52 + i * 0.39:
                art(n, ex + 32 - i * 52 + 178 * ramp(50.52, 51.78), ey - 12, 26)
    else:
        C.march_path(fr, cam, route[::-1], C.YEL, 1, 7, t * 48)
        boat(760 - 484 * ramp(53.52, 55.45), 1012, 158, True)
        art("wagon_box", tx - 47, ty, 40)
        art("cap_thumb", 858, 1260, 157)
    return C.finish(fr, t)


def audio():
    s = C.Sfx(TOTAL)
    s.add("waves", 0, 0.23, d=TOTAL)
    s.add("wind", 0, 0.12, d=TOTAL)

    def mix(at, x):
        i = int(at * s.SR)
        s.buf[i : i + len(x)] += x

    def horn(at, f, d):
        u = s.T(d)
        phase = math.tau * f * (u + 0.00065 * np.sin(16 * u))
        mix(
            at,
            0.024
            * np.sin(np.pi * u / d) ** 0.6
            * (np.sin(phase) + 0.55 * np.sin(1.5 * phase) + 0.36 * np.sin(2 * phase)),
        )

    for t in [0.08, 24.8, 54.12]:
        horn(t, 146, 0.78)
    for t in [4.12, 51.7]:
        horn(t, 370, 0.46)
    for start, end in [(3.82, 10), (23.5, 25.35), (50.36, 53)]:
        for t in np.arange(start, end, 0.245):
            u = s.T(0.17)
            mix(
                t,
                0.093
                * s.lp(s.r.standard_normal(len(u)), 16)
                * np.sin(np.pi * u / 0.17) ** 2,
            )
            s.add("thud", t, 0.064)
    for t in [2.12, 2.52, 12, 28.88, 56.3]:
        u = s.T(0.34)
        mix(
            t,
            0.013
            * np.sin(math.tau * (1010 * u + 685 * u * u - 1950 * u**3))
            * np.sin(np.pi * u / 0.34),
        )
    for at in [WT("Trace") - 0.18, 17.66]:
        s.add("scratch", at, 0.21, d=0.98)
    for at in [oops, another]:
        s.add("pop", at, 0.35)
    s.add("tick", WT("mountain", 2), 0.46)
    s.add("whoosh", drop, 0.66)
    for i in range(1, 11):
        s.add("tick", count + 0.96 * (1 - (1 - i / 10) ** (1 / 3)), 0.26, d=0.019)
    s.add("whoosh", WT("neither") - 0.28, 0.51)
    s.add("scratch", WT("Workers"), 0.23, d=1.46)
    for at in [48, 48.36, 48.72]:
        s.add("clash", at, 0.105)
        s.add("thud", at, 0.12)
    s.add("splash", 49.12, 0.23)
    s.add("outro", OUTRO, 0.42)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(
        S,
        (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame,
        audio,
        "van_tren",
    )

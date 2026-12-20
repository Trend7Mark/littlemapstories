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
C.WORDS = S.words.copy()
for phrase, number in [
    ("twenty eighteen,", "2018,"),
    ("a hundred and thirty-seven", "137"),
]:
    parts = phrase.split()
    i = next(
        i
        for i, w in enumerate(C.WORDS)
        if w[2] == parts[0] and [q[2] for q in C.WORDS[i : i + len(parts)]] == parts
    )
    j = i + len(parts)
    C.WORDS[i:j] = [(C.WORDS[i][0], C.WORDS[j - 1][1], number)]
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
A, B, D = (39.8, 38.1, 19), (42.97, 38.63, 1.65), (42.30, 38.51, 0.42)
views = [
    (0, B),
    (3, B),
    (4, A),
    (6.65, A),
    (7.75, D),
    (10.3, D),
    (11.45, B),
    (22.55, B),
    (23.65, D),
    (25.35, D),
    (26.55, B),
    (34.95, B),
    (36.2, A),
    (37.85, A),
    (39, B),
    (45, B),
    (46.4, D),
    (49.23, D),
    (50.22, B),
    (51.4, B),
    (52.38, A),
    (52.88, A),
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


def terrain(fr, cam, t):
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
        opacity = 1
        if size <= 54 and 45 <= t < 46.4:
            clearance = max(abs(x - 270) - 55 - w, 1040 - y - h / 2, y - h - 1235)
            opacity = C.ease((scale - 1.6) / 0.65) * C.ease(clearance / 100)
            if not opacity:
                continue
        shadow = Image.new("RGBA", (2 * w, h))
        brush = ImageDraw.Draw(shadow)
        for i in range(24):
            r = w * (0.94 - i * 0.025)
            brush.ellipse(
                (w - r, h * 0.5 - r * 0.28, w + r, h * 0.5 + r * 0.28),
                (113, 65, 39, 3 * i),
            )
        peak = snow.resize((w, h), Image.LANCZOS)
        if opacity < 1:
            for layer in (shadow, peak):
                layer.putalpha(layer.getchannel("A").point(lambda a: a * opacity))
        C.paste(fr, shadow, x - w * 0.93, y - h * 0.55)
        C.paste(fr, peak, x - w / 2, y - h)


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
    (29.55, 32.35, "EACH FERRY", "~137 m"),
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
def ground(v, saturation):
    return C.grade(V.ground(C.Cam(*v)), dict(saturation=saturation))


@lru_cache(None)
def hull_image(back, sad):
    hull = C.spr("ferry_sad" if sad else "ferry_happy").copy()
    draw = ImageDraw.Draw(hull)
    draw.rounded_rectangle((26, 120, 278, 177), 10, "#e4d5b9", C.INK, 3)
    for x in (65, 149, 232):
        draw.rectangle((x, 123, x + 7, 174), "#916445")
    return ImageOps.mirror(hull) if back else hull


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
        else (
            ground(fixed, C.LIVE["mood"](t)["saturation"]).copy()
            if fixed
            else C.grade(V.ground(cam), C.LIVE["mood"](t))
        )
    )
    d = ImageDraw.Draw(fr)

    def xy(p):
        return C.scr(cam, *p)

    def art(name, x, y, h, flip=False, alpha=1):
        im = C.spr(name)
        C.sprite_at(
            fr,
            ImageOps.mirror(im) if flip else im,
            x,
            y,
            h,
            False,
            alpha=alpha,
            label=name,
        )

    def label(x, y, txt, size=52, col=C.CREAM):
        kw = dict(font=C.nunito(size), anchor="mm", stroke_width=5)
        d.text((x, y), txt, fill=col, stroke_fill=C.INK, **kw)
        C.reg("label", d.textbbox((x, y), txt, **kw), txt)

    def ramp(a, b):
        return C.ease((t - a) / (b - a))

    def fade_from(base, amount):
        if base is not None:
            fr.paste(Image.blend(base, fr, float(amount)))

    def boat(x, y, h, back=False, sad=False, shift=0, sailing=True, cargo=True):
        # The wagon strip and hull share the same local coordinates, even on the ramp.
        k = h / 240
        if sailing and not 44.32 < t < 44.58:
            for i in range(3):
                u = (t * 1.6 + i / 3) % 1
                dx = (1 if back else -1) * h * (0.83 + 0.28 * u)
                d.line(
                    (x + dx, y - k * (6 + i * 7), x + dx * 0.76, y - k * (6 + i * 7)),
                    "white",
                    max(1, round(4 * k)),
                )
        hull = hull_image(back, sad)
        for at, to_west in [(44.32, True), (54.65, False)]:
            if at < t < at + 0.26:
                hull = Image.blend(
                    hull_image(not to_west, sad),
                    hull_image(to_west, sad),
                    ramp(at, at + 0.26),
                )
                break
        if t >= OUTRO:
            # The continuing lake animation is the background of the closing card.
            tile = hull.resize((round(379 * k), round(h)), Image.BICUBIC)
            C.paste(fr, tile, x - tile.width / 2, y - tile.height)
        else:
            C.sprite_at(fr, hull, x, y, h, False, label="ferry")
        if cargo:
            wagons(x - 120 * k + shift, y - 66 * k, k)

    def wagons(left, rail, k, track=None):
        for i, n in enumerate(("wagon_box", "wagon_tank", "wagon_box")):
            im = C.spr(n).resize(
                (max(1, round(80 * k)), max(1, round(44 * k))), Image.LANCZOS
            )
            cx = left + 83 * i * k
            cy = rail
            if track is not None:
                (cx, cy), _ = C._sample(*track, cx)
                cy = wheel_y(cx, cy)
            C.paste(fr, im, cx - im.width / 2, cy - im.height)

    def pier(x, rail, k):
        d.rounded_rectangle(
            (x - 400 * k, rail, x + 75 * k, rail + 34 * k), 7, "#b87842", C.INK, 4
        )
        for i in range(-2, 14):
            d.line((x - 28 * i * k, rail + 4, x - 28 * i * k, rail + 30 * k), C.INK, 2)

    if not audit:
        terrain(fr, cam, t)
    shore = list(map(xy, lake))
    d.polygon(shore, (35, 222, 209))
    wide = xy(E)[0] - xy(T)[0] < 240
    d.line(shore, (23, 88, 103), 1 if wide else 6, joint="curve")
    if not wide:
        d.line(shore, (176, 255, 231), 2)
    for a, b, k, m in titles:
        if a < t < b:
            C.headline(fr, k, m, t - a, b - a, 280)
    tx, ty = xy(T)
    ex, ey = xy(E)
    if t >= 3.65:
        track_alpha = min(ramp(3.65, 3.93), 1 - ramp(35.1, 35.4) + ramp(38.18, 38.47))
        base = fr.copy() if track_alpha < 1 else None
        if track_alpha:
            C.march_path(fr, cam, west, C.RED, ramp(3.68, 6.6), 9, 0, False)
        C.march_path(fr, cam, east, C.RED, 1, 8, 0, False)
        for x, y in [(tx, ty), (ex, ey)]:
            C.dot(fr, x, y, 3 if wide else 10)
        fade_from(base, track_alpha)
    zoom = C.cl(((ex - tx) / 677.48 - 1) / 2.89)
    k = 0.5 + 0.5 * zoom
    wx, wy = tx + 265 * k, ty + (8 - 36 * zoom) * k
    vx, vy = ex - 226 * k, ey + 5 * k
    rail = wy - 66 * k
    if t < 3.5:
        base = fr.copy() if t > 3.2 else None
        boat(357 + 65 * t, 1012 + 5 * math.sin(t * 4), 150)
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
        fade_from(base, 1 - ramp(3.2, 3.5))
    elif t < 10.65:
        if 3.95 < t < 6.65:
            base = fr.copy()
            label(350, 776, "TURKEY")
            label(945, 1020, "IRAN", 54, C.YEL)
            label(418, 611, "BLACK SEA", 35)
            fade_from(base, ramp(3.95, 4.23) * (1 - ramp(6.37, 6.65)))
        base = fr.copy() if t > 10.35 else None
        path, arc = C._route(cam, west, screen=True)
        h = 44 + 54 * zoom
        dist = (arc[-1] - h * 1.09) * ramp(3.72, 6.65) - 110 * zoom * (
            1 - ramp(7.7, 9.9)
        )
        if t > 7.35:
            b = fr.copy()
            pier(tx, ty, 1)
            label(535, 1170, "TATVAN")
            art("drv_point" if t < 9 else "drv_shock", 485, 805, 295)
            fade_from(b, ramp(7.35, 7.65))
        for i, n in enumerate(["loco", "wagon_box", "wagon_tank", "wagon_flat"]):
            pos = dist - i * h * 2.07
            if pos >= 0:
                q, _ = C._sample(path, arc, pos)
                art(
                    n,
                    q[0],
                    q[1] + (ty - q[1]) * ramp(7.32, 7.72),
                    h,
                    alpha=C.ease(pos / 45),
                )
        fade_from(base, 1 - ramp(10.35, 10.65))
    elif t < 22.95:
        if t < 16.95:
            base = fr.copy()
        if t < 16.95:
            C.tag(fr, 632, 897, "LAKE VAN", C.YEL, t - WT("Lake", 2), 56)
            art("van_cat", 795, 1200, 163)
            art("drv_shock", 218, 813, 282)
            fade_from(base, ramp(10.65, 10.95) * (1 - ramp(16.65, 16.95)))
        if WT("Grab") <= t < 22.55:
            base = fr.copy() if t > 22.25 else None
            p = np.array(list(map(xy, south)))
            arc = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
            length = arc[18] * ramp(15.9, oops) + (arc[-1] - arc[18]) * ramp(
                17.62, another
            )
            length *= 1 - ramp(22.05, 22.54)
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
            fade_from(base, 1 - ramp(22.25, 22.55))
    elif t < 35.4:
        if t < 26.55:
            base = fr.copy()
            pier(tx, rail, k)
            art("drv_point", 360, 742, 223)
            label(467, 1185, "TATVAN")
            fade_from(base, ramp(22.95, 23.23) * (1 - ramp(25.35, 25.65)))
        scale = min(1, (ex - tx) / 677.48)
        base = fr.copy() if t < 23.5 or t > 34.65 else None
        u = ramp(25.35, 26.55)
        x = wx * (1 - u) + (tx + 208 * scale) * u
        y = wy * (1 - u) + (ty - 35 * scale) * u
        boat(
            x,
            y,
            240 * k * (1 - u) + 142 * scale * u,
            shift=-370 * k * (1 - ramp(23.48, 25.23)),
            sailing=False,
        )
        if t > WT("two"):
            b = fr.copy()
            boat(tx + 481 * scale, ty - 35 * scale, 142 * scale, sailing=False)
            fade_from(b, ramp(WT("two"), WT("two") + 0.28))
        if 26.4 < t < 34.95:
            b = fr.copy()
            label(285, 1119, "SULTAN ALPARSLAN", 32)
            if t > WT("two"):
                first = fr.copy()
                label(605, 1119, "İDRİS-İ BİTLİSİ", 32)
                fade_from(first, ramp(WT("two"), WT("two") + 0.28))
            fade_from(b, ramp(26.4, 26.7) * (1 - ramp(34.65, 34.95)))
        if t >= 32.4:
            counter_base = fr.copy() if t < 32.68 else None
            label(540, 230, "UP TO")
            C.counter(fr, 540, 355, 0, 50, t - count, 0.96, size=144)
            label(540, 493, "WAGONS EACH", 59)
            fade_from(counter_base, ramp(32.4, 32.68))
        fade_from(base, ramp(23.22, 23.5) * (1 - ramp(34.95, 35.25)))
    elif t < 38.47:
        base = fr.copy()
        for barrier in [(40.65, 40.22), (38.2, 37.36)]:
            start = np.array(xy((42.95, 38.65)))
            delta = np.array(xy(barrier)) - start
            distance = np.linalg.norm(delta)
            pulse = math.sin(math.pi * ramp(WT("sea") - 0.15, WT("sea") + 0.34))
            dots = np.arange(52, distance - 53, 17)
            for u in dots:
                if u <= distance * ramp(35.55, 37.17):
                    x, y = start + delta * u / distance
                    r = 6 + 10 * pulse * (u == dots[-1])
                    d.ellipse(
                        (x - r, y - r, x + r, y + r),
                        C.YEL if r > 6 else C.CREAM,
                        C.INK,
                        2,
                    )
            x, y = xy(barrier)
            art("mtn_snow", x, y + 49, 102)
        x, y = xy((42.95, 38.65))
        d.ellipse((x - 48, y - 39, x + 48, y + 39), outline=C.CREAM, width=3)
        art("ferry_sad", x, y + 10, 37)
        if 36.2 < t < 37.85:
            sea_base = fr.copy()
            label(394, 631, "BLACK SEA", 44)
            label(244, 1172, "MEDITERRANEAN", 39)
            fade_from(sea_base, ramp(36.2, 36.45) * (1 - ramp(37.6, 37.85)))
        fade_from(base, ramp(35.4, 35.7) * (1 - ramp(37.85, 38.15)))
    elif t < 48.82:
        base = fr.copy() if t < 38.77 or t > 46.1 else None
        if t < 43.8:
            river_base = fr.copy()
            for path in [
                [(42.18, 38.94), (42.39, 38.81), (42.58, 38.66)],
                [(43.61, 39.13), (43.5, 38.99), (43.31, 38.94)],
                [(43.6, 38.34), (43.42, 38.42), (43.24, 38.5)],
            ]:
                C.march_path(
                    fr, cam, path, (40, 110, 217), ramp(38.48, 39.8), 11, t * 54
                )
            fade_from(river_base, 1 - ramp(43.5, 43.8))
        if t < 46.4:
            u = ramp(44.45, 46.35)
            x = (515 + 70 * math.cos(math.pi * ramp(39, 44.45)) * (-1)) * (
                1 - u
            ) + wx * u
            y = (991 + 5 * math.sin(4 * t)) * (1 - u) + wy * u
            boat(x, y, 150 * (1 - u) + 240 * k * u, t >= 44.45, True, sailing=True)
            z = ramp(43.65, 43.95)
            art(
                "cap_shrug" if z < 0.5 else "cap_binoc",
                324 - 54 * z,
                1225 - 5 * z,
                223 - 58 * z,
            )
            fade_from(base, ramp(38.47, 38.77) * (1 - ramp(46.1, 46.4)))
        if t > 46.1:
            b = fr.copy()
            # Composite construction and finished states of the same ship in place.
            build = C.spr("ferry_build").resize(
                (round(397 * k), round(240 * k)), Image.LANCZOS
            )
            C.paste(fr, build, wx - build.width / 2, wy - build.height)
            if 46.4 <= t < 48.52:
                C.reg(
                    "sprite",
                    (wx - build.width / 2, wy - build.height, wx + build.width / 2, wy),
                    "shipyard",
                )
            if t < 48.52:
                art(
                    "wrk_weld" if t < 47.97 else "wrk_hammer",
                    161,
                    1150,
                    261,
                    alpha=1 - ramp(48.22, 48.52),
                )
            # Hook at (198, 85) in the 402 x 243 shipyard artwork.
            cx = wx - 3 * k
            hook = wy - 156 * k
            plate = hook + (7 + 60 * ramp(46.48, 47.65)) * k
            d.line((cx, hook - 2, cx, plate), C.INK, 4)
            d.rounded_rectangle(
                (cx - 49 * k, plate, cx + 49 * k, plate + 23 * k),
                5,
                "#7898a1",
                C.INK,
                4,
            )
            for i in range(15):
                a = i * 2.4
                r = 45 * ((t * 3 + i * 0.23) % 1)
                x = wx - 141 * k + math.cos(a) * r
                y = wy - 68 * k + math.sin(a) * r
                d.ellipse((x - 4, y - 4, x + 4, y + 4), C.YEL if i % 2 else "white")
            fade_from(b, ramp(46.1, 46.4) * (1 - ramp(48.52, 48.82)))
    if t >= 48.52:
        base = fr.copy() if t < 48.82 or 51.4 < t < 53.4 else None
        # Same waterway in both directions, with the endpoints inset by the hull length.
        f = np.linspace(0, 1, 41)
        path = np.column_stack(
            (
                wx + (vx - wx) * f,
                wy + (vy - wy) * f - 68 * np.sin(np.pi * f) * (1 + zoom),
            )
        )
        returning = t >= 53
        if returning:
            path = path[::-1]
        arc = np.r_[0, np.linalg.norm(np.diff(path, axis=0), axis=1).cumsum()]
        u = ramp(53.48, 54.65) if returning else ramp(49.58, 50.38)
        tip, j = C._sample(path, arc, arc[-1] * u)
        x, y = tip
        if t < 51.7 or t >= 53:
            pier(tx, rail, k)
            d.rectangle(
                (vx + 180 * k, vy - 66 * k, ex + 190 * k, vy - 34 * k),
                "#b87842",
                C.INK,
                3,
            )
            if u > 0 and t < 56:
                b = fr.copy() if t > 55.7 else None
                d.line([tuple(p) for p in path[: j + 1]] + [tuple(tip)], C.YEL, 6)
                fade_from(b, 1 - ramp(55.7, 56))
            if returning:
                load = ramp(54.91, 55.65)
                travel = ramp(55.7, 60.9)
                x += 315 * travel
                y -= 61 * travel
                boat(
                    x,
                    y,
                    240 * k,
                    t < 54.7,
                    shift=-290 * k * (1 - load),
                    sailing=0 < u < 1 or travel > 0,
                    cargo=t >= 54.7,
                )
                if t < 54.7:
                    wagons(wx - 410 * k, rail, k)
            else:
                boat(
                    x,
                    y,
                    240 * k,
                    shift=-330 * k * (1 - ramp(48.77, 49.34)),
                    sailing=0 < u < 1,
                    cargo=t < 50.38,
                )

            if not returning:
                if 48.52 <= t < 49.53:
                    art("wrk_proud", 161, 1150, 261, alpha=1 - ramp(49.23, 49.53))
                if 50.18 < t < 51.7:
                    b = fr.copy()
                    label(823, 1155, "VAN PIER", 42)
                    fade_from(b, ramp(50.18, 50.46) * (1 - ramp(51.4, 51.7)))
            fade_from(
                base, ramp(48.52, 48.82) * (1 - ramp(51.4, 51.7) + ramp(53.1, 53.4))
            )
        if 50.38 <= t < 53.15:
            # Roll along the level ramp before joining the geographic rail line.
            b = fr.copy()
            start = vx - 120 * k
            join = min(42, (ex - tx) * 0.065)
            line = np.array(
                [(start, vy - 66 * k), (ex + join, vy - 66 * k)]
                + list(map(xy, east[1:]))
            )
            arc = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
            dist = arc[1] * ramp(50.38, 51.4) + (arc[-1] - arc[1]) * ramp(51.4, 52.85)
            def wheel_y(cx, cy):
                level = vy - 66 * k
                blend = C.ease((cx - ex - 230 * k) / (180 * k))
                return cy + (level - cy) * (1 - blend) * (1 - ramp(51.4, 51.7))

            if t < 51.4:
                wagons(dist, 0, k, (line, arc))
            else:
                for i, n in enumerate(("wagon_box", "wagon_tank", "wagon_box")):
                    q, _ = C._sample(line, arc, dist + 83 * i * k)
                    art(n, q[0], wheel_y(*q), 44 * k)
            if 52.12 < t < 52.88:
                c = fr.copy()
                label(945, 1020, "IRAN", 54, C.YEL)
                label(350, 776, "TURKEY")
                fade_from(c, ramp(52.12, 52.4) * (1 - ramp(52.6, 52.88)))
            fade_from(b, 1 - ramp(52.85, 53.15))
        if 55.45 < t < OUTRO + 0.23:
            b = fr.copy()
            art("cap_salute", 858, 1260, 157)
            label(425, 1135, "LAKE VAN")
            C.swarm(
                fr,
                cam,
                [(42.17, 39.03), (43.65, 39.1)],
                "gull",
                3,
                t - 55.45,
                0.38,
                0.2,
                0.22,
                2,
            )
            fade_from(b, ramp(55.45, 55.75) * (1 - ramp(OUTRO - 0.07, OUTRO + 0.23)))
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=["drv_wave", "cap_salute", "wrk_proud"])
        return fr.convert("RGB")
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
    from scipy.signal import butter, sosfilt

    bed = s.buf.copy()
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
    s.buf[:] = bed + 0.5 * sosfilt(butter(4, 3500, fs=s.SR, output="sos"), s.buf - bed)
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
        s.add("tick", count + 0.96 * (1 - (1 - i / 10) ** (1 / 3)), 0.46, d=0.019)
    s.add("ding", count + 0.96, 0.31)
    s.add("whoosh", WT("neither") - 0.28, 0.51)
    s.add("scratch", WT("Workers"), 0.23, d=1.46)
    for at in [48, 48.36, 48.72]:
        s.add("clash", at, 0.105)
        s.add("thud", at, 0.12)
    s.add("splash", 48.72, 0.23)
    # Crossfade the cyclic wave bed to steady filtered water before the chime.
    tail = int((OUTRO - 0.6) * s.SR)
    age = np.arange(len(s.buf) - tail) / s.SR
    blend = np.minimum(age / 0.6, 1)
    water = s.lp(s.lp(s.r.standard_normal(len(age)), 60), 40) * 0.075
    s.buf[tail:] = (
        s.buf[tail:] * (1 - blend)
        + water * blend * np.minimum(1, 1.2 * (1 - age / age[-1])) ** 2
    )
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

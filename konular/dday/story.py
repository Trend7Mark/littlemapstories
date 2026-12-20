"""D-Day | Little Map Stories. All map positions are longitude, latitude."""

import os, sys, math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from shapely.geometry import Point
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
import lms.core as C

S = C.Story(HERE)
WT = S.WT
TOTAL = S.total = math.ceil(C.sf.info(S.voice).duration * C.FPS) / C.FPS
C.CAP_Y = 1420
i = S.tokens.index("June")
split = WT("sixth", end=True)
C.WORDS = (
    S.words[:i]
    + [(WT("June"), split, "June 6,"), (split, WT("forty-four", end=True), "1944.")]
    + S.words[i + 4 :]
)
ALLIED = (78, 180, 102)
V = C.V
V.STORY = {"United Kingdom": ALLIED}
V.PAL = [(209, 132, 123)]
V.GREEN[:] = (217, 153, 137)
V.DEEP[:] = (32, 129, 183)
V.SHAL[:] = (52, 179, 202)
V.FOAM[:] = (172, 237, 240)
V.INKC[:] = (36, 58, 79)
C.setup_map(-6, 4, 54, 46)
A = (-0.95, 50.08, 3.65)
B = (-0.69, 49.415, 1.42)
GOLD = (-0.62, 49.36, 0.22)
views = [
    (0, A),
    (18.15, A),
    (19.65, B),
    (22.85, B),
    (24.25, A),
    (29.25, A),
    (30.55, B),
    (43.48, B),
    (44.55, A),
    (45.86, A),
    (46.96, GOLD),
    (48.63, GOLD),
    (49.66, B),
    (52.23, B),
    (53.2, A),
    (TOTAL, A),
]
C.KEYS[:] = [(t, *v, "ease") for t, v in views]
C.LIVE["on"] = False
beaches = [
    (-1.22, 49.415),
    (-0.88, 49.37),
    (-0.555, 49.344),
    (-0.45, 49.337),
    (-0.265, 49.3),
]
ports = [(-1.95, 50.7), (-1.39, 50.89), (-1.1, 50.79), (-0.98, 50.78), (-0.74, 50.76)]
routes = [
    [ports[0], (-1.9, 50.53), (-1.55, 50.1), (-1.1, 49.72), beaches[0]],
    [
        ports[1],
        (-1.31, 50.79),
        (-1.57, 50.65),
        (-1.62, 50.52),
        (-1.12, 50.08),
        beaches[1],
    ],
    [ports[2], (-0.94, 50.68), (-0.94, 50.48), (-0.69, 50.1), beaches[2]],
    [ports[3], (-0.76, 50.55), (-0.23, 50.05), beaches[3]],
    [ports[4], (-0.43, 50.51), (0.19, 50.04), beaches[4]],
]
names = "UTAH OMAHA GOLD JUNO SWORD".split()
hits = [WT(n) for n in names]
harbours = [beaches[1], (-0.62, 49.34)]
booms = [
    (34.53, 165),
    (35.63, 380),
    (36.87, 580),
    (38.23, 752),
    (39.21, 890),
    (40.86, 674),
]


def ramp(t, a, b):
    return C.ease((t - a) / (b - a))


def mood(t):
    storm = ramp(t, 7, 8.4) - ramp(t, 13.7, 15)
    night = ramp(t, 15.8, 17.7) - ramp(t, 22.8, 25.4)
    return dict(
        saturation=0.94,
        brightness=1 - 0.14 * storm - 0.16 * night,
        tint=(22, 43, 108),
        amount=0.12 * storm + 0.19 * night,
    )


C.LIVE["mood"] = mood


@lru_cache(3)
def ground(view):
    return V.ground(C.Cam(*view))


def label(fr, x, y, txt, size=48, col=C.CREAM):
    d = ImageDraw.Draw(fr)
    kw = dict(font=C.nunito(size), anchor="mm", stroke_width=max(3, size // 11))
    d.text((x, y), txt, fill=col, stroke_fill=C.INK, **kw)
    C.reg("label", d.textbbox((x, y), txt, **kw), txt)


@lru_cache(120)
def icon(name, h, flip=False):
    im = C.spr(name)
    im = im.resize((round(h * im.width / im.height), h), Image.Resampling.LANCZOS)
    return ImageOps.mirror(im) if flip else im


def art(fr, name, x, foot, h, flip=False):
    if h >= 4:
        C.sprite_at(
            fr, icon(name, round(h), flip), x, foot, h, shadow=False, label=name
        )


def title(fr, t, a, b, k, m):
    C.headline(fr, k, m, t - a, b - a, 275)


def packed(fr, t):
    end = t > 50
    if not end:
        title(fr, t, -0.4, 3.45, "D-DAY", "HOW DO YOU PACK A HARBOUR?")
    elif t < 54.9:
        title(fr, t, 52.59, 54.9, "REMEMBER", "THAT HARBOUR?")
    elif t < 55.72:
        title(fr, t, 54.86, 55.72, "WE PACKED", "TWO!")
    elif t < 57.35:
        title(fr, t, 55.7, 57.35, "SOME ASSEMBLY", "REQUIRED!")
    else:
        title(fr, t, 57.3, 59.03, "WHICH WAR SHOULD", "WE MAP NEXT?")
    x = 502 + 25 * math.sin(t * 4)
    h = 432 + 22 * math.sin(t * 6) + 50 * math.sin(math.pi * ramp(t, 0.68, 1.28))
    foot = 1090 + 25 * math.sin(t * 5)
    # The case and its protruding block move as one prop.
    case = icon("suitcase", round(h)).copy()
    # Slide the block behind the leather front as the traveller tries to shut it.
    squeeze = (
        (
            ramp(t, 52.6, 52.81)
            - ramp(t, 52.81, 53.57)
            + ramp(t, 57.44, 58.41)
            - ramp(t, 58.41, 59.05)
        )
        if end
        else ramp(t, 0.42, 0.85) - ramp(t, 0.85, 1.45)
    )
    if squeeze:
        w, H = case.size
        cut = round(H * 0.53)
        front = case.crop((0, cut, w, H))
        top = case.crop((0, 0, w, cut))
        case = Image.new("RGBA", (w, H))
        case.alpha_composite(top, (0, round(0.183 * H * squeeze)))
        case.alpha_composite(front, (0, cut))
    C.sprite_at(fr, case, x, foot, h, shadow=False, label="France")
    label(fr, 510, 1290, "NORMANDY", 54)
    if end:
        p = ramp(t, 54.66, 55.12) - ramp(t, 57, 57.64)
        explode = ramp(t, 55.73, 56.38)
        for side in [-1, 1]:
            if p > 0.01:
                pier = x + side * p * (300 + 46 * explode)
                top = foot - 530 * p
                d = ImageDraw.Draw(fr)
                for step in range(6):
                    z = top + (33 + step * 13 + explode * step * 8) * p
                    d.rectangle(
                        (pier - 14 * p, z, pier + 14 * p, z + 13 * p),
                        (255, 188, 99),
                        C.INK,
                        2,
                    )
            for j in [-1, 0, 1]:
                cx = x + side * p * (300 + 46 * explode) + j * p * (76 + 12 * explode)
                cy = foot - 530 * p + abs(j) * p * (30 + 80 * explode)
                if p > 0.01:
                    im = icon("caisson", max(5, round(38 * p))).rotate(
                        -j * (56 + 24 * explode), expand=True
                    )
                    C.paste(fr, im, cx - im.width / 2, cy - im.height / 2)
        if 55.84 < t < 57.46:
            w = round(128 * (ramp(t, 55.84, 56.2) - ramp(t, 57.12, 57.46)))
            d = ImageDraw.Draw(fr)
            for side in [-1, 1]:
                l = 510 + min(0, w * side)
                d.rectangle((l, 428, l + w, 574), C.CREAM, C.INK, 4)
                if w > 85:
                    d.text(
                        (l + 12, 435),
                        "1" if side < 0 else "2",
                        font=C.nunito(28),
                        fill=C.INK,
                    )
                    for j in range(3):
                        d.rectangle(
                            (
                                l + 21 + j * 29,
                                510 + (j % 2) * 30 * (side < 0),
                                l + 48 + j * 29,
                                526 + (j % 2) * 30 * (side < 0),
                            ),
                            outline=C.BLU,
                            width=3,
                        )


def waves(fr, t, rough=1):
    d = ImageDraw.Draw(fr)
    for j in range(3):
        for i in range(4):
            x = 110 + 245 * i + 22 * math.sin(t * 3 + j)
            y = 795 + 128 * j + 15 * math.sin(i + t * 4)
            d.line(
                [
                    (x + k, y + rough * math.sin(k * 0.078 + t * 5) * 9)
                    for k in range(120)
                ],
                (147, 222, 244),
                6,
            )


def weather(fr, t, cam):
    label(fr, 530, 513, "BRITAIN", 62)
    label(fr, 500, 1295, "FRANCE", 54)
    waves(fr, t, 1 + ramp(t, 8, 10))
    for path in routes:
        C.march_path(fr, cam, path, prog=ramp(t, 4.9, 6.72), w=6, dash_phase=t * 55)
    if t < 7.5:
        title(fr, t, 3.44, 7.48, "THE ALLIES", "READY TO CROSS")
        for j, name in enumerate(["us_wave", "uk_thumb", "ca_run", "us_point"]):
            im = icon(name, 104)
            C.swarm(
                fr,
                cam,
                [(-2.78 + j * 0.79, 50.76), (-1.87 + j * 0.79, 50.76)],
                im,
                3,
                t - 2.68,
                0.17,
                0.26,
                1,
                j,
            )
        label(fr, 530, 944, "ENGLISH CHANNEL", 55)
        return
    if t < 9.38:
        title(fr, t, 7.42, 9.38, "THE WEATHER", "OTHER PLANS…")
    elif t < 12.6:
        title(fr, t, 9.32, 12.6, "D-DAY DELAYED", "24 HOURS")
    else:
        title(fr, t, 12.55, 16.25, "THE FORECAST", "A SHORT BREAK")
    p = ramp(t, 13.63, 14.65)
    if p:
        art(fr, "sun_cloud", 535, 905, 245 * p)
    for side in [-1, 1]:
        art(
            fr,
            "storm_cloud",
            535 + side * (175 + 139 * p),
            955 + 18 * math.sin(t * 4 + side),
            324 - 92 * p,
        )
    d = ImageDraw.Draw(fr)
    for j in range(88):
        x = 164 + (j * 151 + j * j * 13) % 745
        y = 901 + (j * 77.17 + j * j * 2.89 + t * 660) % 230
        if abs(x - 530) > p * 300 and (x > 325 or y < 961):
            d.line((x, y, x - 11, y + 29), (172, 221, 255), 4)
    art(fr, "fc_happy" if p > 0.52 else "fc_worried", 212, 1258, 285)


def fleet(fr, t, cam, tow=False):
    d = ImageDraw.Draw(fr)
    if tow:
        title(fr, t, 43.93, 46.51, "TUGBOATS", "ACROSS IN PIECES")
    elif t < 19:
        title(fr, t, 16.22, 18.83, "D-DAY", "6 JUNE 1944")
    else:
        title(fr, t, 23.49, 29.45, "ENGLISH CHANNEL", "THOUSANDS OF SHIPS")
    if t < 18.25 or 24.15 < t < 29.32 or 44.55 < t < 45.86:
        label(fr, 540, 515, "BRITAIN", 60)
        label(fr, 478, 1320, "NORMANDY", 51)
    lanes = []
    for i, route in enumerate(routes):
        if tow:
            if i not in (1, 3):
                continue
            route = route[:-1] + [harbours[i // 2]]
        C.march_path(fr, cam, route, w=6, dash_phase=t * 65)
        if tow or i in (0, 2, 4):
            lanes.append((i, route))
    for i, route in lanes:
        path, arc = C._route(cam, route, True)

        def pos(k):
            return C._sample(path, arc, max(0.001, min(0.999, k)) * arc[-1])[0]

        if tow:
            k = 0.47 + 0.42 * ramp(t, 44.08, 46.17)
            x, y = pos(k)
            a, b = pos(k - 0.24)
            d.line((a, b, x, y), C.INK, 7)
            art(fr, "caisson", a, b + 27, 54)
            art(fr, "tugboat", x, y + 46, 112, x < a)
        else:
            lead = 0.36 + 0.055 * (t - 16) if t < 20 else 0.57 + 0.052 * (t - 23)
            for j in range(2):
                k = lead - 0.32 * j - (0.125 if i != 2 else 0)
                if k < 0.19:
                    continue
                x, y = pos(k)
                dx, dy = pos(k + 0.012) - pos(k - 0.012)
                # Side views pitch toward the destination without turning upside down.
                west = dx < 0
                cargo = (i // 2 + j) % 2 == 0
                name = "cargo_ship" if cargo else "landing_craft"
                pitch = 0.36 * math.degrees(math.atan2(dy, abs(dx)))
                ship = icon(name, 90 if cargo else 74, west).rotate(
                    pitch if west else -pitch, Image.Resampling.BICUBIC, expand=True
                )
                y += 5 * math.sin(4 * t + i + j)
                left, top = x - ship.width / 2, y - ship.height / 2
                C.paste(fr, ship, left, top)
                a, b, c, e = ship.getbbox()
                C.reg("ship", (left + a, top + b, left + c, top + e), name)
    if 27.82 < t < 29.46:
        sign = Image.new("RGBA", (124, 177))
        d = ImageDraw.Draw(sign)
        d.line((62, 95, 62, 176), C.INK, 10)
        d.rounded_rectangle((4, 4, 119, 119), 16, (27, 83, 193), "white", 7)
        d.text((62, 58), "P", font=C.nunito(91), anchor="mm", fill="white")
        C.paste(fr, sign.rotate(13 * math.sin(10 * t), expand=True), 187, 682)


def airborne(fr, t, cam):
    title(fr, t, 18.71, 23.53, "BEFORE DAWN", "NORMANDY")
    for i in range(32):
        x = 45 + i * 337 % 990
        y = 415 + i * 79 % 352
        C._star(ImageDraw.Draw(fr), x, y, 11 + 4 * math.sin(i + t * 4), 0, C.CREAM)
    for i, (lon, lat) in enumerate(
        [(-1.285, 49.375), (-1.1, 49.267), (-0.425, 49.224), (-0.246, 49.24)]
    ):
        ds = t - 19.25 - 0.19 * i
        if ds <= 0:
            continue
        x, y = C.scr(cam, lon, lat)
        k = ramp(ds, 0, 2.19)
        x += 11 * math.sin(ds * 4) * (1 - k)
        y -= 540 * (1 - k)
        h = [169, 172, 178, 163][i]
        if k < 1:
            art(fr, "para_float", x, y, h * C.eback(ds / 0.33))
        else:
            art(fr, "para_land", x, y, 96)
    label(fr, 507, 1296, "FRANCE", 52)


def flag(fr, x, y, kind):
    if kind == "UK":
        C.flag(fr, x, y, "uk", 1.45)
        return
    tile = Image.new("RGBA", (69, 100))
    draw_ensign(tile, 3, 96, kind)
    C.paste(fr, tile.resize((108, 156), Image.Resampling.LANCZOS), x, y - 156)
    C.reg("flag", (x, y - 156, x + 108, y), kind)


def draw_ensign(fr, x, y, kind):
    # US 48-star flag and Canadian Red Ensign, reduced to beach-marker scale.
    d = ImageDraw.Draw(fr)
    red = (201, 36, 51)
    navy = (21, 47, 108)
    d.line((x, y, x, y - 96), C.INK, 5)
    y -= 95
    d.rectangle((x, y, x + 64, y + 40), red, C.INK, 2)
    if kind == "US":
        for i in range(6):
            d.rectangle((x + 1, y + 4 + 6 * i, x + 62, y + 6 + 6 * i), "white")
        d.rectangle((x + 1, y + 1, x + 29, y + 21), navy)
        for i in range(48):
            d.point((x + 3 + 3 * (i % 8), y + 3 + 3 * (i // 8)), "white")
    else:
        d.rectangle((x + 1, y + 1, x + 32, y + 21), navy)
        for a, b in [(1, 21), (21, 1)]:
            d.line((x + 1, y + a, x + 32, y + b), "white", 3)
        for c, w in [("white", 7), (red, 4)]:
            d.line((x + 1, y + 11, x + 32, y + 11), c, w)
            d.line((x + 16, y + 1, x + 16, y + 21), c, w)
        d.polygon(
            [
                (x + 39, y + 15),
                (x + 55, y + 15),
                (x + 54, y + 29),
                (x + 47, y + 34),
                (x + 40, y + 29),
            ],
            "white",
        )
        d.rectangle((x + 41, y + 17, x + 53, y + 23), navy)
        d.ellipse((x + 44, y + 25, x + 50, y + 30), red)



def landings(fr, t, cam):
    d = ImageDraw.Draw(fr)
    if t < 31.46:
        title(fr, t, 29.47, 31.46, "SO WHERE DID", "THEY LAND?")
    elif t < 34.94:
        title(fr, t, 31.43, 34.94, "WEST TO EAST", "COUNT THE BEACHES")
    count = sum(t >= a for a in hits)
    if count:
        C.counter(
            fr,
            525,
            279,
            max(1, count - 1),
            count,
            t - hits[count - 1],
            0.14,
            prefix="BEACHES  ",
        )
    label(fr, 496, 1328, "NORMANDY", 53)
    if 32.45 <= t < 34.49:
        x = 89 + 800 * ramp(t, 32.45, 33.63)
        d.line((89, 452, x, 452), C.YEL, 8)
        d.polygon([(x, 435), (x + 26, 452), (x, 469)], C.YEL)
    # Ripples remain offshore through the west-to-east count.
    for j in range(12):
        x = 188 + j * 137 % 798
        y = 500 + j * 59 % 142
        d.line(
            [(x + k, y + 5 * math.sin(0.13 * k + 4 * t + j)) for k in range(73)],
            (129, 219, 244),
            4,
        )
    for i, pt in enumerate(beaches):
        x, y = C.scr(cam, *pt)
        u = [103, 308, 513, 698, 903][i]
        if t < 30.43:
            continue
        d.line((u, 829, x, y), C.CREAM, 5)
        C.dot(fr, x, y, 13)
        if i >= count:
            label(fr, u, 737 + 10 * math.sin(t * 5 + i), "?", 98, C.YEL)
            continue
        ds = t - hits[i]
        kind = ["US", "US", "UK", "CANADA", "UK"][i]
        label(fr, u, 711, names[i], 51, C.YEL)
        label(fr, u, 779, kind, 43)
        flag(fr, u - 50, 656, kind)
        if i != 1:
            soldier, center, foot = {
                0: ("us_wade", 217, 1234),
                2: ("uk_thumb", 480, 1262),
                3: ("ca_cheer", 668, 1268),
                4: ("uk_tea", 866, 1282),
            }[i]
            art(fr, soldier, center, foot, 228 * ramp(ds, 0, 0.28))
        for a in range(8):
            r = C.cl(ds / 0.59)
            if r < 1:
                cx = x + math.cos(a * 2.4) * 62 * r
                cy = y - (48 + 7 * a) * math.sin(math.pi * r)
                d.ellipse((cx - 6, cy - 8, cx + 6, cy + 8), "white")


def harbour(fr, t, cam):
    title(fr, t, 41.99, 44.07, "AFTER D-DAY", "MULBERRY HARBOURS")
    for i, pt in enumerate(harbours):
        x, y = C.scr(cam, *pt)
        if t > 43.7:
            continue
        u = 290 + 468 * i
        label(fr, u, 587, "HARBOUR", 61, C.YEL)
        ImageDraw.Draw(fr).line((u, 641, x, y - 157), C.CREAM, 5)
        for j in range(5):
            angle = (j - 2) * math.pi / 5
            progress = ramp(t, 42 + j * 0.11, 42.42 + j * 0.11)
            block = icon("caisson", 25).rotate(-math.degrees(angle), expand=True)
            cx = x + 78 * math.sin(angle)
            cy = y - 63 - 83 * math.cos(angle) - 104 * (1 - progress)
            left, top = cx - block.width / 2, cy - block.height / 2
            C.paste(fr, block, left, top)
        C.reg("harbour", (x - 94, y - 270, x + 94, y - 52), names[i + 1])
    label(fr, 503, 1272, "NORMANDY", 55)


def assemble(fr, t, cam):
    if t < 46.48:
        return
    title(fr, t, 46.42, 49.19, "GOLD BEACH", "ARROMANCHES")
    x, y = C.scr(cam, *harbours[1])
    d = ImageDraw.Draw(fr)
    k = ramp(t, 47.33, 48.44)
    for j in range(round(17 * k)):
        z = y - j * 16
        d.rectangle(
            (x - 29, z - 17, x + 29, z), fill=(234, 177, 103), outline=C.INK, width=3
        )
    for i in range(5):
        p = ramp(t, 46.52 + 0.23 * i, 47.35 + 0.23 * i)
        angle = (i - 2) * math.pi / 6
        block = icon("caisson", 52).rotate(-math.degrees(angle), expand=True)
        cx = x + 242 * math.sin(angle)
        cy = y - 140 - 239 * math.cos(angle) - 340 * (1 - p)
        C.paste(fr, block, cx - block.width / 2, cy - block.height / 2)
    art(fr, "eng_rope", 283, 1261, 263 * ramp(t, 46.74, 46.96))
    art(
        fr,
        "eng_proud" if t > 48.24 else "eng_wrench",
        735,
        1263 + 8 * math.sin(19 * t),
        263 * ramp(t, 46.74, 46.96),
    )
    if k > 0.6:
        art(fr, "crates", x, y - 245 + 210 * (k - 0.6), 91)


def supplies(fr, t, cam):
    title(fr, t, 49.12, 52.96, "SUPPLIES ASHORE", "THE FOOTHOLD GROWS")
    p = ramp(t, 49.35, 52.3)
    if p:
        # Clip the spreading beachheads to Natural Earth's actual French coastline.
        front = unary_union([Point(*pt).buffer(0.012 + 0.184 * p) for pt in beaches])
        C.fill(fr, cam, front.intersection(france()), ALLIED, 0.97)
    for pt in harbours:
        x, y = C.scr(cam, *pt)
        for j in range(3):
            C.paste(fr, icon("caisson", 21), x - 78 + j * 51, y - 49 + abs(j - 1) * 12)
    for i, pt in enumerate(beaches):
        x, y = C.scr(cam, *pt)
        C.dot(fr, x, y)
    for i in range(3):
        for j in range(3):
            k = (t - 49.1 - j * 0.68 - i * 0.21) / 1.98
            if not 0 < k < 1:
                continue
            x, y = C.scr(cam, -0.62 + (i - 1) * (0.045 + 0.22 * k), 49.34 - 0.191 * k)
            sz = math.sin(math.pi * k) ** 0.38 * (1 - ramp(t, 52.16, 52.43))
            if sz < 0.12:
                continue
            d = ImageDraw.Draw(fr)
            for side in [-1, 1]:
                a = x + side * 22 * sz
                d.ellipse((a - 10 * sz, y - 9 * sz, a + 10 * sz, y + 10 * sz), C.INK)
            d.rectangle(
                (x - 35 * sz, y - 23 * sz, x + 35 * sz, y - 4 * sz), ALLIED, C.INK, 3
            )
            im = icon("crates", max(3, round(63 * sz)))
            C.paste(fr, im, x - im.width / 2, y - 17 * sz - im.height)
    art(fr, "eng_crate", 214, 1285, 240)


@lru_cache(None)
def france():
    return V.countries(["France"])["France"]


def frame(t, audit=False):
    C.REG.clear()
    cam = C.camera(t)
    C.NOW.update(t=t, cam=cam)
    fixed = next(
        (v for (a, v), (b, w) in zip(views, views[1:]) if a <= t <= b and v == w), None
    )
    if audit:
        fr = Image.new("RGBA", (1080, 1920))
    else:
        fr = C.grade(ground(fixed) if fixed else V.ground(cam), C.LIVE["mood"](t))
    if t < 3.48 or t >= 52.83:
        packed(fr, t)
    elif t < 16.24:
        weather(fr, t, cam)
    elif t < 18.81:
        fleet(fr, t, cam)
    elif t < 23.23:
        airborne(fr, t, cam)
    elif t < 29.48:
        fleet(fr, t, cam)
    elif t < 42:
        landings(fr, t, cam)
    elif t < 44.07:
        harbour(fr, t, cam)
    elif t < 46.14:
        fleet(fr, t, cam, True)
    elif t < 49.11:
        assemble(fr, t, cam)
    else:
        supplies(fr, t, cam)
    cap = Image.new("RGBA", fr.size)
    C.caption(cap, t)
    if cap.getbbox():
        dx = min(0, 928 - cap.getbbox()[2])
        fr.alpha_composite(cap, (dx, 0))
        kind, txt, (a, b, c, d) = C.REG[-1]
        C.REG[-1] = (kind, txt, (a + dx, b, c + dx, d))
    fr = fr.convert("RGB")
    if t > TOTAL - 0.32:
        regs = C.REG.copy()
        fr = Image.blend(fr, frame(0, audit), ramp(t, TOTAL - 0.32, TOTAL - 1 / C.FPS))
        C.REG[:] = regs
    return fr


def audio():
    s = C.Sfx(TOTAL)
    s.add("waves", 3.55, 0.32, d=48.95)
    s.add("wind", 7.32, 0.38, d=8)
    s.add("waves", 8, 0.33, d=6)

    def mix(at, sig):
        i = int(s.SR * at)
        s.buf[i : i + len(sig)] += sig

    u = s.T(6.85)
    mix(7.48, 0.012 * s.r.standard_normal(len(u)) * np.sin(np.pi * u / 6.85))
    for at in [0.7, 54.96]:
        s.add("boing", at, 0.24)
    for at in [3.28, 18, 22.91, 29.14, 43.53, 45.92, 48.64, 52.06]:
        s.add("whoosh", at, 0.32)
    for at, d, f, g in [(18.52, 5.23, 84, 0.019), (44.19, 0.85, 151, 0.037)]:
        u = s.T(d)
        ph = math.tau * f * (u + 0.004 * np.sin(3 * u))
        mix(
            at,
            g
            * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.24 * np.sin(3 * ph))
            * np.sin(np.pi * u / d) ** 0.6
            * (1 + 0.19 * np.sin(133 * u)),
        )
    for at in hits:
        s.add("tick", at, 0.34, d=0.016)
        s.add("splash", at + 0.08, 0.19)
    for j, (at, _) in enumerate(booms):
        s.add("boom", at, [0.13, 0.09, 0.12, 0.08, 0.14, 0.1][j])
    for at in np.arange(46.73, 48.59, 0.32):
        s.add("thud", at, 0.14)
        s.add("clash", at, 0.085)
    s.add("ding", 14.58, 0.16)
    s.add("pop", 28.79, 0.29)
    s.add("scratch", 55.95, 0.17, d=0.91)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(
        S,
        (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame,
        audio,
        "dday",
    )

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
VOICE_END = C.sf.info(S.voice).duration
OUTRO = VOICE_END + 0.25
TOTAL = S.total = math.ceil((OUTRO + C.OUTRO_DURATION) * C.FPS) / C.FPS
C.CAP_Y = 1420
# Compensate for the measured loudness offset of this narration in both exports.
C.MIX = C.MIX.replace("48000[a]", "48000,volume=0.6dB[a]")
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
    (46.76, GOLD),
    (48.63, GOLD),
    (49.66, B),
    (52.23, B),
    (53.2, A),
    (OUTRO, A),
    (OUTRO + 0.9, (*A[:2], A[2] * 1.065)),
    (TOTAL, (*A[:2], A[2] * 1.065)),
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


def packed_title(fr, t):
    end = t > 50
    if not end:
        title(fr, t, -0.4, 3.45, "D-DAY", "HOW DO YOU PACK A HARBOUR?")
    elif t < 54.4:
        title(fr, t, 52.83, 54.4, "REMEMBER", "THAT HARBOUR?")
    elif t < 55.72:
        title(fr, t, 54.4, 55.72, "WE PACKED", "TWO!")
    elif t < 57.35:
        title(fr, t, 55.72, 57.35, "SOME ASSEMBLY", "REQUIRED!")
    else:
        title(fr, t, 57.35, 59.3, "WHICH WAR SHOULD", "WE MAP NEXT?")


def packed(fr, t):
    end = t > 50
    settle = 1 - ramp(t, 58.36, 58.83)
    x = 502 + 25 * math.sin(t * 4) * settle
    h = (
        432
        + 22 * math.sin(t * 6) * settle
        + 50 * math.sin(math.pi * ramp(t, 0.68, 1.28))
    )
    foot = 1090 + 25 * math.sin(t * 5) * settle
    # The case and its protruding block move as one prop.
    case = icon("suitcase", round(h)).copy()
    # Slide the block behind the leather front as the traveller tries to shut it.
    squeeze = (
        (
            ramp(t, 52.6, 52.81)
            - ramp(t, 52.81, 53.57)
            + ramp(t, 57.44, 58.41)
            - ramp(t, 58.41, 58.83)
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
            pages = Image.new("RGBA", fr.size)
            d = ImageDraw.Draw(pages)
            for side in [-1, 1]:
                l = 510 + min(0, w * side)
                d.rectangle((l, 428, l + w, 574), C.CREAM, C.INK, 4)
                if w > 85:
                    blank = pages.copy()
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
                    pages.paste(Image.blend(blank, pages, ramp(w, 85, 122)))
            fr.alpha_composite(C.fade(pages, ramp(w, 0, 35)))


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
        if t > 7.35:
            base = fr.copy()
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
        if t > 7.35:
            fr.paste(Image.blend(fr, base, ramp(t, 7.35, 7.50)))
        return
    if t < 9.38:
        title(fr, t, 7.50, 9.38, "THE WEATHER", "OTHER PLANS…")
    elif t < 12.6:
        title(fr, t, 9.32, 12.6, "D-DAY DELAYED", "24 HOURS")
    else:
        title(fr, t, 12.55, 16.25, "THE FORECAST", "A SHORT BREAK")
    if t < 7.65:
        base = fr.copy()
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
    pose(fr, "fc_worried", "fc_happy", 212, 1258, 285, ramp(p, 0.42, 0.62))
    if t < 7.65:
        fr.paste(Image.blend(base, fr, ramp(t, 7.50, 7.65)))


def pose(fr, first, second, x, foot, h, progress, final_height=None):
    final_height = final_height or h
    if progress <= 0 or progress >= 1:
        art(fr, second if progress else first, x, foot, final_height if progress else h)
        return
    a, b = icon(first, round(h)), icon(second, round(final_height))
    w = max(a.width, b.width)

    def centered(im):
        layer = Image.new("RGBA", (w, a.height))
        layer.paste(im, ((w - im.width) // 2, a.height - im.height))
        return layer

    C.sprite_at(
        fr,
        Image.blend(centered(a), centered(b), progress),
        x,
        foot,
        h,
        shadow=False,
        label=first,
    )


def fleet(fr, t, cam, tow=False):
    d = ImageDraw.Draw(fr)
    if tow:
        title(fr, t, 44.1, 46.6, "TUGBOATS", "ACROSS IN PIECES")
    elif t < 19:
        title(fr, t, 16.24, 18.81, "D-DAY", "6 JUNE 1944")
    else:
        title(fr, t, 23.49, 29.45, "ENGLISH CHANNEL", "THOUSANDS OF SHIPS")
    labels = (
        1
        - ramp(t, 18.05, 18.25)
        + ramp(t, 24.15, 24.35)
        - ramp(t, 29.12, 29.32)
        + ramp(t, 44.55, 44.75)
        - ramp(t, 45.66, 45.86)
    )
    if labels:
        base = fr.copy()
        label(fr, 540, 515, "BRITAIN", 60)
        label(fr, 478, 1320, "NORMANDY", 51)
        fr.paste(Image.blend(base, fr, labels))
    if tow:
        # Keep the tow in screen space as the map zooms beneath it.
        cam = C.Cam(*A) if t >= 45.86 else cam
        base = fr.copy()
    lanes = []
    for i, route in enumerate(routes):
        if tow:
            if i not in (1, 3):
                continue
            route = route[:-1] + [harbours[i // 2]]
        if not tow or t < 45.86:
            C.march_path(fr, cam, route, w=6, dash_phase=t * 65)
        if tow or i in (0, 2, 4):
            lanes.append((i, route))
    if tow and 45.70 < t < 45.86:
        fr.paste(Image.blend(fr, base, ramp(t, 45.70, 45.86)))
    for i, route in lanes:
        path, arc = C._route(cam, route, True)

        def pos(k):
            return C._sample(path, arc, max(0.001, min(0.999, k)) * arc[-1])[0]

        if tow:
            k = 0.47 + 0.42 * ramp(t, 44.1, 45.86)
            x, y = pos(k)
            a, b = pos(k - 0.24)
            a, b = staging(i, t, a, b)
            x += (a - x) * 0.35 * ramp(t, 45.86, 46.56)
            y += (b + 145 - y) * ramp(t, 45.86, 46.56)
            d.line((a, b, x, y), C.INK, 7)
            pitch = 9 * math.tanh((x - a) / 90)
            tug = icon("tugboat", 112).rotate(
                -pitch, Image.Resampling.BICUBIC, expand=True
            )
            C.paste(fr, tug, x - tug.width / 2, y - tug.height / 2)
            C.reg(
                "sprite",
                (x - tug.width * 0.45, y - 56, x + tug.width * 0.45, y + 56),
                "tugboat",
            )
            if t < 45.86:
                art(fr, "caisson", a, b + 27, 54)
        else:
            lead = 0.36 + 0.055 * (t - 16) if t < 20 else 0.57 + 0.052 * (t - 23)
            for j in range(2):
                k = lead - 0.32 * j - (0.125 if i != 2 else 0)
                if k <= 0.19 or (t < 20 and j == 1):
                    continue
                x, y = pos(k)
                dx, dy = pos(k + 0.05) - pos(k - 0.05)
                # Side views pitch toward the destination without turning upside down.
                cargo = (i // 2 + j) % 2 == 0
                name = "cargo_ship" if cargo else "landing_craft"
                pitch = 0.36 * math.degrees(math.atan2(dy, abs(dx)))
                ship = icon(name, 90 if cargo else 74).rotate(
                    -pitch, Image.Resampling.BICUBIC, expand=True
                )
                y += 5 * math.sin(4 * t + i + j)
                left, top = x - ship.width / 2, y - ship.height / 2
                C.paste(fr, C.fade(ship, ramp(k, 0.19, 0.207)), left, top)
                a, b, c, e = ship.getbbox()
                C.reg("ship", (left + a, top + b, left + c, top + e), name)
    if tow:
        fr.paste(Image.blend(base, fr, 1 - ramp(t, 46.32, 46.66)))
    if 28.65 < t < 29.46:
        sign = Image.new("RGBA", (124, 177))
        d = ImageDraw.Draw(sign)
        d.line((62, 95, 62, 176), C.INK, 10)
        d.rounded_rectangle((4, 4, 119, 119), 16, (27, 83, 193), "white", 7)
        d.text((62, 58), "P", font=C.nunito(91), anchor="mm", fill="white")
        scale = ramp(t, 28.65, 28.79) - ramp(t, 29.22, 29.46)
        sign = sign.resize(
            (max(1, round(124 * scale)), max(1, round(177 * scale))),
            Image.Resampling.LANCZOS,
        )
        sign = sign.rotate(13 * math.sin(10 * t), expand=True)
        C.paste(fr, sign, 260 - sign.width / 2, 869 - sign.height)


def airborne(fr, t, cam):
    title(fr, t, 18.81, 23.23, "BEFORE DAWN", "NORMANDY")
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
        landed = ramp(ds, 2.04, 2.19)
        pose(fr, "para_float", "para_land", x, y, h * C.eback(ds / 0.33), landed, 96)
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
    if t >= hits[0] - 0.14:
        font = C.nunito(112)
        kw = dict(font=font, fill=C.YEL, stroke_width=6, stroke_fill=C.INK)
        left = 525 - font.getlength("BEACHES  5") / 2
        prefix = Image.new("RGBA", (660, 128))
        ImageDraw.Draw(prefix).text((8, 64), "BEACHES", anchor="lm", **kw)
        C.paste(fr, C.fade(prefix, ramp(t, hits[0] - 0.14, hits[0])), left - 8, 215)
        window = Image.new("RGBA", (100, 128))
        pen = ImageDraw.Draw(window)
        roll = ramp(t, hits[count] - 0.14, hits[count]) if count < 5 else 0
        for n in (count, count + 1):
            if 1 <= n <= 5:
                pen.text((50, 64 + 128 * (n - count - roll)), str(n), anchor="mm", **kw)
        right = left + font.getlength("BEACHES  ") + 84
        C.paste(fr, window, right - 100, 215)
        C.reg("bigtext", (left, 215, right, 343), "BEACHES")
    label(fr, 496, 1328, "NORMANDY", 53)
    if 32.45 <= t < 34.49:
        bg = fr.copy()
        x = 89 + 800 * ramp(t, 32.45, 33.63)
        d.line((89, 452, x, 452), C.YEL, 8)
        d.polygon([(x, 435), (x + 26, 452), (x, 469)], C.YEL)
        fr.paste(Image.blend(bg, fr, ramp(t, 32.45, 32.6) - ramp(t, 34.3, 34.49)))
    # Ripples remain offshore through the west-to-east count.
    for j in range(12):
        x = 188 + j * 137 % 798
        y = 500 + j * 59 % 142
        d.line(
            [(x + k, y + 5 * math.sin(0.13 * k + 4 * t + j)) for k in range(73)],
            (129, 219, 244),
            4,
        )
    if t <= 30.43:
        return
    base = fr.copy() if t < 30.63 else None
    for i, pt in enumerate(beaches):
        x, y = C.scr(cam, *pt)
        u = [103, 308, 513, 698, 903][i]
        d.line((u, 829, x, y), C.CREAM, 5)
        C.dot(fr, x, y, 13)
        ds = t - hits[i]
        if ds < -0.07:
            size = round(98 * (1 - ramp(ds, -0.19, -0.07)))
            if size > 3:
                label(fr, u, 737 + 10 * math.sin(t * 5 + i), "?", size, C.YEL)
            continue
        reveal = ramp(ds, -0.07, 0)
        before = fr.copy() if ds < 0 else None
        kind = ["US", "US", "UK", "CANADA", "UK"][i]
        label(fr, u, 711, names[i], 51, C.YEL)
        label(fr, u, 779, kind, 43)
        flag(fr, u - 50, 656, kind)
        if before is not None:
            fr.paste(Image.blend(before, fr, reveal))
            continue
        if i != 1:
            soldier, center, foot = {
                0: ("us_wade", 217, 1234),
                2: ("uk_thumb", 480, 1262),
                3: ("ca_cheer", 668, 1268),
                4: ("uk_tea", 866, 1282),
            }[i]
            art(fr, soldier, center, foot, 228 * ramp(ds, 0, 0.16))
        for a in range(8):
            r = C.cl(ds / 0.59)
            if r < 1:
                cx = x + math.cos(a * 2.4) * 62 * r
                cy = y - (48 + 7 * a) * math.sin(math.pi * r)
                radius = 7 * math.sin(math.pi * r) ** 0.5
                d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), "white")
    if base is not None:
        fr.paste(Image.blend(base, fr, ramp(t, 30.43, 30.63)))


def harbour(fr, t, cam):
    title(fr, t, 42.4, 44.1, "AFTER D-DAY", "MULBERRY HARBOURS")
    scale = 1 - 0.60 * ramp(t, 43.48, 44.55)
    for i, pt in enumerate(harbours):
        x, y = C.scr(cam, *pt)
        u = 290 + 468 * i
        label(fr, u, 587, "HARBOUR", 61, C.YEL)
        ImageDraw.Draw(fr).line((u, 641, x, y - 157 * scale), C.CREAM, 5)
        for j in range(5):
            angle = (j - 2) * math.pi / 5
            progress = ramp(t, 42.55 + j * 0.075, 43.04 + j * 0.075)
            block = icon("caisson", round(25 * scale)).rotate(
                -math.degrees(angle), expand=True
            )
            cx = x + 78 * scale * math.sin(angle) * (1.5 - 0.5 * progress)
            cy = y - scale * (
                63 + 83 * math.cos(angle) + (105 + 65 * (j % 2)) * (1 - progress)
            )
            left, top = cx - block.width / 2, cy - block.height / 2
            C.paste(fr, block, left, top)
        C.reg(
            "harbour",
            (x - 94 * scale, y - 270 * scale, x + 94 * scale, y - 52 * scale),
            names[i + 1],
        )
    label(fr, 503, 1272, "NORMANDY", 55)


def staging(i, t, a, b):
    p = ramp(t, 45.86, 46.76)
    return a + (180 + 180 * i - a) * p, b + (495 + 87 * (i % 2) - b) * p


def assemble(fr, t, cam):
    title(fr, t, 46.76, 49.11, "GOLD BEACH", "ARROMANCHES")
    x, y = C.scr(cam, *harbours[1])
    d = ImageDraw.Draw(fr)
    k = ramp(t, 47.18, 48.22)
    for j in range(round(17 * k)):
        z = y - j * 16
        d.rectangle(
            (x - 29, z - 17, x + 29, z), fill=(234, 177, 103), outline=C.INK, width=3
        )
    for i in range(5):
        p = ramp(t, 46.76 + 0.16 * i, 47.54 + 0.16 * i)
        angle = (i - 2) * math.pi / 6
        block = icon("caisson", 54).rotate(
            -math.degrees(angle) * p, Image.Resampling.BICUBIC, expand=True
        )
        if i in (1, 3):
            path, arc = C._route(C.Cam(*A), routes[i][:-1] + [harbours[i // 2]], True)
            start = C._sample(path, arc, 0.65 * arc[-1])[0]
        else:
            start = (180 + 180 * i, 495)
            block = C.fade(block, ramp(t, 46.34, 46.74))
        a, b = staging(i, t, *start)
        cx = a + (x + 242 * math.sin(angle) - a) * p
        cy = b + (y - 140 - 239 * math.cos(angle) - b) * p
        C.paste(fr, block, cx - block.width / 2, cy - block.height / 2)
    art(fr, "eng_rope", 283, 1261, 263 * ramp(t, 46.76, 47.02))
    pose(
        fr,
        "eng_wrench",
        "eng_proud",
        735,
        1263 + 8 * math.sin(19 * t),
        263 * ramp(t, 46.76, 47.02),
        ramp(t, 48.16, 48.32),
    )
    if k > 0.6:
        art(fr, "crates", x, y - 245 + 210 * (k - 0.6), 91 * ramp(k, 0.6, 0.82))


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


def towing(fr, t, cam):
    if t < 46.66:
        fleet(fr, t, cam, True)
    if t >= 45.86:
        assemble(fr, t, cam)


scenes = [
    (3.48, 16.24, weather),
    (16.24, 18.81, fleet),
    (18.81, 23.23, airborne),
    (23.23, 29.48, fleet),
    (29.48, 42.4, landings),
    (42.4, 44.1, harbour),
    (44.1, 49.11, towing),
    (49.11, 52.83, supplies),
]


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
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=["us_wave", "uk_thumb", "ca_cheer"])
        return fr.convert("RGB")
    opacity = 1 - ramp(t, 58.81, 59.0)
    if t < 3.48 or t >= 52.83:
        case_alpha = 1 - ramp(t, 3.29, 3.48) + ramp(t, 52.83, 53.02)
        case_alpha *= 1 - ramp(t, VOICE_END, OUTRO)
        base = fr.copy() if case_alpha < 1 else None
        packed(fr, t)
        label(fr, 510, 1290, "NORMANDY", 54)
        if base is not None:
            fr = Image.blend(base, fr, case_alpha)
        head = Image.new("RGBA", fr.size)
        packed_title(head, t)
        fr.alpha_composite(C.fade(head, opacity))
    else:
        for a, b, draw in scenes:
            if a <= t < b:
                alpha = ramp(t, a, a + 0.15) - ramp(t, b - 0.15, b)
                base = fr.copy() if alpha < 1 else None
                draw(fr, t, cam)
                if base is not None:
                    fr = Image.blend(base, fr, alpha)
                break
    cap = Image.new("RGBA", fr.size)
    C.caption(cap, t)
    if cap.getbbox():
        dx = min(0, 928 - cap.getbbox()[2])
        fr.alpha_composite(C.fade(cap, opacity), (dx, 0))
        kind, txt, (a, b, c, d) = C.REG[-1]
        C.REG[-1] = (kind, txt, (a + dx, b, c + dx, d))
    return fr.convert("RGB")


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
    for at in np.arange(47.54, 48.2, 0.16):
        s.add("thud", at, 0.14)
        s.add("clash", at, 0.085)
    s.add("ding", 14.58, 0.16)
    s.add("pop", 28.79, 0.29)
    s.add("scratch", 55.95, 0.17, d=0.91)
    # Keep the opening swell intact and let the closing swell run under the card.
    u = s.T(11.2)
    bed = s.lp(s.lp(s.r.standard_normal(len(u)), 51), 31)
    bed *= 1 + 0.14 * np.sin(2.4 * u)
    bed *= 10 ** (-39 / 20) / np.sqrt(np.mean(bed**2))
    bed *= np.minimum(1, np.minimum(u, 11.2 - u) / 0.72)
    start = round(51.98 * s.SR)
    cut = round(math.ceil(VOICE_END * C.FPS) * s.SR / C.FPS) - start
    s.buf[: len(bed) - cut] += bed[cut:]
    tail = bed[:s.n - start]
    s.buf[start:] += tail * np.minimum(1, (len(tail) - np.arange(len(tail))) / (0.55 * s.SR))
    s.add("outro", OUTRO, 0.42)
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

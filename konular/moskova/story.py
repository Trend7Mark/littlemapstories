"""The March to Moscow | Little Map Stories, 1812."""

import os, sys, math
from functools import lru_cache
import numpy as np
from contextlib import contextmanager
from PIL import Image, ImageDraw, ImageOps
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C

C.setup_map(-12, 55, 74, 20)
S = C.Story(HERE)
WT = S.WT
# The last word trails off at 64.46 s, after the alignment timestamp.
S.total = TOTAL = math.ceil((max(S.words[-1][1], 64.46) + 0.2) * C.FPS) / C.FPS
WEEKS = WT("peace") + 0.26
BEAT = (WT("No") - WEEKS) / 5
C.CAP_Y = 1420
i = S.tokens.index("eighteen")
C.WORDS = (
    S.words[:i] + [(WT("eighteen"), WT("twelve", end=True), "1812,")] + S.words[i + 2 :]
)
WIDE, ROAD, CITY = (21, 51, 44), (30.9, 53.35, 18.8), (37.25, 55.58, 3.8)
FORD = (24.5, 53.45, 13)
FIELD = (36.1, 54.35, 12)
close, empty, wait = WT("who"), WT("almost"), WT("Napoleon", 3)
turn, cold, crossing, home = WT("October"), WT("bitter"), WT("Berezina"), WT("remember")
C.KEYS[:] = [
    C.K(t, v, "ease")
    for t, v in [
        (0, WIDE),
        (WT("line"), WIDE),
        (WT("June"), FORD),
        (14.4, FORD),
        (19.5, ROAD),
        (21, ROAD),
        (23.96, FIELD),
        (close - 0.1, FIELD),
        (close + 0.65, CITY),
        (turn - 0.4, CITY),
        (turn + 0.8, FIELD),
        (44, FIELD),
        (48, ROAD),
        (54.5, ROAD),
        (56.2, FORD),
        (home - 0.3, FORD),
        (home + 0.85, WIDE),
        (TOTAL, WIDE),
    ]
]
C.LIVE["on"] = False  # lock camera, apply grade explicitly after owner fills
KOV, VIL, VIT, SMO, BOR, MOS, BER = (
    (23.9, 54.9),
    (25.28, 54.68),
    (30.2, 55.19),
    (32.05, 54.78),
    (35.82, 55.53),
    (37.62, 55.75),
    (28.35, 54.32),
)
NEMAN = [
    (21.25, 55.32),
    (22.6, 55.05),
    KOV,
    (24.1, 54.5),
    (23.85, 54),
    (24.6, 53.5),
    (26.7, 53.45),
]
BEREZINA = [(28, 55.1), BER, (28.5, 54.2), (28.3, 53.85), (29.1, 53.2), (29.7, 52.55)]
OUT = [(18, 54.45), (21.4, 54.9), KOV, VIL, VIT, SMO, BOR, MOS]
BACK = [
    MOS,
    (36.47, 55.01),
    (34.3, 55.05),
    SMO,
    (30.42, 54.51),
    BER,
    (26.4, 54.32),
    VIL,
    KOV,
]
PAN = [(-5, 53), (12, 54), *OUT]
BLUE, RED, INK = (24, 71, 203), (204, 43, 36), (31, 34, 60)

# Modern Natural Earth outlines approximate the two 1812 blocs.
french = "France Belgium Netherlands Luxembourg Italy Germany Poland".split()
eastern = "Russia Finland Estonia Latvia Lithuania Belarus Ukraine Moldova".split()
countries = C.V.countries(french + eastern)
west = unary_union([countries[n] for n in french])
russia = unary_union([countries[n] for n in eastern])


def ramp(t, a, b):
    return C.ease((t - a) / (b - a))


def season(t):
    return ramp(t, WT("armies"), turn) * (1 - ramp(t, home, home + 1)), ramp(
        t, cold - 0.4, cold + 0.9
    ) * (1 - ramp(t, home, home + 1))


@contextmanager
def overlay(fr, opacity):
    if opacity >= 1:
        yield fr
    else:
        layer = Image.new("RGBA", fr.size)
        start = len(C.REG)
        yield layer
        if opacity > 0:
            fr.alpha_composite(C.fade(layer, opacity))
        else:
            del C.REG[start:]


def window(t, a, b, duration=0.2):
    return ramp(t, a, a + duration) * (1 - ramp(t, b - duration, b))


def art(fr, name, x, y, h, flip=False, alpha=1):
    im = C.spr(name)
    C.sprite_at(
        fr, ImageOps.mirror(im) if flip else im, x, y, h, alpha=alpha, label=name
    )


def title(fr, t, a, b, top, main):
    C.headline(fr, top, main, t - a, b - a)


def label(fr, x, y, text, size=42):
    d = ImageDraw.Draw(fr)
    f = C.nunito(size)
    d.text(
        (x, y), text, font=f, anchor="mm", fill="white", stroke_width=5, stroke_fill=INK
    )
    C.reg("tag", d.textbbox((x, y), text, font=f, anchor="mm"), text)


@lru_cache(None)
def mini(name, h):
    im = C.spr(name)
    if name in ("fr_march", "ru_retreat"):
        # Boost the dark uniform colours so the two ranks read at phone size.
        pixels = np.array(im)
        r, g, b = pixels[:, :, :3].astype(int).transpose(2, 0, 1)
        if name == "fr_march":
            pixels[b > r + 7, :3] = (26, 88, 230)
        else:
            pixels[(g > r) & (g > b + 5), :3] = (5, 91, 44)
        im = Image.fromarray(pixels)
        if name == "fr_march":  # swarm expects right-facing artwork
            im = ImageOps.mirror(im)
    return im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS)


def thin(t):
    return 1 - 0.62 * ramp(t, 12, 25) - 0.19 * ramp(t, 25, 28)


def column(
    fr, t, path, distance, rows, h, spacing, name="fr_march", fraction=1, opacity=1
):
    # Overlapping ranks form one illustration. Audit its visible silhouette's bounds.
    layer = Image.new("RGBA", fr.size)
    start = len(C.REG)
    cam = C.NOW["cam"]
    for j in range(rows):
        offset = (j - (rows - 1) / 2) * h * 0.69 * max(0.44, fraction)
        dy = -offset / (cam.s * C.MAP["K"]) * 0.57
        lane = [(x, y + dy) for x, y in path]
        C.swarm(
            layer,
            cam,
            lane,
            mini(name, h),
            36,
            max(0, distance - (j % 2) * spacing * 0.5),
            1,
            spacing,
            1,
            71 + j,
            thin=lambda _: fraction,
        )
    del C.REG[start:]
    if layer.getbbox() and opacity > 0:
        C.reg("sprite", layer.getbbox(), "column")
        fr.alpha_composite(C.fade(layer, opacity) if opacity < 1 else layer)


def wide(fr, t):
    cam = C.NOW["cam"]
    x, y = C.scr(cam, *MOS)
    C.dot(fr, x, y)
    if t < home:
        title(fr, t, -0.4, WT("come"), "HOW DID THIS ARMY", "FILL THE MAP?")
        title(fr, t, WT("come"), WT("in"), "AND COME BACK AS", "ONE THIN LINE?")
        column(
            fr, t, PAN, 28 + 2.4 * t, 7, 68, 1.9, opacity=1 - ramp(t, WT("come"), 5.08)
        )
        if t < 0.36:
            with overlay(fr, 1 - ramp(t, 0, 0.36)) as line:
                pencil_line(line, cam, 1)
        k = ramp(t, WT("come"), WT("line", end=True))
        if k:
            path, arc = C._route(cam, BACK, screen=True)
            tip, j = C._sample(path, arc, k * arc[-1])
            points = [*map(tuple, path[: j + 1]), tuple(tip)]
            for color, width in [(C.CREAM, 16), (INK, 7)]:
                ImageDraw.Draw(fr).line(points, color, width, joint="curve")
    else:
        pencil = WT("now")
        title(fr, t, home, WT("which"), "THE MARCH", "TO MOSCOW")
        title(fr, t, WT("which"), TOTAL - 0.2, "WHICH WAR SHOULD", "WE MAP NEXT?")
        entry = ramp(t, TOTAL - 0.62, TOTAL)
        if entry:
            with overlay(fr, ramp(t, TOTAL - 0.24, TOTAL)) as intro:
                title(intro, 0, -0.4, WT("come"), "HOW DID THIS ARMY", "FILL THE MAP?")
            column(fr, t, PAN, 28 * entry, 7, 68, 1.9)
        column(
            fr,
            t,
            PAN,
            33 + 1.0 * (t - home),
            7,
            68,
            1.9,
            opacity=0.52 * (1 - ramp(t, pencil, pencil + 1.5)),
        )
        k = ramp(t, pencil, WT("mark"))
        if k:
            tip = pencil_line(fr, cam, k)
            lift = ramp(t, WT("mark"), WT("mark") + 0.72)
            if lift < 1:
                im = ImageOps.mirror(mini("pencil", 29)).rotate(
                    55 + 20 * lift, expand=True, resample=Image.Resampling.BICUBIC
                )
                C.paste(
                    fr,
                    C.fade(im, (1 - lift) * ramp(t, pencil, pencil + 0.16)),
                    tip[0] - 13 + 80 * lift,
                    tip[1] - im.height + 10 - 185 * lift,
                )

    label(fr, x, y - 40, "Moscow", 36)


def pencil_line(fr, cam, k):
    path, arc = C._route(cam, BACK, screen=True)
    tip, j = C._sample(path, arc, k * arc[-1])
    points = [*map(tuple, path[: j + 1]), tuple(tip)]
    draw = ImageDraw.Draw(fr)
    draw.line(points, "#232127", 8, joint="curve")
    draw.line(
        [(x, y + 3 + 1.5 * math.sin(x * 0.33)) for x, y in points],
        "#393639",
        2,
        joint="curve",
    )
    return tip


def battle(start, end):
    raw = C.barrage(start, end, 8, seed=7)
    shots = [
        (
            start + i * (end - start) / 8 + 0.15 * (at - start - i * (end - start) / 8),
            u,
            s,
        )
        for i, (at, u, s) in enumerate(raw)
    ]
    return shots


shots = battle(WT("armies"), WT("pulled", 2))


def boom_times():
    return [(shots[i][0], gain) for i, gain in [(1, 0.21), (3, 0.15), (6, 0.24)]]


def borodino(fr, t):
    x, y = C.scr(C.NOW["cam"], *BOR)
    a, b = WT("armies"), WT("pulled", 2)
    pull = ramp(t, b, close)
    column(fr, t, [(40, 55.53), BOR], 2.45 - 1.45 * pull, 4, 90, 0.63, "ru_retreat")
    # Clear the last puffs before the advancing French reach the battlefield.
    opacity = 1 - ramp(t, b - 0.15, b + 0.18)
    if not opacity:
        return
    effects = Image.new("RGBA", fr.size)
    C.smoke(effects, x - 19, y + 10, t - a, b - a, 0.93, True)
    C.fight(effects, x, y - 25, t - a, b - a, 1.05, swords=False)
    for i, (at, u, s) in enumerate(shots):
        C.blast(effects, x + 110 * (u - 0.5), y - 20, t - at, 1.05 * s, 0.85, i)
    for i, (at, u, s) in enumerate(shots):
        age = (t - at + 0.09) * 0.72
        if 0 <= age < 1:
            side = (-1) ** i
            for flank in (-1, 1):
                C.muzzle(
                    effects,
                    x + flank * 96,
                    y - 82 + 135 * (u if flank == side else 1 - u),
                    age,
                    -flank,
                    1.4,
                )
    fr.alpha_composite(C.fade(effects, opacity))


def advance(fr, t):
    cam = C.NOW["cam"]
    raid, meal, clash = WT("Russians"), WT("Napoleon's"), WT("armies")
    p, arc = C._route(cam, OUT)
    distances = [arc[np.argmin(np.linalg.norm(p - q, axis=1))] for q in OUT]
    dist = np.interp(
        t,
        [5.6, 10.35, raid, meal, clash, 26.68, close],
        [
            4.95,
            distances[2],
            distances[3] + 1,
            distances[4],
            distances[6] - 1.6,
            distances[6] - 1.6,
            arc[-1],
        ],
    )
    C.march_path(fr, cam, OUT, BLUE, (dist + 1.35) / arc[-1], 10, 62 * t)
    column(
        fr,
        t,
        OUT,
        dist,
        4,
        90,
        0.72 + 0.18 * ramp(t, raid, raid + 1.4),
        fraction=thin(t),
    )
    opacity = (
        window(t, 5.3, raid)
        if t < raid
        else (
            window(t, raid, meal)
            if t < meal
            else window(t, meal, clash) if t < clash else window(t, clash, close)
        )
    )
    with overlay(fr, opacity) as props:
        advance_props(props, t, cam, raid, meal, clash, p, arc, dist)


def advance_props(fr, t, cam, raid, meal, clash, p, arc, dist):
    if t < raid:
        title(fr, t, WT("in"), WT("hundreds"), "JUNE", "1812")
        title(fr, t, WT("hundreds"), raid, "ON THE MARCH", "HUNDREDS OF THOUSANDS")
        label(fr, *C.scr(cam, 23.9, 56.85), "Neman")
        label(fr, 795, 565, "RUSSIA", 54)
        art(fr, "nap_point", 628, 1335, 385, True)
    elif t < meal:
        title(fr, t, raid, meal, "RUSSIA PULLS BACK", "SUPPLIES GO TOO")
        k = ramp(t, raid, meal)
        front, j = C._sample(p, arc, dist + 1.35 + 32 / (cam.s * C.MAP["K"]))
        ahead = [tuple(front), *map(tuple, p[j + 1 :: 5]), MOS]
        C.march_path(fr, cam, ahead, RED, 0.33 + 0.43 * k, 10, 70 * t)
        art(fr, "ru_sack", 510 + 220 * k, 1325, 347)
        art(fr, "wagon", 180 + 290 * k, 1290, 185)
        if t >= WT("burning"):
            art(fr, "haystack_fire", 155, 1290, 260 * C.eout((t - WT("burning")) / 0.3))
    elif t < clash:
        title(fr, t, meal, clash, "WHAT’S FOR", "DINNER?")
        art(fr, "fr_hungry", 250, 1320, 359)
        art(fr, "table_empty", 665, 1320, 280)
        k = ramp(t, WT("cleared"), WT("table") + 0.22)
        d = ImageDraw.Draw(fr)
        x = 665 + 260 * k
        y = 1105 - 65 * math.sin(k * math.pi)
        if k < 1:
            with overlay(fr, 1 - ramp(k, 0.72, 1)) as bread:
                d = ImageDraw.Draw(bread)
                d.ellipse((x - 54, y - 26, x + 54, y + 20), "#e18a30", INK, 4)
                for z in (-25, 0, 25):
                    d.line((x + z, y - 19, x + z - 10, y - 3), "#ffe299", 5)
        d = ImageDraw.Draw(fr)
        d.ellipse((775, 1080, 797, 1110), "silver", INK, 3)
        d.line((786, 1110, 790, 1150), INK, 5)
    else:
        title(fr, t, clash, close, "SEPTEMBER", "BORODINO")
        k = ramp(t, WT("pulled", 2), close)
        with overlay(fr, 1 - ramp(t, 26.48, 26.68)) as route:
            C.march_path(route, cam, [MOS, BOR], RED, 1, 9, 65 * t)
        if k:
            with overlay(fr, ramp(k, 0, 0.14)) as route:
                C.march_path(route, cam, [BOR, MOS], RED, k, 9, 65 * t)
        borodino(fr, t)
        art(fr, "nap_shock", 304, 1320, 370)
        with overlay(fr, 1 - ramp(t, 26.55, 26.68)) as pose:
            art(pose, "ru_stop", 690, 1320, 352)
        if k:
            with overlay(fr, ramp(t, 26.68, 26.82)) as pose:
                art(pose, "ru_retreat", 690 + 80 * k, 1320, 352)


def moscow(fr, t):
    cam = C.NOW["cam"]
    x, y = C.scr(cam, *MOS)
    if close + 0.65 <= t <= turn - 0.4:
        u, v = C.scr(cam, 38.25, 55.42)
        with overlay(fr, window(t, close + 0.65, turn - 0.4)) as river_label:
            label(river_label, u + 25, v - 54, "Moskva River", 30)
    C.march_path(fr, cam, [SMO, BOR, MOS], BLUE, 1, 7, arrow=False)
    art(fr, "church", x, y, 315)
    C.dot(fr, x, y)
    label(fr, x, y + 42, "Moscow", 44)
    for j, (dx, dy) in enumerate([(-190, -45), (185, -80), (-335, -115), (298, 15)]):
        k = ramp(t, WT("caught") + j * 0.17, WT("caught") + j * 0.17 + 0.35) * (
            1 - ramp(t, 35.78, 36.1)
        )
        if k:
            flame = mini("haystack_fire", max(2, round(165 * k)))
            C.paste(fr, flame, x + dx - flame.width / 2, y + dy - flame.height)
    a, b = next(
        (a, b)
        for a, b in zip(
            [close, empty, WT("Then"), wait, WT("No")],
            [empty, WT("Then"), wait, WT("No"), turn],
        )
        if a <= t < b
    )
    with overlay(fr, window(t, a, b, 0.14)) as props:
        moscow_props(props, t)


def moscow_props(fr, t):
    d = ImageDraw.Draw(fr)
    if t < wait:
        title(fr, t, close, empty, "WHO WAS WAITING FOR", "NAPOLEON IN MOSCOW?")
        title(fr, t, empty, WT("Then"), "MOSCOW", "ALMOST NOBODY")
        title(fr, t, WT("Then"), wait, "THEN THE CITY", "CAUGHT FIRE")
        if t < empty:
            art(fr, "nap_wait", 276, 1310, 400)
            C.bubble(fr, 237, 902, "?", t - close, size=64)
        elif t < WT("Then"):
            k = (t - empty) / (WT("Then") - empty)
            x, y = 90 + 800 * k, 1070 + 160 * k + 45 * math.sin(14 * k)
            d.polygon(
                [
                    (x - 33, y - 15),
                    (x + 11, y - 18),
                    (x + 32, y + 14),
                    (x - 10, y + 19),
                ],
                "#f69521",
                INK,
                3,
            )
            d.line((x - 42, y - 22, x + 20, y + 9), INK, 3)
        else:
            art(fr, "nap_shock", 275, 1320, 375)
            art(
                fr,
                "haystack_fire",
                731,
                1315,
                275
                * ramp(t, WT("caught"), WT("caught") + 0.35)
                * (1 - ramp(t, 35.78, 36.1)),
            )
    else:
        weeks, no = WEEKS, WT("No")
        title(fr, t, wait, weeks, "WAITING FOR THE TSAR", "PEACE?")
        title(fr, t, no, turn, "THE TSAR SENT", "NO OFFER")
        if weeks <= t < no:
            index = int((t - weeks) / BEAT)
            start = weeks + index * BEAT
            with overlay(fr, window(t, start, start + BEAT, 0.06)) as count:
                C.counter(
                    count,
                    540,
                    310,
                    index + 1,
                    index + 1,
                    0,
                    1,
                    fmt="{}",
                    prefix="WEEK ",
                )
        bob = 9 * math.sin(math.pi * (t - weeks) / BEAT) ** 4
        art(fr, "nap_wait" if t < no else "nap_shock", 277, 1295 - bob, 475)
        if t < no:
            C.bubble(fr, 198, 809, "?", t - wait, size=60)


def survivors(fr, t, cam, path, arc, dist, bank):
    # Project the rear ranks east of Moscow until they enter the route.
    count = 12 - 6 * ramp(t, turn + 1, 50) - 2 * ramp(t, 54.1, 55.8)
    layer = Image.new("RGBA", fr.size)
    paired = 1 - ramp(t, 44, 47)
    winter = ramp(t, cold, cold + 0.36)
    for i in reversed(range(math.ceil(count))):
        spacing = 0.72 - 0.16 * window(t, 49.9, 56.4, 1.35)
        d = dist - i * spacing + paired * (i * 0.36 + (i % 2) * 0.23)
        split = 1 - ramp(abs(d - bank), 1.55, 2.65)
        d += 0.48 * (i % 2) * split
        pos, _ = C._sample(path, arc, max(0, d))
        x, y = C.scr(cam, *pos)
        if d < 0:
            x -= d * cam.s * C.MAP["K"]
        y += split * (-8 + 82 * (i % 2)) + paired * 65 * (i % 2)
        y -= 4 * abs(math.sin(9 * t + i))
        h = round(82 - 20 * split)
        for name, weight in (("fr_march", 1 - winter), ("fr_snow", winter)):
            if weight:
                im = ImageOps.mirror(mini(name, h))
                C.paste(
                    layer,
                    C.fade(im, weight * min(1, count - i)),
                    x - im.width / 2,
                    y - h,
                )
    if layer.getbbox():
        C.reg("sprite", layer.getbbox(), "survivors")
        fr.alpha_composite(layer)


def retreat(fr, t):
    cam = C.NOW["cam"]
    path, arc = C._route(cam, [*BACK, (20.2, 54.9)])

    def distance(point):
        return arc[np.argmin(np.linalg.norm(path - point, axis=1))]

    bank, ford = distance(BER), distance(KOV)
    only = WT("Only")
    dist = np.interp(
        t,
        [turn, WT("turned"), WT("Hungry"), crossing, 52, 54.45, 56.4, 57.5, home],
        [
            0,
            1.6,
            5.5,
            bank - 2.35,
            bank - 1.65,
            bank + 4.28,
            ford + 0.65,
            ford + 2.85,
            arc[-1],
        ],
    )
    C.march_path(
        fr, cam, [*BACK, (20.2, 54.9)], BLUE, (dist + 0.87) / arc[-1], 8, 43 * t
    )
    if turn + 0.7 <= t < crossing - 0.4:
        u, v = C.scr(cam, *MOS)
        with overlay(fr, window(t, turn + 0.7, crossing - 0.4)) as city:
            C.dot(city, u, v)
            label(city, min(u, 830), v - 153, "Moscow")
    if WT("built") <= t < 54.65:
        x, y = C.scr(cam, *BER)
        with overlay(fr, 1 - ramp(t, 54.35, 54.65)) as bridges:
            for j in range(2):
                k = C.eout((t - WT("built") - 0.22 * j) / 0.38)
                if k:
                    im = mini("bridge", max(2, round(85 * k)))
                    C.paste(bridges, im, x - im.width / 2, y - 8 + 82 * j - 25 * k)
    with overlay(fr, ramp(t, turn + 0.47, turn + 0.75)) as troops:
        survivors(troops, t, cam, path, arc, dist, bank)
    if crossing - 0.4 <= t < only:
        title(fr, t, crossing - 0.4, only, "THE BEREZINA", "TWO BRIDGES")
        with overlay(fr, window(t, crossing - 0.4, only)) as engineers:
            art(engineers, "eng_water", 166, 1370, 320)
            art(engineers, "eng_hammer", 701, 1330 + 6 * math.sin(19 * t), 350)
    elif t < only:
        title(fr, t, turn, cold, "OCTOBER", "THE RETREAT")
        title(fr, t, cold, crossing - 0.4, "HUNGER AND", "BITTER COLD")
        end = crossing - 0.4
        with overlay(
            fr, window(t, turn, cold) if t < cold else window(t, cold, end)
        ) as actors:
            art(actors, "nap_wait" if t < cold else "nap_sad", 318, 1315, 395)
            art(
                actors,
                "fr_shiver" if t >= cold else "fr_hungry",
                674 + 4 * math.sin(t * 29),
                1325,
                375,
            )
    else:
        title(fr, t, only, home, "BACK AT THE NEMAN", "ONLY A SMALL PART")
        with overlay(fr, window(t, only, home)) as actors:
            label(actors, 455, 584, "Neman")
            art(actors, "fr_snow", 505 - 55 * (t - only), 1320, 383)
            art(actors, "snowdrift", 731, 1310, 133)


def scene(fr, t):
    cam = C.NOW["cam"]
    if t < WT("in") or t >= home:
        with overlay(
            fr, 1 - ramp(t, 4.98, WT("in")) if t < home else ramp(t, home, home + 0.3)
        ) as overview:
            wide(overview, t)
    if 5.08 <= t < home:
        opacity = window(t, 5.08, home, 0.26)
        for cut in (close, turn):
            opacity *= ramp(abs(t - cut), 0, 0.17)
        with overlay(fr, opacity) as detail:
            detail_scene(detail, t, cam)


def detail_scene(fr, t, cam):
    C.river(
        fr,
        cam,
        [
            (33.7, 55.9),
            (33.4, 55.18),
            SMO,
            (30.42, 54.51),
            (30.35, 53.9),
            (30.6, 52.8),
            (30.55, 51.3),
            (30.5, 50.45),
            (32.1, 49.4),
            (35, 48.5),
            (35.1, 47.8),
            (32.6, 46.6),
        ],
        10,
    )
    C.river(
        fr,
        cam,
        [
            (35.1, 55.5),
            (36, 55.52),
            (36.85, 55.73),
            (36.96, 55.61),
            (37.32, 55.8),
            (37.46, 55.76),
            (37.55, 55.71),
            MOS,
            (37.67, 55.73),
            (37.67, 55.64),
            (37.8, 55.63),
            (38.1, 55.55),
            (38.25, 55.42),
            (38.7, 55.31),
            (38.75, 55.09),
        ],
        15,
    )
    C.river(
        fr,
        cam,
        [
            (36, 54.45),
            (37.4, 54.85),
            (37.8, 54.84),
            (38.2, 54.85),
            (38.75, 55.09),
            (39.3, 54.98),
            (40, 54.6),
        ],
        12,
    )

    if close <= t < turn:
        moscow(fr, t)
    else:
        C.river(fr, cam, NEMAN, 24, (29, 147, 219))
        if t < WT("Russians"):
            x, y = C.scr(cam, *KOV)
            bridge = mini("bridge", 110)
            C.paste(
                fr,
                C.fade(bridge, 1 - ramp(t, 14.16, WT("Russians"))),
                x - bridge.width / 2,
                y - 24,
            )
        if t >= turn:
            C.river(fr, cam, BEREZINA, 22, (18, 123, 193))
            retreat(fr, t)
        else:
            advance(fr, t)


@lru_cache(maxsize=5)
def anchor_ground(view):
    lon, lat, span = view
    return C.V.ground(C.Cam(lon, lat, span)).convert("RGBA")


def camera(t):
    # Keep the existing eased zoom. Moving the center in proportion to span
    # makes the perspective projection of each fixed landmark monotonic.
    cam = C.camera(t)
    for a, b in zip(C.KEYS, C.KEYS[1:]):
        if a[0] < t < b[0] and a[3] != b[3]:
            span = C.W / (cam.s * C.MAP["K"])
            k = (span - a[3]) / (b[3] - a[3])
            lon = a[1] + k * (b[1] - a[1])
            my = (1 - k) * C.mercs(a[2]) + k * C.mercs(b[2])
            lat = math.degrees(math.atan(math.sinh(math.radians(my))))
            return C.Cam(lon, lat, span)
    return cam


def frame(t):
    cam = camera(t)
    C.NOW.update(t=t, cam=cam)
    C.REG.clear()
    fixed = next(
        (
            a[1:4]
            for a, b in zip(C.KEYS, C.KEYS[1:])
            if a[0] <= t <= b[0] and a[1:4] == b[1:4]
        ),
        None,
    )
    fr = anchor_ground(fixed).copy() if fixed else C.V.ground(cam).convert("RGBA")
    fall, ice = season(t)
    # Separate water before applying blue owner colours or snow.
    rgb = np.asarray(fr)
    land_mask = Image.fromarray(
        np.where(rgb[:, :, 0] > rgb[:, :, 2], 255, 0).astype("uint8")
    )
    fr = C.grade(fr, {"saturation": 0.8})
    ground = fr.copy()
    C.fill(fr, cam, russia, (round(29 + 176 * fall), round(143 + 5 * fall), round(87 - 42 * fall)), 0.84)
    C.fill(fr, cam, west, (80, 76, 224), 0.94)
    fr = Image.composite(fr, ground, land_mask)
    if ice:
        snow = Image.new("RGBA", fr.size, (221, 244, 255))
        fr = Image.composite(Image.blend(fr, snow, 0.91 * ice), fr, land_mask)
        C._snow(fr, t, ice * ramp(t, cold, cold + 0.45))
    scene(fr, t)
    return finish(fr, t)


def finish(fr, t):
    # Fit even the widest caption chunks inside the Shorts controls.
    caption = Image.new("RGBA", fr.size)
    C.caption(caption, t)
    if t > TOTAL - 0.23:
        caption = C.fade(caption, 1 - ramp(t, TOTAL - 0.23, TOTAL - 0.12))
        if t > TOTAL - 0.12:
            with overlay(caption, ramp(t, TOTAL - 0.12, TOTAL)) as intro:
                C.caption(intro, 0)
    bounds = caption.getbbox()
    if bounds:
        dx = min(0, 928 - bounds[2])
        fr.alpha_composite(caption, (dx, 0))
        kind, txt, (a, b, c, d) = C.REG[-1]
        C.REG[-1] = (kind, txt, (a + dx, b, c + dx, d))
    return fr.convert("RGB")


def audit_frame(t):
    C.NOW.update(t=t, cam=camera(t))
    C.REG.clear()
    fr = Image.new("RGBA", (C.W, C.H), (92, 138, 150))
    scene(fr, t)
    return finish(fr, t)


def audio():
    s = C.Sfx(TOTAL)
    for at in (WT("line"), close - 0.45, turn - 1, home - 0.3):
        s.add("whoosh", at, 0.5, d=1)
    s.add("drums", 0, 0.4, d=WT("clashed"))
    for at in np.arange(0, 23.9, 0.42):
        s.add("thud", at, 0.066)
    for at, g in boom_times():
        s.add("boom", at, g)
    s.add("rumble", WT("armies"), 0.19, d=2.7)
    s.add("fire", WT("burning"), 0.33, d=2)
    s.add("fire", WT("caught"), 0.44, d=36.1 - WT("caught"))
    for i in range(-6, 5):
        s.add("tick", WEEKS + i * BEAT, 0.18 if i < 0 else 0.34, d=0.016)
    wind = C.Sfx(TOTAL)
    wind.add("wind", cold, 0.48, d=home - cold)
    times = np.arange(s.n) / s.SR
    s.buf += wind.buf * np.interp(times, [49.55, 50, 54, 54.55], [1, 0.66, 0.66, 1])
    s.add("waves", crossing - 0.18, 0.72, d=4.55)
    for at in (crossing + 0.17, WT("bridges") + 0.3):
        s.add("splash", at, 0.32)
    for at in np.arange(WT("engineers"), 53.3, 0.33):
        s.add("thud", at, 0.19)
        s.add("tick", at, 0.26, d=0.08)
    s.add("scratch", WT("now"), 0.35, d=2.23)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "moskova")

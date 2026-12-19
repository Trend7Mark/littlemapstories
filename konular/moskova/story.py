"""The March to Moscow | Little Map Stories, 1812."""

import os, sys, math
from functools import lru_cache
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageOps
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C

C.setup_map(-12, 55, 74, 20)
S = C.Story(HERE)
WT = S.WT
S.total = TOTAL = round(sf.info(S.voice).duration + 0.6, 2)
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

# Approximate blocs. Trace the western frontier through the Neman, Bug,
# Galicia and Prut instead of showing modern Poland and Ukraine as a border.
names = "France Belgium Netherlands Luxembourg Germany Poland Czechia Austria Hungary Slovakia Italy Slovenia Croatia Lithuania Latvia Estonia Belarus Ukraine Moldova Finland Russia Romania Denmark".split()
countries = C.V.countries(names)
land = unary_union([p.intersection(box(-7, 36, 52, 73)) for p in countries.values()])
east = Polygon(
    [
        (20, 73),
        (20, 56),
        (21, 55.9),
        (22.7, 55.1),
        KOV,
        (23.45, 54.35),
        (23.7, 53.85),
        (22.6, 53.48),
        (22.5, 52.75),
        (23.6, 52.1),
        (24.1, 50.65),
        (26.2, 50.23),
        (26.35, 48.55),
        (27, 48.2),
        (28.1, 46.9),
        (28.2, 45.4),
        (30, 45.1),
        (35, 43),
        (52, 43),
        (52, 73),
    ]
)
russia = land.intersection(east).union(countries["Finland"])
# Leave Austria and the Prussian Baltic coast neutral.
west = (
    unary_union(
        [
            countries[n].intersection(box(-7, 36, 25, 56))
            for n in "France Belgium Netherlands Luxembourg Germany Poland Italy".split()
        ]
    )
    .difference(russia)
    .difference(
        Polygon(
            [
                (11.5, 52.5),
                (15, 52),
                (17.8, 50),
                (18.6, 50.8),
                (17, 52.4),
                (18, 53.4),
                (23.5, 53.7),
                (24, 56),
                (11.5, 56),
            ]
        )
    )
)


def ramp(t, a, b):
    return C.ease((t - a) / (b - a))


def season(t):
    return ramp(t, 20, 33) * (1 - ramp(t, home, home + 1)), ramp(
        t, cold - 0.4, cold + 0.9
    ) * (1 - ramp(t, home, home + 1))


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
            pixels[g > r + 5, :3] = (7, 110, 53)
        im = Image.fromarray(pixels)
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
    label(fr, min(910, x - 25), y - 248, "Moscow")
    if t < home:
        title(fr, t, -0.4, WT("come"), "HOW DID THIS ARMY", "FILL THE MAP?")
        title(fr, t, WT("come"), WT("in"), "AND COME BACK AS", "ONE THIN LINE?")
        column(fr, t, PAN, 28 + 2.4 * t, 7, 68, 1.9)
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
        title(fr, t, WT("which"), TOTAL + 0.4, "WHICH WAR SHOULD", "WE MAP NEXT?")
        column(
            fr,
            t,
            PAN,
            35 + 1.5 * (t - home),
            7,
            68,
            1.9,
            opacity=0.52 * (1 - ramp(t, pencil, pencil + 1.5)),
        )
        path, arc = C._route(cam, BACK, screen=True)
        k = ramp(t, pencil, pencil + 2.3)
        tip, j = C._sample(path, arc, k * arc[-1])
        if k:
            ImageDraw.Draw(fr).line([*map(tuple, path[: j + 1]), tuple(tip)], INK, 6)
            im = ImageOps.mirror(mini("pencil", 32)).rotate(
                38, expand=True, resample=Image.Resampling.BICUBIC
            )
            if k < 1:
                C.paste(fr, im, tip[0] - 12, tip[1] - im.height + 15)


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
    cam = C.NOW["cam"]
    pull = ramp(t, b, close)
    column(fr, t, [(40, 55.53), BOR], 2.75 - 1.45 * pull, 4, 90, 0.63, "ru_retreat")
    C.smoke(fr, x, y - 40, t - a, b - a, 0.78, True)
    C.fight(fr, x, y - 25, t - a, b - a, 1.05, swords=False)
    for i, (at, u, s) in enumerate(shots):
        C.blast(fr, x + 110 * (u - 0.5), y - 20, t - at, 1.05 * s, 0.85, i)
    for i, (at, u, s) in enumerate(shots):
        age = (t - at + 0.09) * 0.72
        if 0 <= age < 1:
            side = (-1) ** i
            for flank in (-1, 1):
                C.muzzle(
                    fr,
                    x + flank * 153,
                    y - 130 + 180 * (u if flank == side else 1 - u),
                    age,
                    -flank,
                    1.25,
                )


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
        0.72 if t < raid else 0.9,
        fraction=thin(t) if t < clash else 0.85,
    )
    if t < raid:
        title(fr, t, 5.4, WT("hundreds"), "JUNE", "1812")
        title(fr, t, WT("hundreds"), raid, "ON THE MARCH", "HUNDREDS OF THOUSANDS")
        label(fr, *C.scr(cam, 23.9, 56.85), "Neman")
        label(fr, 795, 565, "RUSSIA", 54)
        art(fr, "nap_point", 628, 1335, 385, True)
    elif t < meal:
        title(fr, t, raid, meal, "RUSSIA PULLS BACK", "SUPPLIES GO TOO")
        k = ramp(t, raid, meal)
        C.march_path(fr, cam, OUT[3:], RED, 0.35 + 0.53 * k, 10, 70 * t)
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
            d.ellipse((x - 54, y - 26, x + 54, y + 20), "#e18a30", INK, 4)
            for z in (-25, 0, 25):
                d.line((x + z, y - 19, x + z - 10, y - 3), "#ffe299", 5)
        d.ellipse((775, 1080, 797, 1110), "silver", INK, 3)
        d.line((786, 1110, 790, 1150), INK, 5)
    else:
        title(fr, t, clash, close, "SEPTEMBER", "BORODINO")
        k = ramp(t, WT("pulled", 2), close)
        if k:
            C.march_path(fr, cam, [BOR, MOS], RED, k, 9, 65 * t)
        else:
            C.march_path(fr, cam, [MOS, BOR], RED, 1, 9, 65 * t)
        borodino(fr, t)
        art(fr, "nap_shock", 304, 1320, 370)
        art(fr, "ru_stop" if not k else "ru_retreat", 690 + 80 * k, 1320, 352)


def moscow(fr, t):
    d = ImageDraw.Draw(fr)
    cam = C.NOW["cam"]
    x, y = C.scr(cam, *MOS)
    for lon, lat, town in [(36.5, 56.33, "Klin"), (37.62, 54.19, "Tula")]:
        u, v = C.scr(cam, lon, lat)
        if close + 0.55 < t < turn - 0.4 and 145 < u < 810 and 470 < v < 1580:
            C.dot(fr, u, v, 9)
            label(fr, u, v + 34, town, 30)
    C.march_path(fr, cam, [SMO, BOR, MOS], BLUE, 1, 7, arrow=False)
    art(fr, "church", x, y, 315)
    C.dot(fr, x, y)
    label(fr, x, y + 42, "Moscow", 44)
    for j, dx in enumerate((-201, 185, -358)):
        k = ramp(t, WT("caught") + j * 0.17, WT("caught") + j * 0.17 + 0.35) * (
            1 - ramp(t, wait, wait + 0.7)
        )
        if k:
            flame = mini("campfire", max(2, round(190 * k)))
            C.paste(fr, flame, x + dx - flame.width / 2, y - 25 - flame.height)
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
            art(fr, "haystack_fire", 731, 1315, 275)
    else:
        weeks, no = WT("Weeks"), WT("No")
        title(fr, t, wait, weeks, "WAITING FOR THE TSAR", "PEACE?")
        title(fr, t, no, turn, "THE TSAR SENT", "NO OFFER")
        if weeks <= t < no:
            C.counter(fr, 540, 310, 1, 5, t - weeks, 0.84, fmt="{}", prefix="WEEK ")
        art(fr, "nap_wait" if t < no else "nap_sad", 277, 1295, 475)
        if t < no:
            C.bubble(fr, 198, 809, "?", t - wait, size=60)


def retreat(fr, t):
    cam = C.NOW["cam"]
    p, arc = C._route(cam, BACK)
    bank = arc[np.argmin(np.linalg.norm(p - BER, axis=1))]
    dist = np.interp(
        t,
        [
            turn,
            WT("turned"),
            WT("Hungry"),
            crossing,
            WT("bridges"),
            WT("escape"),
            WT("Neman", 2),
            home,
        ],
        [0, 0.6, 6.5, bank - 1, bank - 0.65, bank + 0.85, arc[-1], arc[-1]],
    )
    C.march_path(fr, cam, BACK, BLUE, (dist + 0.87) / arc[-1], 8, 43 * t)
    only = WT("Only")
    if turn + 0.7 <= t < crossing - 0.4:
        u, v = C.scr(cam, *MOS)
        C.dot(fr, u, v)
        label(fr, min(u, 830), v - 153, "Moscow")
    if crossing - 0.4 <= t < only:
        title(fr, t, crossing - 0.4, only, "THE BEREZINA", "TWO BRIDGES")
        x, y = C.scr(cam, *BER)
        for j in range(2):
            foot = y - 8 + 82 * j
            k = C.eout((t - WT("built") - 0.28 * j) / 0.42)
            if k:
                C.paste(
                    fr, mini("bridge", max(4, int(85 * k))), x - 76 * k, foot - 25 * k
                )
            if t > WT("two"):
                C.swarm(
                    fr,
                    cam,
                    [(30, 54.47 - 0.8 * j), (26.8, 54.47 - 0.8 * j)],
                    mini("fr_snow", 38),
                    5,
                    t - WT("two"),
                    1.48,
                    0.39,
                    1,
                    43 + j,
                )
        art(fr, "eng_water", 206, 1330, 320)
        art(fr, "eng_hammer", 701, 1330 + 6 * math.sin(19 * t), 350)
    else:
        column(
            fr,
            t,
            BACK,
            dist,
            1,
            82,
            0.87,
            "fr_snow" if t >= cold else "fr_march",
            0.29 - 0.21 * ramp(t, 47, home),
        )
        if t < only:
            title(fr, t, turn - 0.2, cold, "OCTOBER", "THE RETREAT")
            title(fr, t, cold, crossing - 0.4, "HUNGER AND", "BITTER COLD")
            art(fr, "nap_sad", 318, 1315, 395)
            art(
                fr,
                "fr_shiver" if t >= cold else "fr_hungry",
                674 + 4 * math.sin(t * 29),
                1325,
                375,
            )
        else:
            title(
                fr,
                t,
                only - 0.32,
                WT("small") + 0.15,
                "AT THE START",
                "HUNDREDS OF THOUSANDS",
            )
            title(
                fr,
                t,
                WT("small") + 0.15,
                home,
                "BACK AT THE NEMAN",
                "ONLY A SMALL PART",
            )
            label(fr, 455, 584, "Neman")
            art(fr, "fr_snow", 505 - 55 * (t - only), 1320, 383)
            art(fr, "snowdrift", 731, 1310, 133)


def scene(fr, t):
    cam = C.NOW["cam"]
    if WT("in") <= t < home:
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

    if t < WT("in") or t >= home:
        wide(fr, t)
    elif close <= t < turn:
        moscow(fr, t)
    else:
        C.river(fr, cam, NEMAN, 24, (29, 147, 219))
        if t < WT("Russians"):
            x, y = C.scr(cam, *KOV)
            bridge = mini("bridge", 110)
            C.paste(fr, bridge, x - bridge.width / 2, y - 24)
        if t >= turn:
            C.river(fr, cam, BEREZINA, 22, (18, 123, 193))
            retreat(fr, t)
        else:
            advance(fr, t)


@lru_cache(maxsize=5)
def anchor_ground(view):
    lon, lat, span = view
    return C.V.ground(C.Cam(lon, lat, span)).convert("RGBA")


def frame(t):
    cam = C.camera(t)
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
    land_mask = (
        Image.fromarray(np.where(rgb[:, :, 0] > rgb[:, :, 2], 255, 0).astype("uint8"))
        if ice
        else None
    )
    fr = C.grade(fr, {"saturation": 0.8})
    C.fill(fr, cam, russia, (int(29 + 26 * fall), 143, int(87 - 12 * fall)), 0.84)
    C.fill(fr, cam, west, (32, 103, 228), 0.87)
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
    bounds = caption.getbbox()
    if bounds:
        dx = min(0, 928 - bounds[2])
        fr.alpha_composite(caption, (dx, 0))
        kind, txt, (a, b, c, d) = C.REG[-1]
        C.REG[-1] = (kind, txt, (a + dx, b, c + dx, d))
    return fr.convert("RGB")


def audit_frame(t):
    C.NOW.update(t=t, cam=C.camera(t))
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
    s.add("fire", WT("caught"), 0.5, d=2.2)
    s.add("tick", WT("Weeks"), 0.52, d=0.84)
    s.add("wind", cold, 0.48, d=home - cold)
    s.add("waves", crossing, 0.4, d=4.3)
    for at in (crossing + 0.17, WT("bridges") + 0.3):
        s.add("splash", at, 0.17)
    for at in np.arange(WT("engineers"), 53.3, 0.33):
        s.add("thud", at, 0.19)
        s.add("tick", at, 0.26, d=0.08)
    s.add("scratch", WT("now"), 0.35, d=2.23)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "moskova")

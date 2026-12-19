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
WIDE, ROAD, CITY = (21, 51, 44), (30.9, 53.35, 18.8), (37.62, 55.3, 4)
close, empty, wait = WT("who"), WT("almost"), WT("Napoleon", 3)
turn, cold, crossing, home = WT("October"), WT("bitter"), WT("Berezina"), WT("remember")
C.KEYS[:] = [
    C.K(t, v, "ease")
    for t, v in [
        (0, WIDE),
        (WT("line"), WIDE),
        (WT("June"), ROAD),
        (close - 0.45, ROAD),
        (close + 0.65, CITY),
        (turn - 1, CITY),
        (turn + 0.45, ROAD),
        (home - 0.3, ROAD),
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
    (22.8, 54.9),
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
west = land.difference(russia).difference(countries["Romania"])


def ramp(t, a, b):
    return C.ease((t - a) / (b - a))


def season(t):
    return ramp(t, 20, 33) * (1 - ramp(t, home, home + 1)), ramp(
        t, cold - 0.4, cold + 0.9
    ) * (1 - ramp(t, home, home + 1))


def mood(t):
    fall, ice = season(t)
    return dict(
        tint=(45, 168, 255),
        amount=0.26 * ice,
        saturation=1.02,
        snow=ice * ramp(t, cold, cold + 0.45),
    )


C.LIVE["mood"] = mood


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
    if name == "fr_march":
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
        path, arc = C._route(cam, PAN[::-1], screen=True)
        k = ramp(t, pencil, pencil + 2.3)
        tip, j = C._sample(path, arc, k * arc[-1])
        if k:
            ImageDraw.Draw(fr).line([*map(tuple, path[: j + 1]), tuple(tip)], INK, 6)
            im = ImageOps.mirror(mini("pencil", 40)).rotate(
                38, expand=True, resample=Image.Resampling.BICUBIC
            )
            if k < 1:
                C.paste(fr, im, tip[0] - 12, tip[1] - im.height + 15)
        if t > TOTAL - 0.9:
            column(fr, t, PAN, 6.3 + 6 * (t - TOTAL), 7, 68, 1.9)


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
    label(fr, x - 186, y - 176, "Borodino")
    C.smoke(fr, x, y, t - a, b - a, 0.6)
    for i, (at, u, s) in enumerate(shots):
        age = t - at
        if 0 <= age < 1:
            side = (-1) ** i
            C.muzzle(fr, x + side * 94, y + 60 * u, age, -side, 0.8)
            C.blast(fr, x + 60 * (u - 0.5), y - 20, age, 0.58 * s, 0.85, i)


def advance(fr, t):
    cam = C.NOW["cam"]
    raid, meal, clash = WT("Russians"), WT("Napoleon's"), WT("armies")
    p, arc = C._route(cam, OUT)
    distances = [arc[np.argmin(np.linalg.norm(p - q, axis=1))] for q in OUT]
    dist = np.interp(
        t,
        [5.6, 10.35, raid, meal, clash, 26.68, close],
        [
            4.66,
            distances[2],
            distances[3] + 1,
            distances[4],
            distances[6] - 1.6,
            distances[6] - 1.6,
            arc[-1],
        ],
    )
    C.march_path(fr, cam, OUT, BLUE, (dist + 1.35) / arc[-1], 10, 62 * t)
    column(fr, t, OUT, dist, 5, 46, 0.67, fraction=thin(t))
    if t < raid:
        title(fr, t, 5.4, WT("hundreds"), "JUNE", "1812")
        title(fr, t, WT("hundreds"), raid, "ON THE MARCH", "HUNDREDS OF THOUSANDS")
        label(fr, *C.scr(cam, 24.7, 56.85), "Neman")
        label(fr, 740, 644, "RUSSIA", 54)
        art(fr, "nap_point", 510, 1315, 335, True)
    elif t < meal:
        title(fr, t, raid, meal, "RUSSIA PULLS BACK", "SUPPLIES GO TOO")
        k = ramp(t, raid, meal)
        C.march_path(fr, cam, OUT[3:], RED, 0.35 + 0.53 * k, 10, 70 * t)
        art(fr, "ru_sack", 460 + 300 * k, 1300, 285)
        art(fr, "wagon", 180 + 290 * k, 1290, 185)
        if t >= WT("burning"):
            art(fr, "haystack_fire", 155, 1290, 260 * C.eout((t - WT("burning")) / 0.3))
    elif t < clash:
        title(fr, t, meal, clash, "WHAT’S FOR", "DINNER?")
        art(fr, "fr_hungry", 250, 1320, 325)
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
        art(fr, "nap_shock", 265, 1320, 315)
        art(fr, "ru_stop" if not k else "ru_retreat", 660 + 130 * k, 1320, 295)


def moscow(fr, t):
    d = ImageDraw.Draw(fr)
    if t < wait:
        title(fr, t, close, empty, "WHO WAS WAITING FOR", "NAPOLEON IN MOSCOW?")
        title(fr, t, empty, WT("Then"), "MOSCOW", "ALMOST NOBODY")
        title(fr, t, WT("Then"), wait, "THEN THE CITY", "CAUGHT FIRE")
        for i, x in enumerate([100, 280, 800, 980]):
            d.rectangle((x - 80, 760, x + 80, 940), "#ffd590", INK, 5)
            d.polygon([(x - 94, 765), (x, 648), (x + 94, 765)], "#b43d32", INK, 5)
            for u in (-45, 15):
                for v in (785, 855):
                    d.rectangle((x + u, v, x + u + 32, v + 48), INK)
            k = C.eout((t - WT("caught") - 0.17 * i) / 0.35)
            if k:
                C.paste(
                    fr,
                    mini("campfire", max(4, int(185 * k))),
                    x - 83 * k,
                    715 - 185 * k,
                )
        art(fr, "church", 540, 950, 396)
        if t < empty:
            art(fr, "nap_wait", 305, 1320, 325)
            C.bubble(fr, 237, 995, "?", t - close, size=64)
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
            art(fr, "nap_shock", 335, 1320, 320)
            art(fr, "haystack_fire", 729, 1320, 320)
    else:
        weeks, no = WT("Weeks"), WT("No")
        title(fr, t, wait, weeks, "WAITING FOR THE TSAR", "PEACE?")
        title(fr, t, no, turn, "THE TSAR SENT", "NO OFFER")
        if weeks <= t < no:
            C.counter(fr, 540, 310, 1, 5, t - weeks, 0.84, fmt="{}", prefix="WEEK ")
        art(fr, "nap_wait" if t < no else "nap_sad", 277, 1295, 475)
        d.polygon(
            [
                (600, 695),
                (564, 573),
                (654, 623),
                (700, 535),
                (745, 623),
                (835, 573),
                (800, 695),
            ],
            C.YEL,
            INK,
            7,
        )
        d.rounded_rectangle((519, 770, 878, 1010), 22, outline=INK, width=10)
        d.line([(528, 782), (700, 905), (870, 782)], INK, 9)
        if t < no:
            C.bubble(fr, 275, 790, "?", t - wait, size=69)
        if weeks <= t < no:
            y = 1120 + 75 * ((t - weeks) * 3 % 1)
            d.rounded_rectangle((614, y, 790, y + 115), 10, "white", INK, 5)
            d.rectangle((619, y + 5, 785, y + 28), RED)
            for i in range(7):
                d.rectangle((630 + 21 * i, y + 50, 643 + 21 * i, y + 68), BLUE)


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
        [0, 0.6, 6.5, bank - 1, bank - 0.65, bank + 0.85, arc[-1] - 1, arc[-1]],
    )
    C.march_path(fr, cam, BACK, BLUE, (dist + 0.87) / arc[-1], 8, 43 * t)
    only = WT("Only")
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
        art(fr, "eng_water", 269, 1330, 278)
        art(fr, "eng_hammer", 701, 1330 + 6 * math.sin(19 * t), 278)
    else:
        column(
            fr,
            t,
            BACK,
            dist,
            1,
            43,
            0.51,
            "fr_snow" if t >= cold else "fr_march",
            0.29 - 0.21 * ramp(t, 47, home),
        )
        if t < only:
            title(fr, t, turn - 0.2, cold, "OCTOBER", "THE RETREAT")
            title(fr, t, cold, crossing - 0.4, "HUNGER AND", "BITTER COLD")
            art(fr, "nap_sad", 275, 1325, 320)
            art(
                fr,
                "fr_shiver" if t >= cold else "fr_hungry",
                674 + 4 * math.sin(t * 29),
                1325,
                305,
            )
            if t > WT("Hungry"):
                x = 680 + 6 * math.sin(t * 28)
                d = ImageDraw.Draw(fr)
                for r in (73, 52):
                    d.ellipse(
                        (x - r, 600 - r * 0.48, x + r, 600 + r * 0.48), "white", INK, 4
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
            label(fr, 196, 612, "Neman")
            art(fr, "fr_snow", 505 - 55 * (t - only), 1320, 309)
            art(fr, "snowdrift", 731, 1310, 133)


def scene(fr, t):
    cam = C.NOW["cam"]
    if t < WT("in") or t >= home:
        wide(fr, t)
    elif close <= t < turn:
        moscow(fr, t)
    else:
        C.river(fr, cam, NEMAN, 13, (29, 147, 219))
        if t >= turn:
            C.river(fr, cam, BEREZINA, 22, (18, 123, 193))
            retreat(fr, t)
        else:
            advance(fr, t)


@lru_cache(maxsize=3)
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
    color = np.array([124, 190, 87]) * (1 - fall) + np.array([209, 151, 64]) * fall
    color = color * (1 - ice) + np.array([117, 198, 241]) * ice
    C.fill(fr, cam, russia, tuple(map(int, color)), 0.82)
    C.fill(fr, cam, west, (90, 143, 222), 0.86)
    fr = C.grade(fr, C.LIVE["mood"](t))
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

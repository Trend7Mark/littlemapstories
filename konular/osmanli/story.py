"""The Ottoman Empire on one continuous map. Use kare <seconds...> or denetle."""

import math
import os
import sys
from functools import lru_cache
from PIL import Image, ImageDraw
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C

C.setup_map(-45, 100, 81, -55, K=90, fill_holes=["Egypt"])
S = C.Story(HERE)
WT = S.WT
STORY_END = S.total
VOICE_END = C.sf.info(S.voice).duration
OUTRO = VOICE_END + 0.25
TOTAL = S.total = math.ceil((OUTRO + C.OUTRO_DURATION) * C.FPS) / C.FPS
CAST = ["orhan_cheer", "ata_wave", "fatih_win"]
RED, BLUE, GREEN = (165, 37, 53), (35, 115, 177), (46, 152, 92)
START = (30.18, 40.02)
BURSA = (29.06, 40.19)
GEL = (26.67, 40.41)
CITY = (28.97, 41.01)
MOH = (18.68, 45.99)
PRE = (20.75, 38.96)
VIE = (16.37, 48.21)
ANK = (32.86, 39.93)
WIDE = (26, 28, 76)
HOME = (29.6, 39.55, 7)
STRAIT = (26.65, 40.29, 1.85)
quake = WT("earthquake")
C.KEYS[:] = [C.K(WT("it"), (29, 38.8, 13), "lin")]
flights = []


def move(at, view, duration=0.85, mid=None):
    _, x, y, span, _ = C.KEYS[-1]
    assert at >= C.KEYS[-1][0]
    flights.append(at)
    C.KEYS.append(C.K(at, (x, y - span * 0.02, span), "lin"))
    if mid:
        C.KEYS.append(C.K(at + duration * 0.5, mid, "ease"))
    C.KEYS.append(C.K(at + duration, view, "ease"))


move(WT("it", 2), WIDE, 1.45, (29, 35, 32))
move(WT("around") - 0.4, HOME, 1.45, (30, 36, 27))
move(WT("small", 2) - 0.2, (30.08, 39.92, 2.3))
move(WT("his") - 0.25, (29.28, 40, 3.5), 0.72)
move(WT("then"), STRAIT, 1.45, (28, 40, 5))
for i in range(12):
    j = 0.035 * (-1) ** i * (1 - i / 12)
    C.KEYS.append(C.K(quake + i * 0.075, (26.65 + j, 40.29 + j * 0.6, 1.85), "ease"))
move(WT("in", 5), (28.84, 40.93, 1.75), 1.4, (27.85, 40.65, 4.7))
move(WT("then", 2), (30, 34, 39), 1.65, (29, 39, 9))
move(WT("1517"), (31, 26, 22))
move(WT("1526") - 0.32, (18.8, 45, 13), 1.4, (26, 37, 32))
move(WT("1538") - 0.1, (20.4, 38.4, 7), 1.15, (19, 42, 15))
move(WT("at", 2) - 0.3, WIDE, 1.44, (23, 36, 26))
move(WT("twice") + 0.25, (16.52, 47.65, 8), 1.48, (20, 42, 30))
move(WT("after"), WIDE, 1.7, (21, 42, 32))
move(WT("treaty", 2), (14, 39, 43))
move(WT("then", 3), (26.24, 40.2, 1.32), 2, (24, 40, 9))
move(WT("but"), (32, 35, 29), 1.7, (28, 39, 8))
move(WT("later"), (34.2, 38, 23))
move(WT("one"), HOME, 0.55)
move(WT("three", 2) - 0.15, WIDE, 1.26, (29, 35, 26))
C.KEYS.append(C.K(OUTRO, WIDE, "lin"))
C.KEYS.append(C.K(TOTAL, (*WIDE[:2], WIDE[2] * 1.065), "ease"))
C.LIVE["punches"] = [
    WT("tiny"),
    WT("six"),
    WT("very"),
    quake,
    WT("fell"),
    WT("exploded"),
    WT("win"),
    WT("both"),
    WT("stopped"),
    WT("born"),
    WT("six", 2),
]

# Schematic inland limits. All shorelines come from Natural Earth.
BALKANS = [
    "Bulgaria",
    "Albania",
    "North Macedonia",
    "Kosovo",
    "Bosnia and Herzegovina",
    "Montenegro",
]
LEVANT = ["Syria", "Lebanon", "Israel", "Palestine", "Jordan"]
land = C.V.countries(
    BALKANS
    + LEVANT
    + [
        "Turkey",
        "Republic of Serbia",
        "Greece",
        "Algeria",
        "Libya",
        "Tunisia",
        "Egypt",
        "Iraq",
        "Saudi Arabia",
        "Yemen",
        "Hungary",
    ]
)
land["Serbia"] = land.pop("Republic of Serbia")


def drop_island(geom, lon, lat):
    p = Point(lon, lat)
    return unary_union([g for g in getattr(geom, "geoms", [geom]) if not g.contains(p)])


land["Greece"] = drop_island(land["Greece"], 19.83, 39.62)  # Corfu stayed Venetian
land["Turkey_ww"] = drop_island(
    land["Turkey"], 25.85, 40.16
)  # Imbros: Allied base in 1915


def region(name, *line):
    return land[name].intersection(Polygon(line))


tr = land["Turkey"]
land.update(
    {
        "seed": Point(START).buffer(0.035),
        "bursa": region(
            "Turkey",
            (28.85, 40.17),
            (28.97, 40.34),
            (29.27, 40.37),
            (29.6, 40.29),
            (29.92, 40.38),
            (30.34, 40.19),
            (30.28, 39.93),
            (30.06, 39.8),
            (29.77, 39.89),
            (29.34, 39.93),
            (29.21, 40.08),
        ),
        "asia": max(tr.geoms, key=lambda g: g.area).intersection(
            Polygon(
                [
                    (25.8, 39.1),
                    (25.8, 40.06),
                    (26.39, 40.18),
                    (26.61, 40.32),
                    (27.3, 40.45),
                    (30.7, 41.3),
                    (30.6, 39.5),
                    (29.6, 39.3),
                    (28.6, 39.45),
                    (27.6, 39.15),
                    (27, 38.8),
                ]
            )
        ),
        "bridge": tr.intersection(Point(26.64, 40.43).buffer(0.113)),
        "west": region(
            "Turkey", (25, 36), (25, 42.5), (36, 42.5), (35, 39), (32, 37), (30, 36)
        ),
        "siege": region(
            "Turkey", (25, 36), (25, 42.5), (36, 42.5), (35, 39), (32, 37), (30, 36)
        ).difference(Point(CITY).buffer(0.085)),
        "coast": region(
            "Algeria", (-2, 36), (-1, 34), (5, 33), (9, 33.5), (9, 38), (-2, 38)
        ),
        "tripoli": region("Libya", (9, 34), (11, 30), (19, 29), (25, 29), (25, 34)),
        "hejaz": region(
            "Saudi Arabia", (34, 30), (37, 30), (41, 21), (43, 16), (41, 16), (34, 26)
        ),
        "south": region("Yemen", (42, 18), (45, 17), (45, 12), (42, 12)),
        "buda": region(
            "Hungary", (17.6, 45), (17.95, 47), (19, 47.65), (20.4, 47.3), (21.3, 45)
        ),
    }
)
PEAK = (
    BALKANS
    + LEVANT
    + [
        "Turkey",
        "Serbia",
        "Greece",
        "Egypt",
        "Iraq",
        "Tunisia",
        "coast",
        "tripoli",
        "hejaz",
        "south",
        "buda",
    ]
)


def owners(t):
    if WT("ruling") <= t < WT("around") or t >= WT("three", 2):
        return dict.fromkeys(PEAK, RED)
    if t < WT("bursa") or t >= WT("one"):
        return {"seed": RED}
    if t < WT("1354"):
        return {"bursa": RED}
    if t < WT("in", 5):
        return dict.fromkeys(["asia"] + (["bridge"] if t >= WT("moved") else []), RED)
    if t < WT("exploded"):
        return dict.fromkeys(
            ["siege" if t < WT("fell") else "west", "Bulgaria", "North Macedonia"], RED
        )
    if t < WT("height"):
        names = BALKANS + LEVANT + ["Turkey", "Serbia", "Greece"]
        if t >= WT("Egypt"):
            names += ["Egypt", "hejaz"]
        if t >= WT("1538"):
            names += ["Iraq", "coast"]
        return dict.fromkeys(names, RED)
    if t >= WT("born"):
        return {"Turkey": GREEN}
    if t >= WT("but"):
        return {"Turkey_ww": RED}
    names = set(PEAK)
    if WT("reached", 2) + 0.30 <= t < WT("1683"):
        names -= set(["Iraq", "south", "Tunisia", "tripoli"])
    if WT("1529") <= t < WT("1683"):
        names.discard("buda")
    if t >= WT("shrank"):
        names.remove("buda")
    if t >= WT("war", 2):
        names.remove("south")
    if t >= WT("Greece"):
        names.remove("Greece")
    if t >= WT("Serbia"):
        names.remove("Serbia")
    if t >= WT("Algeria", 2):
        names.remove("coast")
    if t >= WT("treaty", 2):
        names -= set(["Tunisia", "Egypt"])
    if t >= WT("Balkans"):
        names -= set(BALKANS + ["tripoli"])
    if t >= WT("then", 3):
        names = (names - {"Turkey"}) | {"Turkey_ww"}
    return dict.fromkeys(names, RED)


@lru_cache(None)
def realm(names):
    return unary_union([land[name] for name in names])


def frame(t):
    fr = C.base(t)
    state = owners(t)
    C.fill(
        fr, C.NOW["cam"], realm(tuple(sorted(state))), next(iter(state.values())), 0.73
    )
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=CAST)
        return fr.convert("RGB")
    scene(fr, t)
    return C.finish(fr, t)


def audit_frame(t):
    C.NOW.update(t=t, cam=C.camera(t))
    C.REG.clear()
    fr = Image.new("RGBA", (C.W, C.H), (92, 138, 150))
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=CAST)
        return fr.convert("RGB")
    scene(fr, t)
    C.caption(fr, t)
    return fr.convert("RGB")


def arrow(fr, a, b, k, label):
    if k < 0.1:
        return
    x, y = a
    u, v = b
    dx, dy = u - x, v - y
    length = math.hypot(dx, dy)
    x1, y1 = x + k * dx, y + k * dy
    dx, dy = dx / length, dy / length
    d = ImageDraw.Draw(fr)
    for col, w in [(C.INK, 16), (C.YEL, 8)]:
        d.line((x, y, x1, y1), col, w)
        for sign in [-1, 1]:
            d.line(
                (x1, y1, x1 - 21 * dx + sign * 14 * dy, y1 - 21 * dy - sign * 14 * dx),
                col,
                w,
            )
    C.reg(
        "arrow",
        (min(x, x1) - 12, min(y, y1) - 12, max(x, x1) + 12, max(y, y1) + 12),
        label,
    )


# Each entry shares its impact clock with the sound mix.
SIEGES = (WT("1529"), WT("1683"))
LOSSES = [
    (WT("Greece"), (22, 38)),
    (WT("Serbia"), (21, 44)),
    (WT("Algeria", 2), (3, 36.5)),
    (WT("Balkans"), (23, 42)),
]
BATTLES = []
BOOMS = []  # per battle: the bigger shells that get a boom (and a muzzle flash), >= 0.55 s apart


def battle(kind, start, end, point=None, cloud=0, lead=0.0):
    # lead: the drums play alone for this long before the first cannon
    start_fire = start + lead
    duration = end - start_fire
    n = max(2, round(duration / 0.35))
    # Keep later shot patterns stable after combining the two sieges.
    index = len(BATTLES) + int(start > SIEGES[1])
    raw = C.barrage(start_fire, end, n, seed=7 + index)
    # Limit the jitter so neighboring shots cannot bunch or leave a long gap.
    shots = []
    for i, (at, u, scale) in enumerate(raw):
        beat = start_fire + i * duration / n
        shots.append((beat + (at - beat) * 0.22, u, scale))
    rng = C.np.random.default_rng(31 + index)
    booms, nxt = [], start_fire
    for at, u, scale in shots:
        if at >= nxt and at < end - 0.3:
            booms.append((at, rng.uniform(0.45, 0.8)))
            nxt = at + rng.uniform(0.55, 0.85)
    BOOMS.append(booms)
    BATTLES.append((kind, start, end, point, cloud, shots))


battle("wall", WT("Second"), WT("fell") + 0.32, lead=0.6)
battle("egypt", WT("Egypt"), WT("1526"), (36.0, 30.4), 0.6)
battle("moh", WT("Mohács"), WT("road") + 0.3, MOH, 1.15)
battle("sea", WT("Preveza"), WT("at", 2), lead=0.5)
battle("vienna", SIEGES[0], WT("turned") + 0.15, VIE, 1.15)
battle("war", WT("war"), WT("war", 2), (22, 43), 0.88)
battle("war", WT("war", 2), WT("treaty"), (32, 39), 0.95)
for (start, point), end in zip(LOSSES, [a for a, _ in LOSSES[1:]] + [WT("then", 3)]):
    battle("loss", start, end, point, 0.75)
battle("coast", WT("Gallipoli", 2), WT("but"))


def splash(fr, x, y, age):
    if not 0 <= age < 0.62:
        return
    d = ImageDraw.Draw(fr)
    u = age / 0.62
    r = 22 + 98 * u
    d.ellipse((x - r, y - 12, x + r, y + 12), outline="white", width=round(7 * (1 - u)))
    for i in range(-3, 4):
        px = x + 41 * i * u
        py = y - (172 - 31 * abs(i)) * 4 * u * (1 - u)
        w = 15 * (1 - u)
        d.ellipse((px - w, py - 2 * w, px + w, py + 2 * w), "#b5efff", BLUE, 3)


def battles(fr, t):
    for x, scale, delay in ((590, 0.55, 0), (622, 0.42, 0.16)):
        start = WT("fell") + delay
        C.smoke(fr, x, 920, t - start, WT("Istanbul") - start, scale, x == 590)
    for (kind, start, end, point, cloud, shots), booms in zip(BATTLES, BOOMS):
        if not start <= t < end:
            continue
        age, duration = t - start, end - start
        fx = Image.new("RGBA", fr.size)
        if point:
            x, y = C.scr(C.NOW["cam"], *point)
            if kind == "moh":  # keep the cloud off Suleiman's turban
                x, y = x + 150, y - 40
        columns = {"vienna": (468, 904), "sea": (380, 1150), "coast": (490, 1070)}
        if kind in columns:
            delay = 0.72 if kind == "sea" else 0.22
            C.smoke(fx, *columns[kind], age - delay, duration - delay, {"sea": 0.65, "vienna": 0.54}.get(kind, 0.75), True)
        if cloud:
            C.fight(fx, x, y, age, duration, cloud, swords=kind not in ("egypt", "loss", "vienna", "war"))
        for i, (at, u, scale) in enumerate(shots):
            dt = t - at
            if not 0 <= dt < 1:
                continue
            side = (-1, 1, 0)[i % 3]
            if kind == "wall":
                tx, ty = 621 + side * 122, 735 + 205 * u
            elif kind == "sea":
                tx, ty = 497 + side * 84, 935 + 145 * u
            elif kind == "vienna":
                tx, ty = x + 48 * side, y - 62 + 56 * u
            elif kind == "coast":
                tx, ty = 455 + 166 * u, 1140 - 305 * u
                splash(fx, 346 + 75 * u, 1175 + 45 * u, dt)
            else:
                tx, ty = x + side * cloud * 87, y + (u - 0.42) * 145
            size = 1.4 if kind == "coast" else max(1.2, 1.5 * scale)
            if kind == "vienna":
                size = min(size, 1.1)
            elif kind in ("loss", "war"):
                size = 0.9
            C.blast(fx, round(tx), round(ty), dt, size, dur=0.94, seed=i)
        if kind == "sea":
            for at, u, _ in shots:
                splash(fx, 456 + 90 * u, 1180 - 60 * u, t - at)
        if kind in ("wall", "sea", "vienna"):
            for at, _ in booms:  # the flash and the boom are one shot
                if not 0 <= t - at < 0.9 or at >= end - 0.24:
                    continue
                if kind == "sea":
                    tip = (279 + 159 * C.ease((at - start) / 1.72), 1105)
                else:
                    tip = (465, 770) if kind == "wall" else (656, 836)
                C.muzzle(fx, *tip, t - at, -1 if kind == "vienna" else 1, 1.4)
        if kind in ("vienna", "war"):
            # Keep the blades visible above the cannon smoke as the cloud shrinks.
            shrink = min(1, (end - t) / 0.3)
            k = C.eback(age / 0.3) * shrink
            C.crossed_swords(fx, x, y - 95 * cloud * k, age, cloud * 0.9 * shrink)
        fx.paste((0, 0, 0, 0), (C.SAFE_RIGHT, 950, C.W, C.H))  # only the caption corner is kept clear
        fx.paste((0, 0, 0, 0), (0, 1380, C.W, C.H))
        layer = fx
        fr.alpha_composite(C.fade(layer, min(1, (end - t) / 0.28)))
    # Let the cannon animate through both ends of the barrage.
    C.put(fr, "cannon", [711, 898], 0, 0, 95, SIEGES[0] - 0.3, WT("turned"), flip=True)


def scene(fr, t):
    battles(fr, t)
    cam = C.NOW["cam"]

    def pos(p):
        return C.scr(cam, *p)

    def actor(name, x, y, h, start, end, line=None, cue=None, flip=False):
        slide = (1 - C.ease((t - start) / 0.42)) * 85
        head = C.put(
            fr,
            name,
            [x + (-slide if x < 540 else slide), y],
            0,
            0,
            h,
            start,
            end - 0.3,
            flip=flip,
        )
        if head and line and t < end - 0.3:
            C.bubble(fr, *head, line, t - cue, True)

    def title(text, start, style="y", slot=1):
        C.sticker(fr, text, style, t - start, slot)

    def big(text, start, size=146, y=324):
        C.bigtext(fr, text, t - start, STORY_END, y, size, C.YEL)

    def pin(p, text, start, color=RED, dy=-80, dx=0):
        if t <= start:
            return
        x, y = pos(p)
        r = round(17 * C.eback((t - start) / 0.28))
        if r > 1:
            C.dot(fr, x, y, r)
            C.reg("dot", (x - r, y - r, x + r, y + r), text)
        C.tag(fr, x + dx, y + dy, text, color, t - start, 39)

    def origin(start):
        x, y = pos(START)
        r = 26 + 5 * math.sin((t - start) * 6)
        ImageDraw.Draw(fr).circle((x, y), r, RED, C.INK, 5)
        C.reg("marker", (x - r, y - r, x + r, y + r), "principality")

    opening = WT("it") - 0.65
    if t < WT("around") or t >= WT("one"):
        C.tag(
            fr,
            540,
            225,
            "OTTOMAN EMPIRE",
            RED,
            t - (opening if t < WT("around") else WT("one")),
            56,
        )
    if t < WT("around"):
        actor(
            "osman_proud" if t < WT("tiny") else "osman_point",
            220,
            1250,
            392,
            opening,
            WT("ruling"),
            "HERE!",
            WT("started"),
        )
        if t < WT("ruling"):
            title("TINY STATE", opening)
            origin(opening)
        if t < WT("it", 2):
            C.face(
                fr,
                790,
                1050,
                123,
                "shocked" if t >= WT("tiny") else "happy",
                t - opening,
            )
            C.tag(fr, 658, 710, "ANATOLIA", RED, t - WT("Anatolia"), 46)
        if t >= WT("ruling"):
            title("THREE CONTINENTS", WT("three"))
            actor("kanuni_proud", 175, 1315, 291, WT("ruling"), WT("around"))
            C.face(fr, 545, 813, 76, "smug", t - WT("continents"))
            big("600+ YEARS", WT("six"), 112, 590)
    elif t < WT("his"):
        big("AROUND 1300", WT("around"), 108)
        actor(
            "osman_proud" if t < WT("ruled") else "osman_point",
            230,
            1240,
            406,
            WT("leader"),
            WT("his"),
        )
        C.tag(fr, 228, 693, "OSMAN", RED, t - WT("Osman"), 45)
        if t >= WT("around"):
            origin(WT("around"))
        if t >= WT("around") + 1.0:
            C.face(
                fr,
                793,
                1060,
                112,
                "happy" if t < WT("small", 2) else "shocked",
                t - WT("around") - 1.0,
            )
        if t >= WT("very"):
            title("VERY SMALL", WT("very"), "r", 2)
        else:
            title("SMALL", WT("small"), "y", 2)
    elif t < WT("in", 5):
        actor(
            "orhan_cheer" if t < quake or t >= WT("moved") else "orhan_shock",
            204,
            1255,
            331,
            WT("his"),
            WT("in", 5),
        )
        if t < WT("then"):
            title("ORHAN", WT("son"))
            pin(BURSA, "BURSA", WT("Bursa"))
        else:
            big("1354", WT("1354"))
            actor(
                "wall",
                (
                    565 + 16 * math.sin(52 * (t - quake)) * C.cl(1 - (t - quake))
                    if t >= quake
                    else 565
                ),
                871,
                190,
                WT("an"),
                WT("they"),
            )
            if t < WT("they"):
                title("EARTHQUAKE!", quake, "r", 2)
            else:
                title("FIRST FOOTHOLD", WT("first"), "y", 2)
                C.tag(fr, 315, 720, "EUROPE", RED, t - WT("in", 4), 38)
                arrow(
                    fr,
                    pos((26.79, 40.25)),
                    pos((26.69, 40.365)),
                    C.ease((t - WT("moved")) / 0.46),
                    "crossing",
                )
            pin(
                GEL,
                "GALLIPOLI",
                WT("Gallipoli"),
                dy=91 - 187 * C.ease((t - WT("they")) / 0.36),
                dx=-222 * math.sin(math.pi * C.ease((t - WT("they")) / 0.36)),
            )
    elif t < WT("then", 2):
        big("1453", WT("1453"))
        actor(
            "fatih_point" if t < WT("fell") else "fatih_win",
            135,
            860,
            283,
            WT("Mehmed"),
            WT("then", 2),
        )
        actor("cannon", 370, 905, 175, WT("Second"), WT("fell") + 0.3)
        actor("wall", 569, 885, 108, WT("Mehmed") - 0.35, WT("fell") + 0.3)
        if t < WT("Istanbul"):
            pin(CITY, "CONSTANTINOPLE", WT("Constantinople"), BLUE, -259)
            if t < WT("Constantinople"):
                title("MEHMED II", WT("Second"), "y", 2)
            C.stamp(fr, "FELL", t - WT("fell"), x=620, y=1040, size=72)
        else:
            pin(CITY, "ISTANBUL", WT("Istanbul"))
            title("CAPITAL", WT("capital"), "y", 2)
    elif t < WT("1517"):
        title("THE MAP", WT("map"))
        big("EXPLODED!", WT("exploded"), 123, 620)
        C.face(fr, 560, 895, 149, "shocked", t - WT("exploded"))
    elif t < WT("1526"):
        big("1517", WT("1517"))
        title("EGYPT", WT("Egypt"), "y", 2)
        C.face(fr, *pos((30, 26)), 131, "shocked", t - WT("Egypt"))
    elif t < WT("1538"):
        big("1526", WT("1526"))
        actor("kanuni_proud", 230, 1250, 390, WT("Mohács") - 0.3, WT("1538"))
        actor(
            "jan_march",
            147 + 192 * C.ease((t - WT("Mohács")) / 1.25),
            821,
            212,
            WT("Mohács"),
            WT("Hungary"),
            flip=True,
        )
        pin(MOH, "MOHÁCS", WT("Mohács"), dy=197)
        title("HUNGARY", WT("Hungary"), "y", 2)
        arrow(
            fr,
            pos((18.7, 46.3)),
            pos((19.04, 47.47)),
            C.ease((t - WT("road")) / 0.55),
            "road",
        )
    elif t < WT("at", 2):
        big("1538", WT("1538"))
        actor("barbaros_laugh", 747, 1270, 321, WT("Preveza") - 0.6, WT("at", 2))
        actor(
            "galley",
            197 + 159 * C.ease((t - WT("Preveza")) / 1.72),
            1210,
            239,
            WT("Preveza"),
            WT("at", 2),
        )
        pin(PRE, "PREVEZA", WT("Preveza"))
        title("VICTORY AT SEA", WT("win"), "b", 2)
    elif t < WT("twice") + 0.25:
        big("AT ITS HEIGHT", WT("height"), 94, 276)
        for name, cue, point, x, y, offset in [
            ("ALGERIA", WT("Algeria"), (3, 36.6), 177, 621, 54),
            ("PERSIAN GULF", WT("Persian"), (48, 30), 840, 699, 54),
            ("HUNGARY", WT("Hungary", 2), (19.1, 47.3), 447, 470, 54),
            ("YEMEN", WT("Yemen") - 0.28, (44, 15.4), 687, 1300, -53),
        ]:
            C.tag(fr, x, y, name, RED, t - cue, 38)
            arrow(fr, (x, y + offset), pos(point), C.ease((t - cue) / 0.28), name)
    elif t < WT("after"):
        back = t >= WT("turned")
        actor(
            "vien_cheer" if back else "vien_stop",
            245,
            1170,
            358,
            WT("gates"),
            WT("after"),
            None if back else "STOP!",
            WT("1529"),
            flip=True,
        )
        actor(
            "jan_back" if back else "jan_march",
            703 + 70 * C.ease((t - WT("turned")) / 0.95),
            1260,
            335,
            WT("reached", 2) + 0.25,
            WT("after"),
        )
        pin(VIE, "VIENNA", WT("Vienna"), BLUE, -255)
        if t < WT("1529"):
            title("TWICE", WT("twice") + 0.25)
        elif t < WT("1683"):
            big("1529", WT("1529"))
        elif t < WT("both"):
            big("1683", WT("1683"))
        else:
            title("TURNED BACK", WT("both"), "r")
    elif t < WT("then", 3):
        if t < WT("Greece"):
            title("SHRINKING", WT("slowly"), "r")
            actor("jan_tired", 221, 1300, 272, WT("war"), WT("treaty"))
            actor(
                "dip_scroll" if t < WT("treaty", 2) else "dip_sign",
                216,
                1300,
                299,
                WT("treaty"),
                WT("Greece"),
            )
            if t < WT("treaty"):
                big("WAR AFTER WAR", WT("war"), 84, 546)
            else:
                big("TREATY AFTER TREATY", WT("treaty"), 71, 590)
        else:
            for name, cue, p in reversed(
                [
                    ("GREECE", WT("Greece"), (22, 38)),
                    ("SERBIA", WT("Serbia"), (21, 44)),
                    ("ALGERIA", WT("Algeria", 2), (3, 36.5)),
                    ("BALKANS", WT("Balkans"), (23, 42)),
                ]
            ):
                if t >= cue:
                    title("LOST TERRITORY", WT("Greece"), "b")
                    pin(p, name, cue, BLUE, -190)
                    break
    elif t < WT("but"):
        title("WORLD WAR I", WT("first", 2), "b")
        pin((26.285, 40.24), "GALLIPOLI", WT("Gallipoli", 2), dy=-214)
        actor(
            "kemal_1915",
            765,
            1280,
            342,
            WT("Ottoman"),
            WT("but"),
            "HOLD!",
            WT("stopped"),
            flip=True,
        )
        actor(
            "allied_wade",
            179 + 133 * C.ease((t - WT("huge")) / 0.88),
            1270,
            296,
            WT("huge"),
            WT("but"),
        )
    elif t < WT("later"):
        if t < WT("in", 8):
            if t >= WT("exhausted") + 0.15:
                C.face(fr, *pos((34.5, 39.0)), 95, "sad", t - WT("exhausted") - 0.15)
            if t >= WT("was", 2):
                title("EXHAUSTED", WT("was", 2), "r")
        else:
            big("1922", WT("1922"))
            actor("throne", 500, 1170, 350, WT("1922"), WT("later"))
            title("SULTANATE", WT("sultanate"), "y", 2)
            if t >= WT("abolished") - 0.15:
                k = min(1.0, (WT("later") - t) / 0.30)  # shrink with the throne
                if k > 0.15:
                    C.stamp(
                        fr,
                        "ABOLISHED",
                        t - WT("abolished") + 0.19,
                        x=480,
                        y=1235,
                        size=int(56 * k),
                    )
    elif t < WT("one"):
        actor(
            "ata_hat" if t < WT("born") else "ata_wave",
            204,
            1260,
            362,
            WT("later"),
            WT("one"),
        )
        if t < WT("Turkey"):
            title("A YEAR LATER", WT("later"))
        else:
            title("TURKEY", WT("Turkey"), "b")
        pin(ANK, "ANKARA", WT("Ankara"), BLUE)
        big("CAPITAL", WT("capital", 2), 88, 591)
    else:
        title("ONE SMALL STATE", WT("one"))
        if t < WT("three", 2):
            origin(WT("one"))
        title("THREE CONTINENTS", WT("three", 2), "b", 2)
        big("600 YEARS", WT("six", 2), 110, 725)
        actor("osman_proud", 190, 1300, 280, WT("small", 4) + 0.25, TOTAL + 1)
        C.tag(fr, 615, 1290, "WHICH EMPIRE NEXT?", BLUE, t - WT("which"), 42)


def audio():
    s = C.Sfx(TOTAL)
    for at in flights:
        s.add("whoosh", at, 0.45 if abs(at - WT("1453")) < 0.4 else 1.0, d=0.85)
    for sound, cues in [
        (
            "thud",
            [
                WT("1453"),
                WT("exploded"),
                WT("abolished"),
            ],
        ),
        (
            "pop",
            [
                WT("tiny"),
                WT("Bursa"),
                WT("moved"),
                WT("Preveza"),
                WT("one"),
                WT("three", 2),
            ],
        ),
        ("boing", [WT("very"), WT("back")]),
        (
            "ding",
            [
                WT("six"),
                WT("Istanbul"),
                WT("win"),
                WT("born"),
                WT("six", 2),
                WT("next"),
            ],
        ),
    ]:
        for at in cues:
            s.add(sound, at, 0.40 if at == WT("win") else 0.75)
    s.add("waves", WT("Preveza"), 0.5, d=WT("at", 2) - WT("Preveza") + 0.4)
    s.add("drums", WT("Preveza"), 0.6, d=WT("at", 2) - WT("Preveza"))
    s.add("scratch", WT("treaty"), 0.6, d=0.65)
    s.add("thud", quake, 0.60)
    s.add("rumble", quake, 0.61, d=WT("walls") - quake)
    s.add("drums", WT("Second"), 0.84, d=WT("cannons") - WT("Second"))
    for at in SIEGES:
        s.add("drums", at - 1.18, 0.74, d=1.28)
    for (kind, start, end, _, cloud, shots), booms in zip(BATTLES, BOOMS):
        guns = C.Sfx(end - start)
        # sieges and the sea battle: guns and shouting, no swords
        bed = {"coast": "gunfire", "wall": "siege", "sea": "siege"}.get(kind, "battle")
        guns.add(bed, 0, 0.78, d=end - start)
        if cloud:
            guns.add("clash", 0, 0.64)
        for at, g in booms:
            guns.add("boom", at - start, g)
        if kind == "sea":  # cannonballs falling into the water
            for at, u, _ in shots[1::2]:
                guns.add("splash", at - start, 0.55)
        offset = int(start * guns.SR)
        fade = min(guns.n, int(0.28 * guns.SR))
        guns.buf[-fade:] *= C.np.linspace(1, 0, fade)
        s.buf[offset : offset + guns.n] += 0.28 * guns.buf
    # Keep the original three-second fade up to the last spoken sample.
    music = C.make_music(STORY_END, os.path.join(S.out, "music.wav"))
    original, rate = C.sf.read(music)
    C.make_music(TOTAL, music)
    track, _ = C.sf.read(music)
    cut = round(VOICE_END * rate)
    track[:cut] = original[:cut]
    track[cut:] *= (STORY_END - VOICE_END) / 3
    C.sf.write(music, track, rate)
    s.add("outro", OUTRO, 0.42)
    return s.write(os.path.join(S.out, "sfx.wav")), music


if __name__ == "__main__":
    C.main(S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "osmanli")

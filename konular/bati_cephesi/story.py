"""A Trench From the Sea to Switzerland. Preview with kare or denetle."""

import math
import os
import sys
from functools import lru_cache
from PIL import Image, ImageDraw
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import substring, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C

C.setup_map(-12, 22, 61, 37, K=110)
S = C.Story(HERE)
WT, TOTAL = S.WT, S.total
BLUE = (46, 111, 188)
OLIVE = (91, 117, 66)
BROWN = (72, 39, 26)
NAVY = (30, 66, 116)
ALLY = (206, 104, 72)  # Allies: coral, never sea-blue
WIDE = (5.12, 49.06, 8.6)
C.KEYS[:] = [C.K(WT("in"), WIDE, "lin")]
flights = []


def move(at, view, duration, mid=None):
    _, x, y, s, _ = C.KEYS[-1]
    assert at >= C.KEYS[-1][0]
    flights.append(at)
    C.KEYS.append(C.K(at, (x, y - s * 0.02, s), "lin"))
    if mid:
        C.KEYS.append(C.K(at + duration / 2, mid, "ease"))
    C.KEYS.append(C.K(at + duration, view, "ease"))


aug = WT("august")
race = WT("then")
sea = WT("sea", 2)
now = WT("now")
truce = WT("at", 2)
verdun = WT("1916")
spring = WT("spring")
nov = WT("november")
end = WT("more", 2)
move(aug, (3.81, 49.58, 5.55), 1.25, (4.5, 49.2, 7))
move(WT("front"), (2.85, 48.84, 1.85), 0.75)
move(race, (2.9, 50.17, 3.94), 1.1, (3, 49.36, 3.4))
move(sea + 0.31, (2.8, 51.045, 0.59), 1.15, (2.85, 50.74, 1.85))
move(now, WIDE, 1.45, (3.24, 50.25, 3.65))
move(WT("between"), (2.87, 50.7, 0.84), 1.14, (3.42, 50.08, 3.6))
move(verdun, (5.38, 49.03, 1.65), 1.48, (4.1, 49.75, 4.7))
move(WT("moved", 2) + 0.12, (2.69, 49.96, 1.36), 1.05, (4, 49.44, 4.55))
move(spring, (3.73, 49.57, 5.1), 1.32, (3.1, 49.75, 3.2))
move(nov, (4.05, 50.2, 2.6), 0.95)
move(end, WIDE, 1.27, (4.7, 49.5, 5.55))
C.KEYS.append(C.K(TOTAL + 1, WIDE, "lin"))
C.LIVE["punches"] = [
    WT(w)
    for w in (
        "ditch",
        "barely",
        "belgium",
        "taxis",
        "stopped",
        "hit",
        "gates",
        "hands",
        "football",
        "ten",
        "tanks",
        "push",
        "pushed",
        "next",
    )
]

front = [
    (2.75, 51.13),
    (2.86, 51.03),
    (2.88, 50.85),
    (2.88, 50.69),
    (2.78, 50.29),
    (2.65, 50),
    (3, 49.58),
    (3.32, 49.38),
    (4.03, 49.25),
    (4.95, 49.2),
    (5.39, 49.16),
    (5.54, 48.89),
    (6.05, 48.9),
    (6.7, 48.6),
    (7.05, 48.15),
    (7.15, 47.5),
]
marne = (
    front[:4]
    + [
        (2.48, 50.24),
        (2.39, 49.87),
        (2.53, 49.42),
        (2.9, 48.95),
        (3.85, 48.95),
        (4.82, 49.1),
    ]
    + front[10:]
)
salient = (
    front[:3]
    + [
        (2.67, 50.69),
        (2.72, 50.29),
        (2.48, 49.93),
        (2.57, 49.65),
        (3.4, 49.05),
        (4.03, 49.21),
    ]
    + front[9:]
)
final = [
    (3.52, 51.28),
    (3.72, 51.05),
    (3.8, 50.85),
    (3.87, 50.62),
    (3.95, 50.45),
    (4.27, 50.22),
    (4.59, 49.96),
    (4.94, 49.7),
    (5.28, 49.55),
    (5.57, 49.43),
    (5.77, 49.32),
    (5.94, 49.1),
] + front[12:]
countries = C.V.countries(
    ["France", "Belgium", "Luxembourg", "United Kingdom", "Germany"]
)
west = (
    unary_union([countries[n] for n in ("France", "Belgium", "Luxembourg")])
    .intersection(box(-5, 42, 10, 53))
    .simplify(0.00035)
)
shore = west.intersection(LineString([(2.75, 51), (2.75, 52)])).bounds[3]
east = countries["Germany"]
britain = countries["United Kingdom"]


def progress(t, a, b):
    return C.ease((t - a) / (b - a))


def blend(a, b, k):
    return [(x + (u - x) * k, y + (v - y) * k) for (x, y), (u, v) in zip(a, b)]


def boundary(t):
    if aug <= t < race:
        return blend(marne, front, progress(t, WT("so"), WT("digging")))
    p = front.copy()
    if WT("barely") <= t < aug:
        p[7] = (3.32 + 0.048 * math.sin((t - WT("barely")) * 10), 49.38)
    if WT("fighting") <= t < WT("the", 16):
        p[10] = (5.39, 49.16 + 0.012 * math.sin((t - WT("fighting")) * 9))
    p[5] = (2.65 + 0.065 * progress(t, WT("gained"), WT("miles")), 50)
    p = blend(p, salient, progress(t, WT("huge"), WT("loose")))
    return blend(p, final, progress(t, WT("pushed"), nov))


def owners(t):
    k = (
        1
        - progress(t, aug - 0.48, aug + 0.22)
        + progress(t, WT("marched"), WT("france"))
    )
    return regions(tuple(boundary(t)), k)


@lru_cache(maxsize=24)
def regions(p, k):
    held = west.intersection(
        Polygon([(p[0][0], 53), *p, (7.15, 47.42), (10, 47.42), (10, 53)])
    )
    # Rewind the occupation for August, then sweep southwest from the border.
    if k < 1:
        # An expanding arc crosses Belgium first and reaches the Marne last.
        held = held.intersection(Point(6.22, 50.84).buffer(4.55 * k))
    return [
        (east, OLIVE),
        (britain, ALLY),
        (west.difference(held), ALLY),
        (held, OLIVE),
    ]


def frame(t):
    fr = C.base(t)
    for geom, col in owners(t):
        if not geom.is_empty:
            C.fill(fr, C.NOW["cam"], geom, col, 0.73)
    scene(fr, t)
    return C.finish(fr, t)


def audit_frame(t):
    C.NOW.update(t=t, cam=C.camera(t))
    C.REG.clear()
    fr = Image.new("RGBA", (C.W, C.H), (92, 138, 150))
    scene(fr, t)
    C.caption(fr, t)
    return fr.convert("RGB")


def arrow(fr, a, b, k, label):
    if k < 0.1:
        return
    x, y = a
    u, v = blend([a], [b], k)[0]
    length = math.hypot(u - x, v - y)
    dx, dy = (u - x) / length, (v - y) / length
    d = ImageDraw.Draw(fr)
    for color, width in [(C.INK, 23), (C.YEL, 12)]:
        d.line((x, y, u, v), color, width)
        for s in (-1, 1):
            d.line(
                (u, v, u - 28 * dx + s * 20 * dy, v - 28 * dy - s * 20 * dx),
                color,
                width,
            )
    for i in range(10):
        pts = blend([a], [b], k * i / 10) + blend([a], [b], k * (i + 1) / 10)
        x0, y0 = pts[0]
        x1, y1 = pts[1]
        C.reg(
            "map", (min(x0, x1) - 21, min(y0, y1), max(x0, x1) + 21, max(y0, y1)), label
        )


def trench(fr, t, pos):
    p = boundary(t)
    a, b = 0, 1
    if t < aug:
        b = (0.035 + 0.965 * progress(t, WT("dug"), WT("switzerland") + 0.25)) * (
            1 - progress(t, aug - 0.48, aug)
        )
    elif t < WT("started"):
        return
    elif t < now:
        pivot = LineString(p[:8]).length / LineString(p).length
        a = pivot * (1 - progress(t, WT("raced"), sea)) - 0.038 * progress(
            t, WT("started"), WT("digging")
        ) * (1 - progress(t, race, WT("both")))
        b = pivot + (1 - pivot) * progress(t, WT("started"), WT("north"))
    if b <= a:
        return
    route = substring(LineString(p), a, b, normalized=True)
    # Nieuwpoort is inland. Follow the last stretch out to the mapped shore.
    if p[0][0] == front[0][0] and a == 0 and route.length > 0:
        route = LineString([(2.75, shore), *route.coords])
    # Clip before projection on the very tight Yser view.
    visible = route.intersection(C.view_box(C.NOW["cam"]))
    d = ImageDraw.Draw(fr)
    for part in getattr(visible, "geoms", [visible]):
        if part.is_empty or part.length == 0:
            continue
        line = LineString([pos(q) for q in part.coords]).intersection(
            box(0, 554, 1080, 1330)
        )
        # Leave a narrow opening for the clasped hands.
        clasp = progress(t, WT("climbed"), WT("shook")) - progress(
            t, WT("then", 2), WT("back")
        )
        if clasp > 0:
            line = line.difference(box(420, 882 - 224 * clasp, 660, 882 + 224 * clasp))
        for seg in getattr(line, "geoms", [line]):
            if seg.length < 2:
                continue
            pts = list(seg.coords)
            d.line(pts, (255, 232, 173), 38, joint="curve")
            # Square traverses on alternate sides of the centreline.
            steps = []
            for i in range(math.ceil(seg.length / 21)):
                start = i * 21
                stop = min(start + 21, seg.length)
                x, y = seg.interpolate(start).coords[0]
                u, v = seg.interpolate(stop).coords[0]
                m = (-1) ** i * 7 / max(1, math.hypot(u - x, v - y))
                steps.extend(
                    [
                        (x - (v - y) * m, y + (u - x) * m),
                        (u - (v - y) * m, v + (u - x) * m),
                    ]
                )
            d.line(steps, BROWN, 15, joint="curve")
            d.line(steps, (140, 83, 42), 5, joint="curve")
            # Disjoint horizontal slices keep the empty corners of bends out of the audit.
            for y in range(480, 1360, 80):
                piece = seg.intersection(box(-50, y, 1130, y + 80))
                if not piece.is_empty:
                    l, top, r, bot = piece.bounds
                    C.reg(
                        "trench",
                        (l - 19, max(y, top - 19), r + 19, min(y + 80, bot + 19)),
                        "front",
                    )


def scene(fr, t):
    cam = C.NOW["cam"]

    def pos(p):
        return C.scr(cam, *p)

    def actor(name, x, y, h, start, stop, flip=False, slide=0, bob=False):
        offset = slide * (1 - progress(t, start, start + 0.45))
        return C.put(fr, name, [x + offset, y], 0, 0, h, start, stop - 0.3, flip, bob)

    def tag(text, x, y, start, size=40, col=NAVY):
        C.tag(fr, x, y, text, col, t - start, size)

    def title(text, start, style="y"):
        C.sticker(fr, text, style, t - start, 1)

    def big(text, start, stop, size=140):
        C.bigtext(fr, text, t - start, stop - start, 335, size)

    def face(x, y, expr, start):
        C.face(fr, x, y, 83, expr, t - start)

    def paris(start):
        x, y = pos((2.35, 48.86))
        C.dot(fr, x, y)
        C.reg("dot", (x - 14, y - 14, x + 14, y + 14), "Paris")
        tag("PARIS", x, y + 73, start)

    def ends(start, swiss):
        x, y = pos(boundary(t)[0])
        tag("SEA", x - 108, y + 48, start, 37)
        x, y = pos(front[-1])
        tag("SWITZERLAND", x - 190, y + 18, swiss, 35, BROWN)

    trench(fr, t, pos)
    if t < aug:
        big("1914", WT("1914"), WT("more"))
        actor("fr_dig", 292, 1300, 310, WT("in") - 0.65, aug)
        actor("de_dig", 650, 858, 308, WT("in") - 0.65, aug, True)
        face(111, 916, "sweat", WT("in") - 0.4)
        face(900, 728, "shocked" if t >= WT("dug") else "smug", WT("in") - 0.4)
        ends(WT("armies"), WT("to"))
        if t < WT("barely"):
            title("3+ YEARS", WT("more"))
        else:
            title("BARELY MOVED", WT("barely"), "r")
    elif t < WT("front"):
        big("AUG 1914", aug, WT("germany"), 120)
        title("BELGIUM", WT("through"))
        C.face(fr, 958, 711, 74, "smug", t - WT("germany"))
        face(125, 990, "worried", aug + 1.26)
        k = progress(t, WT("marched"), WT("paris") + 0.45)
        arrow(fr, pos((5.42, 50.81)), pos((2.93, 49.12)), k, "advance")
        actor(
            "de_march",
            809 - 53 * k,
            1130 + 52 * k,
            300,
            WT("germany"),
            WT("front"),
            False,
            35,
            True,
        )
        if t >= WT("paris"):
            paris(WT("paris"))
        actor(
            "fr_run",
            184 + 113 * progress(t, WT("rushed"), WT("front")),
            848,
            295,
            WT("france"),
            WT("front"),
            True,
            -65,
            True,
        )
    elif t < race:
        if t < WT("at"):
            paris(WT("some"))
            k = progress(t, WT("rode"), WT("at"))
            actor(
                "taxi",
                331 + 370 * k,
                903 - 52 * k,
                183,
                WT("some"),
                WT("at"),
                slide=-75,
            )
            head = actor(
                "taxi_man",
                498 + 205 * k,
                1316 - 12 * k,
                253,
                WT("even"),
                WT("at"),
                slide=-45,
            )
            if head:
                C.bubble(fr, *head, "HOP IN!", t - WT("paris", 2), size=36)
            title("PARIS TAXIS", WT("taxis"))
        else:
            x, y = pos((2.9, 48.95))
            tag("MARNE", x, y + 103, WT("marne"))
            head = actor("fr_stop", 275, 1090, 373, WT("river"), race, True, -70)
            if head and t < WT("started"):
                C.bubble(fr, *head, "HALT!", t - WT("stopped"), True)
            k = progress(t, WT("so"), WT("started"))
            actor(
                "de_shock",
                795 + 60 * k,
                868 - 160 * k,
                326,
                WT("germans"),
                WT("started"),
                slide=65,
            )
            actor("de_dig", 787, 877, 260, WT("started"), race, True, 65)
    elif t < now:
        if t < sea + 0.31:
            if t < WT("hit"):
                title("RACE NORTH", WT("raced"))
            k = progress(t, WT("raced"), sea)
            for side, name in [(-1, "uk_run"), (1, "de_march")]:
                x = 510 + side * 141
                arrow(fr, (x, 1110), (x, 550), k, name)
                actor(
                    name,
                    516 + side * 323,
                    1210 - 360 * k,
                    277,
                    WT("both"),
                    sea + 0.31,
                    name == "uk_run",
                    side * 50,
                    True,
                )
            if t >= WT("nobody"):
                tag("NO WINNER", 275, 1250, WT("nobody"))
            if t >= WT("hit"):
                C.stamp(fr, "SEA!", t - WT("hit"), 540, 373, 68)
        else:
            actor("lock_wheel", 176, 938, 313, WT("belgians") + 0.61, now, slide=-64)
            actor(
                "sluice",
                794,
                787 - 85 * progress(t, WT("opened"), WT("gates") + 0.25),
                205,
                WT("opened"),
                now,
                slide=58,
            )
            title("SEA GATES", WT("gates"))
            k = progress(t, WT("flooded"), WT("germans", 2))
            if k > 0.01:
                a = pos(front[0])
                flood = [
                    (a[0] - 63 * (1 - k) + dx * k, a[1] - 68 * (1 - k) + dy * k)
                    for dx, dy in [
                        (-68, -77),
                        (-48, 12),
                        (-27, 71),
                        (20, 135),
                        (38, 195),
                        (105, 267),
                        (75, 288),
                        (12, 268),
                        (-9, 229),
                        (-43, 208),
                        (-55, 148),
                        (-90, 101),
                        (-79, 39),
                        (-93, -8),
                    ]
                ]
                d = ImageDraw.Draw(fr)
                d.polygon(flood, (41, 183, 232), outline=(18, 102, 161), width=5)
                patch = Polygon(flood)
                for y in range(560, 1160, 40):
                    part = patch.intersection(box(0, y, 1080, y + 40))
                    if not part.is_empty:
                        C.reg("map", part.bounds, "Yser flood")
            tag("YSER", 414, 1178, WT("fields"))
    elif t < WT("between"):
        title("ONE LINE", WT("one"))
        ends(WT("from", 2), WT("swiss"))
    elif t < verdun:
        if t < truce:
            tag("NO MAN'S LAND", 273, 835, WT("no"), 45, BROWN)
        else:
            title("CHRISTMAS 1914", WT("christmas"))
        k = progress(t, WT("climbed"), WT("hands")) - progress(
            t, WT("then", 2), WT("trenches", 2)
        )
        actor(
            "uk_hand", 254 + 192 * k, 1076, 360, WT("1914", 3), WT("played"), True, -72
        )
        actor("de_hand", 826 - 181 * k, 1055, 360, WT("1914", 3), verdun, True, 70)
        actor("uk_kick", 243 + 108 * k, 1060, 357, WT("played"), verdun, slide=-80)
        if t >= WT("football"):
            tag("FOOTBALL!", 340, 1200, WT("football"))
    elif t < spring:
        if t < WT("moved", 2) + 0.12:
            big("1916", verdun, WT("ten"))
            title("10 MONTHS", WT("ten"))
            x, y = pos(front[10])
            tag("VERDUN", x - 43, y - 111, WT("verdun"), 45, BROWN)
            actor(
                "fr16_tired",
                304,
                1275,
                359,
                WT("verdun"),
                WT("moved", 2) + 0.12,
                slide=-80,
            )
            face(812, 805, "sad", WT("hardly"))
        else:
            x, y = pos(front[5])
            tag("SOMME", x - 155, y + 108, WT("somme"))
            actor("uk16_point", 182, 910, 333, WT("somme") + 0.06, spring, slide=-62)
            k = progress(t, WT("tanks"), WT("battle"))
            actor("tank", 211 + 205 * k, 1295, 142, WT("tanks"), spring, slide=-65)
            if t < WT("only"):
                title("FIRST TANKS", WT("tanks"))
            else:
                title("ONLY A FEW MILES", WT("only"))
    elif t < nov:
        big("SPRING 1918", spring, WT("last"), 99)
        if t >= WT("germany", 2):
            paris(WT("germany", 2))
        k = progress(t, WT("huge"), WT("loose"))
        actor(
            "de18_rush",
            809 - 289 * k,
            914,
            346,
            WT("germany", 2),
            WT("then", 3),
            True,
            80,
            True,
        )
        if t < WT("then", 3):
            title("ONE LAST PUSH", WT("last"))
        else:
            title("THE ALLIES", WT("allies", 2), "b")
            k = progress(t, WT("pushed"), nov)
            actor(
                "us_march",
                139 + 339 * k,
                1004,
                312,
                WT("american"),
                nov,
                slide=-30,
                bob=True,
            )
            actor(
                "de18_back",
                562 + 327 * k,
                904,
                321,
                WT("allies", 2),
                nov,
                slide=80,
                bob=True,
            )
    elif t < end:
        big("11.11.1918", nov, WT("silent"), 110)
        actor("clock", 765, 888, 341, WT("1918", 2), end, slide=65)
        if t >= WT("11"):
            tag("11:00", 273, 1090, WT("11"), 79, BROWN)
        if t >= WT("silent"):
            title("SILENCE", WT("silent"), "b")
    else:
        if t < WT("one", 3):
            big("4+ YEARS", WT("four"), WT("one", 3), 118)
        elif t < WT("which"):
            title("ONE LONG DITCH", WT("one", 3))
        else:
            tag("WHICH WAR SHOULD WE MAP NEXT?", 540, 350, WT("which"), 40)
        ends(WT("war") + 0.06, WT("most"))
        actor("fr_cheer", 269, 1172, 353, WT("which"), TOTAL, slide=-87)


def audio():
    s = C.Sfx(TOTAL)
    for at in flights:
        s.add("whoosh", at, d=1)
    for sound, cues in [
        ("thud", [WT("stopped"), WT("hit"), WT("tanks"), WT("push")]),
        (
            "pop",
            [
                WT("1914"),
                WT("paris"),
                WT("taxis"),
                WT("gates"),
                WT("ten"),
                WT("american"),
            ],
        ),
        ("boing", [WT("barely"), WT("football")]),
        ("ding", [WT("switzerland"), WT("hands"), WT("11"), WT("next")]),
    ]:
        for at in cues:
            s.add(sound, at, 0.72)
    for at in [WT("dug"), WT("started"), WT("raced")]:
        s.add("scratch", at, 0.5, d=0.85)
    s.add("waves", WT("flooded"), 0.55, d=1.9)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav")
    )


if __name__ == "__main__":
    C.main(
        S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "bati_cephesi"
    )

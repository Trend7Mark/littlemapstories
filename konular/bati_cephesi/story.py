"""A Trench From the Sea to Switzerland. Preview with kare or denetle."""

import numpy as np
import soundfile as sf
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
WT = S.WT
VOICE_END = C.sf.info(S.voice).duration
OUTRO = VOICE_END + 0.25
TOTAL = S.total = math.ceil((OUTRO + C.OUTRO_DURATION) * C.FPS) / C.FPS
CAST = ["fr_cheer", "lock_cheer", "taxi_man"]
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
move(aug, (3.81, 49.58, 5.55), 1.25)
move(WT("front"), (2.85, 48.84, 1.85), 0.75)
move(race, (2.9, 50.17, 3.94), 1.1)
move(sea + 0.31, (2.8, 51.045, 0.59), 1.15)
move(now, WIDE, 1.45)
move(WT("between"), (2.87, 50.7, 0.84), 1.14)
move(verdun, (5.38, 49.03, 1.65), 1.48, (4.1, 49.75, 4.7))
move(WT("moved", 2) + 0.12, (2.69, 49.96, 1.36), 1.05, (4, 49.44, 4.55))
move(spring, (3.73, 49.57, 5.1), 1.32)
move(nov, (4.05, 50.2, 2.6), 0.95)
move(end, WIDE, 1.27)
C.KEYS.append(C.K(OUTRO, WIDE, "lin"))
C.KEYS.append(C.K(TOTAL, (*WIDE[:2], WIDE[2] * 1.065), "ease"))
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
# Alsace-Lorraine was German in 1914 (approximate 1871 border).
ALSACE = Polygon([(5.9, 49.55), (5.95, 49.0), (6.6, 48.6), (7.0, 48.3), (7.0, 47.6), (7.6, 47.55), (8.3, 48.9), (8.2, 49.1), (6.4, 49.5)])
britain = countries["United Kingdom"]


def progress(t, a, b):
    return C.ease((t - a) / (b - a))


def blend(a, b, k):
    return [(x + (u - x) * k, y + (v - y) * k) for (x, y), (u, v) in zip(a, b)]


def smooth(p, n=2):
    # Chaikin corner cutting: rounded front, same ends.
    for _ in range(n):
        q = [p[0]]
        for (x, y), (u, v) in zip(p, p[1:]):
            q += [(0.75 * x + 0.25 * u, 0.75 * y + 0.25 * v), (0.25 * x + 0.75 * u, 0.25 * y + 0.75 * v)]
        p = q + [p[-1]]
    return p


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
    p = blend(p, final, progress(t, WT("pushed"), nov))
    # Recap: back to the ditch that held most of the war (sea to Switzerland).
    return blend(p, front, progress(t, WT("more", 2), WT("war")))


def owners(t):
    k = (
        1
        - progress(t, aug - 0.48, aug + 0.22)
        + progress(t, WT("marched"), WT("france"))
    )
    coast = 0.85 * (1 - progress(t, WT("raced"), sea)) if aug - 0.48 <= t < sea + 0.3 else None
    return regions(tuple(boundary(t)), k, coast)


@lru_cache(maxsize=24)
def regions(p, k, coast=None):
    held = west.intersection(
        Polygon([(p[0][0], 53), *smooth(list(p)), (7.15, 47.42), (10, 47.42), (10, 53)])
    )
    # Rewind the occupation for August, then sweep southwest from the border.
    if k < 1:
        # An expanding arc crosses Belgium first and reaches the Marne last.
        held = unary_union(
            [held.intersection(Point(6.22, 50.84).buffer(4.55 * k)), held.intersection(ALSACE)]
        )
    if coast:
        # West Flanders and the coast stayed free until the race reached the sea.
        held = held.difference(Point(2.4, 51.2).buffer(coast))
    return [
        (east, OLIVE),
        (britain, ALLY),
        (west.difference(held), ALLY),
        (held, OLIVE),
    ]


def camera(t):
    cam = C.camera(t)
    # Follow the Yser as the field of view widens or narrows. Pan in
    # proportion to visible width while keeping the uninterrupted zoom.
    for start, duration, lon, span in ((now, 1.45, 2.8, 0.59), (WT("between"), 1.14, 2.87, 0.84)):
        if start < t < start + duration:
            u = (t - start) / duration
            k = u ** 3 * (10 - 15 * u + 6 * u ** 2)
            if start != now:
                k = 1 - k
            ratio = WIDE[2] / span
            pan = (ratio ** k - 1) / (ratio - 1)
            shift = (pan - k) * (WIDE[0] - lon) * C.MAP["K"]
            cam.tu += shift
            cam.C[0] += shift
    return cam


def frame(t):
    C.NOW.update(t=t, cam=camera(t))
    C.REG.clear()
    ground = C.V.ground(C.NOW["cam"])
    fr = C.grade(ground) if C.LIVE["on"] else ground.convert("RGBA")
    for geom, col in owners(t):
        if not geom.is_empty:
            C.fill(fr, C.NOW["cam"], geom, col, 0.73)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=CAST)
        return fr.convert("RGB")
    scene(fr, t)
    return C.finish(fr, t)


def audit_frame(t):
    C.NOW.update(t=t, cam=camera(t))
    C.REG.clear()
    fr = Image.new("RGBA", (C.W, C.H), (92, 138, 150))
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, cast=CAST)
        return fr.convert("RGB")
    scene(fr, t)
    C.caption(fr, t)
    return fr.convert("RGB")


def arrow(fr, a, b, k, label):
    if k <= 0.001:
        return
    x, y = a
    u, v = blend([a], [b], k)[0]
    length = math.hypot(u - x, v - y)
    dx, dy = (u - x) / length, (v - y) / length
    d = ImageDraw.Draw(fr)
    scale = min(1, length / 50)
    for color, width in [(C.INK, 23), (C.YEL, 12)]:
        width = max(1, round(width * scale))
        d.line((x, y, u, v), color, width)
        for s in (-1, 1):
            d.line(
                (u, v, u - scale * (28 * dx - s * 20 * dy), v - scale * (28 * dy + s * 20 * dx)),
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
        if t < WT("dug"):
            return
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
    route = substring(LineString(smooth(p)), a, b, normalized=True)
    # Nieuwpoort is inland. Follow the last stretch out to the mapped shore.
    if p[0][0] == front[0][0] and a == 0 and route.length > 0:
        route = LineString([(2.75, shore), *route.coords])
    spread = progress(t, WT("between") + 0.6, WT("no")) - progress(t, verdun, verdun + 0.4)
    # Clip before projection on the very tight Yser view.
    visible = route.intersection(C.view_box(C.NOW["cam"]))
    d = ImageDraw.Draw(fr)
    for part in getattr(visible, "geoms", [visible]):
        if part.is_empty or part.length == 0:
            continue
        line = LineString([pos(q) for q in part.coords]).intersection(
            box(-40, -40, 1120, 1960)
        )
        for seg in getattr(line, "geoms", [line]):
            if seg.length < 2:
                continue
            pts = list(seg.coords)
            band = 38 + 130 * spread
            d.line(pts, (255, 232, 173), int(band), joint="curve")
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
            w2 = 70 * spread
            for off in ((-w2, w2) if w2 > 1 else (0,)):
                sh = [(x + off, y) for x, y in steps]
                d.line(sh, BROWN, 15, joint="curve")
                d.line(sh, (140, 83, 42), 5, joint="curve")
            # The soldiers deliberately stand over the trench. Only exclude their
            # foreground area from the guide boxes, never from the painted line.
            guide = seg
            if WT("climbed") <= t < WT("back"):
                guide = seg.difference(box(420, 658, 660, 1106))
            # Disjoint horizontal slices keep the empty corners of bends out of the audit.
            for y in range(554, 1330, 80):
                piece = guide.intersection(box(-50, y, 1130, min(1330, y + 80)))
                if not piece.is_empty and not (WT("no") - 0.6 <= t < truce):
                    l, top, r, bot = piece.bounds
                    C.reg(
                        "trench",
                        (l - 19, max(y, top - 19), r + 19, min(y + 80, bot + 19)),
                        "front",
                    )
    return route


# Each salvo drives both the picture and the boom track.
SALVOS = [
    ("opening", WT("three"), aug),
    ("advance", WT("marched"), WT("front")),
    ("marne", WT("marne"), WT("started")),
    ("race", WT("each"), sea + 0.31),
    ("line", WT("one"), truce),
    ("return", WT("back"), verdun),
    ("verdun", WT("verdun"), WT("moved", 2) + 0.12),
    ("somme", WT("somme"), WT("miles")),
    ("push", WT("last"), nov),
    ("guns", WT("guns"), WT("silent")),
]


def impacts():
    for seed, (name, start, stop) in enumerate(SALVOS):
        heavy = name == "verdun"
        count = round((stop - start) / (0.28 if heavy else 0.35))
        step = (stop - start) / count
        for i, (at, u, scale) in enumerate(C.barrage(start, stop, count, seed)):
            # Retain a little jitter without leaving gaps between fireballs.
            beat = start + i * step
            at = beat + (at - beat) * (0.15 if heavy else 0.24)
            size = min(1.8, max(1.2, scale * (1.85 if heavy else 1.48)))
            yield name, at, stop, i, u, size


SHELLS = tuple(impacts())
STOPS = {name: stop for name, _, stop in SALVOS}


def boom_times():
    # Only the bigger shells get a boom, never closer than 0.55 s (a grid sounds like a kick drum).
    rng = np.random.default_rng(18)
    out, nxt = [], {}
    for name, at, stop, i, u, size in SHELLS:
        if at >= nxt.get(name, 0) and at < stop - 0.25 and (size >= 1.35 or at >= nxt.get(name, 0) + 0.3):
            out.append((at, rng.uniform(0.45, 0.8)))
            nxt[name] = at + rng.uniform(0.55, 0.85)
    return out


BOOMS = boom_times()
FIGHTS = [
    (WT("marne"), WT("started"), 1.8),
    (WT("last"), WT("then", 3), 1.15),
    (WT("then", 3), nov, 1.15),
]


def battles(fr, t, pos, route):
    active = [shell for shell in SHELLS if shell[1] <= t < min(shell[2], shell[1] + 1.2)]
    fights = [f for f in FIGHTS if f[0] <= t < f[1]]
    if not active and not fights:
        return
    fx = Image.new("RGBA", fr.size)
    visible = LineString([(330, 900), (760, 1100)])
    if route is not None:
        path = LineString([pos(q) for q in route.coords])
        visible = path.intersection(box(190, 595, 880, 1150))
        if visible.is_empty:
            visible = path

    def target(name, at, i, u):
        side = 1 if i % 2 else -1
        if name == "advance":
            k = progress(at, WT("marched"), WT("paris") + 0.45)
            x, y = blend([pos((6.05, 50.75))], [pos((3.1, 49.3))], k * (0.55 + 0.45*u))[0]
            return min(740, x + side*85), y - 85
        if name == "marne":
            return [(445, 565), (755, 1170), (650, 535), (405, 590)][i % 4]
        if name == "push":
            x, y = pos(boundary(t)[8 + i % 2])
            return min(730 if side > 0 else 575, x + 90*u - 45), max(1080, y + side*65)
        if name == "guns":
            return 435 + side*40, 780 + 150*u
        if name == "return" or (name == "line" and at >= WT("no")):
            return 540 + side*52, 1000 + 145*u
        # Alternate banks and spread consecutive hits across different thirds.
        fraction = ((2*i) % 3 + u) / 3
        x, y = visible.interpolate(fraction, normalized=True).coords[0]
        if name == "race":
            return min(600, x + side*60), min(1180, y)
        if name == "opening":
            if y > 860:
                return max(455, x), min(1125, max(970, y + side*58))
            return max(313, x), y + side*58
        if name == "verdun":
            # clear of the VERDUN tag, the 10 MONTHS text and the tired soldier's face
            return min(650, max(495, x + side*60)), max(900, y + side*42)
        if name == "line" and at < WT("between"):
            return max(326, x + side*65), y + side*42
        if name == "somme":
            # clear of FIRST TANKS / ONLY A FEW MILES / SOMME
            return max(590, x + side*75), min(max(740, y), 1060)
        return x + side*65, y + side*42

    hits = []
    for name, at, stop, i, u, scale in active:
        x, y = target(name, at, i, u)
        if y > 790:
            x = min(x, C.SAFE_RIGHT - 110 * scale)
        x, y = round(x), round(y)
        age = t - at
        k = max(0.0, min(1.0, (stop - t) / 0.3))
        if i % 3 == 0 and y > 845 and (name != "push" or i % 2 == 0):
            plume = Image.new("RGBA", fx.size) if k < 1 else fx
            C.smoke(plume, x, y, age - 0.32, 1.2 - 0.32, 0.75 if name == "verdun" else 0.7, dark=True)
            if k < 1:
                fx.alpha_composite(C.fade(plume, k))
        hits.append((name, x, y, age, scale, i, k))
    for name, x, y, age, scale, i, k in hits:
        layer = fx if k == 1 else Image.new("RGBA", fx.size)
        C.blast(layer, x, y, age, scale, dur=1.15, seed=i)
        if name == "advance" and i % 2:
            C.muzzle(layer, x - 95, y - 60, age, -1, 1.45)
        if k < 1:
            fx.alpha_composite(C.fade(layer, k))
    for start, stop, scale in FIGHTS:
        if start <= t < stop:
            if start == WT("marne"):
                x, y = pos(boundary(t)[7])
                x, y = min(550, x - 48), max(680, y - 125)
            else:
                x, y = pos(boundary(t)[5])
                if start == WT("then", 3):
                    x += 140
                    y -= 45
            C.fight(fx, x, y, t - start, stop - start, scale, swords=False)
    fx.paste((0, 0, 0, 0), (C.SAFE_RIGHT, 950, C.W, 1380))
    fr.alpha_composite(fx.crop((0, 200, C.W, 1380)), (0, 200))


def scene(fr, t):
    cam = C.NOW["cam"]

    def pos(p):
        return C.scr(cam, *p)

    def actor(name, x, y, h, start, stop, flip=False, slide=0, bob=False):
        offset = slide * (1 - progress(t, start, start + 0.45))
        return C.put(fr, name, [x + offset, y], 0, 0, h, start, stop - 0.3, flip, bob)

    # Reverse the entrance scale as each overlay leaves its scene.
    cuts = (aug, WT("front"), WT("at"), race, sea + 0.31, now, WT("between"),
            truce, WT("then", 2), verdun, WT("moved", 2) + 0.12, spring, nov, end, TOTAL + 1)
    cut = next(c for c in cuts if c > t)

    def age(start, stop=None):
        remaining = (cut if stop is None else stop) - t
        return min(t - start, 0.105 * (remaining / 0.20) ** 2)

    def tag(text, x, y, start, size=40, col=NAVY, stop=None):
        C.tag(fr, x, y, text, col, age(start, stop), size)

    def title(text, start, style="y", stop=None):
        C.sticker(fr, text, style, age(start, stop), 1)

    def big(text, start, stop, size=140):
        C.bigtext(fr, text, t - start, stop - start, 335, size)

    def face(x, y, expr, start):
        C.face(fr, x, y, 83, expr, age(start))

    paris_stop = WT("at") if t < race else nov

    def paris(start):
        x, y = pos((2.35, 48.86))
        radius = round(13 * min(1, max(0, C.eback(age(start, paris_stop) / 0.3))))
        if not radius:
            return
        C.dot(fr, x, y, radius)
        C.reg("dot", (x - 14, y - 14, x + 14, y + 14), "Paris")
        tag("PARIS", x, y + 73, start, stop=paris_stop)

    def ends(start, swiss):
        x, y = pos(boundary(t)[0])
        tag("SEA", x - 108, y + 48, start, 37)
        x, y = pos(front[-1])
        tag("SWITZERLAND", x - 190, y + 18, swiss, 35, BROWN)

    route = trench(fr, t, pos)
    battles(fr, t, pos, route)
    if t < aug:
        big("1914", WT("1914"), WT("more"))
        actor("fr_dig", 292, 1300, 310, WT("in") - 0.65, aug)
        actor("de_dig", 650, 858, 308, WT("in") - 0.65, aug, True)
        face(111, 916, "sweat", WT("in") - 0.4)
        face(900, 728, "shocked" if t >= WT("dug") else "smug", WT("in") - 0.4)
        ends(WT("armies"), WT("to"))
        if t < WT("barely"):
            title("3+ YEARS", WT("more"), stop=WT("barely"))
        else:
            title("BARELY MOVED", WT("barely"), "r")
    elif t < WT("front"):
        big("AUG 1914", aug, WT("germany"), 120)
        if t < WT("france"):
            title("BELGIUM", WT("through"), stop=WT("france"))
        else:
            title("TO THE FRONT", WT("france"), "b")
        C.face(fr, 990, 530, 74, "smug", age(aug + 1.0))
        face(125, 990, "worried", aug + 1.26)
        k = progress(t, WT("marched"), WT("paris") + 0.45)
        a0, a1 = pos((6.05, 50.75)), pos((3.1, 49.3))
        arrow(fr, a0, a1, k * progress(t, WT("front"), WT("front") - 0.3), "advance")
        tip = blend([a0], [a1], max(k, 0.1))[0]
        actor(
            "de_march",
            min(850, tip[0]),
            tip[1] + 300,
            270,
            WT("marched"),
            WT("front"),
            False,
            20,
            True,
        )
        if t >= WT("paris"):
            paris(WT("paris"))
        actor(
            "fr_run",
            630 + 20 * progress(t, WT("rushed"), WT("front")),
            1330,
            295,
            WT("france") + 0.3,
            WT("front"),
            True,
            20,
            True,
        )
    elif t < race:
        if t < WT("at"):
            paris(WT("paris"))
            k = progress(t, WT("rode"), WT("at"))
            actor(
                "taxi",
                245 + 95 * k,
                895 - 35 * k,
                160,
                WT("some"),
                WT("at"),
                slide=-55,
            )
            head = actor(
                "taxi_man",
                420 + 40 * k,
                1220,
                253,
                WT("even"),
                WT("at"),
                slide=-45,
            )
            if head and t < WT("at") - 0.3:
                C.bubble(fr, *head, "HOP IN!", age(WT("paris", 2), WT("at") - 0.3), size=36)
            title("PARIS TAXIS", WT("paris", 2))
        else:
            x, y = pos((2.9, 48.95))
            tag("MARNE", x, y + 103, WT("marne"))
            head = actor("fr_stop", 212, 1090, 373, WT("river"), WT("started") + 0.3, True, -70)
            actor("fr_dig", 275, 1090, 340, WT("started") + 0.2, race, False)
            if head and t < WT("started"):
                C.bubble(fr, *head, "HALT!", age(WT("stopped"), WT("started")), True)
            k = progress(t, WT("so"), WT("started"))
            actor(
                "de_shock",
                855 + 15 * k,
                868 - 160 * k,
                326,
                WT("germans"),
                WT("started"),
                slide=65,
            )
            gx, gy = pos(boundary(t)[7])
            actor("de_dig", gx + 120, gy - 20, 260, WT("started"), race, True, 65)
    elif t < now:
        if t < sea + 0.31:
            if t < WT("hit"):
                title("RACE NORTH", WT("raced"), stop=WT("hit"))
            k = progress(t, WT("raced"), sea)
            for side, name in [(-1, "uk_run"), (1, "de_march")]:
                x = 510 + side * 120
                arrow(fr, (x, 1110), (x, 550), k * progress(t, cut, cut - 0.3), name)
                actor(
                    name,
                    (231, 850)[side > 0],
                    1210 - 360 * k,
                    277,
                    max(WT("both"), race + 1.15),
                    sea + 0.31,
                    name == "uk_run",
                    -30,
                    True,
                )
            if t >= WT("nobody"):
                tag("NO WINNER", 275, 1250, WT("nobody"))
            if t >= WT("hit"):
                size = round(68 * min(progress(t, WT("hit"), WT("hit") + 0.15),
                                      progress(t, cut, cut - 0.2)))
                if size >= 3:
                    C.stamp(fr, "SEA!", t - WT("hit"), 540, 373, size)
        else:
            actor("lock_wheel", 165, 965, 313, WT("belgians") + 0.61, now, slide=-64)
            actor(
                "sluice",
                pos(front[0])[0] - 115,
                pos(front[0])[1] - 20 - 25 * progress(t, WT("opened"), WT("gates") + 0.25),
                145,
                WT("opened"),
                now,
                slide=-40,
            )
            title("SEA GATES", WT("gates"))
            k = progress(t, WT("flooded"), WT("germans", 2)) * progress(t, now, now - 0.3)
            if k > 0.01:
                a = pos(front[0])
                flood = [
                    (a[0] - 20 - 63 * (1 - k) + dx * k, a[1] - 68 * (1 - k) + dy * k)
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
                    if not part.is_empty and y > a[1] - 40:
                        C.reg("map", part.bounds, "Yser flood")
            tag("YSER", 414, 1178, WT("fields"))
    elif t < WT("between"):
        title("ONE LINE", WT("one"))
        ends(WT("from", 2), WT("swiss"))
    elif t < verdun:
        if t < truce:
            tag("NO MAN'S LAND", 540, 720, WT("no"), 45, BROWN)
            actor("uk_tired", 230, 1080, 300, WT("between") + 1.2, truce, slide=-60)
            actor("de_dig", 815, 1080, 300, WT("between") + 1.2, truce, True, 30)
        elif t < WT("then", 2):
            title("CHRISTMAS 1914", WT("christmas"))
        else:
            title("BACK TO WAR", WT("then", 2), "r")
        k = progress(t, WT("climbed"), WT("hands")) - progress(
            t, WT("then", 2), WT("trenches", 2)
        )
        played = WT("played")
        step = progress(t, played - 0.27, played + 0.11)
        x = 254 + 192 * k - (11 + 84 * k) * step
        if t < played - 0.06:
            actor("uk_hand", x, 1076, 360, WT("1914", 3), played + 0.3, True, -72)
        elif t < played + 0.06:
            # Blend full-height poses around the same foot position.
            poses = []
            for sprite in (C.spr("uk_hand").transpose(Image.FLIP_LEFT_RIGHT), C.spr("uk_kick")):
                poses.append(sprite.resize((round(360 * sprite.width / sprite.height), 360)))
            width = max(im.width for im in poses)
            layers = []
            for im in poses:
                layer = Image.new("RGBA", (width, 360))
                layer.paste(im, ((width - im.width) // 2, 0))
                layers.append(layer.convert("RGBa"))
            mix = (t - played + 0.06) / 0.12
            pose = Image.blend(*layers, mix).convert("RGBA")
            C.sprite_at(fr, pose, x, 1076 - 16 * mix, 360, label="uk_hand_to_kick")
        else:
            actor("uk_kick", x, 1060, 360, played - 0.4, WT("then", 2) + 0.3)
        actor("de_hand", 826 - 181 * k, 1055, 360, WT("1914", 3), WT("then", 2) + 0.3, True, 70)
        actor("de_dig", 826 - 181 * k, 1055, 330, WT("then", 2) + 0.2, verdun, True)
        actor("uk_tired", 243 + 108 * k, 1070, 300, WT("then", 2) + 0.2, verdun)
        if WT("played") <= t < WT("then", 2):
            tag("FOOTBALL!", 340, 1200, WT("played"))
    elif t < spring:
        if t < WT("moved", 2) + 0.12:
            big("1916", verdun, WT("ten"))
            title("10 MONTHS", WT("ten"))
            x, y = pos(front[10])
            tag("VERDUN", 230, 925, WT("verdun"), 45, BROWN)
            actor(
                "fr16_tired",
                200,
                1330,
                359,
                WT("verdun"),
                WT("moved", 2) + 0.12,
                slide=-80,
            )
            face(812, 805, "sad", WT("fighting"))
        else:
            x, y = pos(front[5])
            tag("SOMME", x - 155, y + 108, WT("somme"))
            actor("uk16_point", 182, 910, 333, WT("somme") + 0.06, spring, slide=-62)
            k = progress(t, WT("tanks"), WT("battle"))
            actor("tank", 211 + 205 * k, 1295, 142, WT("tanks"), spring, slide=-65)
            if t < WT("only"):
                title("FIRST TANKS", WT("tanks"), stop=WT("only"))
            else:
                title("ONLY A FEW MILES", WT("only"))
    elif t < nov:
        big("SPRING 1918", spring, WT("last"), 99)
        if t >= WT("germany", 2):
            paris(WT("germany", 2))
        k = progress(t, WT("huge"), WT("loose"))
        actor(
            "de18_rush",
            835 - 150 * k,
            914,
            346,
            WT("germany", 2),
            WT("then", 3),
            True,
            80,
            True,
        )
        if t < WT("then", 3):
            title("ONE LAST PUSH", WT("last"), stop=WT("then", 3))
        else:
            title("THE ALLIES", WT("allies", 2), "b")
            k = progress(t, WT("pushed"), nov)
            if t >= WT("american"):
                tag("US TROOPS", max(165, 139 + 151 * k), 1060, WT("american"), 44)
            actor(
                "us_march",
                139 + 151 * k,
                1004,
                312,
                WT("american"),
                nov,
                slide=-30,
                bob=True,
            )
            actor(
                "de18_back",
                735 + 165 * k,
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
            title("ONE LONG DITCH", WT("one", 3), stop=WT("which"))
        else:
            tag("WHICH WAR NEXT?", 540, 350, WT("which"), 56)
        ends(WT("war") + 0.06, WT("most"))
        actor("fr_cheer", 260, 1330, 353, WT("which"), TOTAL + 1, slide=-87)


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
    war = C.Sfx(TOTAL)
    for at, g in BOOMS:
        war.add("boom", at, g)
    for name, at, stop in SALVOS:
        bed = {"advance": "gunfire"}.get(name, "front")  # WWI: rifles and shells, no swords
        war.add(bed, at, 0.76, d=stop - at)
    war.add("rumble", WT("tanks"), 0.45, d=WT("miles") - WT("tanks"))
    s.buf += 0.32 * war.buf
    music = C.make_music(TOTAL, os.path.join(S.out, "music.wav"))
    track, rate = sf.read(music)
    for buf, sr in [(track, rate), (s.buf, s.SR)]:
        cut = int(WT("silent") * sr)
        pause = int(truce * sr)
        buf[pause - 440:pause] *= np.linspace(1, 0, 440)
        buf[pause:int(WT("back") * sr)] = 0
        buf[cut - 440:cut] *= np.linspace(1, 0, 440)
        stop = math.ceil(VOICE_END * sr) if buf is track else len(buf)
        buf[cut:stop] = 0
    # Re-enter gently after the silence. make_music fades the final three seconds.
    tail = track[int(VOICE_END * rate):]
    tail *= np.minimum(0.5, np.arange(len(tail)) / rate)
    # the officer's whistle ends the truce, in the pause after "football." (not over the words)
    s.add("whistle", WT("football", end=True) + 0.04, 0.45, d=0.42)
    sf.write(music, track, rate)
    s.add("outro", OUTRO, 0.42)
    return s.write(os.path.join(S.out, "sfx.wav")), music


if __name__ == "__main__":
    C.main(
        S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "bati_cephesi"
    )

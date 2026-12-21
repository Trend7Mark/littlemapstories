"""Vennbahn • OSM borders and derived corridor axes."""

import json, math, os, sys
from collections import Counter
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
import lms.core as C

S = C.Story(HERE)
WT = S.WT
# Word offsets in the narration, resolving repeated words through WT.
counts = Counter()
T = []
for _, _, word in S.words:
    counts[C.norm(word)] += 1
    T.append(WT(word, counts[C.norm(word)]))
OUTRO = max(C.sf.info(S.voice).duration, S.words[-1][1] + 0.45)
TOTAL = S.total = math.ceil((OUTRO + 1.4) * C.FPS) / C.FPS
T.extend([OUTRO, OUTRO + 0.67, TOTAL])
C.CAP_Y = 1420
C.LIVE.update(on=True)
C.FLAGS.update(
    DE=dict(stripes=["#141421", "#ed2834", "#ffcd13"]),
    BE=dict(vstripes=["#141421", "#ffcd13", "#ed2834"]),
)
I, W, Y = C.INK, C.CREAM, (255, 195, 22)
B = (232, 107, 79)
points = json.load(open(os.path.join(HERE, "veri/points.geojson")))["features"]


def coord(p):
    x, y = p["geometry"]["coordinates"]
    return np.array([(x - 6.2) * 70.65, (50.59 - y) * 111.2])


P = list(map(coord, points))


from shapely.geometry import shape, LineString
from shapely.affinity import affine_transform
from shapely import line_merge, MultiLineString, contains_xy
from scipy.spatial import Voronoi


def read_map(name):
    with open(os.path.join(HERE, "veri", "osm_" + name + ".geojson")) as f:
        data = json.load(f)
    return [
        affine_transform(
            shape(feature["geometry"]), [70.65, 0, 0, -111.2, -438.03, 5625.608]
        )
        for feature in data.get("features", [data])
    ]


main = max(read_map("germany")[0].geoms, key=lambda p: p.area)
islands = read_map("exclaves")
from shapely.geometry import box, Point


def axis(island):
    # Voronoi edges between opposite banks, sampled at <= 3 m.
    edge = main.exterior.intersection(box(*island.buffer(0.4).bounds))
    from shapely import get_coordinates

    a = get_coordinates(island.exterior.segmentize(0.003))
    b = get_coordinates(edge.segmentize(0.003))
    v = Voronoi(np.vstack([a, b]))
    ridges = [
        r
        for (i, j), r in zip(v.ridge_points, v.ridge_vertices)
        if (i < len(a)) != (j < len(a))
        and -1 not in r
        and max(np.linalg.norm(v.vertices[k] - v.points[i]) for k in r) < 0.085
    ]
    return (
        line_merge(MultiLineString(list(v.vertices[ridges])))
        .difference(main)
        .difference(island)
    )


axes = [axis(p) for p in islands]
from shapely import get_parts
from shapely.ops import nearest_points


def at_y(i, y):
    p = axes[i].intersection(LineString([(-4, y), (6, y)]))
    return np.array(p.coords[0])


close = at_y(3, 7.54)
bike = at_y(1, 2.2)
station = np.array(nearest_points(axes[1], Point(P[11]))[0].coords[0])
P[2] = np.array(islands[4].centroid.coords[0])
countries = []
for name, col in [
    ("belgium", Y),
    ("netherlands", "#91bf59"),
    ("luxembourg", "#4bb575"),
]:
    countries.extend((p, col) for p in get_parts(read_map(name)[0]))
countries.extend((p, B) for p in [main, *islands])
fills = [(np.array(p.exterior.coords), col) for p, col in countries]
belgium_outline = max((a for a, col in fills if col == Y), key=len)
tracks = [
    np.array(l.simplify(0.00025).coords)
    for a in axes
    for l in get_parts(a)
    if l.length > 0.01
]


def mix(a, b, u):
    return tuple(round(x + (y - x) * u) for x, y in zip(a, b))


def frame(t, audit=False):
    C.REG.clear()
    C.NOW["t"] = t

    def up(i, d=0.3):
        return C.ease((t - T[i]) / d)

    def move(i, j):
        return up(i, T[j] - T[i])

    def pulse(i, d=0.68):
        return math.sin(math.pi * up(i, d))

    def show(i, j):
        return (up(i, 0.18) if i else 1) * C.ease((T[j] - t) / 0.18)

    @contextmanager
    def fade(a):
        old = fr.copy() if a < 1 else None
        yield
        if old:
            fr.paste(Image.blend(old, fr, a))

    # Interpolate centre and scale on a local north-up grid in km.
    region = np.array([-3.6, 4.1])
    history = np.array([0.35, -1.5])
    five = np.array([1.5, 0])
    cam = [
        (0, close, 6800),
        (30, close, 6800),
        (33, history, 46),
        (59, history, 46),
        (64, region, 33),
        (81, region, 33),
        (86, five, 54),
        (101, five, 54),
        (105, bike, 10000),
        (129, bike, 10000),
        (135, five, 54),
        (155, five, 54),
        (159, P[2], 3800),
        (165, P[2], 3800),
        (168, (P[2] + station) / 2, 150),
        (170, station, 2800),
        (188, station, 2800),
        (191, (station + bike) / 2, 650),
        (194, bike, 8600),
        (214, bike, 10000),
        (216, bike, 13500),
        (217, bike, 13500),
        (218, bike, 13500),
        (219, (bike + close) / 2, 125),
        (220, close, 6800),
    ]
    c, s = cam[-1][1:]
    for (i, a, m), (j, b, n) in zip(cam, cam[1:]):
        if t < T[j]:
            u = move(i, j)
            s = m ** (1 - u) * n**u
            c = a + (b - a) * (u if m == n else (1 - m / s) / (1 - m / n))
            break

    def xy(k):
        return tuple((P[k] - c) * s + [540, 865])

    wide = move(59, 64) - move(101, 105) + move(129, 135) - move(165, 170)
    past = move(30, 33) - move(68, 70)
    gold = mix(Y, (255, 245, 109), max(pulse(k) for k in [1, 19, 105, 175, 216, 217]))
    fr = Image.new("RGBA", (1080, 1920), "#90b756")
    d = ImageDraw.Draw(fr)

    def screen(arr):
        return np.rint((arr - c) * s + [540, 865]).astype(int).ravel().tolist()

    for idx, (arr, col) in enumerate(fills):
        if col == Y:
            col = mix(gold, B, past)
        elif col == B:
            flash = max(
                pulse(5),
                pulse(144),
                pulse(0 if idx == len(fills) - 6 else 2),
                pulse(205 if idx == len(fills) - 6 else 210),
            )
            col = mix(B, (255, 145, 85), flash)
        d.polygon(screen(arr), col)
    if a := show(33, 59):
        with fade(a):
            for km in range(-25, 26, 5):
                for dim in range(2):
                    v = round((km - c[dim]) * s + (540, 865)[dim])
                    d.line(
                        (v, 0, v, 1920) if not dim else (0, v, 1080, v), "#db6046", 2
                    )
    if a := show(104, 111):
        with fade(a):
            mask = Image.new("L", fr.size)
            md = ImageDraw.Draw(mask)
            md.polygon(screen(belgium_outline), 255)
            for poly in (main, islands[1]):
                edge = screen(np.asarray(poly.exterior.coords))
                md.polygon(edge, 0)
                d.line(edge, I, 10)
            hatch = fr.copy()
            hd = ImageDraw.Draw(hatch)
            for v in range(-1920, 1080, 38):
                hd.line((v, 1920, v + 1920, 0), "#c77a15", 9)
            fr.paste(hatch, mask=mask)
    # Link the measured sections across gaps between exclaves at regional scale.
    if s < 120:
        links = [
            [P[8], axes[0].coords[0]],
            [axes[2].coords[-1], axes[4].coords[-1]],
            [axes[4].coords[0], axes[1].coords[-1]],
            [axes[1].coords[0], axes[3].coords[0]],
        ]
        for link in links:
            pts = screen(np.asarray(link))
            d.line(pts, I if past else gold, 13 if past else 11)
            d.line(pts, W if past else I, 5 if past else 3)
    rail = 1 - move(155, 159) + move(165, 170) - move(188, 194)
    for arr in tracks:
        if np.any((arr.min(axis=0) - c) * s > 1200) or np.any(
            (arr.max(axis=0) - c) * s < -1200
        ):
            continue
        pts = screen(arr)
        if s < 1500:
            d.line(
                pts,
                mix(gold, B, past),
                max(3, round(11 * (1 - s / 1500))),
                joint="curve",
            )
        if not rail:
            continue
        with fade(rail):
            if s < 900:
                d.line(pts, I, 13 if past else 3)
                if past:
                    d.line(pts, W, 5)
                continue
            # Ties and paired rails follow the local tangent of the medial axis.
            z = min(1, s / 6800)
            dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arr, axis=0), axis=1))]

            def sample(u):
                return np.column_stack([np.interp(u, dist, v) for v in arr.T])

            u = np.arange(0, dist[-1], 0.009)
            p = sample(u)
            tangent = sample(u + 0.006) - sample(u - 0.006)
            normal = (
                tangent[:, ::-1] * [-1, 1] / np.linalg.norm(tangent, axis=1)[:, None]
            )
            for a, b in zip(p - normal * 0.007, p + normal * 0.007):
                if np.max(np.abs((a - c) * s)) < 1250:
                    d.line(screen(np.array([a, b])), "#743d26", max(2, int(17 * z)))
            for sign in (-1, 1):
                line = screen(p + sign * normal * 0.004)
                d.line(line, I, max(2, int(15 * z)), joint="curve")
                d.line(line, "#fff5db", max(1, int(7 * z)), joint="curve")

    def label(x, y, txt, size, col=W):
        opt = dict(
            font=C.nunito(int(size)), anchor="mm", stroke_width=max(4, int(size / 14))
        )
        d.text((x, y), txt, col, stroke_fill=I, **opt)
        C.reg("bigtext", d.textbbox((x, y), txt, **opt), txt)

    def title(i, j, txt, size=83, y=345, col=W):
        if a := show(i, j):
            with fade(a):
                label(540, y, txt, size, col)

    def actor(i, j, name, x, y, h):
        if a := show(i, j):
            with fade(a):
                C.sprite_at(
                    fr,
                    C.spr(name),
                    x,
                    y + 4 * math.sin(6 * t),
                    h * (0.94 + 0.06 * a),
                    label=name,
                )

    def ring(x, y, r, col=W, width=8, fill=None):
        d.ellipse((x - r, y - r, x + r, y + r), fill, col, width)

    if a := show(0, 30):
        with fade(a):
            for col, w in [(I, 122), ("#ffdfad", 105)]:
                d.line((0, 1020, 1080, 1020), col, w)
            for x in range(0, 1080, 60):
                d.line((x, 1020, x + 30, 1020), W, 7)
            if t >= T[7]:
                d.line((1080, 1020, 1080 - 875 * move(7, 15), 1020), Y, 12)
            if t >= T[4]:
                with fade(show(4, 7)):
                    ring(540, 1020, 80 + 30 * up(4))
            if t >= T[22]:
                with fade(show(22, 30)):
                    d.line([(410, 1090), (408, 1125), (604, 1125), (618, 1090)], I, 12)
    if a := show(0, 30):
        with fade(a):
            for x, k in [(153, "DE"), (665, "BE"), (862, "DE")]:
                C.flag(fr, x, 680, k, 1.55 if k == "BE" else 1.8)
    title(0, 7, "GERMANY TWICE?", 94 + 7 * pulse(5), 322)
    actor(0, 1, "vil_step", 870 - 310 * move(0, 1), 1040, 335)
    actor(1, 2, "vil_peek", 540, 1040, 320)
    actor(2, 7, "vil_shock", 395 - 157 * move(2, 4), 1040, 322)
    actor(15, 30, "vil_wave", 220, 1040, 304)
    if a := show(13, 30):
        with fade(a):
            label(837, 1148, "Kalterherberg", 48)
    if a := show(15, 30):
        with fade(a):
            label(221, 1148, "Ruitzhof", 51)
    title(19, 30, "BELGIUM?", 101, col=Y)
    title(33, 38, "A RAILWAY?", 92)
    if a := show(7, 19):
        with fade(a):
            inset = Image.new("RGBA", (880, 255), "#88b857")
            pen = ImageDraw.Draw(inset)
            for arr, col in fills:
                pen.polygon(
                    np.rint(arr * 8.3 + [440, 128]).astype(int).ravel().tolist(), col
                )
            pen.rectangle((405, 54, 492, 203), outline=I, width=6)
            pen.rectangle((0, 0, 879, 254), outline=I, width=7)
            fr.paste(inset, (100, 204))
            label(306, 373, "BELGIUM", 45)
            label(787, 334, "GERMANY", 49)

    if a := show(33, 59):
        with fade(a):
            for k, dx in [(8, -100), (9, 151), (10, 168), (11, 210), (12, -175)]:
                x, y = xy(k)
                ring(x, y, 15, I, 5, W)
                label(
                    x + dx,
                    y,
                    points[k]["properties"]["name"].replace(" station", ""),
                    40,
                )
        route = axes[1]
        u = move(34, 56)

        def train_pos(f):
            point = route.interpolate(1 - f, normalized=True)
            return (np.array(point.coords[0]) - c) * s + [540, 865]

        x, y = train_pos(u)
        actor(34, 59, "loco_roll", x, y + 36, 205)
        cx, cy = train_pos(max(0, u - 0.56))
        actor(47, 56, "coal_cart", cx, min(cy, y - 180), 108)
    if a := show(33, 59):
        with fade(a):
            label(830, 476, "GERMANY", 62)
    title(53, 56, "VENNBAHN", 98, col=Y)
    title(56, 61, "1914–18", 98)
    if wide:
        with fade(wide):
            for k in range(8, 13) if t < T[129] else ():
                x, y = xy(k)
                if -10 < x < 1090 and -10 < y < 1930:
                    glow = max(pulse(86 + k - 8), pulse(95 + k - 8), pulse(136))
                    ring(x, y, 14 + 12 * glow, I, 3, mix(W, Y, up(95 + (k - 8))))
                    if a := show(64, 73):
                        with fade(a):
                            label(
                                x,
                                y - 44 if k == 8 else y + 46,
                                points[k]["properties"]["name"].replace(" station", ""),
                                38,
                            )
            if a := show(64, 81):
                with fade(a):
                    for k in (6, 7):
                        x, y = xy(k)
                        ring(
                            x,
                            y,
                            22 + 10 * pulse(76 if k == 7 else 64),
                            I,
                            5,
                            mix(B, Y, up(70)),
                        )
                        label(x + 146, y, points[k]["properties"]["name"], 49)
            if a := (show(86, 101) + show(131, 155)):
                with fade(a):
                    for k in range(5):
                        x, y = xy(k)
                        if not -60 < y < 1980:
                            continue
                        r = 31 + 10 * max(
                            pulse(89),
                            pulse(132),
                            pulse(144),
                            pulse(159) if k == 2 else 0,
                        )
                        ring(x, y, r, W, 5, B)
                        if b := show(135, 155):
                            with fade(b):
                                label(
                                    x + (251 if k in (0, 3, 4) else -276),
                                    y,
                                    points[k]["properties"]["name"],
                                    38,
                                )
                        if t >= T[148]:
                            with fade(C.ease((t - T[148] - 0.18 * k) / 0.26)):
                                ring(x, y, r + 16 + 7 * pulse(152), Y, 6)
                                label(x, y, str(k + 1), 36)
    if a := show(70, 101) + show(131, 155):
        with fade(a):
            label(188, 1120, "BELGIUM", 60)
            label(878, 465 - 75 * move(78, 81), "GERMANY", 59)
    title(61, 71, "VERSAILLES • 1919", 79, 270)

    if T[73] <= t < T[81]:
        route = axes[1]
        u = move(73, 79)
        if route.coords[0][1] > route.coords[-1][1]:
            u = 1 - u
        pos = np.array(route.interpolate(u, normalized=True).coords[0])
        actor(73, 81, "loco_roll", *((pos - c) * s + [540, 865]), 170)
    actor(81, 93, "rail_point", 247, 1040, 364)
    title(81, 93, "VENNBAHN", 86, 275)
    title(93, 101, "1920", 94, 275, col=Y)
    title(105, 109, "THE GROUND", 83)
    for k, i, j in [(1, 111, 120), (2, 124, 127)]:
        if a := show(i, 129):
            with fade(a):
                ys = np.linspace(560, 560 + 600 * move(i, j), 90)
                bank = main if k == 1 else islands[1]
                path = []
                for yy in ys:
                    lat = c[1] + (yy - 865) / s
                    edge = nearest_points(Point(at_y(1, lat)), bank.exterior)[1]
                    path.append(tuple((np.array(edge.coords[0]) - c) * s + [540, 865]))
                d.line(path, W, 13)
                ring(*path[-1], 19, I, 4, W)
                if k == 2 or t < T[124]:
                    px, py = path[-1]
                    side = 1 if k == 1 else -1

                    def pencil(coords, color):
                        pts = [
                            (px + side * (u - v) * 0.707, py + (u + v) * 0.707)
                            for u, v in coords
                        ]
                        d.polygon(pts, color, I, width=5)

                    pencil([(0, 0), (58, -25), (58, 25)], "#ffe1ad")
                    pencil([(0, 0), (21, -9), (21, 9)], I)
                    pencil([(56, -25), (211, -25), (211, 25), (56, 25)], "#ffb311")
                    pencil([(210, -25), (250, -25), (250, 25), (210, 25)], "#f77d93")
                    C.reg(
                        "prop",
                        (
                            min(px, px + side * 200),
                            py,
                            max(px, px + side * 200),
                            py + 200,
                        ),
                        "pencil",
                    )
                label(path[0][0] + (139 if k == 1 else -139), 540, "BORDER", 52)
    actor(128, 131, "vil_shock", 836, 1060, 300)
    title(131, 139, "GERMANY", 82, 275)
    title(139, 144, "BELGIUM", 85, 275, col=Y)
    title(144, 148, "GERMAN", 85, 275)
    title(148, 155, "5 PIECES", 88, 275, col=Y)
    title(155, 165, "Rückschlag", 88, 275)
    if a := show(159, 165):
        with fade(a):
            ring(540, 865, 24, I, 5, Y)
    actor(160, 165, "home_small", 540, 806, 328)
    title(165, 188, "MONSCHAU • 1922", 76)
    actor(170, 186, "rail_ticket", 355, 1110, 465)
    title(181, 186, "?", 150, 574, Y)
    actor(184, 188, "vil_peek", 780, 1110, 368)
    actor(186, 188, "rail_coin", 355, 1110, 461)
    title(187, 188, "MARK", 99, 551, Y)
    title(189, 199, "Mützenich", 86)
    for x, i in [(825, 205), (247, 210)]:
        if a := show(i, 214):
            with fade(a):
                C.flag(fr, x, 804, "DE", 1.7)
    if a := show(194, 218):
        with fade(a):
            for x in (168, 912):
                label(x, 502, "GERMANY", 55)
    if a := show(217, 218):
        with fade(a):
            label(540, 266, "BELGIUM", 64)
    h = 395 + 124 * move(214, 216) - 124 * move(217, 218)
    actor(194, 217, "bike_ride", 540, 919 + 231 * move(198, 210), h)
    actor(217, 218, "bike_wave", 540, 1150, h)
    if a := show(217, 218):
        with fade(a):
            C.flag(fr, 468, 595, "BE", 1.95)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


def audio():
    s = C.Sfx(TOTAL)
    for i in [1, 2, 5, 15, 34, 47, 64, 95, 120, 127, 148, 160, 187, 217]:
        s.add("pop", T[i], 0.27)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(S, frame, audio, "vennbahn")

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
OUTRO = max(C.sf.info(S.voice).duration, T[-1] + 1.65)
TOTAL = S.total = math.ceil((OUTRO + 1.4) * C.FPS) / C.FPS
T.extend([OUTRO, OUTRO + 0.67, TOTAL])
C.CAP_Y = 1420
C.LIVE.update(on=True)
C.FLAGS.update(
    DE=dict(stripes=["#141421", "#ed2834", "#ffcd13"]),
    BE=dict(vstripes=["#141421", "#ffcd13", "#ed2834"]),
)
I, W, Y = C.INK, C.CREAM, (255, 195, 22)
BLUE = (36, 119, 248)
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


# Area transferred to Belgium in 1920 (Eupen-Malmedy, incl. the Vennbahn strip):
# OSM German-speaking Community + Malmedy + Waimes (veri/osm_eupen_malmedy.geojson).
_em = read_map("eupen_malmedy")[0]
districts = np.array(max(getattr(_em, "geoms", [_em]), key=lambda g: g.area).exterior.coords)
links = [
    np.array(pair)
    for pair in [
        [P[8], axes[0].coords[0]],
        [axes[0].coords[-1], axes[2].coords[0]],
        [axes[2].coords[-1], axes[4].coords[-1]],
        [axes[4].coords[0], axes[1].coords[-1]],
        [axes[1].coords[0], axes[3].coords[0]],
    ]
]
route = LineString(
    np.vstack([P[8], tracks[0], tracks[2], tracks[4][::-1], tracks[1][::-1], tracks[3]])
)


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
    region = np.array([-3.3, 4.1])
    history = np.array([1.4, -1.5])
    five = np.array([1.5, 0])
    cam = [
        (0, close, 6800),
        (34, close, 6800),
        (38, history, 46),
        (59, history, 46),
        (64, region, 27),
        (71, region, 27),
        (75, np.array([-2.0, -7.0]), 153),
        (81, np.array([-2.0, -7.0]), 153),
        (86, five, 54),
        (100, five, 54),
        (105, bike, 10000),
        (128, bike, 10000),
        (132, five, 54),
        (155, five, 54),
        (159, P[2], 3800),
        (163, P[2], 3800),
        (166, (P[2] + station) / 2, 150),
        (170, station, 2800),
        (188, station, 2800),
        (190, (station + bike) / 2, 650),
        (194, bike, 8600),
        (212, bike, 10000),
        (216, bike, 13500),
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

    past = move(38, 43) - move(68, 70)
    blue = up(131, 0.26) - move(144, 145)
    pocket = mix(B, BLUE, blue)
    grant = move(95, 100)
    historical = move(38, 43) - int(t >= T[100])
    gold = mix(Y, (255, 245, 109), max(pulse(k) for k in [1, 19, 105, 175, 216, 217]))
    fr = Image.new("RGBA", (1080, 1920), "#90b756")
    d = ImageDraw.Draw(fr)

    def screen(arr):
        return np.rint((arr - c) * s + [540, 865]).astype(int).ravel().tolist()

    for idx, (arr, col) in enumerate(fills):
        if col == Y:
            col = gold
        elif col == B:
            flash = max(
                pulse(5),
                pulse(0 if idx == len(fills) - 6 else 2),
                pulse(210 if idx == len(fills) - 6 else 205),
            )
            col = mix(B, (255, 145, 85), flash)
            if idx > len(fills) - 6 and blue:
                col = pocket
        d.polygon(screen(arr), col)
        if arr is belgium_outline and past:
            mask = Image.new("L", fr.size)
            ImageDraw.Draw(mask).polygon(screen(arr), 255)
            layer = fr.copy()
            ImageDraw.Draw(layer).polygon(screen(districts), mix(gold, B, past))
            fr.paste(layer, mask=mask)
    if a := show(38, 59):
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
    # Fade the regional line into sleepers. The commission colours the
    # corridor north to south, following distance along the railway.
    detail = C.ease((s - 600) / 600)
    rail = 1 - move(155, 159) + move(163, 170) - move(187, 194)
    if detail < 1 and rail:
        with fade((1 - detail) * rail):
            for arr in tracks + links:
                pts = screen(arr)
                d.line(pts, mix(gold, I, historical), 14, joint="curve")
                if rail:
                    d.line(pts, mix(I, W, historical), 4)
            if 0 < grant < 1:
                from shapely.ops import substring

                pts = screen(
                    np.array(substring(route, 0, grant, normalized=True).coords)
                )
                d.line(pts, Y, 16, joint="curve")
                d.line(pts, I, 4)
    for arr in tracks:
        if (
            not detail
            or not rail
            or np.any((arr.min(axis=0) - c) * s > 1200)
            or np.any((arr.max(axis=0) - c) * s < -1200)
        ):
            continue
        with fade(detail * rail):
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

    def actor(i, j, name, x, y, h, poses=()):
        if a := show(i, j):
            with fade(a):
                img = C.spr(name)
                for when, pose in poses:
                    blend = up(when, 0.15)
                    if blend:
                        nxt = C.spr(pose)
                        if blend < 1:
                            # Blend poses on one transparent canvas, aligned at the feet.
                            w = max(round(p.width * h / p.height) for p in (img, nxt))

                            def fitted(p):
                                layer = Image.new("RGBA", (w, round(h)))
                                scaled = p.resize(
                                    (round(p.width * h / p.height), round(h))
                                )
                                layer.paste(scaled, ((w - scaled.width) // 2, 0))
                                return layer.convert("RGBa")

                            img = Image.blend(fitted(img), fitted(nxt), blend).convert(
                                "RGBA"
                            )
                        else:
                            img = nxt
                        name = pose
                C.sprite_at(fr, img, x, y + 4 * math.sin(6 * t), h, label=name)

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
    actor(
        0,
        7,
        "vil_step",
        870 - 330 * move(0, 1) - 302 * move(2, 4),
        1040,
        335 - 13 * up(1),
        [(1, "vil_peek"), (2, "vil_shock")],
    )
    actor(15, 30, "vil_wave", 220, 1040, 304)
    if a := show(13, 30):
        with fade(a):
            label(837, 1148, "Kalterherberg", 48)
    if a := show(15, 30):
        with fade(a):
            label(221, 1148, "Ruitzhof", 51)
    title(19, 30, "BELGIUM?", 101, col=Y)
    title(32, 34, "A RAILWAY?", 92)
    title(34, 38, "IT WAS ONE!", 92, col=Y)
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

    if a := show(38, 71):
        with fade(a):
            for k, dx in [(8, -104), (9, 157), (10, 163), (11, 184), (12, 212)]:
                x, y = xy(k)
                ring(x, y, 15, I, 5, W)
                label(
                    x + dx,
                    y,
                    points[k]["properties"]["name"].replace(" station", ""),
                    38,
                )
    if a := show(43, 59):
        with fade(a):
            label(832, 460, "GERMANY", 62)
    if T[44] <= t < T[59]:
        pos = route.interpolate(0.64 + 0.34 * move(44, 59), normalized=True)
        x, y = (np.array(pos.coords[0]) - c) * s + [540, 865]
        actor(44, 59, "loco_roll", x, y + 36, 168)
        actor(47, 59, "coal_cart", x - 105, y + 36, 105)
    title(53, 56, "VENNBAHN", 98, col=Y)
    title(56, 61, "1914–18", 98)
    if a := show(90, 100):
        with fade(a):
            for k in range(8, 13):
                ring(*xy(k), 12, I, 3, mix(W, Y, up(95 + k - 8)))
    if T[64] <= t < T[155]:
        if t < T[71]:
            if a := show(64, 71):
                with fade(a):
                    for k in (6, 7):
                        x, y = xy(k)
                        ring(
                            x,
                            y,
                            22 + 10 * pulse(76 if k == 7 else 64),
                            I,
                            5,
                            mix(B, Y, move(68, 70)),
                        )
                        label(x + 146, y, points[k]["properties"]["name"], 49)
        if a := show(86, 90) + up(131, 0.28) * C.ease((T[155] - t) / 0.18):
            with fade(a):
                for k in range(5):
                    x, y = xy(k)
                    if not (-60 < y < 1980 and -60 < x < 1140):
                        continue
                    r = 31 + 10 * max(
                        pulse(89),
                        pulse(132),
                        pulse(144),
                        pulse(159) if k == 2 else 0,
                    )
                    if blue:
                        halo = Image.new("RGBA", (120, 120))
                        hd = ImageDraw.Draw(halo)
                        for radius in range(59, round(r), -1):
                            hd.ellipse(
                                (60 - radius, 60 - radius, 60 + radius, 60 + radius),
                                BLUE + (int(blue * (60 - radius) * 5),),
                            )
                        fr.alpha_composite(halo, (round(x) - 60, round(y) - 60))
                        ring(x, y, r + 10, mix(B, BLUE, blue), 5)
                    ring(x, y, r, W, 5, pocket)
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
    if a := show(64, 71) + show(86, 100) + show(132, 155):
        with fade(a):
            label(188, 1120, "BELGIUM", 60)
            label(878, 465 - 75 * move(78, 81), "GERMANY", 59)
    title(61, 71, "VERSAILLES • 1919", 79, 270)

    if T[73] <= t < T[81]:
        # Reach the first bank on "leaving", then stop beyond the frontier.
        distance = 2.51 * move(73, 79) + 0.98 * move(79, 80)
        pos = np.array(route.interpolate(distance).coords[0])
        x, y = xy(8)
        with fade(show(73, 81)):
            ring(x, y, 14, I, 4, W)
            label(x, y + 60, "Raeren", 44)
        actor(73, 81, "loco_roll", *((pos - c) * s + [540, 865]), 170)
    actor(81, 93, "rail_point", 247, 1040, 364)
    title(81, 93, "VENNBAHN", 86, 275)
    title(93, 101, "1920", 94, 275, col=Y)
    title(105, 109, "THE GROUND", 83)
    for k, i, j in [(1, 111, 120), (2, 124, 127)]:
        if a := show(i, 128):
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

                    def hand(u, v):
                        return px + side * u, py + v

                    # Rounded index finger, palm, folded fingers and thumb.
                    skin = "#ffd29e"
                    for color, pad in [(I, 6), (skin, 0)]:
                        for u, v, end, w in [
                            (12, 12, 75, 31),
                            (63, 83, 122, 75),
                            (38, 97, 68, 29),
                            (82, 58, 109, 29),
                            (110, 77, 135, 29),
                        ]:
                            start = hand(u, v)
                            stop = hand(end, v + end - u)
                            radius = w // 2 + pad
                            d.line([start, stop], color, 2 * radius)
                            for q in (start, stop):
                                ring(*q, radius, color, 1, color)
                    for u, v in [(76, 74), (99, 91), (53, 101)]:
                        d.line([hand(u, v), hand(u + 18, v + 18)], I, 5)
                    d.polygon(
                        [
                            hand(u, v)
                            for u, v in [(77, 151), (133, 95), (162, 124), (106, 180)]
                        ],
                        W,
                        I,
                        6,
                    )
                    C.reg(
                        "prop",
                        (
                            min(px, px + side * 162),
                            py,
                            max(px, px + side * 162),
                            py + 180,
                        ),
                        "hand",
                    )
                label(path[0][0] + (139 if k == 1 else -139), 540, "BORDER", 52)
    actor(126, 128, "vil_shock", 836, 1060, 300)
    title(148, 155, "5 PIECES", 88, 275, col=Y)
    title(159, 163, "Rückschlag", 88, 275)
    if a := show(159, 163):
        with fade(a):
            ring(540, 865, 24, I, 5, Y)
    actor(160, 163, "home_small", 540, 806, 328)
    title(165, 170, "1922", 76)
    title(170, 187, "MONSCHAU • 1922", 76)
    actor(170, 188, "rail_ticket", 355, 1110, 465, [(186, "rail_coin")])
    title(181, 186, "?", 150, 574, Y)
    actor(184, 188, "vil_peek", 780, 1110, 368)
    title(187, 188, "MARK", 99, 551, Y)
    title(194, 199, "Mützenich", 86)
    for x, i in [(247, 205), (825, 210)]:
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
    h = 395 + 124 * move(214, 216)
    actor(
        194, 218, "bike_ride", 540, 919 + 231 * move(198, 210), h, [(217, "bike_wave")]
    )
    if a := show(217, 218):
        with fade(a):
            C.flag(fr, 468, 595, "BE", 1.95)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, min(t, T[217] + 0.22))
    return fr.convert("RGB")


def audio():
    s = C.Sfx(TOTAL)
    for i in [1, 2, 5, 15, 44, 47, 64, 95, 120, 127, 148, 160, 187, 217]:
        s.add("pop", T[i], 0.27)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(S, frame, audio, "vennbahn")

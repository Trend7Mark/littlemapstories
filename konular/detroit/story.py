"""Is Detroit West of All of South America? North-up Mercator, lon/lat."""

import json, math, os, sys
from collections import Counter
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
import lms.core as C

S = C.Story(HERE)
WT = S.WT
# Word offsets in take 2, resolving repeated words through WT.
counts = Counter()
T = []
for _, _, word in S.words:
    counts[C.norm(word)] += 1
    T.append(WT(word, counts[C.norm(word)]))
OUTRO = max(C.sf.info(S.voice).duration, WT("wins", end=True) + 0.65)
TOTAL = S.total = math.ceil((OUTRO + 1.4) * C.FPS) / C.FPS
C.CAP_Y = 1420
C.TILT = 0
V = C.V
countries = "Colombia Venezuela Guyana Suriname Ecuador Peru Brazil Bolivia Paraguay Uruguay Argentina Chile".split()
V.STORY = {name: (222, 133 + 9 * (i % 3), 115) for i, name in enumerate(countries)}
V.STORY.update(Panama=(139, 195, 126), Peru=(234, 153, 109), Ecuador=(228, 166, 100))
V.PAL = [(222, 192, 132), (230, 199, 145), (216, 177, 121)]
V.BORDER = 0.58
V.GRAT = 0.09
V.DEEP[:] = (35, 72, 113)
V.SHAL[:] = V.FOAM[:] = (45, 100, 140)
V.INKC[:] = (21, 54, 85)
V.INKW = (2, 1)
C.LIVE.update(
    on=True,
    punches=[WT("tiptoe"), WT("beats"), WT("tortoise")],
    mood=dict(saturation=0.88),
)
C.setup_map(-180, 0, 85, -85)
geo = V.countries(countries + ["France"])


def largest(g):
    return max(getattr(g, "geoms", [g]), key=lambda p: p.area)


guiana = geo["France"].intersection(box(-55, 1, -51, 6))
mainland = largest(unary_union([largest(geo[n]) for n in countries] + [guiana]))
coast = LineString(mainland.simplify(0.11).exterior.coords)
islands = [
    p for p in geo["Ecuador"].geoms if -93 < p.centroid.x < -89 and p.area > 0.012
]
# Natural Earth 10m lakes and rivers_lake_centerlines, local subset.
with open(os.path.join(HERE, "water.json")) as src:
    water = json.load(src)
middle, north, south = water.pop("Panama Canal")
canal = LineString(
    north[::-1] + middle[::-1] + south + [(-79.54, 8.929), (-79.526, 8.897)]
)
D = (-83.0458, 42.3314)
P = (-81.328, -4.681)
G = (-90.55, -0.55)
wide = (-66, -8, 76)
tip = (-82.18, -4.35, 4.9)
channel = (-79.73, 9.10, 1.65)
isle = (-86.3, -1.9, 15)
views = [
    (0, (-66, 2, 76)),
    (7, (-66, 2, 76)),
    (9, (-69, 6, 68)),
    (11, (-69, 6, 68)),
    (14, (-79, 12, 35)),
    (18, (-80, 1, 24)),
    (20, (-80, 1, 24)),
    (23, tip),
    (40, tip),
    (41, wide),
    (57, wide),
    (58, (-82, -4, 18)),
    (61, (-74, 6, 92)),
    (69, (-74, 6, 92)),
    (74, channel),
    (88, channel),
    (92, wide),
    (104, wide),
    (106, (-80, 0, 32)),
    (107, tip),
    (117, tip),
    (119, wide),
    (124, wide),
    (126, isle),
    (135, isle),
    (138, wide),
]
# Interpolate centres in proportion to span to retain the zoom target.
camera_times = T.copy()
camera_times[58] -= 0.22  # Start pulling back before “Picture”.
C.KEYS = []
for (i, a), (j, b) in zip(views, views[1:]):
    start, end = camera_times[i], camera_times[j]
    for u in np.linspace(0, 1, 60 if a != b else 1, endpoint=False):
        z = C.ease(u)
        span = a[2] * (b[2] / a[2]) ** z
        k = (span - a[2]) / (b[2] - a[2]) if a[2] != b[2] else z
        C.KEYS.append(
            (start + u * (end - start), *(x + (y - x) * k for x, y in zip(a, b)), "lin")
        )
C.KEYS.append((TOTAL, *wide, "lin"))


def frame(t, audit=False):
    if audit:
        C.REG.clear()
        fr = Image.new("RGBA", (1080, 1920))
        cam = C.camera(t)
    else:
        fr = C.base(t)
        cam = C.NOW["cam"]

    def xy(p):
        return C.scr(cam, *p)

    def during(i, j):
        return T[i] <= t < T[j]

    def ramp(i, d=0.35):
        return C.ease((t - T[i]) / d)

    def fade_out(i, d=0.25):
        return C.ease((T[i] - t) / d)

    @contextmanager
    def opacity(alpha):
        # Blend a whole group, including sprite shadows, against its backdrop.
        before = fr.copy() if alpha < 1 and not audit else None
        yield
        if before is not None:
            fr.paste(Image.blend(before, fr, alpha))

    def move(i, j):
        return ramp(i, T[j] - T[i])

    def pulse(i, d=0.6):
        return math.sin(math.pi * ramp(i, d))

    dx, dy = xy(D)
    px, py = xy(P)
    gx, gy = xy(G)
    Y, W, I = C.YEL, C.CREAM, C.INK
    d = ImageDraw.Draw(fr)

    def label(x, y, s, size, c=W):
        opts = dict(font=C.nunito(size), anchor="mm", stroke_width=max(5, size // 13))
        d.text((x, y), s, c, stroke_fill=I, **opts)
        C.reg("bigtext", d.textbbox((x, y), s, **opts), s)

    def dot(x, y, r, c=Y):
        d.ellipse((x - r, y - r, x + r, y + r), c, I, max(2, int(r * 0.16)))

    def actor(name, x, y, h, shadow=True):
        h *= 1 + 0.018 * math.sin(6 * t)
        C.sprite_at(fr, C.spr(name), x, y + 4 * math.sin(t * 5), h, shadow, label=name)

    def arrow(a, b, y, c=Y):
        if abs(a - b) < 20:
            return
        sign = 1 if b > a else -1
        for color, w in [(I, 22), (c, 12)]:
            d.line((a, y, b, y), color, w)
            d.line(
                [(b - sign * 40, y - 34), (b, y), (b - sign * 40, y + 34)],
                color,
                w,
                joint="curve",
            )

    if not audit:
        for n, ring in water.items():
            if n != "Lago Gatun" and dy >= 0:
                d.polygon([xy(p) for p in ring], (33, 96, 151))
        C.fill(fr, cam, guiana, (224, 133, 115), 0.8)
        if during(5, 7):
            for u in np.linspace(max(0, move(5, 7) - 0.12), move(5, 7), 230):
                x, y = xy(coast.interpolate(u, normalized=True).coords[0])
                d.ellipse((x - 4, y - 4, x + 4, y + 4), Y)
        for i, j, g in [
            (20, 23, largest(geo["Peru"])),
            (51, 52, mainland),
            (124, 126, largest(geo["Ecuador"])),
        ]:
            if during(i, j):
                C.fill(fr, cam, g, (255, 200, 85), 0.52 * pulse(i, T[j] - T[i]))
    if during(57, 58):
        with opacity(ramp(57, 0.25) * fade_out(58)):
            d.rectangle((dx, xy((P[0], P[1] + 1.8))[1],
                         px, xy((P[0], P[1] - 1.8))[1]), (49, 164, 190))
    if -20 < dx < 1100:
        w = 6 if px - dx < 40 else 12
        w += int(10 * pulse(115))
        d.line((dx, dy, dx, 1920), I, w + 4)
        d.line((dx, dy, dx, 1920), Y, w)
    if during(45, 59) or during(104, 118):
        with opacity(fade_out(59) if t < T[59] else fade_out(118, 0.24)):
            extent = 2000 * (ramp(45) if t < T[59] else ramp(104))
            for y in range(-int(py) % 40, 1920, 40):
                if abs(y - py) < extent:
                    d.line((px, y, px, y + 22), W, 5)
    if during(35, 59) or during(104, 119):
        dot(px, py, 14 + 18 * pulse(35))
    if 0 < dy < 1900:
        dot(dx, dy, 21 + 13 * pulse(0))
    for p in islands:
        x, y = xy(p.centroid.coords[0])
        if 0 < x < 1080 and 0 < y < 1920 and px - dx < 150:
            dot(x, y, 9 + 5 * pulse(123), V.STORY["Ecuador"])
    if t < T[7]:
        with opacity(fade_out(7)):
            actor("wrk_point", dx - 123, dy + 165, 265)
            label(652, 289, "DETROIT", 137, Y)
            label(600, 525, "WEST OF", 128)
            label(600, 667, "ALL?", 156, Y if t >= T[3] else W)
            if t >= T[1]:
                arrow(dx - 23, dx - 23 - 186 * ramp(1), 677)
            if t >= T[3]:
                actor("llama_peek", px + 99, py + 90, 225 * ramp(3) + 30 * pulse(6))
    if during(9, 35):
        with opacity(fade_out(35)):
            y = dy + (py - dy) * (0.73 * move(11, 14) + 0.27 * move(15, 20))
            d.line((dx, dy, dx, y), Y, 13)
            actor(
                "pen_stop" if t >= T[29] else "pen_dive",
                dx,
                y,
                285 * ramp(9),
                False,
            )
    if during(18, 40):
        with opacity(fade_out(40)):
            h = (260 + 255 * move(20, 23) + 48 * pulse(23)) * ramp(18)
            actor(
                "llama_peek" if t < T[23] else "llama_reach" if t < T[29] else "llama_miss",
                min(863, px + 125 - 213 * move(25, 27) + 278 * move(29, 35)),
                py + 80,
                h,
            )
    if during(42, 57):
        d.line((px, py, 220, 1115, 220, 1150), W, 4)
        label(282, 1205, "Punta Pariñas", 62)
    if during(53, 58):
        with opacity(ramp(53, 0.25) * fade_out(58)):
            actor("wrk_shock", dx - 118, dy + 180, 274)
    if during(61, 71) and not audit:
        with opacity(ramp(61, 0.25) * fade_out(71)):
            offset = (D[0] - mainland.centroid.x) * (1 - move(68, 71))
            # Locate dash endpoints once along the projected coastline.
            points = [xy((lon + offset, lat)) for lon, lat in coast.coords]
            lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
            starts = np.arange(0, int(lengths[-1]), 43)
            bounds = np.column_stack((starts, starts + 28))
            xs, ys = (np.interp(bounds, lengths, axis) for axis in zip(*points))
            for (i, j), x, y in zip(np.searchsorted(lengths, bounds), xs, ys):
                dash = [(x[0], y[0]), *points[i:j], (x[1], y[1])]
                d.line(dash, I, 15)
                d.line(dash, W, 8)
    if during(69, 88) and not audit:
        with opacity(ramp(69, 0.25) * fade_out(88, 0.3)):
            d.polygon([xy(p) for p in water["Lago Gatun"]], (99, 188, 210))
    if during(73, 88):
        with opacity(ramp(73, 0.25) * fade_out(88, 0.3)):
            route = [xy(p) for p in canal.coords]
            d.line(route, I, 21, joint="curve")
            d.line(route, Y, 11, joint="curve")
            if t >= T[74]:
                with opacity(ramp(74, 0.25)):
                    label(539, 321, "PANAMA CANAL", 84, Y)
                    x0, y0 = route[0]
                    x1, y1 = route[-1]
                    label(x0 - 157, y0 - 20, "Colón", 60)
                    label(x1 + 132, y1 + 86, "Panama City", 49)
                    label(480, 548, "ATLANTIC", 63)
                    label(733, 1300, "PACIFIC", 65)
                    if t >= T[75]:
                        x, y = xy(canal.interpolate(move(79, 87), normalized=True).coords[0])
                        h = 113 * ramp(75)
                        actor("ship_se", x, y + h * 0.5, h, False)
                        if t >= T[83]:
                            a, b = x - 135, y + 32
                            d.line((a, b, a + 55, b + 55), W, 8)
                            d.line([(a + 23, b + 55), (a + 55, b + 55), (a + 55, b + 23)], W, 8)
                    dot(x0, y0, 15 + 6 * pulse(81))
                    dot(x1, y1, 15 + 6 * pulse(87))
    if during(93, 96):
        arrow(391, 391 + 470 * ramp(95), 697)
    if during(96, 104):
        actor("wrk_squint", dx - 121, dy + 184, 280 * ramp(96, 0.25) * fade_out(104))
    with opacity(fade_out(118, 0.24) if during(99, 118) else 1):
        if during(99, 118):
            label(max(150, dx - 161), 551, "83°W", 92, Y)
        if during(106, 118):
            actor("llama_grin", min(864, px + 140), py + 122, 366 * ramp(106))
        if during(108, 118):
            label(max(582, px + 65), 550, "81.3°W", 85)
        if during(112, 118):
            arrow(px - 30, px - 30 - (px - dx - 60) * ramp(112), 725)
    if during(123, 124):
        with opacity(ramp(123, 0.2) * fade_out(124, 0.2)):
            label(600, 667, "ALL?", 156 + int(24 * pulse(123)), Y)
    if t >= T[126]:
        with opacity(ramp(126, 0.25) * fade_out(135)):
            if during(129, 135):
                d.line((gx, gy, gx + (dx - gx) * ramp(129), gy), W, 6)
                if t >= T[132]:
                    with opacity(ramp(132, 0.2)):
                        label(dx, gy - 92, "DETROIT", 45, Y)
            if t < T[135]:
                label(325, 1186, "Galápagos", 78)
        actor(
            "tort_wave",
            gx,
            gy - 6,
            min(303, (dx - gx) * 1.22) * ramp(126),
        )
        if t >= T[133]:
            # Lift the llama clear of the closing title as the view widens.
            actor("llama_miss", px + 4, py - 3 - 135 * move(135, 138),
                  min(290, (dx - gx) * 0.98) * ramp(133, 0.25))
        if t >= T[138]:
            actor("wrk_laugh", dx - 113, dy + 183, 289 * ramp(138, 0.25))
    if not audit:
        fr = C.atmos(fr, t)
    if t >= OUTRO:
        C.outro(fr, t, OUTRO, short=True)
    else:
        C.caption(fr, t)
    return fr.convert("RGB")


def audio():
    # This take measures -14.5 LUFS after the shared normalization and AAC encode.
    C.MIX = C.MIX.replace("aresample=48000[a]", "aresample=48000,volume=0.5dB[a]")
    s = C.Sfx(TOTAL)
    for i in (0, 3, 18, 35, 75, 99, 110, 126, 138):
        s.add("pop", T[i], 0.32)
    s.add("outro", OUTRO, 0.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(
        TOTAL, os.path.join(S.out, "music.wav"), style="none"
    )


if __name__ == "__main__":
    C.main(
        S,
        (lambda t: frame(t, True)) if sys.argv[1:2] == ["denetle"] else frame,
        audio,
        "detroit",
    )

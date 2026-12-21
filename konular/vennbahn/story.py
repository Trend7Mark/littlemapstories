"""Vennbahn timing preview. Survey points and a schematic crossing, no inferred boundaries."""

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
T.append(OUTRO)
C.CAP_Y = 1420
C.LIVE.update(on=True)
C.FLAGS.update(
    DE=dict(stripes=["#141421", "#ed2834", "#ffcd13"]),
    BE=dict(vstripes=["#141421", "#ffcd13", "#ed2834"]),
)
I, W, Y = C.INK, C.CREAM, (255, 195, 22)
B = (16, 121, 231)
points = json.load(open(os.path.join(HERE, "veri/points.geojson")))["features"]


def coord(p):
    x, y = p["geometry"]["coordinates"]
    return np.array([(x - 6.2) * 70.65, (50.59 - y) * 111.2])


P = list(map(coord, points))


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
    close = (P[4] + P[5]) / 2
    region = np.array([-3.6, 4.1])
    five = np.array([1.5, 0])
    cam = [
        (0, close, 320),
        (30, close, 320),
        (38, P[4], 440),
        (59, P[4], 330),
        (64, region, 33),
        (81, region, 33),
        (86, five, 54),
        (101, five, 54),
        (111, P[3], 370),
        (129, P[3], 370),
        (135, five, 54),
        (155, five, 54),
        (159, P[2], 525),
        (165, P[2], 525),
        (170, P[11], 330),
        (188, P[11], 330),
        (194, P[3], 380),
        (214, P[3], 420),
        (216, P[3], 540),
        (217, P[3], 540),
        (218, close, 320),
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

    wide = move(59, 64) - move(101, 106) + move(129, 135) - move(165, 170)
    past = move(42, 44) - move(68, 70)
    fr = Image.new("RGBA", (1080, 1920), mix(B, (13, 58, 103), wide))
    d = ImageDraw.Draw(fr)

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

    # Graphic key for the spoken cross-section. Never converted to geographic coordinates.
    local = 1 - wide
    span = 80 + move(109, 111) * 57 + move(214, 216) * 43 - move(217, 218) * 100
    if local:
        with fade(local):
            for side, flash in [
                (0, pulse(2) + pulse(5) + pulse(210)),
                (1, pulse(0) + pulse(5) + pulse(205)),
            ]:
                d.rectangle(
                    (540 * side, 0, 540 * (1 + side), 1920),
                    mix(B, (64, 195, 255), flash),
                )
            gold = mix(
                mix(
                    Y,
                    (255, 246, 126),
                    max(pulse(k) for k in [1, 19, 105, 175, 216, 217]),
                ),
                B,
                past,
            )
            d.rectangle((540 - span, 0, 540 + span, 1920), gold)
            for x in [540 - span, 540 + span]:
                d.line((x, 0, x, 1920), mix(I, B, past), 6)
    # Map graticule moves continuously even behind the diagram.
    step = s * 2

    layer = Image.new("RGBA", fr.size)
    g = ImageDraw.Draw(layer)
    for offset, limit, vert in [
        (540 - c[0] * s, 1080, True),
        (865 - c[1] * s, 1920, False),
    ]:
        for p in np.arange(offset % step, limit, step):
            g.line((p, 0, p, 1920) if vert else (0, p, 1080, p), (235, 255, 255, 28), 2)
    fr.alpha_composite(layer)
    rail = 1 - move(103, 106) + move(165, 170) - move(188, 194)
    if rail * local:
        with fade(rail * local):
            offset = round(98 * move(30, 33) + 260 * move(44, 54))
            for y in range(offset % 62 - 62, 1960, 62):
                d.rounded_rectangle((480, y, 600, y + 19), 6, "#954825", I, 4)
            with fade(0.24 + 0.76 * up(33)):
                for x in [502, 578]:
                    d.line((x, 0, x, 1920), I, 17)
                    d.line((x, 0, x, 1920), "#e0ebef", 8)
    if local and t < OUTRO:
        with fade(local * C.ease((OUTRO - t) / 0.2)):
            label(540, 1270, "SCHEMATIC", 34)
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
                    d.line([(460, 1090), (460, 1125), (620, 1125), (620, 1090)], I, 12)
    if a := show(0, 34):
        with fade(a):
            for x, k in [(153, "DE"), (477, "BE"), (807, "DE")]:
                C.flag(fr, x, 680, k, 1.8)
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
    train = 925 + 240 * move(44, 54)
    actor(34, 59, "loco_roll", 540, train, 340 - 128 * move(56, 59))
    actor(47, 56, "coal_cart", 540, train - 352, 181)
    if a := show(37, 38):
        with fade(a):
            ring(572, 567 - 90 * up(37), 22 + 38 * up(37))
    title(43, 53, "GERMANY")
    title(53, 56, "VENNBAHN", 98, col=Y)
    title(56, 61, "1914–18", 98)
    if wide:
        with fade(wide):
            for k in range(8, 13) if t < T[129] else ():
                x, y = xy(k)
                if -10 < x < 1090 and -10 < y < 1930:
                    glow = max(pulse(86 + k - 8), pulse(95 + k - 8), pulse(136))
                    ring(x, y, 14 + 12 * glow, I, 3, mix(W, Y, up(95 + (k - 8))))
                    if a := show(64, 81):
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
            if a := (show(86, 101) + show(131, 165)):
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
    title(61, 71, "VERSAILLES • 1919", 79, 270)
    title(71, 81, "BELGIUM", 85, 285, col=Y)
    actor(
        73,
        81,
        "loco_roll",
        xy(8)[0] + 124 - 218 * move(76, 79),
        xy(8)[1] + 195 + 310 * move(73, 79),
        196,
    )
    actor(81, 93, "rail_point", 247, 1040, 364)
    title(81, 93, "VENNBAHN", 86, 275)
    title(93, 101, "1920", 94, 275, col=Y)
    title(105, 109, "THE GROUND", 83)
    for k, x, i, j in [(1, 677, 111, 120), (2, 403, 124, 127)]:
        if a := show(i, 129):
            with fade(a):
                y = 560 + 600 * move(i, j)
                d.line((x, 560, x, y), W, 13)
                ring(x, y, 19, I, 4, W)
                label(x + (139 if k == 1 else -139), 540, "BORDER", 52)
    actor(128, 131, "vil_shock", 836, 1060, 300)
    title(131, 139, "GERMANY", 82, 275)
    title(139, 144, "BELGIUM", 85, 275, col=Y)
    title(144, 148, "GERMAN", 85, 275)
    title(148, 155, "5 PIECES", 88, 275, col=Y)
    title(155, 165, "Rückschlag", 88, 275)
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
    h = 395 + 124 * move(214, 216) - 124 * move(217, 218)
    actor(194, 217, "bike_ride", 540, 919 + 231 * move(198, 210), h)
    actor(217, 218, "bike_wave", 540, 1150, h)
    if a := show(217, 218):
        with fade(a):
            C.flag(fr, 453, 546, "BE", 2.3)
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

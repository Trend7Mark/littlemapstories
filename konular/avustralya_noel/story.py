"""Ç3 "Why Is It Summer in Australia at Christmas?". Kids' style (lms/cocuk.py) on the Python engine. Facts and sources: metin.txt.

The map runs from the Atlantic to the Pacific so Europe (north) and Australia (south) share one screen. A season tint
colours the map by latitude: s(t) = +1 is December (the southern half warm and sunny, the northern half cool and snowy),
-1 is June. The middle of the story ("Here's a surprise" .. "leans toward the Sun") is a space panel over the map:
the Sun, the orbit and the leaning Earth.

python story.py              -> out/avustralya_noel.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr
from lms.cocuk import put, icon, sparkles, bubble, tag, arrow, waves, bigtext, CANDY

C.setup_map(-35.0, 200.0, 76.0, -56.0, K=20.0); KID.enable()
S = C.Story(HERE); TOTAL = S.total
def WT(w, n=1, end=False): return S.WT(w, n, end)

# ------------------------------------------------------------------ places
EUR = (12.0, 50.0)            # kids up north (Central Europe)
NORTH = (60.0, 55.0)          # the northern half, for labels
AUS = (134.0, -25.0)
SYD = (151.0, -33.9)          # the beach (Sydney's coast)
SANTA = (138.0, -27.0)

# ------------------------------------------------------------------ the season: +1 December, -1 June
SK = [(0.0, 0.0), (WT("December") - 0.2, 0.0), (WT("December") + 0.6, 1.0), (WT("June") - 0.1, 1.0), (WT("flips") + 0.9, -1.0),
      (WT("So", 2) - 0.3, -1.0), (WT("So", 2) + 0.6, 1.0), (TOTAL + 1, 1.0)]
def season(t):
    for (a, va), (b, vb) in zip(SK, SK[1:]):
        if a <= t <= b: return va + (vb - va) * ease((t - a) / max(1e-6, b - a))
    return SK[-1][1]
SPACE0, SPACE1 = WT("Here's") + 0.5, WT("The", 12) - 0.2     # the space panel: "Here's a surprise" .. "The sunshine"
JUN0, JUN1 = WT("Six") + 0.35, WT("Now") - 0.2                # a second, short space panel: "Six months later, in June, it flips"
def space_a(t): return max(ease((t - SPACE0) / 0.45) * (1 - ease((t - SPACE1) / 0.45)), ease((t - JUN0) / 0.35) * (1 - ease((t - JUN1) / 0.35)))

def tint(fr, t):
    """season colours by latitude: the summer half warm and golden, the winter half cool with a frosty north"""
    s = season(t)
    if abs(s) < 0.01: return fr
    cam = C.NOW["cam"]; gw, gh = W // 8, H // 8
    ys, xs = np.mgrid[0:gh, 0:gw].astype(np.float64); xs = (xs + 0.5) * 8; ys = (ys + 0.5) * 8
    dr = cam.f[None, None, :] + ((xs - W / 2) / C.F)[..., None] * cam.r - ((ys - H / 2) / C.F)[..., None] * cam.u
    tt = -cam.C[2] / dr[..., 2]; mv = cam.C[1] + tt * dr[..., 1]
    my = C.MAP["MTOP"] - mv / C.MAP["K"]; lat = np.degrees(2 * np.arctan(np.exp(np.radians(my))) - np.pi / 2)
    hot = np.clip(-lat * s / 18.0, -1, 1)                        # +1 deep in the summer half, -1 deep in the winter half
    frost = np.clip((np.abs(lat) - 38) / 22, 0, 1) * np.clip(-hot, 0, 1)
    up = lambda a: np.asarray(Image.fromarray(((a + 1) * 127.5).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(8)), np.float32)[..., None] / 127.5 - 1
    h = up(hot) * min(1, abs(s) * 1.2); fz = (up(frost * 2 - 1) + 1) / 2 * min(1, abs(s))
    a = np.asarray(fr.convert("RGB"), np.float32)
    warm = np.minimum(255, a * np.array([1.06, 1.0, 0.82], np.float32) + np.array([18, 8, -6], np.float32))
    cool = a * np.array([0.84, 0.92, 1.06], np.float32) + np.array([0, 6, 22], np.float32)
    wp, cp = np.clip(h, 0, 1) * 0.85, np.clip(-h, 0, 1) * 0.8
    out = a * (1 - wp - cp) + warm * wp + cool * cp
    out = out * (1 - 0.45 * fz) + 0.45 * fz * np.array([246, 250, 255], np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

# ------------------------------------------------------------------ camera
K = C.K
ALL = (85.0, 8.0, 250.0)
NORTH_V = (25.0, 48.0, 75.0)
AUS_V = (140.0, -28.0, 62.0)
def mv(t0, d, a, b, mode="ease"): return [K(t0, a, "lin"), K(t0 + d, b, mode)]
C.KEYS[:] = [K(0.0, (ALL[0], ALL[1], ALL[2] * 1.06), "lin"), K(2.6, ALL, "ease"),
    K(WT("lots") - 0.3, ALL, "lin"), K(WT("north") + 0.3, NORTH_V, "ease"),
    K(WT("But") - 0.2, NORTH_V, "lin"), K(WT("Australia", 2) + 0.3, AUS_V, "ease"),
    K(WT("So") - 0.2, AUS_V, "lin"), K(WT("Is", 2) + 0.2, ALL, "ease"),
    K(WT("The", 12) - 0.6, ALL, "lin"), K(WT("The", 12) + 0.4, AUS_V, "ease"),
    K(WT("The", 14) - 0.3, AUS_V, "lin"), K(WT("away.") + 0.2, NORTH_V, "ease"),
    K(WT("Six") + 0.3, NORTH_V, "lin"), K(WT("June") + 0.2, ALL, "ease"), K(TOTAL + 5, ALL, "lin")]
C.LIVE["punches"] = [WT("hot!"), WT("Nope!"), WT("tilt."), WT("summer!", 2), WT("flips.")]
SEA = [(-20, 30), (-25, -10), (65, -20), (85, -5), (75, 10), (110, -45), (160, -15), (175, -40), (160, 25), (185, 10), (40, -40), (0, -30)]
_r = np.random.default_rng(11); STARS = [(_r.uniform(30, W - 30), _r.uniform(120, H - 40), _r.uniform(3, 7)) for _ in range(100)]

# ------------------------------------------------------------------ helpers
def glow(t, a, b, fade=0.25): return ease((t - a) / fade) * (1 - ease((t - b) / fade))
def rays(fr, pts, col, k, w=14, head=36, t=None, t1=1e9):
    if t is not None: k *= 1 - ease((t - t1 + 0.3) / 0.25)        # the rays pull back before their Sun leaves
    for a, b in pts: arrow(fr, a, b, col, prog=k, w=w, head=head)
def dashed(d, P, col, w=6, on=18, off=14):
    seg = 0.0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6: continue
        u = 0.0
        while u < L:
            ph = (seg + u) % (on + off)
            if ph < on:
                v = min(L, u + on - ph); d.line([(x0 + (x1 - x0) * u / L, y0 + (y1 - y0) * u / L), (x0 + (x1 - x0) * v / L, y0 + (y1 - y0) * v / L)], fill=col, width=w); u = v
            else: u += on + off - ph
        seg += L
LEAN = -24.0                  # the toy Earth's lean on screen (top to the right), the same everywhere
def earth_at(fr, x, y, h, a=1.0, rot=LEAN, flip=False):
    """the leaning toy Earth, no pop: for the orbit, where it moves every frame"""
    im = C.spr("earth_tilt"); im = im.resize((max(2, int(h * im.width / im.height)), max(2, int(h))), Image.BICUBIC)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    C.paste(fr, im, x - im.width / 2, y - im.height / 2)
def earth_pop(fr, x, y, h, t0, t1, flip=False):
    """the leaning Earth popping in and out (like icon(), but keeping its lean)"""
    t = C.NOW["t"]
    if not (t0 - 0.05 <= t < t1 + 0.3): return
    k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3))
    if k > 0.04: earth_at(fr, x, y + 4 * math.sin((t - t0) * 3.1), h * k, flip=flip)

# ------------------------------------------------------------------ the space panel
OCX, OCY, ORX, ORY = W / 2, 760, 300, 300
def orbit_pt(th): return OCX + ORX * math.cos(th), OCY + ORY * math.sin(th)
def space(fr, t):
    a = space_a(t)
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(0, H, 6):
        u = y / H; c = (int(34 + 30 * u), int(38 + 26 * u), int(92 + 40 * u))
        d.rectangle((0, y, W, y + 6), fill=c + (int(250 * a),))
    for i, (x, y, r) in enumerate(STARS):
        tw = 0.6 + 0.4 * math.sin(t * 3 + i)
        d.ellipse((x - r * tw, y - r * tw, x + r * tw, y + r * tw), fill=(255, 246, 210, int(230 * a)))
    fr.alpha_composite(lay)
    if a < 0.6: return
    if t >= JUN0 - 0.5:                                  # June: the same lean, the Earth now on the other side of the Sun
        dd = ImageDraw.Draw(fr)
        icon(fr, "sun", 850, 700, 210, JUN0 + 0.2, JUN1 - 0.25, bob=0)
        earth_pop(fr, W / 2 - 150, 700, 500, JUN0 + 0.2, JUN1 - 0.25)
        if t >= WT("June") - 0.1: tag(fr, W / 2 - 150, 340, "JUNE", "mint", t - WT("June") + 0.1, size=56, out=JUN1 - 0.25 - WT("June"))
        if t >= WT("flips") - 0.1:
            sparkles(fr, 520, 590, t - WT("flips") + 0.1, n=8, r=110)
            rays(fr, [((730, 605), (592, 605)), ((730, 650), (600, 650)), ((730, 695), (605, 695))], CANDY["yellow"], ease((t - WT("flips") + 0.1) / 0.5), t=t, t1=JUN1 - 0.25)
        return
    t_tilt, t_orb, t_dec = WT("The", 6) - 0.25, WT("And", 3) - 0.15, WT("In", 5) - 0.15
    d = ImageDraw.Draw(fr)
    # 1) early January, the whole Earth at its closest to the Sun ... and still winter up north
    if t < t_tilt:
        k = 1 - ease((t - t_tilt + 0.3) / 0.3)
        dashed(d, [orbit_pt(i / 60 * 2 * math.pi) for i in range(61)], (200, 210, 255, int(200 * k)), w=6)
        icon(fr, "sun", OCX + 45, OCY, 230, SPACE0 + 0.2, t_tilt - 0.3, bob=0)
        th = -1.3 + 1.3 * ease((t - WT("in", 4) + 0.1) / (WT("closest") - WT("in", 4) + 0.2))   # rolls to the right of the Sun: its southern half leans toward it
        x, y = orbit_pt(th)
        if t >= SPACE0 + 0.3: earth_at(fr, x, y, 190, a=k)
        if WT("January") - 0.1 <= t: tag(fr, W / 2, 400, "JANUARY", "yellow", t - WT("January") + 0.1, size=50, out=t_tilt - 0.3 - WT("January"))
        if WT("closest") - 0.1 <= t < t_tilt:
            cx, cy = (x + OCX + 45) / 2, (y + OCY) / 2; sparkles(fr, cx, cy, t - WT("closest") + 0.1, n=8, r=90)
        if WT("winter") - 0.15 <= t:
            icon(fr, "snowman", x + 40, y - 200, 150, WT("winter") - 0.15, t_tilt - 0.3, bob=3)
    # 2) the real secret is a tilt: like a spinning top leaning to one side
    if t_tilt <= t < t_orb:
        k = 1 - ease((t - t_orb) / 0.25)
        earth_pop(fr, W / 2 - 120 * ease((t - WT("like") + 0.2) / 0.4), 730, 540, t_tilt, t_orb - 0.3)
        if WT("tilt.") - 0.1 <= t: sparkles(fr, W / 2, 470, t - WT("tilt.") + 0.1, n=10, r=260)
        if WT("tipped") - 0.1 <= t < WT("like") + 0.3:
            arrow(fr, (W / 2 + 210, 420), (W / 2 + 300, 560), CANDY["yellow"], prog=ease((t - WT("tipped") + 0.1) / 0.5), w=16, head=40)
        if WT("like") - 0.2 <= t: icon(fr, "top", W / 2 + 280, 820, 320, WT("like") - 0.2, t_orb - 0.3, bob=0, rock=6.0)
    # 3) it keeps leaning the same way all year, as it travels around the Sun
    if t_orb <= t < t_dec:
        k = 1 - ease((t - t_dec + 0.3) / 0.25)
        dashed(d, [orbit_pt(i / 60 * 2 * math.pi) for i in range(61)], (200, 210, 255, int(220 * k)), w=6)
        icon(fr, "sun", OCX + 45, OCY, 210, t_orb, t_dec - 0.3, bob=0)
        u = ease((t - WT("as") + 0.2) / (WT("Sun", 3) - WT("as") + 0.6)) if t >= WT("as") - 0.2 else 0.0
        for j in range(4):                                  # four seasons' places, the Earth leans the same way in each
            th = math.pi + j * math.pi / 2 + u * 2 * math.pi * 0.25
            x, y = orbit_pt(th); earth_at(fr, x, y, 160 if j != 1 else 180, a=k * (1.0 if j == 0 or t >= WT("same") - 0.1 + 0.15 * j else 0.0))
        if WT("same") - 0.1 <= t: tag(fr, W / 2, 250, "SAME LEAN ALL YEAR", "mint", t - WT("same") + 0.1, size=58, out=t_dec - 0.5 - WT("same"))
    # 4) in December the bottom half leans toward the Sun
    if t_dec <= t:
        icon(fr, "sun", 170, 700, 210, t_dec, SPACE1 - 0.3, bob=0)
        earth_pop(fr, W / 2 + 160, 700, 500, t_dec, SPACE1 - 0.3)
        if t >= WT("December", 2) - 0.1: tag(fr, W / 2 + 160, 340, "DECEMBER", "yellow", t - WT("December", 2) + 0.1, size=52, out=SPACE1 - 0.25 - WT("December", 2))
        if t >= WT("bottom") - 0.1:
            sparkles(fr, W / 2 + 0, 820, t - WT("bottom") + 0.1, n=8, r=110)
        if t >= WT("leans") - 0.1:
            rays(fr, [((300, 715), (520, 715)), ((300, 755), (528, 755)), ((300, 795), (548, 795))], CANDY["yellow"], ease((t - WT("leans") + 0.1) / 0.6), t=t, t1=SPACE1 - 0.3)

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    waves(fr, cam, t, SEA)
    return tint(fr, t)

def labels(fr, t):
    cam = C.NOW["cam"]
    if space_a(t) > 0.3: return
    if WT("December") - 0.1 <= t < WT("But") - 0.2:
        tag(fr, W / 2, 330, "DECEMBER", "yellow", t - WT("December") + 0.1, size=60, out=WT("But") - 0.45 - WT("December"))
    if WT("Australia", 2) - 0.1 <= t < WT("So") - 0.2:
        x, y = scr(cam, *AUS); tag(fr, x - 40, y - 330, "AUSTRALIA", "coral", t - WT("Australia", 2) + 0.1, size=58, out=WT("So") - 0.45 - WT("Australia", 2))
    if WT("June") - 0.1 <= t < WT("So", 2) - 0.2:
        tag(fr, W / 2, 330, "JUNE", "mint", t - WT("June") + 0.1, size=64, out=WT("So", 2) - 0.45 - WT("June"))
    if WT("So", 2) - 0.1 <= t < WT("Which") - 0.2:
        tag(fr, W / 2, 330, "DECEMBER", "yellow", t - WT("So", 2) + 0.1, size=60, out=WT("Which") - 0.45 - WT("So", 2))

def characters(fr, t):
    cam = C.NOW["cam"]
    # hook: summer at Christmas?
    ax, ay = scr(cam, *AUS)
    icon(fr, "xmas_tree", ax, ay - 150, 300, 0.0, WT("Look") - 0.1, bob=3)
    icon(fr, "sun", ax + 60, ay - 440, 190, 1.4, WT("Look") - 0.1, bob=4)
    p = put(fr, "bear_puzzled", [W / 2 - 200, 1340], 0, 0, 380, 0.0, WT("Look") - 0.1, leave="swap")
    if p and t >= 0.6: bubble(fr, p[0] + 120, p[1] + 10, "?", t - 0.6, size=90, out=WT("Look") - 0.75)
    put(fr, "bear_point", [W / 2 - 200, 1340], 0, 0, 380, WT("Look") - 0.1, WT("lots") - 0.2, enter="swap")
    # up north: snowmen
    if WT("kids") - 0.3 <= t < WT("But") + 0.2:
        x, y = scr(cam, *EUR)
        put(fr, "boy_snowman", [x - 20, y + 120], 0, 0, 300, WT("kids") - 0.1, WT("But") - 0.1)
        icon(fr, "snowman", x + 250, y - 120, 200, WT("snowmen") - 0.15, WT("But") - 0.1, bob=3)
    # down in Australia: hot! Santa in shorts, the beach
    if WT("down") - 0.1 <= t < WT("So") + 0.2:
        icon(fr, "sun", W - 190, 360, 230, WT("down") - 0.1, WT("So") - 0.1, bob=4)
        put(fr, "bear_hot", [190, 1350], 0, 0, 300, WT("hot!") - 0.15, WT("So") - 0.1)
        x, y = scr(cam, *SANTA)
        put(fr, "santa_coat", [x, y + 60], 0, 0, 330, WT("Santa") - 0.1, WT("shorts") - 0.1, leave="swap")
        put(fr, "santa_surf", [x, y + 60], 0, 0, 330, WT("shorts") - 0.1, WT("So") - 0.1, enter="swap")
        if t >= WT("shorts") - 0.1: sparkles(fr, x, y - 120, t - WT("shorts") + 0.1, n=10, r=200)
        sx, sy = scr(cam, *SYD)
        icon(fr, "umbrella", min(sx + 40, 880), sy + 10, 220, WT("families") - 0.1, WT("So") - 0.1, bob=2)
        put(fr, "girl_wave", [min(sx - 120, 760), sy + 160], 0, 0, 260, WT("families") - 0.05, WT("So") - 0.1)
    # so why? closer to the Sun? nope!
    if WT("So") - 0.1 <= t < SPACE0 + 0.3:
        p = put(fr, "bear_puzzled", [W / 2 - 220, 1340], 0, 0, 360, WT("So") + 0.2, WT("Nope!") - 0.1, leave="swap")
        if p and t >= WT("why?") - 0.1: bubble(fr, p[0] + 120, p[1] + 10, "?", t - WT("why?") + 0.1, size=86, out=WT("Is", 2) - 0.2 - WT("why?"))
        put(fr, "bear_wave", [W / 2 - 220, 1340], 0, 0, 360, WT("Nope!") - 0.1, SPACE0 + 0.1, enter="swap", leave="swap")
        x, y = scr(cam, *AUS)
        m = ease((t - WT("Is", 2)) / 0.75) * (1 - ease((t - WT("Nope!") + 0.05) / 0.35))
        icon(fr, "sun", W - 180 + (x + 60 - W + 180) * m, 340 + (y - 190 - 340) * m, 220, WT("Is", 2) - 0.1, SPACE0, bob=4)
        bigtext(fr, "NOPE!", t - WT("Nope!") + 0.05, SPACE0 - WT("Nope!") + 0.2, y=700, size=200, col="coral")
    # space: drawn as one panel over the map
    space(fr, t)
    if WT("Here's") - 0.1 <= t < WT("The", 6) + 0.1:
        put(fr, "bear_amazed", [190, 1350], 0, 0, 280, SPACE0 + 0.15, WT("winter") - 0.15, leave="swap")
        put(fr, "bear_cold", [190, 1350], 0, 0, 280, WT("winter") - 0.15, WT("The", 6) - 0.55, enter="swap")
    if WT("And", 3) - 0.15 <= t < WT("In", 5) + 0.2:
        put(fr, "bear_point", [180, 1350], 0, 0, 260, WT("same") - 0.1, WT("In", 5) - 0.45)
    # the sunshine hits it straight on: summer in Australia
    if WT("The", 12) - 0.3 <= t < WT("The", 14) + 0.2:
        x, y = scr(cam, *AUS)
        icon(fr, "sun", x + 20, 500, 210, SPACE1 + 0.35, WT("The", 14) - 0.1, bob=3)
        if t >= WT("straight") - 0.1:
            rays(fr, [((x - 120, 630), (x - 120, y - 150)), ((x + 20, 630), (x + 20, y - 170)), ((x + 160, 630), (x + 160, y - 150))], CANDY["yellow"], ease((t - WT("straight") + 0.1) / 0.5), t=t, t1=WT("The", 14) - 0.1)
        if t >= WT("days") - 0.1: icon(fr, "umbrella", min(scr(cam, *SYD)[0], 860), scr(cam, *SYD)[1] - 20, 200, WT("days") - 0.1, WT("The", 14) - 0.1, bob=2)
        put(fr, "bear_swim", [200, 1350], 0, 0, 300, WT("That's") - 0.15, WT("The", 14) - 0.1, hop=8)
        bigtext(fr, "SUMMER!", t - WT("That's") + 0.2, WT("The", 14) - WT("That's") + 0.5, y=300, size=150, col="yellow")
    # the top half leans away: short days, slanting sunshine, winter
    if WT("The", 14) - 0.1 <= t < WT("Six") + 0.4:
        icon(fr, "sun", 820, 860, 170, WT("Short") - 0.1, WT("Six"), bob=2)
        if t >= WT("slanting") - 0.1:
            xk, yk = scr(C.NOW["cam"], *EUR)
            rays(fr, [((740, 800 + 70 * j), (xk + 150, 860 + 70 * j)) for j in range(3)], CANDY["yellow"], ease((t - WT("slanting") + 0.1) / 0.6), w=12, head=32, t=t, t1=WT("Six"))
        x, y = scr(cam, *EUR)
        put(fr, "boy_snowman", [x - 40, y + 60], 0, 0, 300, WT("Short") - 0.1, WT("Six"))
        put(fr, "bear_cold", [160, 1360], 0, 0, 270, WT("That's", 2) - 0.15, WT("Six"))
        bigtext(fr, "WINTER", t - WT("That's", 2) + 0.2, WT("Six") - WT("That's", 2) + 0.55, y=330, size=150, col="sky")
    # six months later, in June, it flips
    if WT("Six") - 0.1 <= t < WT("So", 2) + 0.2:
        if t >= WT("Now") - 0.1:
            xe, ye = scr(cam, *EUR); xa, ya = scr(cam, *AUS)
            icon(fr, "sun", xe + 40, ye - 140, 170, WT("Now") - 0.1, WT("So", 2) - 0.1, bob=3)
            put(fr, "bear_cold", [xa - 230, ya + 170], 0, 0, 230, WT("Australia", 4) - 0.1, WT("So", 2) - 0.1)
            if WT("Australia", 4) <= t < WT("So", 2) - 0.1:
                arrow(fr, (xa - 120, ya + 90), (xa - 75, ya + 35), CANDY["white"], prog=ease((t - WT("Australia", 4)) / 0.4), w=12, head=30)
    # sledding up north, a sandcastle down south
    if WT("So", 2) - 0.1 <= t < WT("Which") + 0.2:
        xe, ye = scr(cam, *EUR); xs, ys = scr(cam, *SYD)
        put(fr, "boy_sled", [xe, ye + 120], 0, 0, 260, WT("sledding") - 0.2, WT("Which") - 0.1, hop=6)
        put(fr, "girl_sand", [min(xs - 10, 900), ys + 175], 0, 0, 250, WT("sandcastle") - 0.2, WT("Which") - 0.1)
        icon(fr, "presents", xe + 210, ye + 60, 130, WT("Christmas", 2) - 0.1, WT("Which") - 0.1, bob=2)
    # which Christmas would you pick? snowy... or sunny?
    if WT("Which") - 0.15 <= t:
        put(fr, "santa_coat", [250, 1120], 0, 0, 340, WT("Snowy") - 0.15, TOTAL + 1)
        icon(fr, "snowman", 250, 640, 220, WT("Snowy") - 0.05, TOTAL + 1, bob=3)
        put(fr, "santa_cool", [W - 275, 1120], 0, 0, 340, WT("sunny") - 0.15, TOTAL + 1)
        icon(fr, "sandcastle", W - 275, 650, 200, WT("sunny") - 0.05, TOTAL + 1, bob=3)
        p = put(fr, "bear_amazed", [W / 2, 1350], 0, 0, 300, WT("Which") - 0.15, TOTAL + 1)
        if p and t >= WT("pick") - 0.1: bubble(fr, p[0] + 120, p[1] + 10, "?", t - WT("pick") + 0.1, size=86)

def frame(t):
    fr = scene(t)
    characters(fr, t); labels(fr, t)
    return C.finish(fr, t)

def audio():
    s = KID.Sfx(TOTAL)
    s.add("pop2", 0.0, 0.8); s.add("boing", 0.6, 0.4); s.add("pop2", WT("Look") - 0.1, 0.7)
    s.add("twinkle", WT("December") - 0.1, 0.7); s.add("whoosh", WT("lots") - 0.3, 0.4, d=1.6); s.add("pop2", WT("snowmen") - 0.15, 0.7)
    s.add("whoosh", WT("But") - 0.2, 0.4, d=1.6); s.add("boing", WT("hot!") - 0.1, 0.5); s.add("pop2", WT("Santa") - 0.1, 0.7)
    s.add("twinkle", WT("shorts") - 0.1, 0.8); s.add("pop2", WT("families") - 0.1, 0.7)
    s.add("whoosh", WT("So") - 0.2, 0.35, d=1.4); s.add("slideup", WT("closer") - 0.2, 0.15, d=0.8); s.add("boing", WT("Nope!") - 0.05, 0.6)
    s.add("whoosh", SPACE0, 0.4, d=1.2); s.add("ding", WT("closest") - 0.1, 0.5); s.add("pop2", WT("winter") - 0.15, 0.6)
    s.add("twinkle", WT("tilt.") + 0.4, 0.5); s.add("wobble", WT("like") - 0.2, 0.4, d=1.6); s.add("whoosh", WT("as") - 0.2, 0.3, d=1.4)
    s.add("pop2", WT("In", 5) - 0.15, 0.7); s.add("slideup", WT("leans") - 0.1, 0.15, d=0.8)
    s.add("whoosh", WT("The", 12) - 0.3, 0.4, d=1.2); s.add("twinkle", WT("That's") - 0.1, 0.8)
    s.add("whoosh", WT("The", 14) - 0.3, 0.35, d=1.4); s.add("pop2", WT("That's", 2) - 0.1, 0.6)
    s.add("whoosh", JUN0 - 0.1, 0.35, d=1.4); s.add("spin", WT("flips") - 0.1, 0.25, d=0.9); s.add("pop2", WT("Now") - 0.1, 0.6)
    s.add("pop2", WT("sledding") - 0.2, 0.7); s.add("pop2", WT("sandcastle") - 0.2, 0.7)
    s.add("pop2", WT("Snowy") - 0.15, 0.7); s.add("pop2", WT("sunny") - 0.15, 0.7); s.add("twinkle", WT("sunny"), 0.9)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "avustralya_noel")

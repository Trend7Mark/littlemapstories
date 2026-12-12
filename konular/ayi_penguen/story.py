"""Ç1 "Why Polar Bears Never Meet Penguins". Kids' style (lms/cocuk.py) on the Python engine. Facts and sources: metin.txt.

The flat (Mercator) map cannot show that the Arctic is an ocean ringed by land and Antarctica a continent ringed by ocean,
so the two poles appear as round "look down on the globe" cards (azimuthal, drawn here from Natural Earth). The star bear
is the Big Dipper (Ursa Major) drawn from real star positions. The ending folds the map like an accordion so the north
meets the south.

python story.py              -> out/ayi_penguen.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py deneme       -> test clip (0 .. "Here's a funny thing") -> out/ayi_penguen_deneme.mp4
"""
import os, sys, math, json, functools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from shapely.geometry import box as _box, shape as _shape, Point as _Pt
from shapely.ops import unary_union
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr, cl
from lms.cocuk import put, icon, sparkles, wipe, sticker, bigtext, bubble, tag, shape, arrow, waves, CANDY

C.setup_map(-180.0, 180.0, 85.0, -80.0, K=20.0, fill_holes=("South Africa",)); KID.enable()
S = C.Story(HERE); TOTAL = S.total
def WE(w, n=1): return S.WT(w, n, end=True)
_WT = S.WT
def WT(w, n=1, end=False):
    if isinstance(w, tuple): w, n = w
    return _WT(w, n, end)

# ------------------------------------------------------------------ timing
WIPE0, WIPE_D = WE("snow!") + 0.1, 0.7      # bubble wipe from the warm beaches to the night sky
CUT = WIPE0 + WIPE_D / 2
FOLD0, FOLD1 = WT("folded") - 0.05, WT("map", 2) + 0.15   # the accordion fold
END = WT("Here's") - 0.15
T_ANT1 = WT("also") - 0.1                     # the polar cards close
T_SAF = WT("Some") - 0.15                         # the zoom onto southern Africa's beaches

# ------------------------------------------------------------------ camera
K = C.K
WORLD = (-25.0, -12.0, 275.0)                   # pole to pole
NORTH = (-30.0, 70.0, 110.0)
SOUTHP = (10.0, -60.0, 120.0)
SHEM = (75.0, -28.0, 330.0)                   # South America to New Zealand
SAF = (21.0, -31.0, 34.0)                     # southern Africa's beaches
GAL = (-90.9, -0.5, 5.5)
ATL = (-9.0, 1.0, 82.0)                       # the open Atlantic between the two cool patches                      # the Galápagos
ISA = (-91.15, -0.45, 2.4)                    # Isabela Island
def mv(t0, d, a, b, mode="ease"): return [K(t0, a, "lin"), K(t0 + d, b, mode)]
C.KEYS[:] = [K(0.0, (WORLD[0], WORLD[1], WORLD[2] * 1.05), "lin"), K(2.2, WORLD, "ease"),
    *mv(WT("Way") - 0.1, 1.3, WORLD, NORTH), *mv(WT("slide") - 0.05, 1.7, NORTH, SOUTHP),
    K(T_ANT1 - 0.1, SOUTHP, "lin"), *mv(T_ANT1 - 0.1, 1.1, SOUTHP, SHEM), K(T_SAF, SHEM, "lin"), *mv(T_SAF, 1.1, SHEM, SAF),
    K(CUT - 0.01, SAF, "lin"), K(CUT, NORTH, "lin"), K(WT("Now", 2) - 0.25, NORTH, "lin"),
    *mv(WT("Now", 2) - 0.25, 1.4, NORTH, WORLD), K(WT("And", 3) - 0.2, WORLD, "lin"), *mv(WT("And", 3) - 0.2, 1.0, WORLD, ATL),
    K(WT("But", 2) - 0.45, ATL, "lin"), *mv(WT("But", 2) - 0.45, 1.4, ATL, GAL), K(WT("Some", 2) - 0.2, GAL, "lin"),
    *mv(WT("Some", 2) - 0.2, 1.3, GAL, ISA), K(WT("So") - 0.15, ISA, "lin"),
    *mv(WT("So") - 0.15, 1.4, ISA, WORLD, "fly"), K(TOTAL + 5, WORLD, "lin")]
C.LIVE["punches"] = [WT("snow!"), WT("stars"), WT("equator!"), WT("map", 2) + 0.2]
KID.CAP_HIDE[:] = [(WIPE0 - 0.02, WIPE0 + WIPE_D - 0.03)]   # the wipe never covers a caption

# ------------------------------------------------------------------ polar cards: the globe seen from above one pole
_D = json.load(open(os.path.join(C.ROOT, "data", "countries10.geojson")))
LAND_C, ICE_LAND, SEA_C, SEA_D = (252, 236, 196), (244, 250, 255), (104, 200, 240), (52, 156, 226)
R_CARD = 405; R0 = 50.0                          # card radius (px) and how many degrees from the pole it shows

def _pp(P, north, R, c):
    """polar azimuthal equidistant: lon/lat (n, 2) -> card pixels; Greenwich down (north card) / up (south card)"""
    r = ((90 - P[:, 1]) if north else (90 + P[:, 1])) / R0 * R; a = np.radians(P[:, 0])
    return np.column_stack([c + r * np.sin(a), c + (r if north else -r) * np.cos(a)])

@functools.lru_cache(None)
def polar(north):
    """(card RGBA, land mask, sea mask) at 2x, then scaled down"""
    R = R_CARD * 2; n = 2 * R + 40; c = n / 2
    win = _box(-180, 90 - R0 - 3, 180, 90) if north else _box(-180, -90, 180, -90 + R0 + 3)
    land = Image.new("L", (n, n), 0); ice = Image.new("L", (n, n), 0); dl, di = ImageDraw.Draw(land), ImageDraw.Draw(ice)
    for f in _D["features"]:
        g = _shape(f["geometry"]).intersection(win)
        if g.is_empty: continue
        g = g.segmentize(0.8)
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            if p.geom_type != "Polygon": continue
            Q = [tuple(q) for q in _pp(np.array(p.exterior.coords), north, R, c)]
            if len(Q) > 2: (di if f["properties"]["ADMIN"] == "Antarctica" else dl).polygon(Q, fill=255)
            for h in p.interiors:
                Q = [tuple(q) for q in _pp(np.array(h.coords), north, R, c)]
                if len(Q) > 2: (di if f["properties"]["ADMIN"] == "Antarctica" else dl).polygon(Q, fill=0)
    disc = Image.new("L", (n, n), 0); ImageDraw.Draw(disc).ellipse((c - R, c - R, c + R, c + R), fill=255)
    allL = ImageChops.lighter(land, ice)
    # sea: deep at the rim, lighter toward the middle
    yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot(xx - c, yy - c) / R
    sea = (np.array(SEA_C) * (1 - rr[..., None] * 0.55) + np.array(SEA_D) * rr[..., None] * 0.55)
    im = np.dstack([np.clip(sea, 0, 255), np.full((n, n), 255)]).astype(np.uint8); im = Image.fromarray(im, "RGBA")
    d = ImageDraw.Draw(im)
    for la in (60, 75):                                   # two soft latitude rings
        rl = (90 - la) / R0 * R; d.ellipse((c - rl, c - rl, c + rl, c + rl), outline=(235, 250, 255, 120), width=4)
    im.paste(Image.new("RGBA", (n, n), LAND_C + (255,)), (0, 0), land)
    im.paste(Image.new("RGBA", (n, n), ICE_LAND + (255,)), (0, 0), ice)
    edge = ImageChops.subtract(allL.filter(ImageFilter.MaxFilter(9)), allL)
    im.paste(Image.new("RGBA", (n, n), KID.COAST + (255,)), (0, 0), edge)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0)); out.paste(im, (0, 0), disc)
    floes = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    if north:                                             # floating sea ice: separate floes with blue gaps between them
        rng = np.random.default_rng(4); si = Image.new("L", (n, n), 0); ds_ = ImageDraw.Draw(si)
        for i in range(9):
            q = 0 if i == 0 else rng.uniform(0.25, 0.95) * (90 - 79) / R0 * R; b = rng.uniform(0, 2 * np.pi)
            fx, fy = c + q * math.cos(b), c + q * math.sin(b); fr_ = (0.26 if i == 0 else rng.uniform(0.10, 0.17)) * (90 - 79) / R0 * R
            A = np.linspace(0, 2 * np.pi, 24, endpoint=False); rad = fr_ * (1 + 0.18 * np.sin(3 * A + i) + rng.uniform(-0.06, 0.06, 24))
            ds_.polygon([(fx + r_ * math.cos(a_), fy + r_ * math.sin(a_)) for a_, r_ in zip(A, rad)], fill=255)
        si = ImageChops.subtract(si, allL.filter(ImageFilter.MaxFilter(9)))
        floes.paste(Image.new("RGBA", (n, n), (240, 250, 255, 255)), (0, 0), si)
        e = ImageChops.subtract(si.filter(ImageFilter.MaxFilter(7)), si); floes.paste(Image.new("RGBA", (n, n), (120, 190, 230, 255)), (0, 0), e)
    seaM = ImageChops.subtract(disc, allL.filter(ImageFilter.MaxFilter(5)))
    landM = ImageChops.multiply(allL, disc)
    h = n // 2
    return tuple(x_.resize((h, h), Image.LANCZOS) for x_ in (out, landM, seaM, floes))

def card(fr, t, north, x, y, t0, t1, scale=1.0, glow_land=0.0, glow_sea=0.0, ice=1.0, dim=0.0):
    """the round polar card, popping in at t0 and out at t1 (north: turning slowly); returns (x, y, r) or None.
    glow_land: the land turns gold; glow_sea: the ocean turns a deep, rich blue; ice: the floating sea ice (north)"""
    if not (t0 <= t < t1 + 0.3): return None
    k = (1 + 0.08 * math.sin(cl((t - t0) / 0.4) * math.pi)) * ease((t - t0) / 0.3) * (1 - ease((t - t1) / 0.3)) * scale
    if k < 0.03: return None
    im, lm, sm, fl = polar(north); im = im.copy()
    for m, col, g in ((lm, CANDY["yellow"], glow_land), (sm, (24, 110, 220), glow_sea)):
        if g > 0.01:
            a = m.point(lambda v: int(v * 0.6 * g)); im.paste(Image.new("RGBA", im.size, col + (255,)), (0, 0), a)
    if north and ice > 0.01:
        f2 = fl.copy(); f2.putalpha(fl.getchannel("A").point(lambda v: int(v * ice))); im.alpha_composite(f2)
    if dim > 0.01: im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", im.size, c_) for c_ in (230, 236, 244)], im.getchannel("A").point(lambda v: int(v * dim)))))
    if north: im = im.rotate((t - t0) * 4.0, resample=Image.BICUBIC)
    s = int(im.width * k); im = im.resize((max(2, s), max(2, s)), Image.BICUBIC); r = R_CARD * k
    d = ImageDraw.Draw(fr)
    d.ellipse((x - r - 10, y - r + 4, x + r + 10, y + r + 24), fill=KID.PLUM + (255,))
    d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), fill=CANDY["white"] + (255,), outline=KID.PLUM + (255,), width=8)
    C.paste(fr, im, x - im.width / 2, y - im.height / 2)
    d.arc((x - r * 0.86, y - r * 0.86, x + r * 0.86, y + r * 0.86), 200, 245, fill=(255, 255, 255, 150), width=int(14 * k) + 1)
    C.reg("card", (x - r, y - r, x + r, y + r), "north" if north else "south")
    return x, y, r

# ------------------------------------------------------------------ the star bear (Big Dipper + the rest of Ursa Major), RA hours / Dec
UMA = {"Dubhe": (11.06, 61.75), "Merak": (11.03, 56.38), "Phecda": (11.90, 53.69), "Megrez": (12.26, 57.03), "Alioth": (12.90, 55.96),
       "Mizar": (13.40, 54.93), "Alkaid": (13.79, 49.31), "Muscida": (8.50, 60.72), "Talitha": (8.99, 48.04), "Tania": (10.37, 41.50),
       "Alula": (11.31, 31.53), "Psi": (11.16, 44.50), "Theta": (9.55, 51.68)}
UMA_L = [("Alkaid", "Mizar"), ("Mizar", "Alioth"), ("Alioth", "Megrez"), ("Megrez", "Phecda"), ("Phecda", "Merak"), ("Merak", "Dubhe"),
         ("Dubhe", "Megrez"), ("Dubhe", "Muscida"), ("Merak", "Theta"), ("Theta", "Talitha"), ("Phecda", "Psi"), ("Psi", "Tania"), ("Psi", "Alula")]
def sky_card(fr, t, x, y, t0, t1):
    """a round night-sky window; the star bear's stars twinkle in, then the lines join them one by one"""
    if not (t0 <= t < t1 + 0.3): return
    k = eback((t - t0) / 0.45) * (1 - ease((t - t1) / 0.3))
    if k < 0.03: return
    r = 430 * k; d = ImageDraw.Draw(fr)
    d.ellipse((x - r - 10, y - r + 4, x + r + 10, y + r + 24), fill=KID.PLUM + (255,))
    d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), fill=(48, 44, 104, 255), outline=KID.PLUM + (255,), width=8)
    rng = np.random.default_rng(2)
    for i in range(70):                                   # background stars
        a = rng.uniform(0, 2 * np.pi); q = r * math.sqrt(rng.uniform(0, 0.92)); s = rng.uniform(1.5, 4) * k
        tw = 0.6 + 0.4 * math.sin(t * 3 + i)
        d.ellipse((x + q * math.cos(a) - s, y + q * math.sin(a) - s, x + q * math.cos(a) + s, y + q * math.sin(a) + s), fill=(255, 250, 220, int(200 * tw)))
    # project: east (larger RA) to the LEFT as on the real sky, centred on the bear
    ras = np.array([v[0] for v in UMA.values()]); des = np.array([v[1] for v in UMA.values()])
    cx_, cy_ = ras.mean(), des.mean(); sc = r * 0.19
    P = {n: (x - (ra - cx_) * 15 * math.cos(math.radians(52)) * sc / 8.0, y - (de - cy_) * sc / 8.0 + 20 * k) for n, (ra, de) in UMA.items()}
    if False:
        bs = C.spr("bear_wave").transpose(Image.FLIP_LEFT_RIGHT); bh = r * 1.05; bw = bh * bs.width / bs.height
        a = bs.getchannel("A").resize((int(bw), int(bh))).point(lambda v: int(v * 0.22 * ease((t - t0 - 0.3) / 0.6)))
        C.paste(fr, Image.merge("RGBA", (*[Image.new("L", a.size, c_) for c_ in (150, 160, 255)], a)), x - bw / 2 + r * 0.05, y - bh / 2)
    for i, (a_, b_) in enumerate(UMA_L):
        p = ease((t - t0 - 0.6 - 0.09 * i) / 0.25)
        if p > 0:
            A, B = P[a_], P[b_]; d.line([A, (A[0] + (B[0] - A[0]) * p, A[1] + (B[1] - A[1]) * p)], fill=(255, 226, 120, 255), width=max(3, int(10 * k)))
    for i, (n, q) in enumerate(P.items()):
        s = (21 if n in ("Dubhe", "Merak", "Alioth", "Mizar", "Alkaid", "Phecda", "Megrez") else 14) * k * eback((t - t0 - 0.15 - 0.04 * i) / 0.3)
        s *= 1 + 0.18 * math.sin(t * 5 + i)
        if s > 1.5: KID.star(d, q[0], q[1], s, CANDY["yellow"], rot=t * 0.5 + i, w=3)
    if t >= WT("northern") - 0.1: tag(fr, x, y + r + 50, "GREAT BEAR", "yellow", t - WT("northern") + 0.1, size=50, out=t1 + 0.1 - WT("northern"))
    C.reg("card", (x - r, y - r, x + r, y + r), "sky")

SOUTH4 = [(("South", 2), "SOUTH AMERICA"), ("southern", "SOUTHERN AFRICA"), ("Australia", "AUSTRALIA"), ("Zealand.", "NEW ZEALAND")]
def named_now(t, w):
    ws = [a for a, _ in SOUTH4]; i = ws.index(w); t1 = WT(ws[i + 1]) - 0.08 if i < 3 else T_SAF
    return WT(w) - 0.05 <= t < t1
BEAR0, PENG0 = (-64.0, 73.0), (30.0, -69.5); PUP = 140   # the penguin stands PUP px above its coast (clear of the captions)
def coast_pin(fr, x, y, ds):
    """a little dot on the real coast and a dotted line up to the penguin's feet"""
    k = ease(ds / 0.3)
    if k <= 0: return
    d = ImageDraw.Draw(fr)
    for i in range(5): yy = y - (PUP - 10) * (i + 0.5) / 5 * k; d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=(255, 252, 246, 230))
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=CANDY['coral'] + (255,), outline=KID.PLUM + (255,), width=4)   # the bear on Baffin Bay's sea ice, the penguin on Antarctica's coast
# ------------------------------------------------------------------ map extras
GAL_COOL = [(4.0, -24.0), (-23.0, 26.0)]   # cold, food-rich water off south-west Africa (Benguela) and north-west Africa (Canary)
def _isabela():
    ec = C.V.countries(["Ecuador"])["Ecuador"]
    return max((g for g in ec.geoms if g.bounds[0] < -91.5), key=lambda g: g.area)
ISAB = _isabela()

def sea_mask(fr):
    a = np.asarray(fr.convert("RGB"), np.int16)
    m = np.clip((a[..., 2] - a[..., 0] - 40) / 40.0, 0, 1)
    return Image.fromarray((m * 255).astype(np.uint8))
def warm_belt(fr, cam, t, a):
    """the warm belt of ocean around the middle (between the tropics), only on the sea, with soft wavy edges"""
    if a < 0.01: return
    y1 = scr(cam, -20, 23.4)[1]; y2 = scr(cam, -20, -23.4)[1]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    top = [(x, y1 + 10 * math.sin(x / 70 + t * 2)) for x in range(-20, W + 40, 20)]
    bot = [(x, y2 + 10 * math.sin(x / 70 - t * 2)) for x in range(W + 40, -40, -20)]
    d.polygon(top + bot, fill=CANDY["orange"] + (255,))
    m = ImageChops.multiply(lay.getchannel("A"), sea_mask(fr)).point(lambda v: int(v * 0.88 * a))
    fr.paste(Image.new("RGBA", (W, H), (255, 186, 112, 255)), (0, 0), m)
    for yy in (y1, y2):
        dd = ImageDraw.Draw(fr)
        for x in range(0, W, 46): dd.line([(x, yy + 10 * math.sin(x / 70 + t * 2)), (x + 24, yy + 10 * math.sin((x + 24) / 70 + t * 2))], fill=CANDY["orange"] + (int(255 * a),), width=7)

def cool_patch(fr, cam, t, lo, la, r, a, seed=0):
    if a < 0.01: return
    x, y = scr(cam, lo, la); d = ImageDraw.Draw(fr); r *= 0.9 + 0.08 * math.sin(t * 3 + seed)
    d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(150, 225, 255, int(200 * a)), outline=(255, 255, 255, int(230 * a)), width=6)

def eq_line(fr, cam, t, t0):
    p = ease((t - t0) / 0.8)
    if p <= 0: return
    d = ImageDraw.Draw(fr); x0, y0 = scr(cam, -180, 0); x1, y1 = scr(cam, 180, 0); xe = x0 + (x1 - x0) * p
    for xx in np.arange(max(x0, -60), min(xe, W + 60), 44): d.line([(xx, y0), (min(xe, xx + 24), y0)], fill=CANDY["yellow"] + (255,), width=9)

def sweat(fr, t, x, y, s=1.0):
    """two little sweat drops beside a head"""
    d = ImageDraw.Draw(fr)
    for i, (dx, ph) in enumerate(((-1, 0.0), (1, 0.45))):
        u = ((t + ph) % 0.9) / 0.9; xx = x + dx * 70 * s; yy = y + 30 * s + 50 * s * u
        r = 13 * s; al = int(255 * (1 - u))
        d.polygon([(xx, yy - r * 1.8), (xx - r, yy), (xx + r, yy)], fill=(140, 210, 255, al))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(140, 210, 255, al), outline=KID.PLUM + (al,), width=3)

SEA = [(-40, 30), (-30, -20), (-140, 10), (-120, -30), (70, -15), (80, -35), (-10, -38), (160, 20), (-150, 45), (60, 5), (-150, -50), (100, -55)]
CLOUDS = [(-128.0, 25.0, 80), (75.0, -45.0, 80), (150.0, 10.0, 70)]

# ------------------------------------------------------------------ the accordion fold
def fold_k(t): return 0.8 * ease((t - FOLD0) / (FOLD1 - FOLD0))   # stops with the pleats still showing, like real folded paper
def fold_rows(cam):
    return scr(cam, -20, 52.0)[1], scr(cam, -20, -50.0)[1]
def fold_y(y, u, ya, yb):
    """where screen row y lands when the band ya..yb has folded away by u"""
    dh = (yb - ya) * u
    if y <= ya: return y + dh / 2
    if y >= yb: return y - dh / 2
    return ya + dh / 2 + (y - ya) * (1 - u)
def fold(fr, u, ya, yb):
    if u <= 0: return fr
    ya, yb = int(ya), int(yb); n = 6; out = Image.new("RGBA", (W, H), (48, 165, 244, 255))
    top = fr.crop((0, 0, W, ya)); bot = fr.crop((0, yb, W, H)); mid = fr.crop((0, ya, W, yb))
    dh = (yb - ya) * u; mh = max(2, int((yb - ya) * (1 - u)))
    out.paste(top, (0, int(dh / 2)))
    m = mid.resize((W, mh), Image.BICUBIC); n = 4; ph = mh / n
    sh = np.zeros((mh, 1), np.float32)
    for i in range(n):                                    # each panel lit at one edge and shaded at the other, like folded paper
        y0, y1 = int(i * ph), int((i + 1) * ph); g = np.linspace(0, 1, max(1, y1 - y0))[:, None]
        sh[y0:y1] = (0.12 + 0.40 * g) if i % 2 else (0.34 - 0.30 * g)
    lay = np.zeros((mh, W, 4), np.uint8); lay[..., :3] = (60, 40, 90); lay[..., 3] = np.clip(sh * u * 255, 0, 255).astype(np.uint8)
    m.alpha_composite(Image.fromarray(lay, "RGBA")); dm = ImageDraw.Draw(m)
    for i in range(n + 1):                                # the creases
        yy = min(mh - 2, int(i * ph)); dm.line([(0, yy), (W, yy)], fill=KID.PLUM + (int(200 * u / 0.8),), width=4 if 0 < i < n else 6)
    out.paste(m, (0, ya + int(dh / 2)))
    out.paste(bot, (0, yb - int(dh / 2)))
    return out

SWIM = [(4.0, -24.0), (-3.0, -13.0), (-13.0, -2.0), (-23.0, 10.0), (-23.0, 26.0)]   # open ocean, west of Africa
def swim(cam, u):
    P = np.array(SWIM); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; v = u * s_[-1]
    lo = np.interp(v, s_, P[:, 0]); la = np.interp(v, s_, P[:, 1]); return scr(cam, lo, la)

def melt_flake(fr, t, x, y):
    """a snowflake pops in, then melts into a drop under the sun and is gone"""
    t0, t1 = WT("never") - 0.1, WT("snow!")
    k = eback((t - t0) / 0.35); m = ease((t - t1 + 0.1) / 0.6)
    if k * (1 - m) > 0.04:
        im = C.spr("snowflake"); h = 170 * k * (1 - 0.75 * m); im = im.resize((max(2, int(h)), max(2, int(h * im.height / im.width * (1 - 0.4 * m)))), Image.BICUBIC)
        if m > 0: im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - m))))
        C.paste(fr, im, x - im.width / 2, y - im.height / 2 + 60 * m)
    if 0 < m and t < t1 + 0.8:
        d = ImageDraw.Draw(fr); r = 20 * ease(m / 0.5); yy = y + 40 + 120 * m; al = int(255 * (1 - ease((t - t1 - 0.5) / 0.3)))
        d.polygon([(x, yy - r * 1.9), (x - r, yy), (x + r, yy)], fill=(140, 210, 255, al)); d.ellipse((x - r, yy - r, x + r, yy + r), fill=(140, 210, 255, al), outline=KID.PLUM + (al,), width=4)

# ------------------------------------------------------------------ the scene
def glow(t, a, b, fade=0.25): return ease((t - a) / fade) * (1 - ease((t - b) / fade))

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    waves(fr, cam, t, SEA)
    if WT("warm") - 0.2 <= t < WT("But", 2) + 0.4:
        warm_belt(fr, cam, t, glow(t, WT("warm") - 0.2, WT("But", 2) - 0.5, 0.3))
    if WT("between") - 0.1 <= t < WT("Some", 2) - 0.2:
        a = glow(t, WT("between") - 0.1, WT("But", 2) - 0.5, 0.3)
        for i, (lo, la) in enumerate(GAL_COOL): cool_patch(fr, cam, t, lo, la, 60, a, i)
    if WT("But", 2) - 0.1 <= t < WT("So") + 0.3: eq_line(fr, cam, t, WT("But", 2) + 0.5)
    if WT("Some", 2) - 0.2 <= t < WT("So") + 0.2:
        shape(fr, cam, ISAB, CANDY["mint"], a=glow(t, WT("Isabela") - 0.1, WT("So") + 0.1, 0.3), wob=0.04 if WT("Isabela") <= t < WT("Isabela") + 0.8 else 0.0, wt=t)
    if WT("Cold") - 0.1 <= t < WT("Some", 2) - 0.1:      # cold currents bring dinner: from the south (Humboldt) and from the west (undercurrent)
        a1 = ease((t - WT("Cold")) / 0.8); al = int(255 * (1 - ease((t - WT("Some", 2) + 0.5) / 0.3)))
        for A, B in (((-89.5, -1.95), (-90.45, -1.05)), ((-94.2, -0.3), (-92.0, -0.35))):
            arrow(fr, scr(cam, *A), scr(cam, *B), (150, 225, 255), prog=a1, w=22, head=54)
    return fr

def labels(fr, t):
    cam = C.NOW["cam"]
    for i, (w, txt) in enumerate(SOUTH4):
        t0 = WT(w) - 0.05; t1 = WT(SOUTH4[i + 1][0]) - 0.32 if i < 3 else T_SAF
        if t0 <= t < t1 + 0.3: tag(fr, W / 2, 400, txt, "yellow", t - t0, size=66, out=t1 - t0)
    if WT("Greek") - 0.1 <= t < WT("bear?", 2) + 0.3:
        ds = t - WT("Greek") + 0.1; bigtext(fr, "ARKTOS", ds, 99, y=420, size=170, col="sky")
        if t >= WT("Greek") + 0.5: tag(fr, W / 2, 590, "= BEAR", "white", t - WT("Greek") - 0.5, size=60)
    if WT("Antarctic") - 0.1 <= t < WT("Now", 2) - 0.2:
        ds = t - WT("Antarctic") + 0.1
        tag(fr, W / 2, 300, "ARCTIC", "sky", ds, size=56)
        tag(fr, W / 2, 1180, "ANTARCTIC", "mint", ds - 0.25, size=56)
        if t >= WT("opposite") - 0.1:
            p = ease((t - WT("opposite") + 0.1) / 0.5)
            for sx in (-1, 1):
                arrow(fr, (W / 2 + sx * 330, 420), (W / 2 + sx * 330, 420 + 640 * p if sx > 0 else 1060 - 640 * p) if False else (W / 2 + sx * 330, 420), CANDY["white"], prog=0)
            arrow(fr, (W / 2 + 330, 450), (W / 2 + 330, 1060), CANDY["white"], prog=p, w=22, head=54)
            arrow(fr, (W / 2 - 330, 1060), (W / 2 - 330, 450), CANDY["white"], prog=p, w=22, head=54)
    if WT("equator!") - 0.1 <= t < WT("It's", 3) + 0.2 + 1.2 and t < WT("Cold") - 0.2:
        x, y = scr(cam, -86.0, 0.0); tag(fr, x + 60, y - 70, "EQUATOR", "yellow", t - WT("equator!") + 0.1, size=44)
    if WT("Galápagos") - 0.05 <= t < WT("Some", 2) - 0.3: tag(fr, W / 2, 330, "GALÁPAGOS", "mint", t - WT("Galápagos") + 0.05, size=58)
    if WT("Some", 2) + 0.9 <= t < WT("So") - 0.05:
        x, y = scr(cam, -90.4, 0.0); tag(fr, min(x, W - 200), y - 60, "EQUATOR", "yellow", t - WT("Some", 2) - 0.9, size=44)
    if WT("Isabela") - 0.3 <= t < WT("So") - 0.05:
        tag(fr, W / 2, 1150, "ISABELA ISLAND", "mint", t - WT("Isabela") + 0.3, size=52)


def characters(fr, t):
    cam = C.NOW["cam"]
    # hook: the bear on the sea ice up north, the penguin on Antarctica's coast down south
    bx, by = scr(cam, *BEAR0); px, py = scr(cam, *PENG0)
    put(fr, "bear_ice", [bx, by], 0, 0, 230, WT("polar") - 0.15, WT("Arctic.") - 0.2, rock=4.0)
    if WT("penguins") - 0.15 <= t < WT("Way") - 0.1: coast_pin(fr, px, py, t - WT("penguins") + 0.15)
    pp = put(fr, "peng_wave", [px, py - PUP], 0, 0, 200, WT("penguins") - 0.15, WT("Way") - 0.1, rock=6.0)
    if pp and WT("meet") <= t < WT("Look") + 0.15: bubble(fr, pp[0] + 30, pp[1], "?", t - WT("meet"), size=80, out=WT("Look") - 0.05 - WT("meet"))
    # the Arctic card: an ocean in the middle, land around it, then the floating sea ice
    cx, cy = W / 2, 720
    c = card(fr, t, True, cx, cy, WT("Arctic.") - 0.1, WT("slide") + 0.05, ice=ease((t - WT("sea") + 0.1) / 0.4),
             glow_sea=glow(t, WT("ocean"), WT("land")), glow_land=glow(t, WT("land"), WT("Polar", 3) - 0.1))
    if c:
        tag(fr, cx, cy + c[2] + 55, "ARCTIC", "sky", t - WT("Arctic."), size=56)
        put(fr, "bear_ice", [cx + 10, cy + 150], 0, 0, 260, WT("Polar", 3) - 0.1, WT("slide"), shadow=False)
        icon(fr, "seal", cx + 215, cy + 125, 125, WT("seals.") - 0.1, WT("slide"))
    # slide all the way south: a big arrow down the map
    if WT("slide") <= t < WT("Antarctica."):
        arrow(fr, (W / 2, 420), (W / 2, 1180), CANDY["white"], prog=ease((t - WT("slide") - 0.1) / 1.2) * (1 - ease((t - WT("Antarctica.") + 0.25) / 0.2)), w=30, head=70)
    # Antarctica: land in the middle, ocean around it; on "It's the other way around!" both cards side by side
    v = ease((t - WT("It's") + 0.1) / 0.5); ax, ay, asc = cx + (775 - cx) * v, cy + (690 - cy) * v, 1 - 0.4 * v
    c = card(fr, t, False, ax, ay, WT("Antarctica.") - 0.1, T_ANT1, scale=asc,
             glow_land=glow(t, WT("Land", 2), WT("ocean", 2) - 0.05), glow_sea=glow(t, WT("ocean", 2), WT("That's") + 0.2))
    if c:
        tag(fr, ax - 15 * v, ay + c[2] + 55, "ANTARCTICA", "mint", t - WT("Antarctica."), size=56 - 16 * v)
        gl, go = glow(t, WT("Land", 2), WT("ocean", 2) - 0.05), glow(t, WT("ocean", 2), WT("That's") + 0.2)
        n_ = card(fr, t, True, 260, 690, WT("It's") + 0.35, T_ANT1, scale=0.6, ice=1.0, dim=0.35 * max(gl, go))
        if n_:
            tag(fr, 260, 690 + n_[2] + 55, "ARCTIC", "sky", t - WT("It's") - 0.45, size=40)
            put(fr, "bear_ice", [260, 690 + 70], 0, 0, 130, WT("penguin") - 0.1, T_ANT1 - 0.05, shadow=False)
        put(fr, "peng_wave", [ax + 20, ay + c[2] * 0.62], 0, 0, 150, WT("penguin") - 0.1, T_ANT1 - 0.05, shadow=False, hop=6)
    # penguins on four southern coasts (small banded penguins; the Galápagos one comes later)
    for w, lo, la, nm, fl in ((("South", 2), -68.0, -50.0, "beach_wave", False), ("Australia", 137.0, -35.5, "beach_wave", True),
                              ("Zealand.", 174.0, -41.0, "beach_wave", False)):
        x, y = scr(cam, lo, la); named = named_now(t, w)
        put(fr, nm, [x, y], 0, 0, 105 * (1.25 if named else 1.0), WT(w) - 0.1, T_SAF, hop=14 if named else 0)
    # southern Africa's penguin stays on its beach while the camera zooms in (it grows with the map)
    x, y = scr(cam, 19.0, -34.2); s0 = C.Cam(*SHEM[:2], SHEM[2]).s
    put(fr, "beach_cool", [x, y], 0, 0, min(330.0, 105.0 * (cam.s / s0) ** 0.7) * (1.25 if named_now(t, "southern") else 1.0), WT("southern") - 0.1, CUT - 0.2,
        hop=14 if named_now(t, "southern") else 0)
    KID.sun(fr, 820, 380, 90, t, t - T_SAF - 1.0) if T_SAF + 1.0 <= t < CUT else None
    # the name Arctic
    put(fr, "bear_puzzled", [210, 1360], 0, 0, 290, CUT + 0.15, WT("Greek") - 0.1, leave="swap")
    put(fr, "bear_thumbs", [210, 1360], 0, 0, 290, WT("Greek") - 0.1, WT("Which") - 0.1, enter="swap", leave="swap")
    p = put(fr, "bear_puzzled", [210, 1360], 0, 0, 290, WT("Which") - 0.1, WT("The", 9) - 0.1, enter="swap", leave="swap")
    if p and t >= WT("Which"): bubble(fr, p[0] + 40, p[1], "?", t - WT("Which"), size=80)
    put(fr, "bear_shock", [210, 1360], 0, 0, 290, WT("The", 9) - 0.1, WT("Antarctic") - 0.2, enter="swap")
    sky_card(fr, t, W / 2 + 60, 600, WT("The", 9) - 0.15, WT("Antarctic") - 0.3)
    if WT("Antarctic") - 0.1 <= t < WT("Now", 2) + 0.1:   # opposite ends of the globe
        icon(fr, "globe", W / 2, 740, 620, WT("Antarctic") - 0.1, WT("Now", 2) - 0.2, bob=6)
    # the warm belt: the sun, a melting ice cream, a sweaty bear, a long swim
    if WT("warm") - 0.1 <= t < WT("But", 2) + 0.2:
        x, y = scr(cam, -125.0, 12.0); KID.sun(fr, x, y - 40, 66, t, t - WT("warm"))
        x, y = scr(cam, 68.0, -4.0); icon(fr, "icecream", x, y - 40, 190, WT("belt") - 0.1, WT("And", 3) - 0.2, wob=0.0, rock=6.0)
        p = put(fr, "bear_puzzled", list(scr(cam, -100.0, 50.0)), 0, 0, 250, WT("no") - 0.1, WT("And", 3) - 0.1)
        if p and WT("no") <= t < WT("And", 3) - 0.15: sweat(fr, t, p[0], p[1] + 50)
        if WT("ice", 2) - 0.1 <= t < WT("And", 3):              # a lonely slab of ice melts away
            x, y = scr(cam, -28.0, -8.0); k = 1 - ease((t - WT("ice", 2) - 0.1) / 0.45)
            if k > 0.05: im = C.spr("ice"); im = im.resize((int(200 * (0.6 + 0.4 * k)), max(2, int(200 * im.height / im.width * k))), Image.BICUBIC); C.paste(fr, im, x - im.width / 2, y - im.height)
        if WT("long") - 0.1 <= t < WT("But", 2) - 0.3:      # the long swim between cool patches
            u = ease((t - WT("long")) / (WT("food.") - WT("long") + 0.3)); d = ImageDraw.Draw(fr)
            for v in np.linspace(0, u, 24)[:-1]: x, y = swim(cam, v); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 252, 246, 230))
            u = 0.8 * u; x, y = swim(cam, u); x2, _ = swim(cam, min(1, u + 0.02))
            icon(fr, "gal_swim", x, y - 10, 120, WT("long") - 0.1, WT("But", 2) - 0.6, flip=x2 < x, bob=4)
        for i, (lo, la) in enumerate(GAL_COOL[:2]):
            x, y = scr(cam, lo, la); icon(fr, "fish", x, y, 100, WT("packed") - 0.1 + 0.15 * i, WT("But", 2) - 0.6)
    # the Galápagos penguin at the equator
    gx, gy = scr(cam, -91.0, -0.35)
    put(fr, "gal_rock", [gx, gy], 0, 0, 230, WT("waving") - 0.1, WT("north", 2) - 0.1, rock=6.0, leave="swap")
    if WT("dinner") - 0.1 <= t < WT("Some", 2) - 0.3:
        x, y = scr(cam, -92.6, -1.6); icon(fr, "fish", x, y, 130, WT("dinner") - 0.1, WT("Some", 2) - 0.3)
    x, y = scr(cam, -91.36, 0.08)                          # just north of the equator, on Isabela's northern tip
    put(fr, "gal_rock", [x, y], 0, 0, 215, WT("north", 2) - 0.1, WT("So") - 0.25, hop=6, enter="swap")
    # how did these two meet? We folded the map!
    if t >= WT("So") + 0.6 and t < FOLD0:
        bx, by = scr(cam, *BEAR0); px, py = scr(cam, *PENG0)
        put(fr, "bear_hi5", [bx, by], 0, 0, 230, WT("So") + 0.6, FOLD0, leave="swap")
        coast_pin(fr, px, py, t - WT("So") - 0.75)
        pp = put(fr, "peng_wave", [px, py - PUP], 0, 0, 200, WT("So") + 0.75, FOLD0, leave="swap")
        if pp and t >= WT("meet", 2): bubble(fr, pp[0] + 30, pp[1], "?", t - WT("meet", 2), size=80)

def finale(fr, t):
    """after the fold: the bear (north) and the penguin (south) meet at the crease and high-five"""
    cam = C.NOW["cam"]; u = fold_k(t); ya, yb = fold_rows(cam)
    bx, by = scr(cam, *BEAR0); px, py = scr(cam, *PENG0)
    by2, py2 = fold_y(by, u, ya, yb), fold_y(py - PUP, u, ya, yb)
    mx = W / 2; hit = FOLD1 + 0.05
    v = ease((t - FOLD0 - 0.2) / (hit - FOLD0 - 0.2))
    yc = (ya + yb) / 2 + 60
    by2 += (yc - by2) * v; py2 += (yc - py2) * v
    put(fr, "bear_hi5", [bx + (mx - 130 - bx) * v, by2], 0, 0, 230 + 40 * v, FOLD0, TOTAL + 1, enter="swap")
    put(fr, "peng_hi5", [px + (mx + 130 - px) * v, py2], 0, 0, 200 + 40 * v, FOLD0, TOTAL + 1, enter="swap")
    if t >= hit:
        sparkles(fr, mx, (by2 + py2) / 2 - 170, t - hit, n=12, r=240, seed=3)
        if t >= hit + 0.5: icon(fr, "map", mx, 330, 260, hit + 0.5, TOTAL + 1, rock=6.0)

def frame(t):
    fr = scene(t)
    KID.clouds(fr, C.NOW["cam"], t, CLOUDS if (t < WT("Way") or WT("Now", 2) <= t < WT("But", 2) or t >= WT("So")) else [])
    if t >= FOLD0:
        ya, yb = fold_rows(C.NOW["cam"]); fr = fold(fr, fold_k(t), ya, yb); finale(fr, t)
    else:
        labels(fr, t); characters(fr, t)
    out = C.finish(fr, t)
    wipe(out, (t - WIPE0) / WIPE_D)
    return out

def audio():
    s = KID.Sfx(TOTAL)
    s.add("pop2", WT("polar") - 0.15, 0.8); s.add("pop2", WT("penguins") - 0.15, 0.8); s.add("boing", WT("meet"), 0.4)
    s.add("whoosh", WT("Way") - 0.1, 0.5, d=1.2); s.add("pop2", WT("Arctic.") - 0.1, 0.9); s.add("twinkle", WT("ocean"), 0.7)
    s.add("pop2", WT("Polar", 3) - 0.15, 0.8); s.add("pop2", WT("seals.") - 0.1, 0.8)
    s.add("whoosh", WT("slide"), 0.35, d=WT("Antarctica.") - WT("slide")); s.add("pop2", WT("Antarctica.") - 0.1, 0.9)
    s.add("boing", WT("around!", 2), 0.5); s.add("pop2", WT("It's") + 0.35, 0.6); s.add("twinkle", WT("Land", 2), 0.7); s.add("pop2", WT("penguin") - 0.1, 0.8)
    s.add("whoosh", T_ANT1 - 0.1, 0.5, d=1.1)
    for w in (("South", 2), "southern", "Australia", "Zealand."): s.add("pop2", WT(w) - 0.1, 0.8)
    s.add("whoosh", T_SAF, 0.4, d=1.0); s.add("pop2", WT("never"), 0.7); s.add("boing", WT("snow!") + 0.2, 0.5)
    s.add("bubbles", WIPE0, 1.0, d=WIPE_D); s.add("pop2", CUT + 0.15, 0.8)
    s.add("twinkle", WT("Greek"), 0.8); s.add("pop2", WT("Which"), 0.7); s.add("twinkle", WT("The", 9) - 0.1, 1.0); s.add("twinkle", WT("stars"), 0.8)
    s.add("pop2", WT("Antarctic") - 0.1, 0.8); s.add("slideup", WT("opposite"), 0.5, d=0.5)
    s.add("whoosh", WT("Now", 2) - 0.25, 0.5, d=1.3); s.add("pop2", WT("belt") - 0.1, 0.7); s.add("slide", WT("ice", 2) + 0.2, 0.5, d=0.9)
    s.add("waves", WT("long"), 0.3, d=3.0); s.add("pop2", WT("packed") - 0.1, 0.7)
    s.add("whoosh", WT("But", 2) - 0.1, 0.5, d=1.5); s.add("pop2", WT("waving") - 0.1, 0.9); s.add("twinkle", WT("Galápagos"), 0.8)
    s.add("waves", WT("Cold"), 0.3, d=2.0); s.add("pop2", WT("dinner") - 0.1, 0.7)
    s.add("whoosh", WT("Some", 2) - 0.2, 0.4, d=1.3); s.add("pop2", WT("north", 2) - 0.1, 0.8)
    s.add("whoosh", WT("So") - 0.25, 0.5, d=1.1); s.add("boing", WT("meet", 2), 0.4)
    s.add("slide", FOLD0, 0.8, d=FOLD1 - FOLD0); s.add("ding", FOLD1 + 0.05, 0.6); s.add("twinkle", FOLD1 + 0.1, 1.0); s.add("pop2", FOLD1 + 0.55, 0.7)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    if sys.argv[1:2] == ["deneme"]:
        import subprocess
        N = int(END * C.FPS); cut = [round(N * i / 4) for i in range(5)]; parts = [os.path.join(S.out, f"_d{i}.mp4") for i in range(4)]
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "parca", str(cut[i]), str(cut[i + 1]), parts[i]]) for i in range(4)]
        if any(p.wait() for p in ps): raise SystemExit("a part failed")
        sp, mp = audio(); wav = C.mix_audio(S, sp, mp, os.path.join(S.out, "_ses.wav"))
        lst = os.path.join(S.out, "_l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(S.out, "ayi_penguen_deneme.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"afade=t=out:st={END - 0.4}:d=0.4", "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", out], check=True)
        for p in parts + [lst]: os.remove(p)
        print(out)
    else:
        C.main(S, frame, audio, "ayi_penguen")

"""N9 "Why Egypt Is a Line of Light". Python living look (the channel standard). Facts and sources: metin.txt.

Night lights are real: NASA Black Marble 2016 (VIIRS), cropped in veri/isik_20E45E_35N5N.png.
The Nile, its delta branches and the lakes come from Natural Earth (veri/nil.json).

python story.py              -> out/misir_isik.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math, json, functools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from shapely.geometry import LineString, Polygon, MultiPoint, shape
import lms.core as C
import lms.vecmap as V
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, poly_fill, path_line

C.setup_map(15.0, 50.0, 40.0, 0.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ data
NIL = json.load(open(os.path.join(HERE, "veri", "nil.json")))
CHAIN = [tuple(p) for p in NIL["chain_tana_cairo"]]            # Lake Tana -> Blue Nile -> Khartoum -> Nile -> Cairo
ENILE = [tuple(p) for p in NIL["egypt_nile"]]                  # Aswan -> Cairo
ROS = [tuple(p) for p in NIL["rosetta"]]; DAM = [tuple(p) for p in NIL["damietta"]]
def thin(P, k): return P[::k] + [P[-1]]
CHAIN_T, ENILE_T, ROS_T, DAM_T = thin(CHAIN, 3), thin(ENILE, 2), thin(ROS, 2), thin(DAM, 2)
NASSER = shape(NIL["Lake Nasser"]); TANA = shape(NIL["Lake Tana"])
G = C.V.countries(["Egypt", "Ethiopia", "Sudan"])
EGYPT = G["Egypt"]; ETHIOPIA = G["Ethiopia"]
DELTA = MultiPoint(ROS + DAM + [(31.24, 30.05)]).convex_hull.buffer(0.15).intersection(EGYPT)
STRIP = LineString(ENILE).buffer(0.16).union(DELTA).intersection(EGYPT)   # where the people live (the valley + the delta)
CAIRO = (31.24, 30.05); TANA_C = (37.3, 12.0); KHARTOUM = (32.53, 15.6)

# night lights (Black Marble crop: lon 20..45 E, lat 35..5 N, equirectangular)
LIT = np.asarray(Image.open(os.path.join(HERE, "veri", "isik_20E45E_35N5N.png")), np.float32) / 255.0
LIT = np.clip((LIT - 0.20) / 0.65, 0, 1) ** 1.25
LH, LW = LIT.shape

def lights(fr, cam, n, on=1.0, south=None):
    """night: darken the map and add the real lights. n 0..1 = how much night; on = how much of the lights;
    south = only lights north of this latitude are on (lights switching on from the south)"""
    if n <= 0.01: return fr
    co, _ = V._homog(cam); hs = 2
    LON, MY = V._grid(co, W // hs, H // hs, hs); LAT = np.degrees(2 * np.arctan(np.exp(np.radians(MY))) - np.pi / 2)
    px = (LON - 20.0) / 25.0 * LW; py = (35.0 - LAT) / 30.0 * LH
    v = ndimage.map_coordinates(LIT, [py, px], order=1, mode="constant", cval=0.0)
    if south is not None: v = v * np.clip((south - LAT) / 0.8 + 0.5, 0, 1)
    gain = min(1.0, (90.0 / (cam.s * C.MAP["K"])) ** 0.6)       # close-ups: the 3 km pixels must not blow out
    v = v * on * gain
    def up(a): return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((W, H), Image.BILINEAR))
    v = up(v); g = np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    a = np.asarray(fr.convert("RGB"), np.float32)
    night = a * np.array([0.20, 0.23, 0.40], np.float32) + np.array([6, 8, 22], np.float32)
    lit = night + (np.array([255, 206, 120], np.float32) * np.clip(v * 1.05, 0, 1)[..., None]) + np.array([255, 160, 70], np.float32) * (g * 0.8 * gain)[..., None]
    out = a * (1 - n) + np.clip(lit, 0, 255) * n
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

# ------------------------------------------------------------------ camera
K = C.K
EG = (30.6, 25.0, 15.0)                    # all of Egypt
VAL = (32.3, 27.4, 5.2)                    # the valley near Luxor
ETH = (34.0, 20.5, 25.0)                   # Ethiopia to the Mediterranean
DEL = (31.1, 31.2, 4.6)                   # the delta
def hop(w, n, a, b, d=0.9, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.97), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (EG[0], EG[1], EG[2] * 1.08), "lin"), K(2.0, EG, "ease"),
    *hop("Walk", 1, EG, VAL, 1.0, 0.4), *hop("flows", 1, VAL, ETH, 1.3, 0.3, "fly"),
    *hop("Where", 2, ETH, VAL, 1.2, 0.5, "fly"), *hop("At", 3, VAL, DEL, 1.1, 0.3),
    *hop("So", 3, DEL, EG, 1.1, 0.3), K(TOTAL + 5, (EG[0], EG[1], EG[2] * 1.05), "lin")]
C.LIVE["punches"] = [WT("line"), WT("Dark"), WT("Dark", 2), WT("Nile"), WT("Sahara"), WT("Ethiopia"), WT("on", 2), WT("flower", 2), WT("square"), WT("river", 4)]

# ------------------------------------------------------------------ helpers
def along(P, u):
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P[:-1], P[1:])]; d = max(0.0, min(1.0, u)) * sum(L)
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if d <= l: k = d / max(l, 1e-9); return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d -= l
    return P[-1]
def ring_at(fr, cam, p, ds, rx=120, ry=80):
    if ds < 0: return
    k = eback(ds / 0.35); x, y = scr(cam, *p); d = ImageDraw.Draw(fr)
    d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), outline=C.INK + (255,), width=16); d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), outline=(226, 60, 50, 255), width=9)
    C.reg("ring", (x - rx * 0.7, y - ry * 0.7, x + rx * 0.7, y + ry * 0.7), "ring")
WATER = (70, 150, 220)

def night_amount(t):
    """1 = night with lights, 0 = day map"""
    if t < WT("Why"): return 1.0
    if t < WT("towns", 2) - 0.2: return 1 - ease((t - WT("Why") + 0.1) / 1.0)
    if t < WT("So", 3) - 0.2: return ease((t - WT("towns", 2) + 0.2) / 1.2)
    if t < WT("people"): return 1 - ease((t - WT("So", 3) + 0.2) / 0.8)
    return ease((t - WT("people") + 0.2) / 0.8)

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    n = night_amount(t)
    # day overlays (under the night)
    if WT("Nile") - 0.3 <= t < WT("towns", 2) + 1.5 or WT("Where", 2) - 0.6 <= t < WT("So", 3) + 0.6:
        k = ease((t - WT("Nile") + 0.3) / 0.6)
        if t >= WT("Walk") - 0.4: fill(fr, cam, STRIP, (96, 170, 80), 0.75 * k)
    if WT("Ethiopia") - 0.3 <= t < WT("Where", 2) + 0.4:
        fill(fr, cam, ETHIOPIA, (120, 170, 110), 0.45 * ease((t - WT("Ethiopia") + 0.3) / 0.5))
        poly_fill(fr, cam, np.array(TANA.exterior.coords) if TANA.geom_type == "Polygon" else np.array(max(TANA.geoms, key=lambda g: g.area).exterior.coords), WATER, 0.9)
    if WT("big") - 0.4 <= t < WT("borders") + 1.5:                       # Egypt, a big square
        k = ease((t - WT("big") + 0.4) / 0.5) * (1 - 0.6 * ease((t - WT("Egyptians", 2) + 0.2) / 0.6))
        fill(fr, cam, EGYPT, (232, 176, 80), 0.55 * k)
    if WT("Egyptians", 2) - 0.2 <= t < WT("people") + 0.6:              # where the people actually live
        fill(fr, cam, STRIP, (40, 200, 70), 1.0 * ease((t - WT("Egyptians", 2) + 0.2) / 0.5))
    # the rivers (day)
    if WT("Nile") - 0.2 <= t:
        u = ease((t - WT("Nile") + 0.2) / 0.9)
        w = 7 if cam.s * C.MAP["K"] < 90 else 10
        path_line(fr, cam, ENILE_T, WATER, prog=u, w=w)
        path_line(fr, cam, ROS_T, WATER, prog=u, w=w - 2); path_line(fr, cam, DAM_T, WATER, prog=u, w=w - 2)
    if WT("travels") - 0.4 <= t < WT("Where", 2) + 0.4:
        u = ease((t - WT("travels") + 0.4) / 2.2); path_line(fr, cam, CHAIN_T, WATER, prog=u, w=8, glow=0.6)
    # night + real lights
    south = None
    if WT("towns", 2) - 0.2 <= t < WT("At", 3) - 0.2:                       # lights switch on from the south
        south = 23.5 + 8 * ease((t - WT("towns", 2)) / 1.6)
    fr = lights(fr, cam, n, on=1.0, south=south)
    if n > 0.3 and WT("splits") - 0.2 <= t < WT("So", 3):               # delta branches over the night
        u = ease((t - WT("splits") + 0.2) / 1.0)
        path_line(fr, cam, ROS_T, WATER, prog=u, w=7, glow=0.5); path_line(fr, cam, DAM_T, WATER, prog=u, w=7, glow=0.5)
    if WT("borders") - 0.2 <= t:                                         # the borders: a square
        k = ease((t - WT("borders") + 0.2) / 0.6); d = ImageDraw.Draw(fr)
        for P in C.rings(EGYPT, 1.0):
            Q = [scr(cam, lo, la) for lo, la in P]; d.line(Q + [Q[0]], fill=(255, 214, 72, int(255 * k)), width=8, joint="curve")
    return fr

def characters(fr, t):
    cam = C.NOW["cam"]
    # the hook: an astronaut takes the photo from space
    if t < WT("Almost") - 0.2:
        p = put(fr, "astro_camera" if t < WT("So") - 0.1 else "astro_point", [820, 1380], 0, 0, 300, -0.2, WT("Almost") - 0.3)
        if p and WT("flower") - 0.1 <= t < WT("So") - 0.2: bubble(fr, p[0] - 40, p[1], "A FLOWER!", t - WT("flower") + 0.1, size=40)
        q = put(fr, "girl_lantern" if t < WT("Dark") else "girl_shrug", [230, 1380], 0, 0, 290, WT("everyone") - 0.3, WT("Almost") - 0.3)
        if q and WT("Dark") <= t: bubble(fr, q[0], q[1], "DARK...", t - WT("Dark"), size=40)
        ring_at(fr, cam, (27.6, 26.0), t - WT("here", 1) + 0.1, 160, 110)
        if t >= WT("Dark"): x, y = scr(cam, 27.6, 26.0); red_x(fr, x, y, t - WT("Dark"), 50)
        ring_at(fr, cam, (33.2, 26.4), t - WT("here", 2) + 0.1, 90, 120)
        if t >= WT("Dark", 2): x, y = scr(cam, 34.2, 25.3); red_x(fr, x, y, t - WT("Dark", 2), 45)
    if WT("Almost") - 0.2 <= t < WT("Walk") - 0.4:
        put(fr, "farmer_thumbs", [240, 1380], 0, 0, 300, WT("Almost") - 0.2, WT("Walk") - 0.5)
        p = put(fr, "astro_shock", [820, 1380], 0, 0, 300, WT("ninety-five") - 0.2, WT("Why") - 0.45)
        q = put(fr, "girl_point", [820, 1380], 0, 0, 290, WT("Why") - 0.1, WT("Walk") - 0.5)
    # no rain, the Sahara a short walk away
    if WT("Walk") - 0.4 <= t < WT("flows") - 0.3:
        put(fr, "icon_sun", [830, 1250], 0, 0, 220, WT("no", 1) - 0.2, WT("flows") - 0.4, shadow=False)
        if WT("rain") - 0.1 <= t < WT("Walk"):
            put(fr, "icon_rain", [540, 1240], 0, 0, 180, WT("rain") - 0.2, WT("Walk") - 0.1, shadow=False); red_x(fr, 540, 1150, t - WT("rain"), 60)
        u = ease((t - WT("Walk")) / 2.8); x0, y0 = scr(cam, 32.62, 25.8)
        put(fr, "farmer_hot" if t > WT("Sahara") - 0.3 else "farmer_point", [x0 - 30 - 330 * u, min(1360, y0 + 300)], 0, 0, 260, WT("Walk") - 0.2, WT("flows") - 0.4, flip=True)
        if WT("Sahara") - 0.1 <= t: x, y = scr(cam, 31.0, 26.9); tag(fr, x, y - 130, "SAHARA", (200, 140, 60), t - WT("Sahara"), 46)
        if WT("doesn't", 2) - 0.1 <= t < WT("flows") - 0.3:
            put(fr, "icon_rain", [540, 1240], 0, 0, 180, WT("fall") - 0.2, WT("flows") - 0.4, shadow=False)
            if t >= WT("sky"): red_x(fr, 540, 1150, t - WT("sky"), 60)
    # far away: Ethiopia's rain
    if WT("flows") - 0.3 <= t < WT("Where", 2) - 0.4:
        if WT("rain", 2) - 0.2 <= t:
            x, y = scr(cam, 38.0, 12.2); put(fr, "icon_rain", [x, y - 20], 0, 0, 170, WT("rain", 2) - 0.2, WT("Where", 2) - 0.5, shadow=False)
        if WT("Ethiopia") - 0.1 <= t: x, y = scr(cam, 41.5, 8.0); tag(fr, x + 60, y - 60, "ETHIOPIA", (90, 140, 80), t - WT("Ethiopia"), 42)
        if WT("travels") - 0.4 <= t < WT("Where", 2) - 0.8:
            u = 0.42 + 0.58 * ease((t - WT("travels") + 0.4) / 2.2); x, y = scr(cam, *along(CHAIN_T, u)); C.sprite_at(fr, C.spr("icon_drop"), x, y + 40, 90, shadow=False, label="drop")
        x, y = scr(cam, *CAIRO); C.dot(fr, x, y, 12); tag(fr, x - 190, y + 20, "EGYPT", (200, 140, 60), t - WT("flows"), 42)
        put(fr, "girl_point", [210, 1390], 0, 0, 280, WT("Most") - 0.2, WT("Where", 2) - 0.5)
    # water -> farms -> towns -> lights
    if WT("Where", 2) - 0.4 <= t < WT("At", 3) - 0.2:
        for i, u in enumerate((0.42, 0.53, 0.64)):
            x, y = scr(cam, *along(ENILE_T, u))
            put(fr, "icon_wheat", [x - 120, y + 50], 0, 0, 120, WT("farms") - 0.2 + 0.15 * i, WT("At", 3) - 0.3, shadow=False)
            put(fr, "icon_house", [x + 130, y + 40], 0, 0, 100, WT("towns") - 0.2 + 0.15 * i, WT("At", 3) - 0.3, shadow=False)
        put(fr, "farmer_hoe", [860, 1400], 0, 0, 290, WT("farms") - 0.3, WT("lights") - 0.4)
        put(fr, "girl_lantern", [860, 1390], 0, 0, 280, WT("lights") - 0.3, WT("At", 3) - 0.3)
    # the delta: the flower, Cairo at the stem
    if WT("At", 3) - 0.2 <= t < WT("So", 3) - 0.2:
        if WT("delta") - 0.1 <= t: x, y = scr(cam, 31.0, 31.15); tag(fr, x, y - 40, "THE DELTA", (200, 140, 60), t - WT("delta"), 44)
        if WT("Cairo") - 0.1 <= t:
            x, y = scr(cam, *CAIRO); C.dot(fr, x, y, 14); tag(fr, x + 40, y + 90, "CAIRO", (214, 72, 56), t - WT("Cairo"), 44)
        put(fr, "astro_point", [830, 1400], 0, 0, 290, WT("splits") - 0.3, WT("So", 3) - 0.3, flip=True)
        p = put(fr, "girl_point", [220, 1400], 0, 0, 280, WT("flower", 2) - 0.3, WT("So", 3) - 0.3)
    # a big square, a thin strip
    if WT("So", 3) - 0.2 <= t:
        put(fr, "farmer_point", [230, 1390], 0, 0, 290, WT("map") - 0.2, WT("borders") - 0.3)
        put(fr, "girl_smug", [830, 1390], 0, 0, 280, WT("Egyptians", 2) - 0.2)
        put(fr, "astro_wave", [230, 1390], 0, 0, 290, WT("borders") - 0.2)
        if WT("map") - 0.1 <= t < WT("Egyptians", 2) - 0.2: x, y = scr(cam, 28.5, 25.5); tag(fr, x, y, "EGYPT", (200, 120, 40), t - WT("map"), 50)

def frame(t):
    fr = scene(t); characters(fr, t)
    if WT("Egypt") <= t < WT("line") - 0.1: sticker(fr, "EGYPT AT NIGHT", "b", t - WT("Egypt"), 1)
    if WT("line") - 0.1 <= t < WT("So") - 0.2: sticker(fr, "A LINE OF LIGHT", "y", t - WT("line") + 0.1, 1)
    if WT("Dark") <= t < WT("Almost") - 0.2: sticker(fr, "DARK", "note", t - WT("Dark"), 1)
    if WT("Dark", 2) <= t < WT("Almost") - 0.2: sticker(fr, "DARK AGAIN", "note", t - WT("Dark", 2), 2)
    if WT("ninety-five") - 0.2 <= t < WT("Why") - 0.1:
        v = int(95 * eout((t - WT("ninety-five") + 0.2) / 1.0)); bigtext(fr, f"{v} OF 100", t - WT("ninety-five") + 0.2, 99, y=360, size=140, col=C.YEL)
        if t >= WT("live") - 0.1: sticker(fr, "LIVE ON THE LINE", "y", t - WT("live") + 0.1, 2)
    if WT("Nile") - 0.1 <= t < WT("Egypt", 2) - 0.2: bigtext(fr, "THE NILE", t - WT("Nile") + 0.1, 99, y=360, size=150, col=(150, 210, 255))
    if WT("no", 1) - 0.1 <= t < WT("Walk") - 0.1: sticker(fr, "ALMOST NO RAIN", "r", t - WT("no", 1) + 0.1, 1)
    if WT("few") - 0.1 <= t < WT("So", 2) - 0.2: sticker(fr, "A FEW KM AWAY...", "note", t - WT("few") + 0.1, 1)
    if WT("Sahara") - 0.1 <= t < WT("So", 2) - 0.2: sticker(fr, "DESERT!", "r", t - WT("Sahara") + 0.1, 2)
    if WT("sky") - 0.1 <= t < WT("flows") - 0.2: sticker(fr, "NOT FROM THE SKY", "r", t - WT("sky") + 0.1, 1)
    if WT("far") - 0.1 <= t < WT("Most") - 0.1: sticker(fr, "FROM FAR AWAY", "b", t - WT("far") + 0.1, 1)
    if WT("rain", 2) - 0.1 <= t < WT("travels") - 0.2: sticker(fr, "RAIN IN THE MOUNTAINS", "b", t - WT("rain", 2) + 0.1, 1)
    if WT("thousands") - 0.1 <= t < WT("Where", 2) - 0.4: sticker(fr, "THOUSANDS OF KM", "y", t - WT("thousands") + 0.1, 1)
    for i, (w, txt, st) in enumerate((("water", "WATER", "b"), ("farms", "> FARMS", "g"), ("towns", "> TOWNS", "y"))):
        if WT(w, 2 if w == "water" else 1) - 0.1 <= t < (WT("lights") - 0.1 if w == "towns" else WT("At", 3) - 0.2): sticker(fr, txt, st, t - WT(w, 2 if w == "water" else 1) + 0.1, 1 + i)
    if WT("lights") - 0.1 <= t < WT("At", 3) - 0.2: sticker(fr, "> LIGHTS!", "y", t - WT("lights") + 0.1, 3)
    if WT("fan") - 0.1 <= t < WT("delta") - 0.1: sticker(fr, "A FAN OF CHANNELS", "b", t - WT("fan") + 0.1, 1)
    if WT("flower", 2) - 0.1 <= t < WT("So", 3) - 0.2: sticker(fr, "THE FLOWER", "y", t - WT("flower", 2) + 0.1, 1)
    if WT("stem") - 0.1 <= t < WT("So", 3) - 0.2: sticker(fr, "STEM + PETALS", "g", t - WT("stem") + 0.1, 2)
    if WT("square") - 0.1 <= t < WT("But") - 0.1: sticker(fr, "A BIG SQUARE", "y", t - WT("square") + 0.1, 1)
    if WT("strip") - 0.1 <= t < WT("borders") - 0.2: sticker(fr, "A THIN STRIP", "g", t - WT("strip") + 0.1, 1)
    if WT("percent") - 0.2 <= t < WT("borders") - 0.2: sticker(fr, "ONLY A FEW %", "r", t - WT("percent") + 0.2, 2)
    if WT("borders") - 0.1 <= t: sticker(fr, "BORDERS: A SQUARE", "y", t - WT("borders") + 0.1, 1)
    if WT("people") - 0.1 <= t: sticker(fr, "PEOPLE: A RIVER", "b", t - WT("people") + 0.1, 2)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("line"), WT("Dark"), WT("Dark", 2), WT("Nile"), WT("Sahara"), WT("sky"), WT("square"), WT("river", 4)): s.add("thud", at, 1.0)
    for at in (WT("Egypt"), WT("flower"), WT("ninety-five"), WT("live"), WT("no", 1), WT("few"), WT("far"), WT("Ethiopia"), WT("thousands"),
               WT("farms"), WT("towns"), WT("fan"), WT("delta"), WT("flower", 2), WT("Cairo"), WT("strip"), WT("percent"), WT("people")): s.add("pop", at, 0.9)
    for at in (WT("here", 1), WT("here", 2), WT("Why")): s.add("boing", at, 0.8)
    s.add("ding", WT("lights"), 0.8); s.add("ding", WT("on", 2), 0.6); s.add("wind", WT("Walk"), 0.4, d=3.5)
    s.add("waves", WT("travels") - 0.3, 0.35, d=3.0)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "misir_isik")

"""R3 "The Russian City in China" (Harbin). Python living look (the channel standard). Facts and sources: metin.txt.

Rivers: Natural Earth 1:10m (veri/nehirler.json, veri/KAYNAK.txt). Railways: hand-drawn through the main stations.

python story.py              -> out/harbin.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, red_x, fill, path_line

C.setup_map(55.0, 165.0, 72.0, 18.0, K=150.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ data
RIV = json.load(open(os.path.join(HERE, "veri", "nehirler.json")))
CO = C.V.countries(["Russia", "China"])
RUSSIA, CHINA = CO["Russia"], CO["China"]
HRB = (126.63, 45.75); VLA = (131.89, 43.12); CHITA = (113.5, 52.03)
TSR = [(60.6, 56.8), (73.4, 55.0), (82.9, 55.0), (92.9, 56.0), (104.3, 52.3), (107.6, 51.8), CHITA]
AMUR = [CHITA, (116.5, 52.9), (119.8, 53.7), (123.9, 54.0), (125.8, 53.45), (127.7, 52.0), (128.1, 51.4), (128.5, 50.9),
        (130.1, 49.4), (131.05, 49.0), (132.9, 48.8), (135.1, 48.5), (134.75, 47.5), (134.25, 46.8), (133.4, 45.5),
        (132.8, 44.6), (131.95, 43.8), VLA]
CER = [CHITA, (116.5, 50.4), (117.43, 49.6), (119.7, 49.2), (121.9, 48.2), (123.9, 47.35), (125.0, 46.6), HRB,
       (128.0, 45.3), (129.6, 44.58), (131.15, 44.4), (131.95, 43.8), VLA]
CERL = LineString(CER); TSRL = LineString(TSR)
RED = (214, 64, 52); GOLD = (255, 200, 60); RUS = (226, 120, 100); CHN = (240, 196, 92)
WATER = (70, 150, 220)

def on_cer(u):
    p = CERL.interpolate(max(0.0, min(1.0, u)), normalized=True); return (p.x, p.y)

# ------------------------------------------------------------------ camera
K = C.K
ASIA = (124.0, 47.0, 24.0)                 # China, the northeast in view
NE = (127.0, 46.5, 13.0)                    # Harbin in Manchuria
WIDE = (110.0, 54.5, 62.0)                  # Siberia to the Pacific
MAN = (123.0, 48.5, 30.0)                   # Manchuria: the long way and the shortcut
CITY = (126.63, 45.82, 4.2)                 # Harbin on the Songhua
def hop(w, n, a, b, d=0.9, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.97), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (ASIA[0], ASIA[1], ASIA[2] * 1.06), "lin"), K(1.4, ASIA, "ease"),
    *hop("This", 1, ASIA, NE, 1.1, 0.2, "fly"), *hop("Look", 1, NE, WIDE, 1.1, 0.1, "fly"),
    *hop("There", 1, WIDE, MAN, 1.0, 0.1), *hop("Where", 1, MAN, CITY, 1.4, 0.3, "fly"),
    *hop("Later", 2, CITY, NE, 1.1, 0.3), *hop("Today", 1, NE, CITY, 1.1, 0.3),
    *hop("All", 1, CITY, MAN, 1.3, 0.2, "fly"), K(TOTAL + 5, (MAN[0], MAN[1], MAN[2] * 1.04), "lin")]
C.LIVE["punches"] = [WT("domes"), WT("Harbin"), WT("north"), WT("shortcut"), WT("straight"), WT("ninetyeight"), WT("boomed"),
                     WT("stayed"), WT("shortcut", 2)]

# ------------------------------------------------------------------ helpers
INKA = C.INK + (255,)
def rail(fr, cam, P, col, prog=1.0, w=12):
    """railway: ink edge, colour, white sleepers"""
    if prog <= 0: return
    Q = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        n = max(2, int(math.hypot(c - a, d - b) * 10))
        for i in range(n): Q.append(scr(cam, a + (c - a) * i / n, b + (d - b) * i / n))
    Q.append(scr(cam, *P[-1])); Q = Q[:max(2, int(len(Q) * prog))]
    dr = ImageDraw.Draw(fr)
    dr.line(Q, fill=INKA, width=w + 10, joint="curve"); dr.line(Q, fill=col + (255,), width=w, joint="curve")
    for i in range(0, len(Q) - 1, 3):
        dr.line(Q[i:i + 2], fill=(255, 250, 236, 255), width=max(3, w // 3))

def rivers(fr, cam, names, col=WATER, w=6):
    for n in names:
        for P in RIV[n]: C.river(fr, cam, P, w=w, col=col)

def train_at(fr, cam, u, h=90, label="train"):
    x, y = scr(cam, *on_cer(u)); C.sprite_at(fr, C.spr("icon_train"), x, y + 18 + 3 * math.sin(u * 90), h, shadow=False, label=label)

def city(fr, cam, t, t0, t1=1e9):
    """Harbin's growing skyline around the dot: shop, church, lamps"""
    x, y = scr(cam, *HRB)
    put(fr, "icon_shop", [x + 160, y - 150], 0, 0, 170, max(t0, WT("buildings") - 0.2), t1, shadow=False)
    put(fr, "icon_shop", [x + 360, y - 200], 0, 0, 150, max(t0, WT("shops") - 0.2), t1, shadow=False)
    put(fr, "icon_cathedral", [x + 120, y + 370], 0, 0, 230, max(t0, WT("churches") - 0.2), t1, shadow=False)
    for i, (dx, dy) in enumerate(((-60, 330), (290, 380))):
        put(fr, "icon_lamp", [x + dx, y + dy], 0, 0, 120, max(t0, WT("avenues") - 0.2 + 0.1 * i), t1, shadow=False)

def cobbles(fr, k):
    """a strip of cobblestone street under the lamps"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, x1, y0, y1 = 360, 900, 1238, 1300
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(196, 182, 160, 255), outline=INKA, width=5)
    for r, y in enumerate(range(y0 + 8, y1 - 10, 18)):
        for x in range(x0 + 10 + (r % 2) * 14, x1 - 24, 28):
            d.rounded_rectangle((x, y, x + 24, y + 14), 5, fill=(150, 138, 122, 255))
    if k < 1: im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * k)))
    fr.alpha_composite(im); C.reg("street", (x0, y0, x1, y1), "street")

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    if t < WT("Look") - 0.1:                                               # northeast China
        fill(fr, cam, CHINA, CHN, 0.55 * ease((t - 0.3) / 0.6) * (1 - ease((t - WT("This") + 0.2) / 0.8) * 0.5))
    fo = 1 - ease((t - WT("Where") + 0.4) / 0.7)                            # fills fade during the fly-in
    if WT("Russia") - 0.2 <= t < WT("Where") + 0.3:                        # Russia, then the long way round
        fill(fr, cam, RUSSIA, RUS, 0.5 * ease((t - WT("Russia") + 0.2) / 0.6) * fo)
    if WT("China", 2) - 0.2 <= t < WT("Where") + 0.3:
        fill(fr, cam, CHINA, CHN, 0.45 * ease((t - WT("China", 2) + 0.2) / 0.6) * fo)
    if WT("Look") - 0.1 <= t < WT("Where") - 0.2 or WT("All") - 0.2 <= t:
        rivers(fr, cam, ["amur", "ussuri"], w=5)
        rivers(fr, cam, ["songhua"], w=4)
    if WT("Later", 2) - 0.3 <= t < WT("Today") - 0.2:
        if WT("China", 3) - 0.2 <= t: fill(fr, cam, CHINA, CHN, 0.4 * ease((t - WT("China", 3) + 0.2) / 0.6))
        rivers(fr, cam, ["amur", "ussuri"], w=5)
    if WT("Where") - 0.4 <= t < WT("All") - 0.2:                           # the Songhua at Harbin
        rivers(fr, cam, ["songhua"], col=WATER, w=10)
    # the railways
    if WT("TransSiberian") - 0.2 <= t < WT("Where") - 0.2:
        rail(fr, cam, TSR, (150, 110, 90), ease((t - WT("TransSiberian") + 0.2) / 1.4), w=10)
    if WT("Staying") - 0.2 <= t < WT("Where") - 0.2:
        rail(fr, cam, AMUR, (150, 110, 90), ease((t - WT("Staying") + 0.2) / 3.0), w=10)
        if t < WT("There"): path_line(fr, cam, C.smooth(AMUR, 2), GOLD, prog=ease((t - WT("Staying") + 0.2) / 3.0), w=8, glow=0.7)
    if WT("straight") - 0.3 <= t < WT("Where") - 0.2:
        rail(fr, cam, CER, RED, ease((t - WT("straight") + 0.3) / 1.4), w=14)
    if WT("Where") - 0.2 <= t < WT("All") - 0.2:                           # close-up: the line through Harbin
        col = RED if t < WT("China", 3) - 0.1 else (200, 150, 40)
        rail(fr, cam, CER, col, 1.0, w=18)
    if WT("All") - 0.2 <= t:
        k = ease((t - WT("All") + 0.2) / 0.8); fill(fr, cam, RUSSIA, RUS, 0.35 * k); fill(fr, cam, CHINA, CHN, 0.35 * k)
        rail(fr, cam, TSR, (150, 110, 90), 1.0, w=10)
        rail(fr, cam, AMUR, (150, 110, 90), 1.0, w=10); rail(fr, cam, CER, RED, 1.0, w=14)
    return fr

def characters(fr, t):
    cam = C.NOW["cam"]
    # hook: Russian streets in northeast China
    if t < WT("Look") - 0.1:
        x, y = scr(cam, *HRB)
        put(fr, "icon_shop", [x - 150, y + 10], 0, 0, 200, WT("streets") - 0.3, WT("Look") - 0.3, shadow=False)
        put(fr, "icon_cathedral", [x + 140, y + 20], 0, 0, 250, WT("green") - 0.2, WT("Look") - 0.3, shadow=False)
        C.dot(fr, x, y, 14)
        if t < WT("This") - 0.2:
            if WT("northeast") - 0.1 <= t: tag(fr, x - 40, y - 300, "NORTHEAST CHINA", (200, 120, 40), t - WT("northeast") + 0.1, 46)
            pass
        else:
            if WT("Harbin") - 0.1 <= t: tag(fr, x, y - 300, "HARBIN", RED, t - WT("Harbin") + 0.1, 52)
            if WT("railway") - 0.2 <= t:
                k = eout((t - WT("railway") + 0.2) / 0.9)
                C.sprite_at(fr, C.spr("icon_train"), x - 480 + 360 * k, y + 190, 150, shadow=False, label="train")
        p = put(fr, "kid_photo" if t < WT("Russianstyle") - 0.1 else "kid_wow", [230, 1355], 0, 0, 290, 0.0, WT("Look") - 0.2, flip=t >= WT("Russianstyle") - 0.1)
        if p and WT("domes") - 0.1 <= t < WT("This") - 0.2: bubble(fr, p[0] + 40, p[1], "IN CHINA?", t - WT("domes") + 0.1, size=42)
        q = put(fr, "eng_thumbs", [830, 1355], 0, 0, 290, WT("railway") - 0.3, WT("Look") - 0.2, flip=True)
    # the Trans-Siberian, the long way round the Amur
    if WT("Look") - 0.1 <= t < WT("There") - 0.1:
        x, y = scr(cam, *VLA); C.dot(fr, x, y, 12)
        if WT("Vladivostok") - 0.1 <= t: tag(fr, x - 90, y - 70, "VLADIVOSTOK", (60, 120, 200), t - WT("Vladivostok") + 0.1, 40)
        if WT("Russia") - 0.1 <= t < WT("Staying"):
            x, y = scr(cam, 90.0, 61.0); tag(fr, x, y, "RUSSIA", RED, t - WT("Russia") + 0.1, 50)
        if WT("looping") - 0.1 <= t:
            x, y = scr(cam, 121.0, 55.6); tag(fr, x, y, "AMUR RIVER", (40, 110, 190), t - WT("looping") + 0.1, 40)
        if WT("TransSiberian") - 0.2 <= t:
            k = ease((t - WT("TransSiberian") + 0.2) / 1.4)
            p = TSRL.interpolate(k, normalized=True); x, y = scr(cam, p.x, p.y)
            a = 1 - ease((t - WT("Staying") + 0.2) / 0.3)
            if a > 0.02: C.sprite_at(fr, C.spr("icon_train"), x, y + 16, 80, alpha=a, shadow=False, label="train")
        put(fr, "eng_blueprint", [230, 1355], 0, 0, 290, WT("Look") - 0.1, WT("looping") - 0.3)
        put(fr, "eng_confused", [230, 1355], 0, 0, 290, WT("looping") - 0.2, WT("There") - 0.2)
    # the shortcut across Manchuria
    if WT("There") - 0.1 <= t < WT("Where") - 0.2:
        x, y = scr(cam, *VLA); C.dot(fr, x, y, 12); tag(fr, x - 90, y - 70, "VLADIVOSTOK", (60, 120, 200), 1.0, 40)
        if t < WT("After") - 0.1:
            put(fr, "icon_arrow", [scr(cam, 121.0, 47.0)[0], scr(cam, 121.0, 47.0)[1]], 0, 0, 170, WT("shortcut") - 0.3, WT("After") - 0.2, shadow=False)
        if WT("agreement") - 0.2 <= t < WT("straight") - 0.2:
            put(fr, "icon_deal", [540, 640], 0, 0, 150, WT("agreement") - 0.2, WT("straight") - 0.3, shadow=False)
        if WT("Manchuria") - 0.1 <= t:
            x, y = scr(cam, 123.5, 49.6); tag(fr, x, y, "MANCHURIA", (200, 120, 40), t - WT("Manchuria") + 0.1, 44)
        if WT("straight") - 0.2 <= t:
            hx, hy = scr(cam, *HRB); C.dot(fr, hx, hy, 13)
            u = ease((t - WT("straight") + 0.2) / 2.4); train_at(fr, cam, u * 0.86, 80)
        put(fr, "eng_point", [230, 1355], 0, 0, 290, WT("There") - 0.1, WT("called") - 0.3)
        put(fr, "eng_thumbs", [230, 1355], 0, 0, 290, WT("called") - 0.2, WT("Where") - 0.3)
    # the river crossing, 1898
    if WT("Where") - 0.2 <= t < WT("town") - 0.2:
        x, y = scr(cam, 126.60, 45.80)
        if WT("crossed") - 0.2 <= t: put(fr, "icon_bridge", [x, y + 10], 0, 0, 120, WT("crossed") - 0.2, shadow=False)
        if WT("Songhua") - 0.1 <= t:
            a, b = scr(cam, 127.6, 46.0); tag(fr, a, b - 40, "SONGHUA RIVER", (40, 110, 190), t - WT("Songhua") + 0.1, 40)
        hx, hy = scr(cam, *HRB)
        if WT("villages") - 0.3 <= t < WT("built", 2) - 0.2:
            put(fr, "icon_hut", [hx - 220, hy + 150], 0, 0, 140, WT("villages") - 0.3, WT("engineers") - 0.5, shadow=False)
            put(fr, "icon_hut", [hx - 60, hy + 200], 0, 0, 120, WT("villages") - 0.1, WT("engineers") - 0.5, shadow=False)
        if WT("hub") - 0.2 <= t:
            C.dot(fr, hx, hy, 16)
            if WT("Harbin", 2) - 0.1 <= t: tag(fr, hx - 120, hy + 45, "HARBIN", RED, t - WT("Harbin", 2) + 0.1, 44)
        put(fr, "eng_survey", [230, 1355], 0, 0, 290, WT("engineers") - 0.3, WT("town") - 0.3)
        put(fr, "eng_point", [230, 1355], 0, 0, 290, WT("Where") - 0.1, WT("engineers") - 0.6)
    # the boom
    if WT("town") - 0.2 <= t < WT("Later", 2) - 0.2:
        x, y = scr(cam, 126.60, 45.80); put(fr, "icon_bridge", [x, y + 10], 0, 0, 120, WT("town") - 0.7, WT("Later", 2) - 0.3, shadow=False)
        hx, hy = scr(cam, *HRB); C.dot(fr, hx, hy, 16); tag(fr, hx - 120, hy + 45, "HARBIN", RED, 1.0, 44)
        city(fr, cam, t, WT("town") - 0.2, WT("Later", 2) - 0.3)
        if WT("boomed") - 0.3 <= t < WT("Russian", 2) + 0.6:
            k = ease((t - WT("boomed") + 0.3) / 2.4); train_at(fr, cam, 0.60 + 0.35 * k, 110)
        put(fr, "eng_thumbs", [230, 1355], 0, 0, 290, WT("town") - 0.2, WT("refugees") - 0.3)
        put(fr, "trav_walk", [230, 1355], 0, 0, 290, WT("refugees") - 0.2, WT("Later", 2) - 0.3)
    # control changes, people leave, the buildings stay
    if WT("Later", 2) - 0.2 <= t < WT("Today") - 0.2:
        x, y = scr(cam, *VLA); C.dot(fr, x, y, 12)
        hx, hy = scr(cam, *HRB); C.dot(fr, hx, hy, 14); tag(fr, hx, hy + 90, "HARBIN", RED, 1.0, 44)
        put(fr, "eng_shock", [230, 1355], 0, 0, 290, WT("Later", 2) - 0.2, WT("Most") - 0.3)
        put(fr, "trav_bye", [230, 1355], 0, 0, 290, WT("Most") - 0.2, WT("Today") - 0.3)
        if WT("stayed") - 0.3 <= t:
            put(fr, "icon_cathedral", [hx + 40, hy - 40], 0, 0, 200, WT("stayed") - 0.3, WT("Today") - 0.3, shadow=False)
    # Harbin today
    if WT("Today") - 0.2 <= t < WT("All") - 0.2:
        hx, hy = scr(cam, *HRB)
        if t < WT("cobblestone") - 0.3:
            C.dot(fr, hx, hy, 14); tag(fr, hx - 120, hy + 45, "HARBIN", RED, t - WT("Today") + 0.2, 44)
        if WT("cobblestone") - 0.3 <= t < WT("Nearby") + 0.25:
            k = ease((t - WT("cobblestone") + 0.3) / 0.5) * (1 - ease((t - WT("Nearby") + 0.05) / 0.3))
            if k > 0.02: cobbles(fr, k)
            for i in range(3):
                put(fr, "icon_lamp", [430 + 170 * i, 1262], 0, 0, 150, WT("cobblestone") - 0.2 + 0.12 * i, WT("Nearby") - 0.05, shadow=False)
        if WT("Saint") - 0.3 <= t:
            put(fr, "icon_cathedral", [hx, hy + 120], 0, 0, 420, WT("Saint") - 0.3, WT("All") - 0.3, shadow=False)
        put(fr, "kid_point", [230, 1355], 0, 0, 290, WT("Today") - 0.2, WT("Saint") - 0.3, flip=True)
        put(fr, "kid_photo", [230, 1355], 0, 0, 290, WT("Saint") - 0.2, WT("museum") - 0.3)
        put(fr, "kid_wow", [230, 1355], 0, 0, 290, WT("museum") - 0.2, WT("All") - 0.3, flip=True)
    # one shortcut, one skyline
    if WT("All") - 0.2 <= t:
        x, y = scr(cam, *VLA); C.dot(fr, x, y, 12)
        if WT("train") - 0.3 <= t: tag(fr, x, y + 60, "VLADIVOSTOK", (60, 120, 200), t - WT("train") + 0.3, 40)
        u = ease((t - WT("train") + 0.3) / 2.2) if t >= WT("train") - 0.3 else 0.0
        train_at(fr, cam, 0.02 + 0.36 * u, 80)
        hx, hy = scr(cam, *HRB); C.dot(fr, hx, hy, 16)
        if WT("skyline") - 0.3 <= t:
            put(fr, "icon_cathedral", [hx + 10, hy - 30], 0, 0, 170, WT("skyline") - 0.3, shadow=False)
        tag(fr, hx - 150, hy + 55, "HARBIN", RED, t - WT("All") + 0.2, 46)
        put(fr, "eng_thumbs", [230, 1355], 0, 0, 290, WT("All") - 0.1)

def frame(t):
    fr = scene(t); characters(fr, t)
    if WT("Russianstyle") - 0.1 <= t < WT("green") - 0.1: sticker(fr, "RUSSIAN STREETS", "y", t - WT("Russianstyle") + 0.1, 1)
    if WT("green") - 0.1 <= t < WT("This") - 0.2: sticker(fr, "ONION DOMES?!", "r", t - WT("green") + 0.1, 1)
    if WT("railway") - 0.2 <= t < WT("Look") - 0.1: sticker(fr, "A RAILWAY BUILT IT", "y", t - WT("railway") + 0.2, 1)
    if WT("nineties") - 0.1 <= t < WT("Staying") - 0.1: bigtext(fr, "1890s", t - WT("nineties") + 0.1, 99, y=420, size=140, col=C.YEL)
    if WT("TransSiberian") - 0.1 <= t < WT("Staying") - 0.1: sticker(fr, "TRANS-SIBERIAN", "b", t - WT("TransSiberian") + 0.1, 2)
    if WT("looping") - 0.2 <= t < WT("There") - 0.1: sticker(fr, "THE LONG WAY ROUND", "y", t - WT("looping") + 0.2, 1)
    if WT("shortcut") - 0.1 <= t < WT("After") - 0.1: sticker(fr, "A SHORTCUT!", "g", t - WT("shortcut") + 0.1, 1)
    if WT("agreement") - 0.1 <= t < WT("straight") - 0.2: sticker(fr, "DEAL WITH CHINA", "y", t - WT("agreement") + 0.1, 1)
    if WT("straight") - 0.2 <= t < WT("Chinese") - 0.1: sticker(fr, "STRAIGHT ACROSS", "r", t - WT("straight") + 0.2, 1)
    if WT("Chinese") - 0.1 <= t < WT("Where") - 0.2: sticker(fr, "CHINESE EASTERN RAILWAY", "y", t - WT("Chinese") + 0.1, 1)
    if WT("quiet") - 0.1 <= t < WT("In", 2) - 0.1: sticker(fr, "QUIET VILLAGES", "g", t - WT("quiet") + 0.1, 1)
    if WT("ninetyeight") - 0.1 <= t < WT("town") - 0.2: bigtext(fr, "1898", t - WT("ninetyeight") + 0.1, 99, y=620, size=170, col=C.YEL)
    if WT("hub") - 0.1 <= t < WT("town") - 0.2: sticker(fr, "RAILWAY HUB", "r", t - WT("hub") + 0.1, 1)
    if WT("boomed") - 0.1 <= t < WT("Russian", 2) - 0.1: sticker(fr, "BOOM!", "r", t - WT("boomed") + 0.1, 1)
    if WT("dozens") - 0.1 <= t < WT("Europeanstyle") - 0.1: sticker(fr, "DOZENS OF NATIONALITIES", "b", t - WT("dozens") + 0.1, 1)
    if WT("Europeanstyle") - 0.1 <= t < WT("Later", 2) - 0.2: sticker(fr, "EUROPEAN STREETS", "y", t - WT("Europeanstyle") + 0.1, 1)
    if WT("wars") - 0.1 <= t < WT("By") - 0.1: sticker(fr, "CONTROL CHANGED", "y", t - WT("wars") + 0.1, 1)
    if WT("fifties") - 0.1 <= t < WT("Most") - 0.1: bigtext(fr, "1950s", t - WT("fifties") + 0.1, 99, y=420, size=150, col=C.YEL)
    if WT("China", 3) - 0.1 <= t < WT("Most") - 0.1: sticker(fr, "RAILWAY TO CHINA", "g", t - WT("China", 3) + 0.1, 3)
    if WT("Most") - 0.1 <= t < WT("yet") - 0.1: sticker(fr, "PEOPLE LEFT...", "b", t - WT("Most") + 0.1, 1)
    if WT("yet") - 0.1 <= t < WT("Today") - 0.2: sticker(fr, "...THE BUILDINGS STAYED", "y", t - WT("yet") + 0.1, 1)
    if WT("cobblestone") - 0.1 <= t < WT("Nearby") - 0.1: sticker(fr, "COBBLESTONE STREET", "y", t - WT("cobblestone") + 0.1, 1)
    if WT("Saint") - 0.1 <= t < WT("now") - 0.1: sticker(fr, "SAINT SOPHIA", "r", t - WT("Saint") + 0.1, 1)
    if WT("museum") - 0.2 <= t < WT("All") - 0.2: sticker(fr, "NOW A MUSEUM", "g", t - WT("museum") + 0.2, 1)
    if WT("shortcut", 2) - 0.1 <= t < WT("Russianstyle", 2) - 0.1: sticker(fr, "ONE SHORTCUT...", "y", t - WT("shortcut", 2) + 0.1, 1)
    if WT("Russianstyle", 2) - 0.1 <= t: sticker(fr, "...A RUSSIAN-STYLE SKYLINE", "r", t - WT("Russianstyle", 2) + 0.1, 1)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("domes"), WT("north"), WT("straight"), WT("ninetyeight"), WT("boomed"), WT("stayed"), WT("skyline")): s.add("thud", at, 1.0)
    for at in (WT("northeast"), WT("Harbin"), WT("Vladivostok"), WT("Amur"), WT("shortcut"), WT("agreement"), WT("Manchuria"), WT("Chinese"),
               WT("Songhua"), WT("villages"), WT("Harbin", 2), WT("buildings"), WT("shops"), WT("churches"), WT("changed"), WT("left"),
               WT("cobblestone"), WT("Saint"), WT("museum"), WT("shortcut", 2)): s.add("pop", at, 0.9)
    s.add("boing", WT("looping"), 0.8); s.add("thud", WT("wars"), 0.6)
    s.add("ding", WT("Today"), 0.8)
    s.add("scratch", WT("TransSiberian") - 0.2, 0.5, d=1.6); s.add("scratch", WT("straight") - 0.3, 0.6, d=1.6)
    s.add("wind", WT("Later", 2) - 0.3, 0.3, d=5.0)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "harbin")

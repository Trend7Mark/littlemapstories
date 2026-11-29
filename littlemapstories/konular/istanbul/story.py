"""Istanbul 1453: "They Sailed Ships Over a Hill". House map style (one continuous map, big-head characters).

The city close-ups use the real OSM coastline (veri/istanbul_land.geojson, (c) OpenStreetMap contributors, ODbL),
because Natural Earth 1:10m has no Golden Horn.

python story.py              -> out/istanbul.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape, Polygon, Point, box
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, path_line

# ------------------------------------------------------------------ map + words
LAND = shape(json.load(open(os.path.join(HERE, "veri", "istanbul_land.geojson"))))
C.setup_map(20.0, 42.0, 46.0, 34.0, K=400.0, patches=[(28.80, 29.15, 40.94, 41.17, LAND, "Turkey")])
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ places (lon, lat), checked against the coastline
WALLS = [(28.9405, 41.0418), (28.9355, 41.0310), (28.9255, 41.0200), (28.9230, 41.0060), (28.9215, 40.9935)]   # Theodosian land walls
_east = Polygon([(28.9405, 41.07), (28.9405, 41.0418)] + WALLS[1:] + [(28.9215, 40.95), (29.0, 40.95), (29.0, 41.07)])
_parts = LAND.intersection(_east); _parts = list(getattr(_parts, "geoms", [_parts]))
CITY = next(p for p in _parts if p.contains(Point(28.980, 41.008)))              # Constantinople inside the walls
GALATA = LAND.intersection(Point(28.9745, 41.0245).buffer(0.0065))                    # the Genoese town across the Horn
OTTO = LAND.difference(CITY.buffer(0.0003))       # Ottoman land around the city (1453)
CITY_C, GALATA_C, HAGIA = (28.958, 41.013), (28.9741, 41.0256), (28.980, 41.008)
CHAIN = [(28.9776, 41.0164), (28.9764, 41.0224)]                                    # Sarayburnu side -> Galata
ROUTE = [(29.003, 41.034), (28.992, 41.0345), (28.983, 41.0385), (28.973, 41.0375), (28.963, 41.0315)]   # Bosphorus -> over the hill -> Golden Horn
HILL = (28.979, 41.038); CAMP = (28.905, 41.022); WAIT = (29.010, 41.040)
GH_PARK = [(28.958, 41.034), (28.952, 41.0365), (28.965, 41.029), (28.946, 41.040), (28.955, 41.0355)]
BYZ, OTC = (150, 90, 170), (210, 80, 60)
STONE = (120, 100, 86)

def along(P, u):
    """point and heading (radians) at fraction u along a lon/lat polyline"""
    P = np.array(P, float); seg = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)]); s = min(max(u, 0), 1) * L[-1]
    i = min(len(seg) - 1, int(np.searchsorted(L, s, side="right") - 1)); v = (s - L[i]) / max(seg[i], 1e-9)
    p = P[i] + (P[i + 1] - P[i]) * v; d = P[i + 1] - P[i]; return tuple(p), math.atan2(d[1], d[0])

def ship(fr, x, y, h, left=False, rot=0.0, alpha=1.0):
    im = C.spr("icon_galley")
    if left: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    w = h * im.width / im.height; im = im.resize((max(2, int(w)), max(2, int(h))), Image.BICUBIC)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: im = C.fade(im, alpha)
    C.paste(fr, im, x - im.width / 2, y - im.height * 0.8)

def chain(fr, cam, glow=0.0):
    (a, b), (c, d) = CHAIN; n = 16; pts = [scr(cam, a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n + 1)]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(pts, fill=(255, 214, 90, int(230 * glow)), width=46); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    dr = ImageDraw.Draw(fr); r = max(5, int(cam.s * C.MAP["K"] * 0.00022))
    for i in range(0, n + 1, 3):                                      # wooden floats (logs)
        x, y = pts[i]; dr.rounded_rectangle((x - r * 2.4, y - r * 0.9, x + r * 2.4, y + r * 0.9), r, fill=(150, 100, 60, 255), outline=C.INK + (255,), width=3)
    for i in range(n):                                                # chain links
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dr.ellipse((mx - r, my - r * 0.7, mx + r, my + r * 0.7), outline=(60, 60, 70, 255), width=max(3, r // 2))

def plank_road(fr, cam, prog, grease=0.0):
    pts = []
    for i in range(160):
        p, a = along(ROUTE[1:], i / 159); pts.append(scr(cam, *p))
    pts = pts[:max(2, int(len(pts) * prog))]
    dr = ImageDraw.Draw(fr); w = max(14, int(cam.s * C.MAP["K"] * 0.00055))
    dr.line(pts, fill=C.INK + (255,), width=w + 8, joint="curve"); dr.line(pts, fill=(176, 120, 70, 255), width=w, joint="curve")
    for i in range(0, len(pts) - 1, 4):                               # cross planks
        (x0, y0), (x1, y1) = pts[i], pts[min(i + 1, len(pts) - 1)]; a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
        dx, dy = math.cos(a) * w * 0.75, math.sin(a) * w * 0.75; dr.line((x0 - dx, y0 - dy, x0 + dx, y0 + dy), fill=(110, 70, 40, 255), width=4)
    if grease > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(pts, fill=(255, 220, 90, int(150 * grease)), width=w, joint="curve"); fr.alpha_composite(g)

def night(fr, k):
    if k <= 0: return
    ov = Image.new("RGBA", (W, H), (18, 26, 70, int(150 * k))); fr.alpha_composite(ov)

# ------------------------------------------------------------------ timing helpers
T_NIGHT0, T_NIGHT1 = WT("single") - 0.6, WT("morning,") - 0.2
SHIPS_GO = WT("leave"); SHIPS_END = WT("Splash.", 3) + 0.3
N_SHIPS = 5
def ship_u(j, t):
    """progress of the j-th ship along the road"""
    t0 = SHIPS_GO + j * (SHIPS_END - SHIPS_GO - 2.2) / (N_SHIPS - 1)
    return (t - t0) / 2.2

# ------------------------------------------------------------------ camera (lon, lat, span in degrees)
K = C.K
MOUTH = (28.979, 41.021, 0.060); WIDE = (29.0, 40.95, 2.6); CITYV = (28.955, 41.017, 0.115); WESTV = (28.925, 41.020, 0.115)
HORN = (28.968, 41.029, 0.085); ROUTEV = (28.980, 41.035, 0.062); ALL = (28.965, 41.024, 0.10)
C.KEYS[:] = [K(0.0, MOUTH, "lin"), K(WT("over") - 0.2, (28.979, 41.023, 0.064), "lin"), K(WT("hill.") + 0.2, (28.978, 41.030, 0.075), "ease"),
    K(WT("1453.") - 0.1, (28.978, 41.030, 0.08), "lin"), K(WT("1453.") + 0.8, WIDE, "ease"), K(WT("Capital") - 0.3, (29.0, 40.97, 2.3), "lin"),
    K(WT("Capital") + 0.7, CITYV, "ease"), K(WT("confident.") + 0.3, (28.955, 41.017, 0.105), "lin"),
    K(WT("young") + 0.4, WESTV, "ease"), K(WT("city.") + 0.3, (28.925, 41.020, 0.105), "lin"),
    K(WT("Problem") + 0.4, CITYV, "ease"), K(WT("called") - 0.3, (28.955, 41.017, 0.11), "lin"),
    K(WT("called") + 0.5, HORN, "ease"), K(WT("across") + 0.2, (28.972, 41.025, 0.07), "ease"), K(WT("Ottoman", 2) - 0.2, (28.972, 41.025, 0.068), "lin"),
    K(WT("Ottoman", 2) + 0.5, (28.990, 41.027, 0.075), "ease"), K(WT("relax.") + 0.2, (28.985, 41.025, 0.072), "lin"),
    K(WT("map.") + 0.1, ROUTEV, "ease"), K(WT("His") - 0.2, (28.980, 41.035, 0.058), "lin"), K(WT("single"), ROUTEV, "ease"),
    K(WT("Splash.", 3) + 0.4, (28.976, 41.034, 0.060), "lin"), K(WT("morning,") + 0.4, HORN, "ease"), K(WT("anymore.") + 0.2, (28.968, 41.028, 0.08), "lin"),
    K(WT("Five") + 0.5, CITYV, "ease"), K(WT("time...") + 0.2, (28.958, 41.016, 0.10), "lin"),
    K(WT("thousand", 2) + 0.2, ALL, "ease"), K(TOTAL + 5, (28.968, 41.026, 0.092), "lin")]

# ------------------------------------------------------------------ scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    fell = WT("fell.")
    # owners: Byzantine city (purple) from 'Constantinople', Ottoman land from the sultan; the city turns Ottoman when it falls
    if t >= WT("Constantinople.") - 0.1:
        a = 0.5 * ease((t - WT("Constantinople.") + 0.1) / 0.5); k = ease((t - fell) / 0.8)
        fill(fr, cam, CITY, tuple(int(BYZ[i] * (1 - k) + OTC[i] * k) for i in range(3)), a)
    if t >= WT("Mehmed.") - 0.2: fill(fr, cam, OTTO, OTC, 0.28 * ease((t - WT("Mehmed.") + 0.2) / 0.6))
    # walls
    if t >= WT("Huge") - 0.1:
        g = 0.8 if WT("Problem") <= t < WT("Problem", 2) else 0.0
        path_line(fr, cam, WALLS, STONE, prog=ease((t - WT("Huge") + 0.1) / 0.8), w=max(10, int(cam.s * C.MAP["K"] * 0.0004)), glow=g)
    nk = ease((t - T_NIGHT0) / 0.8) * (1 - ease((t - T_NIGHT1) / 1.2))
    night(fr, nk)
    # the road of planks
    if t >= WT("build") - 0.1: plank_road(fr, cam, ease((t - WT("build") + 0.1) / 2.4), grease=ease((t - WT("grease")) / 0.6) if t >= WT("grease") else 0.0)
    # the chain (always there, glows when it matters)
    g = 0.9 if (WT("giant") - 0.1 <= t < WT("Easy.")) or (WT("giant", 2) <= t < WT("Ottoman", 2)) or (WT("chain", 6) <= t < WT("Five")) else 0.0
    chain(fr, cam, g)
    # labels
    if WT("Constantinople.") - 0.1 <= t < WT("Istanbul."):
        x, y = scr(cam, *CITY_C); tag(fr, x, y + 70, "CONSTANTINOPLE", BYZ, t - WT("Constantinople."), 44)
    if t >= WT("Istanbul.") - 0.1:
        x, y = scr(cam, *CITY_C); tag(fr, x, y + 70, "ISTANBUL", OTC, t - WT("Istanbul."), 54)
    if WT("Golden") - 0.1 <= t < WT("Mehmed", 2) - 0.2 or WT("Behind", 2) <= t < WT("Five"):
        x, y = scr(cam, 28.944, 41.0425); tag(fr, x, y - 50, "GOLDEN HORN", (70, 120, 170), t - WT("Golden"), 40)
    if WT("Galata.") - 0.1 <= t < WT("Five"):
        x, y = scr(cam, *GALATA_C); tag(fr, x + 40, y - 40, "GALATA", (120, 110, 100), t - WT("Galata."), 36)
    if WT("Bosphorus.") - 0.1 <= t < WT("Five") or WT("here.") <= t < WT("there.") + 0.3:
        x, y = scr(cam, 29.004, 41.030); tag(fr, x, y, "BOSPHORUS", (70, 120, 170), t - min(WT("here."), WT("Bosphorus.")), 38)
    # hook: one ship bumps the chain, then one hops over the hill
    if t < WT("1453.") - 0.2:
        cx_, cy_ = scr(cam, *CHAIN[0]); cx2, cy2 = scr(cam, *CHAIN[1]); mx, my = (cx_ + cx2) / 2, (cy_ + cy2) / 2
        if t < WT("over"):
            u = ease(t / max(0.1, WT("chain?") - 0.1)); bx = mx + 380 - 300 * u + (14 * math.sin(t * 30) if WT("chain?") <= t < WT("chain?") + 0.4 else 0)
            ship(fr, bx, my + 10, 170, left=True)
            if t >= WT("chain?"): bubble(fr, mx + 140, my - 190, "BONK!", t - WT("chain?"), burst=True)
            if t >= WT("don't."): red_x(fr, bx, my - 50, t - WT("don't."), 80)
        else:
            u = ease((t - WT("over")) / max(0.6, WT("hill.", 1, end=True) - WT("over") + 0.3))
            (lo, la), a = along(ROUTE, u); x, y = scr(cam, lo, la); y -= math.sin(math.pi * u) * 260
            ship(fr, x, y, 160, left=True, rot=-25 * math.cos(math.pi * u))
    # the Byzantine guard
    if WT("Very") - 0.1 <= t < WT("Ottoman") - 0.2:
        p = put(fr, "guard_proud", (28.966, 41.012), 0, 0, 290, WT("Very") - 0.1, WT("Ottoman") - 0.3)
        if p: bubble(fr, p[0] + 60, p[1] - 40, "TOTALLY SAFE.", t - WT("confident."), size=40)
    # the sultan at his camp
    if WT("young") - 0.2 <= t < WT("Problem") + 0.3:
        put(fr, "icon_tent", CAMP, -120, -40, 150, WT("young") - 0.2, WT("Problem"), shadow=False)
        p = put(fr, "sultan_point", CAMP, 60, 30, 320, WT("young"), WT("Problem"))
        if p and t >= WT("wants"): bubble(fr, p[0] + 30, p[1] - 50, "MINE!", t - WT("wants"), burst=True)
    if WT("Problem") <= t < WT("harbour.") + 0.4:
        x, y = scr(cam, *WALLS[2]); red_x(fr, x, y, t - WT("walls.", 2), 60) if t >= WT("walls.", 2) else None
    # ships try the chain
    if WT("Ottoman", 2) - 0.2 <= t < WT("defenders", 2):
        cx_, cy_ = scr(cam, *CHAIN[0]); cx2, cy2 = scr(cam, *CHAIN[1]); mx, my = (cx_ + cx2) / 2, (cy_ + cy2) / 2
        tb, tt = WT("Bonk."), WT("Turn")
        for j in range(3):
            if t < tb: u = ease((t - WT("Ottoman", 2) + 0.2 + 0.15 * j) / max(0.5, tb - WT("Ottoman", 2))); x = mx + 520 - 400 * u
            elif t < tt: x = mx + 120 + 12 * math.sin((t - tb) * 40) * max(0, 1 - (t - tb) * 2)
            else: x = mx + 120 + 600 * ease((t - tt) / 1.4)
            ship(fr, x + 30 * j, my + 40 - 110 * j, 150, left=t < tt)
        if t >= tb: bubble(fr, mx + 170, my - 330, "BONK!", t - tb, burst=True)
        if t >= WT("Chain.", 1): bubble(fr, mx + 230, my + 170, "CHAIN.", t - WT("Chain."), size=40)
    if WT("defenders", 2) - 0.1 <= t < WT("Mehmed", 2) - 0.1:
        p = put(fr, "guard_relax", (28.9805, 41.0135), 0, 0, 300, WT("defenders", 2) - 0.1, WT("Mehmed", 2) - 0.2)
        if p and t >= WT("Nobody"): bubble(fr, p[0] + 40, p[1] - 50, "NOBODY GETS PAST THE CHAIN.", t - WT("Nobody"), size=34)
    # Mehmed and the map: water here, water there, a hill in between
    if WT("Mehmed", 2) - 0.2 <= t < WT("His"):
        name = "sultan_idea" if t >= WT("So") - 0.1 else "sultan_map"
        p = put(fr, name, (28.9865, 41.0425), 0, 0, 300, WT("Mehmed", 2) - 0.2, WT("His") - 0.1)
        if t >= WT("here."):
            x, y = scr(cam, 29.0, 41.036); C.dot(fr, x, y, 18); bubble(fr, x + 60, y - 70, "WATER HERE", t - WT("here."), size=36)
        if t >= WT("there."):
            x, y = scr(cam, 28.957, 41.034); C.dot(fr, x, y, 18); bubble(fr, x, y + 120, "WATER THERE", t - WT("there."), size=36)
        if t >= WT("between...") - 0.1:
            x, y = scr(cam, *HILL); tag(fr, x, y + 20, "JUST A HILL", (150, 110, 60), t - WT("between...") + 0.1, 40)
        if p and t >= WT("So") - 0.1:
            put(fr, "icon_bulb", [p[0] + 120, p[1] + 40], 0, 0, 130, WT("So") - 0.1, WT("His") - 0.1, shadow=False)
        if p and t >= WT("If"): bubble(fr, p[0] - 40, p[1] - 70, "OVER THE LAND!", t - WT("If"), burst=True, size=40)
    # builders and greasers
    if WT("build") - 0.1 <= t < WT("single"):
        for j, (u, nm) in enumerate(((0.25, "worker_plank"), (0.55, "worker_plank"), (0.8, "worker_grease"))):
            (lo, la), _ = along(ROUTE[1:], u); t0 = WT("build") + 0.3 * j if nm == "worker_plank" else WT("grease") - 0.2
            put(fr, nm, (lo, la), 40 if j % 2 else -40, 60, 210, t0, WT("single") - 0.2)
        if t >= WT("Lots") - 0.1:
            (lo, la), _ = along(ROUTE[1:], 0.45); put(fr, "icon_bucket", (lo, la), 120, 90, 110, WT("Lots") - 0.1, WT("single") - 0.2, shadow=False)
    # the night crossing
    if nk > 0.05: put(fr, "icon_moon", [W - 170, 560], 0, 0, 170, T_NIGHT0 + 0.3, T_NIGHT1, shadow=False)
    if WT("leave") - 0.3 <= t:
        waiting = [j for j in range(N_SHIPS) if ship_u(j, t) < 0]
        for k_, j in enumerate(waiting[:3]):
            x, y = scr(cam, WAIT[0] + 0.004 * k_, WAIT[1] + 0.003 * k_); ship(fr, x, y, 120, left=True, alpha=0.95)
        for j in range(N_SHIPS):
            u = ship_u(j, t)
            if u < 0: continue
            if u <= 1:
                (lo, la), a = along(ROUTE, ease(u)); x, y = scr(cam, lo, la); rot = 0 if u < 0.12 or u > 0.92 else (-14 if u < 0.5 else 16)
                ship(fr, x, y, 165, left=True, rot=rot)
                if 0.12 < u < 0.92 and j == 0 and t < WT("Splash."):
                    (lo2, la2), _ = along(ROUTE, min(1, ease(u) + 0.08)); x2, y2 = scr(cam, lo2, la2)
                    C.sprite_at(fr, C.spr("icon_ox").transpose(Image.FLIP_LEFT_RIGHT), x2 - 40, y2 + 10, 90)
                    C.sprite_at(fr, C.spr("worker_pull").transpose(Image.FLIP_LEFT_RIGHT), x2 + 40, y2 + 20, 120)
            else:
                lo, la = GH_PARK[j % len(GH_PARK)]; x, y = scr(cam, lo, la); ship(fr, x, y, 130, left=True)
        for i in range(3):
            ts = WT("Splash.", i + 1)
            if ts <= t < ts + 1.2:
                x, y = scr(cam, *ROUTE[-1]); r = 30 + 120 * eout((t - ts) / 1.0); dr = ImageDraw.Draw(fr)
                dr.ellipse((x - r, y - r * 0.45, x + r, y + r * 0.45), outline=(255, 255, 255, int(255 * (1 - (t - ts) / 1.2))), width=6)
                bubble(fr, x - 160 + 160 * i, y - 220 - 40 * i, "SPLASH!", t - ts, burst=True, size=44)
    # morning: the guard sees the fleet
    if WT("morning,") <= t < WT("Five"):
        put(fr, "icon_sun", [170, 560], 0, 0, 170, WT("morning,"), WT("look") + 1.0, shadow=False)
        nm = "guard_shocked" if t >= WT("see") else "guard_proud"
        p = put(fr, nm, (28.9665, 41.0175), 0, 0, 300, WT("defenders", 3) - 0.1, WT("Five") - 0.2)
        if p and t >= WT("fleet.", 2): bubble(fr, p[0] + 40, p[1] - 50, "WHAT?!", t - WT("fleet.", 2), burst=True)
    if WT("anymore.") - 1.2 <= t < WT("Five") - 0.1:
        x, y = scr(cam, *CHAIN[1]); stamp(fr, "USELESS", t - WT("protecting"), x=x + 40, y=y - 160, size=64, rot=-10)
    # the fall and the new name
    if WT("Constantinople", 2) - 0.1 <= t:
        x, y = scr(cam, *HAGIA); put(fr, "icon_hagia_sophia", HAGIA, 0, -30, 170, WT("time...") - 0.2, shadow=False)
        put(fr, "sultan_cheer", (28.940, 41.012), 0, 0, 300, WT("Constantinople", 2) - 0.1)
    if WT("thousand", 2) - 0.2 <= t:
        (lo, la), a = along(ROUTE, ease((t - WT("ended")) / 2.0)) if t >= WT("ended") else (ROUTE[0], 0)
        if t >= WT("ended"):
            u = ease((t - WT("ended")) / 2.2); x, y = scr(cam, lo, la); y -= math.sin(math.pi * u) * 200
            ship(fr, x, y, 130, left=True, rot=-20 * math.cos(math.pi * u))
    return fr

def frame(t):
    fr = scene(t)
    if WT("giant") - 0.1 <= t < WT("Easy.") + 1.2: sticker(fr, "GIANT IRON CHAIN", "b", t - WT("giant") + 0.1, 1)
    if WT("Easy.") <= t < WT("1453.") - 0.3: sticker(fr, "EASY.", "g", t - WT("Easy."), 2)
    if WT("over") <= t < WT("1453.") - 0.2: bigtext(fr, "OVER A HILL?!", t - WT("over"), WT("1453.") - WT("over") - 0.2, y=1420, size=110, col=C.YEL)
    bigtext(fr, "1453", t - WT("1453.") + 0.1, 2.2)
    if WT("Byzantine") <= t < WT("Huge") - 0.1: sticker(fr, "BYZANTINE CAPITAL", "b", t - WT("Byzantine"), 1)
    if WT("thousand") - 0.2 <= t < WT("confident.") + 0.6: bigtext(fr, "1,100+ YEARS", t - WT("thousand") + 0.2, 99, y=1430, size=100, col=C.YEL)
    if WT("Huge") <= t < WT("young") - 0.2: sticker(fr, "HUGE WALLS", "y", t - WT("Huge"), 2)
    if WT("Twenty-one") <= t < WT("Problem") - 0.2: sticker(fr, "AGE: 21", "y", t - WT("Twenty-one"), 1)
    if WT("Problem") <= t < WT("called") - 0.2: sticker(fr, "PROBLEM 1: WALLS", "r", t - WT("Problem"), 1)
    if WT("Problem", 2) <= t < WT("called") - 0.2: sticker(fr, "PROBLEM 2: HARBOUR", "r", t - WT("Problem", 2), 2)
    if WT("chain,", 2) - 0.2 <= t < WT("Ottoman", 2) - 0.2: sticker(fr, "IRON CHAIN", "b", t - WT("chain,", 2) + 0.2, 1)
    if WT("logs.") <= t < WT("Ottoman", 2) - 0.2: sticker(fr, "+ FLOATING LOGS", "y", t - WT("logs."), 2)
    if WT("Turn") <= t < WT("defenders", 2) + 0.3: sticker(fr, "TURN AROUND.", "r", t - WT("Turn"), 1)
    if WT("fat.") <= t < WT("single") - 0.2: sticker(fr, "+ FAT", "y", t - WT("fat."), 1)
    if WT("Lots") <= t < WT("single") - 0.2: sticker(fr, "+ LOTS OF FAT", "y", t - WT("Lots"), 2)
    if WT("night,") <= t < WT("Up", 2) - 0.1: sticker(fr, "ONE NIGHT", "b", t - WT("night,"), 1)
    if WT("dozens") <= t < WT("Up", 2) - 0.1: sticker(fr, "DOZENS OF SHIPS", "y", t - WT("dozens"), 2)
    if WT("oxen") <= t < WT("Up", 2) - 0.1: sticker(fr, "OXEN + MEN", "g", t - WT("oxen"), 3)
    for w, n, txt in (("Up", 2, "UP"), ("Over", 4, "OVER"), ("down", 1, "DOWN!")):
        bigtext(fr, txt, t - WT(w, n) + 0.05, (WT("Over", 4) if txt == "UP" else WT("down") if txt == "OVER" else WT("Splash.") + 0.2) - WT(w, n), y=380, size=150, col=C.YEL)
    if WT("Behind", 2) <= t < WT("chain", 6) - 0.1: sticker(fr, "BEHIND THE CHAIN", "r", t - WT("Behind", 2), 1)
    if WT("twenty-ninth") - 0.1 <= t < WT("Constantinople", 2) - 0.1: bigtext(fr, "29 MAY 1453", t - WT("twenty-ninth") + 0.1, 99, y=360, size=120, col=C.YEL)
    if WT("Ottoman", 4) <= t < WT("thousand", 2) - 0.2: sticker(fr, "OTTOMAN CAPITAL", "r", t - WT("Ottoman", 4), 1)
    if t >= WT("thousand", 2): sticker(fr, "1,000 YEARS OF WALLS", "b", t - WT("thousand", 2), 1)
    if t >= WT("One", 2): sticker(fr, "1 GIANT CHAIN", "y", t - WT("One", 2), 2)
    if t >= WT("ships", 4): sticker(fr, "SHIPS OVER A HILL", "r", t - WT("ships", 4), 3)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("chain?"), WT("Bonk.")): s.add("thud", at, 1.4)
    for at in (WT("confident."), WT("wants"), WT("Nobody"), WT("fleet.", 2), WT("If")): s.add("boing", at, 0.9)
    for at in (WT("giant"), WT("Easy."), WT("1453."), WT("Byzantine"), WT("thousand"), WT("Huge"), WT("Twenty-one"), WT("Problem"), WT("Problem", 2), WT("chain,", 2), WT("logs."),
               WT("Turn"), WT("fat."), WT("Lots"), WT("night,"), WT("dozens"), WT("oxen"), WT("Up", 2), WT("Over", 4), WT("down"), WT("Behind", 2), WT("twenty-ninth"),
               WT("Ottoman", 4), WT("thousand", 2), WT("One", 2), WT("ships", 4)): s.add("thud", at)
    s.add("ding", WT("hill.")); s.add("ding", WT("between...")); s.add("ding", WT("protecting"), 0.8)
    s.add("scratch", WT("build") - 0.1, d=2.4); s.add("waves", WT("harbour", 2), 0.5, d=3.0)
    for i in range(3): s.add("pop", WT("Splash.", i + 1), 0.9); s.add("waves", WT("Splash.", i + 1), 0.5, d=0.8)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "istanbul")

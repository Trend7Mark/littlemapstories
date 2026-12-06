"""N5 "The Canal That Goes the Wrong Way". Python living look (the channel standard). Facts and sources: metin.txt.

Gatun Lake and the canal centerline come from Natural Earth 1:10m (veri/kanal.json, veri/KAYNAK.txt).

python story.py              -> out/panama_kanal.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, shape
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, poly_fill, path_line

C.setup_map(-135.0, -20.0, 74.0, -60.0, K=150.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ data
KD = json.load(open(os.path.join(HERE, "veri", "kanal.json")))
CANAL = [tuple(p) for p in KD["canal"]]; CL = LineString(CANAL)
GATUN = shape(KD["gatun"])
PANAMA = C.V.countries(["Panama"])["Panama"]
COLON = (-79.90, 9.36); PCITY = (-79.52, 8.98)
GATUN_LOCKS = (-79.921, 9.27); PM_LOCKS = (-79.613, 9.016); MF_LOCKS = (-79.592, 8.997)
U_G = CL.project(Point(GATUN_LOCKS), normalized=True); U_PM = CL.project(Point(PM_LOCKS), normalized=True)
U_MF = CL.project(Point(MF_LOCKS), normalized=True)
ATL_IN, PAC_IN = CANAL[0], CANAL[-1]
S_SPINE = [(-82.8, 8.75), (-81.6, 8.35), (-80.7, 8.05), (-80.1, 8.45), (-79.65, 9.15), (-78.9, 9.15), (-78.1, 8.65), (-77.5, 8.05)]
WATER = (70, 150, 220)

def along(u):
    p = CL.interpolate(max(0.0, min(1.0, u)), normalized=True); return (p.x, p.y)

# ------------------------------------------------------------------ camera
K = C.K
MID = (-79.0, 3.0, 46.0)                   # the Americas' waist: Pacific left, Atlantic right
AME = (-76.0, -8.0, 110.0)                  # the Americas standing up
PAN = (-80.0, 9.0, 7.6)                    # Panama on its side
CAN = (-79.74, 9.12, 1.15)                 # the canal
PC = (-79.42, 8.70, 0.95)                  # Panama City and the Gulf
def hop(w, n, a, b, d=0.9, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.97), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (MID[0], MID[1], MID[2] * 1.06), "lin"), K(2.0, MID, "ease"),
    *hop("Look", 1, MID, AME, 1.0, 0.05), *hop("But", 1, AME, PAN, 1.3, 0.3, "fly"),
    *hop("Right", 2, PAN, CAN, 1.2, 0.3, "fly"), *hop("That's", 1, CAN, PC, 1.0, 0.2),
    *hop("The", 24, PC, MID, 1.3, 0.3, "fly"), K(TOTAL + 5, (MID[0], MID[1], MID[2] * 1.04), "lin")]
C.LIVE["punches"] = [WT("west"), WT("Wrong"), WT("east"), WT("side"), WT("S"), WT("locks"), WT("east", 3), WT("east", 5)]

# ------------------------------------------------------------------ helpers
INKA = C.INK + (255,)
def arrow(fr, a, b, col, prog=1.0, w=20, head=46):
    """thick map arrow a->b (screen points), drawn up to prog"""
    if prog <= 0: return
    x0, y0 = a; x1, y1 = b[0] * prog + x0 * (1 - prog), b[1] * prog + y0 * (1 - prog)
    ang = math.atan2(y1 - y0, x1 - x0); d = ImageDraw.Draw(fr)
    bx, by = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    hp = [(x1, y1), (bx + head * 0.6 * math.cos(ang + math.pi / 2), by + head * 0.6 * math.sin(ang + math.pi / 2)),
          (bx - head * 0.6 * math.cos(ang + math.pi / 2), by - head * 0.6 * math.sin(ang + math.pi / 2))]
    d.line([(x0, y0), (bx, by)], fill=INKA, width=w + 12); d.polygon(hp, fill=INKA, outline=INKA, width=8)
    d.line([(x0, y0), (bx, by)], fill=col + (255,), width=w); d.polygon(hp, fill=col + (255,))
    C.reg("arrow", (min(x0, x1) - 10, min(y0, y1) - 10, max(x0, x1) + 10, max(y0, y1) + 10), "arrow")

def ring_at(fr, cam, p, ds, rx=120, ry=80):
    if ds < 0: return
    k = eback(ds / 0.35); x, y = scr(cam, *p); d = ImageDraw.Draw(fr)
    d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), outline=INKA, width=16)
    d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), outline=(226, 60, 50, 255), width=9)

SHIP_KEYS = None
def ship_u(t):
    """how far along the canal the ship is (0 Atlantic .. 1 Pacific), pinned to the words"""
    global SHIP_KEYS
    if SHIP_KEYS is None:
        SHIP_KEYS = ([WT("Start") - 0.2, WT("climbs") - 0.1, WT("locks") + 0.4, WT("lake") - 0.2, WT("crosses"), WT("lake", 2),
                      WT("steps") + 0.1, WT("side", 3), WT("comes"), WT("City")],
                     [0.0, U_G - 0.035, U_G + 0.01, U_G + 0.07, 0.30, 0.52, U_PM, U_MF + 0.02, 0.92, 1.0])
    return float(np.interp(t, *SHIP_KEYS))

def elev(u):
    """the ship's height in lock steps: 0 sea, 3 Gatun Lake"""
    if u < U_G - 0.035: return 0.0
    if u < U_G + 0.01: return min(3.0, math.floor((u - (U_G - 0.035)) / 0.045 * 3) + 1)
    if u < U_PM - 0.01: return 3.0
    if u < U_MF + 0.02: return max(0.0, 3 - (math.floor((u - (U_PM - 0.01)) / (U_MF + 0.02 - U_PM + 0.01) * 3) + 1))
    return 0.0

def profile(fr, u, ds):
    """side view inset: sea, steps up, the lake, steps down, sea; the ship's dot on it"""
    if ds < 0: return
    a = ease(ds / 0.4); x0, x1, y0, y1 = 110, 970, 400, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(250, 244, 226, 235), outline=INKA, width=7)
    sea, step = y1 - 50, 38
    us = np.linspace(0, 1, 400); pts = [(x0 + 40 + (x1 - x0 - 80) * v, sea - step * elev(v)) for v in us]
    d.polygon(pts + [(pts[-1][0], y1 - 14), (pts[0][0], y1 - 14)], fill=WATER + (255,))
    d.line(pts, fill=(30, 80, 140, 255), width=6)
    f = C.nunito(34)
    d.text((x0 + 90, sea + 26), "SEA", font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text((x1 - 90, sea + 26), "SEA", font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text(((x0 + x1) / 2, sea - 3 * step - 34), "LAKE, HIGH UP", font=f, fill=(40, 28, 24, 255), anchor="mm")
    sx, sy = x0 + 40 + (x1 - x0 - 80) * u, sea - step * elev(u)
    shp = C.spr("ship_cargo"); shp.thumbnail((110, 110)); im.alpha_composite(shp, (int(sx - shp.width / 2), int(sy - shp.height + 14)))
    if a < 1: im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    fr.alpha_composite(im); C.reg("profile", (x0, y0, x1, y1), "profile")

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    if WT("But") - 0.2 <= t < WT("Start") - 0.2:                          # Panama, lying on its side
        k = ease((t - WT("But") + 0.2) / 0.6) * (1 - 0.6 * ease((t - WT("Right", 2) + 0.2) / 0.8))
        fill(fr, cam, PANAMA, (232, 176, 80), 0.6 * k)
    if WT("Right", 2) - 0.4 <= t:                                         # the lake
        poly_fill(fr, cam, np.array(GATUN.exterior.coords), WATER, 0.95 if t >= WT("lake") - 0.2 else 0.6)
    if WT("canal", 3) - 0.2 <= t < WT("The", 24) + 0.6:                    # the canal
        u = ease((t - WT("canal", 3) + 0.2) / 2.6)
        path_line(fr, cam, CANAL, WATER, prog=u, w=12, glow=0.6 if t < WT("Start") else 0.0)
    if WT("bent") - 0.3 <= t < WT("Right", 2) + 0.4:                      # the S
        u = ease((t - WT("bent") + 0.3) / 1.3); path_line(fr, cam, C.smooth(S_SPINE, 3), (226, 72, 56), prog=u, w=18, dash=True)
    return fr

def characters(fr, t):
    cam = C.NOW["cam"]
    # hook: which way to the Pacific?
    if t < WT("Look"):
        x, y = scr(cam, -97.0, 6.0)
        if WT("Pacific") - 0.1 <= t: tag(fr, x, y, "PACIFIC", (60, 120, 200), t - WT("Pacific") + 0.1, 46)
        x, y = scr(cam, -60.0, 12.0)
        if WT("Atlantic") - 0.1 <= t: tag(fr, x, y, "ATLANTIC", (60, 120, 200), t - WT("Atlantic") + 0.1, 46)
        px, py = scr(cam, -79.7, 9.1)
        if WT("Panama") - 0.1 <= t: C.dot(fr, px, py, 14)
        if WT("West") - 0.1 <= t:
            arrow(fr, (px - 20, py), (px - 300, py), (255, 214, 72), ease((t - WT("West") + 0.1) / 0.4))
            if t >= WT("Wrong"): red_x(fr, px - 170, py, t - WT("Wrong"), 55)
        if WT("east") - 0.1 <= t:
            k = ease((t - WT("southeast") + 0.3) / 0.6)
            ang = math.radians(35) * k
            arrow(fr, (px + 20, py), (px + 20 + 280 * math.cos(ang), py + 280 * math.sin(ang)), (110, 200, 90), ease((t - WT("east") + 0.1) / 0.4))
        p = put(fr, "capt_wheel" if t < WT("West") - 0.2 else ("capt_point" if t < WT("Wrong") - 0.1 else "capt_shock"), [800, 1380], 0, 0, 300, -0.2, WT("Look") - 0.05, flip=True)
        if p and WT("Which") - 0.1 <= t < WT("West") - 0.2: bubble(fr, p[0] - 30, p[1], "WHICH WAY?", t - WT("Which") + 0.1, size=40)
        if p and WT("West") - 0.1 <= t < WT("Wrong") - 0.1: bubble(fr, p[0] - 30, p[1], "WEST!", t - WT("West") + 0.1, size=44)
        q = put(fr, "girl_compass", [240, 1380], 0, 0, 290, WT("Wrong") - 0.3, WT("Look") - 0.05)
        if q and WT("east") - 0.1 <= t: bubble(fr, q[0], q[1], "EAST!", t - WT("east") + 0.1, size=44)
    # the Americas stand up
    if WT("Look") <= t < WT("But") - 0.2:
        for (a, b), w0 in ((((-98.0, 38.0), (-95.0, 16.0)), "north"), (((-60.0, -2.0), (-66.0, -38.0)), "north")):
            arrow(fr, scr(cam, *a), scr(cam, *b), (255, 214, 72), ease((t - WT(w0) + 0.2) / 0.6), w=24, head=56)
        put(fr, "girl_point", [230, 1390], 0, 0, 280, WT("Look") - 0.2, WT("But") - 0.3)
    # Panama on its side, a long S
    if WT("But") - 0.2 <= t < WT("Right", 2) - 0.3:
        if WT("side") - 0.2 <= t < WT("bent") - 0.3:
            arrow(fr, scr(cam, -82.6, 10.1), scr(cam, -77.6, 10.1), (255, 214, 72), ease((t - WT("side") + 0.2) / 0.5), w=22)
        x, y = scr(cam, -80.6, 8.9)
        if WT("Panama", 2) - 0.1 <= t: tag(fr, x, y - 120, "PANAMA", (200, 120, 40), t - WT("Panama", 2) + 0.1, 50)
        put(fr, "capt_scope", [820, 1390], 0, 0, 290, WT("lies") - 0.3, WT("Right", 2) - 0.4, flip=True)
    # by the canal: west to east, Atlantic north, Pacific south
    if WT("Right", 2) - 0.3 <= t < WT("Start") - 0.2:
        if WT("west", 3) - 0.2 <= t < WT("So") + 0.3:
            arrow(fr, scr(cam, -80.10, 9.25), scr(cam, -79.40, 9.25), (255, 214, 72), ease((t - WT("west", 3) + 0.2) / 0.6), w=22)
        x, y = scr(cam, -79.78, 9.50)
        if WT("Atlantic", 2) - 0.1 <= t: tag(fr, x, y, "ATLANTIC SIDE", (60, 120, 200), t - WT("Atlantic", 2) + 0.1, 46)
        x, y = scr(cam, -79.40, 8.78)
        if WT("Pacific", 3) - 0.1 <= t: tag(fr, x, y, "PACIFIC SIDE", (60, 120, 200), t - WT("Pacific", 3) + 0.1, 46)
        if WT("northwest") - 0.2 <= t:
            put(fr, "icon_compass", [830, 1150], 0, 0, 200, WT("northwest") - 0.2, WT("Start") - 0.3, shadow=False)
        put(fr, "capt_point", [230, 1390], 0, 0, 290, WT("Right", 2) - 0.2, WT("canal", 3) - 0.3)
        put(fr, "girl_compass", [230, 1390], 0, 0, 280, WT("canal", 3) - 0.2, WT("Start") - 0.3)
    # the voyage
    if WT("Start") - 0.2 <= t < WT("That's") - 0.2:
        x, y = scr(cam, *COLON); C.dot(fr, x, y, 12)
        if WT("Colón") - 0.1 <= t < WT("Now") - 0.2: tag(fr, x + 30, y - 70, "COLÓN", (214, 72, 56), t - WT("Colón") + 0.1, 42)
        for p, w, n in ((GATUN_LOCKS, "locks", 1), (MF_LOCKS, "steps", 1)):
            if WT(w, n) - 0.2 <= t:
                x, y = scr(cam, *p); put(fr, "icon_locks", [x - 90, y + (40 if p == GATUN_LOCKS else 70)], 0, 0, 90, WT(w, n) - 0.2, WT("Now") - 0.3, shadow=False)
        if WT("lake") - 0.2 <= t < WT("Now") - 0.3:
            x, y = scr(cam, -79.98, 9.06); tag(fr, x - 70, y - 110, "GATUN LAKE", (40, 110, 190), t - WT("lake") + 0.2, 40)
        if WT("Panama", 3) - 0.1 <= t:
            x, y = scr(cam, *PCITY); C.dot(fr, x, y, 12); tag(fr, x - 40, y - 75, "PANAMA CITY", (214, 72, 56), t - WT("Panama", 3) + 0.1, 40)
        if t < WT("Now") - 0.2:
            u = ship_u(t); x, y = scr(cam, *along(u)); bob = 4 * math.sin(t * 4.0)
            C.sprite_at(fr, C.spr("ship_cargo"), x, y + 20 + bob, 92, shadow=False, label="ship")
        put(fr, "capt_wheel", [230, 1390], 0, 0, 290, WT("Start") - 0.2, WT("Now") - 0.3)
        # forty km east
        if WT("Now") - 0.2 <= t:
            d = ImageDraw.Draw(fr); k = ease((t - WT("Now") + 0.2) / 0.6)
            for lon in (ATL_IN[0], PAC_IN[0]):
                a, b = scr(cam, lon, 9.50), scr(cam, lon, 8.80)
                for i in range(14):
                    if i % 2: continue
                    f0, f1 = i / 14, (i + 1) / 14
                    if f0 > k: break
                    d.line([(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0), (a[0] + (b[0] - a[0]) * min(f1, k), a[1] + (b[1] - a[1]) * min(f1, k))], fill=(255, 255, 255, 255), width=8)
            if WT("east", 3) - 0.3 <= t:
                arrow(fr, scr(cam, ATL_IN[0], 8.82), scr(cam, PAC_IN[0], 8.82), (110, 200, 90), ease((t - WT("east", 3) + 0.3) / 0.5), w=18, head=40)
            x, y = scr(cam, *ATL_IN); C.sprite_at(fr, C.spr("ship_cargo"), x, y + 20, 70, alpha=0.45, shadow=False, label="ghost")
            x, y = scr(cam, *PAC_IN); C.sprite_at(fr, C.spr("ship_cargo"), x, y + 20, 92, shadow=False, label="ship")
            put(fr, "capt_map", [230, 1390], 0, 0, 290, WT("Now") - 0.2, WT("You", 5) - 0.3)
            put(fr, "capt_confused", [230, 1390], 0, 0, 290, WT("You", 5) - 0.2, WT("That's") - 0.3)
    # sunrise over the Pacific
    if WT("That's") - 0.2 <= t < WT("The", 24) - 0.2:
        x, y = scr(cam, *PCITY); C.dot(fr, x, y, 12); tag(fr, x - 60, y - 80, "PANAMA CITY", (214, 72, 56), 1.0, 40)
        if WT("sun") - 0.3 <= t:
            k = eout((t - WT("sun") + 0.3) / 1.6); sx, sy = scr(cam, -79.25, 8.80)
            put(fr, "icon_sunrise", [sx, sy + 90 - 60 * k], 0, 0, 200, WT("sun") - 0.3, WT("The", 24) - 0.3, shadow=False)
        put(fr, "girl_point", [230, 1390], 0, 0, 280, WT("That's") - 0.2, WT("The", 24) - 0.3)
    # the ocean of the west, reached by sailing east
    if WT("The", 24) - 0.2 <= t:
        x, y = scr(cam, -97.0, 6.0); tag(fr, x, y, "PACIFIC", (60, 120, 200), t - WT("The", 24) + 0.2, 46)
        x, y = scr(cam, -60.0, 12.0)
        if t >= WT("west", 4): tag(fr, x, y, "ATLANTIC", (60, 120, 200), t - WT("west", 4), 46)
        px, py = scr(cam, -79.7, 9.1); C.dot(fr, px, py, 14)
        if WT("east", 5) - 0.3 <= t:
            arrow(fr, (px + 20, py), (px + 20 + 200 * math.cos(math.radians(35)), py + 200 * math.sin(math.radians(35))), (110, 200, 90), ease((t - WT("east", 5) + 0.3) / 0.4))
        put(fr, "capt_salute", [820, 1390], 0, 0, 290, WT("The", 24) - 0.2, flip=True)
        put(fr, "girl_smug", [230, 1390], 0, 0, 280, WT("sailing") - 0.3)

def frame(t):
    fr = scene(t); characters(fr, t)
    if WT("Atlantic") <= t < WT("Which") - 0.1: sticker(fr, "ATLANTIC > PACIFIC", "b", t - WT("Atlantic"), 1)
    if WT("Which") - 0.1 <= t < WT("Wrong") - 0.1: sticker(fr, "WHICH WAY?", "y", t - WT("Which") + 0.1, 1)
    if WT("Wrong") - 0.1 <= t < WT("Look"): sticker(fr, "WRONG!", "r", t - WT("Wrong") + 0.1, 1)
    if WT("east") - 0.1 <= t < WT("southeast") - 0.1: sticker(fr, "EAST...", "g", t - WT("east") + 0.1, 2)
    if WT("southeast") - 0.1 <= t < WT("Look"): sticker(fr, "SOUTHEAST!", "y", t - WT("southeast") + 0.1, 2)
    if WT("stand") - 0.1 <= t < WT("But") - 0.2: sticker(fr, "STANDING UP", "y", t - WT("stand") + 0.1, 1)
    if WT("side") - 0.2 <= t < WT("Right", 2) - 0.3: sticker(fr, "LYING ON ITS SIDE", "y", t - WT("side") + 0.2, 1)
    if WT("S") - 0.2 <= t < WT("Right", 2) - 0.3: sticker(fr, "A LONG S", "note", t - WT("S") + 0.2, 2)
    if WT("west", 3) - 0.2 <= t < WT("canal", 3) - 0.3: sticker(fr, "WEST > EAST", "y", t - WT("west", 3) + 0.2, 1)
    if WT("northwest") - 0.2 <= t < WT("Start") - 0.3: sticker(fr, "NORTHWEST > SOUTHEAST", "g", t - WT("northwest") + 0.2, 1)
    if WT("Start") - 0.1 <= t < WT("stairs") - 0.4: sticker(fr, "START: ATLANTIC", "b", t - WT("Start") + 0.1, 1)
    if WT("stairs") - 0.4 <= t < WT("Pacific", 4) - 0.2: profile(fr, ship_u(t), t - WT("stairs") + 0.4)
    if WT("Pacific", 4) - 0.1 <= t < WT("Now") - 0.3: sticker(fr, "PACIFIC!", "b", t - WT("Pacific", 4) + 0.1, 1)
    if WT("forty") - 0.1 <= t < WT("You", 5) - 0.1: bigtext(fr, "40 KM EAST", t - WT("forty") + 0.1, 99, y=380, size=140, col=C.YEL)
    if WT("ended") - 0.1 <= t < WT("That's") - 0.2: sticker(fr, "FURTHER EAST?!", "r", t - WT("ended") + 0.1, 1)
    if WT("rise") - 0.2 <= t < WT("The", 24) - 0.2: sticker(fr, "SUNRISE OVER THE PACIFIC", "y", t - WT("rise") + 0.2, 1)
    if WT("ocean", 2) - 0.1 <= t: sticker(fr, "THE OCEAN OF THE WEST...", "b", t - WT("ocean", 2) + 0.1, 1)
    if WT("sailing") - 0.1 <= t: sticker(fr, "...REACHED SAILING EAST", "g", t - WT("sailing") + 0.1, 2)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("West"), WT("Wrong"), WT("side"), WT("locks"), WT("forty"), WT("east", 5)): s.add("thud", at, 1.0)
    for at in (WT("Atlantic"), WT("Pacific"), WT("east"), WT("southeast"), WT("stand"), WT("S"), WT("Atlantic", 2), WT("Pacific", 3),
               WT("northwest"), WT("Colón"), WT("lake"), WT("City"), WT("ended"), WT("ocean", 2), WT("sailing")): s.add("pop", at, 0.9)
    for at in (WT("Which"), WT("further")): s.add("boing", at, 0.8)
    s.add("ding", WT("sun"), 0.8); s.add("waves", WT("Start") - 0.3, 0.35, d=13.0)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "panama_kanal")

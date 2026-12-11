"""N7 "The Sea That Is Actually a Lake" (the Caspian). Python living look (the channel standard). Facts and sources: metin.txt.

Caspian outline and rivers: Natural Earth 1:10m (veri/hazar.json, veri/KAYNAK.txt).

python story.py              -> out/hazar.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, shape
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, red_x, fill, poly_fill, path_line

C.setup_map(20.0, 75.0, 66.0, 18.0, K=150.0, fill_holes=("Kazakhstan",))
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ data
D = json.load(open(os.path.join(HERE, "veri", "hazar.json")))
CASPIAN = shape(D["caspian"]); CAS_P = np.array(CASPIAN.exterior.coords)
RIV = D["rivers"]
VOLGA = RIV["volga_main"][0]; DON = RIV["don_main"][0]
CO = C.V.countries(["Azerbaijan", "Iran", "Kazakhstan", "Russia", "Turkmenistan"])
NAMES = [("Azerbaijan", (47.6, 40.4), (90, 170, 120)), ("Iran", (50.5, 35.9), (205, 125, 160)), ("Kazakhstan", (55.0, 44.3), (170, 130, 200)),
         ("Russia", (45.6, 44.6), (220, 110, 100)), ("Turkmenistan", (56.0, 41.5), (232, 176, 80))]
WATER = (60, 140, 215); RED = (214, 64, 52)
VOLGOGRAD, KALACH = (44.52, 48.71), (43.53, 48.71)
KBG = (53.4, 41.25); STRAIT = (52.97, 41.06)

def nearest(P, p): return int(np.argmin([(a - p[0]) ** 2 + (b - p[1]) ** 2 for a, b in P]))
_iv = nearest(VOLGA, VOLGOGRAD); _id = nearest(DON, KALACH)
ROUTE = [(49.2, 45.2)] + VOLGA[::-1][: len(VOLGA) - _iv] + [VOLGOGRAD, (44.0, 48.75), KALACH] + DON[: _id + 1][::-1] + [(38.6, 46.9)]
ROUTE = [tuple(p) for p in ROUTE]; RL = LineString(ROUTE)
CANAL = [VOLGOGRAD, (44.0, 48.75), KALACH]

UC = RL.project(shape({"type": "Point", "coordinates": CANAL[1]}), normalized=True)
BARGE = C.spr("icon_barge").transpose(Image.FLIP_LEFT_RIGHT)
def along(u):
    p = RL.interpolate(max(0.0, min(1.0, u)), normalized=True); return (p.x, p.y)

# ------------------------------------------------------------------ camera
K = C.K
CAS = (51.0, 41.5, 18.0)                    # the Caspian, whole
WIDE = (42.0, 40.0, 52.0)                   # Europe, Asia, the seas and the ocean
VOL = (47.0, 50.0, 22.0)                    # the Volga coming down
DONV = (42.6, 47.4, 9.0)                    # the Volga-Don link
KB = (53.2, 41.0, 4.2)                      # Kara-Bogaz-Gol
def hop(w, n, a, b, d=0.9, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.97), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (CAS[0], CAS[1], CAS[2] * 1.06), "lin"), K(1.5, CAS, "ease"),
    *hop("Look", 1, CAS, WIDE, 1.1, 0.1, "fly"), *hop("Rivers", 1, WIDE, VOL, 1.0, 0.2),
    *hop("The", 7, VOL, CAS, 1.0, 0.2), *hop("Ships", 1, CAS, DONV, 1.2, 0.2, "fly"),
    *hop("So", 1, DONV, CAS, 1.1, 0.2, "fly"), *hop("On", 2, CAS, KB, 1.2, 0.2, "fly"),
    *hop("Five", 1, KB, CAS, 1.1, 0.2, "fly"), K(TOTAL + 5, (CAS[0], CAS[1], CAS[2] * 1.05), "lin")]
C.LIVE["punches"] = [WT("sea"), WT("crisis"), WT("ocean"), WT("out"), WT("sky"), WT("salty"), WT("level"), WT("lower"), WT("eighteen"), WT("fact")]

# ------------------------------------------------------------------ helpers
INKA = C.INK + (255,)
def arrow(fr, a, b, col, prog=1.0, w=20, head=46):
    if prog <= 0: return
    x0, y0 = a; x1, y1 = b[0] * prog + x0 * (1 - prog), b[1] * prog + y0 * (1 - prog)
    ang = math.atan2(y1 - y0, x1 - x0); d = ImageDraw.Draw(fr)
    bx, by = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    hp = [(x1, y1), (bx + head * 0.6 * math.cos(ang + math.pi / 2), by + head * 0.6 * math.sin(ang + math.pi / 2)),
          (bx - head * 0.6 * math.cos(ang + math.pi / 2), by - head * 0.6 * math.sin(ang + math.pi / 2))]
    d.line([(x0, y0), (bx, by)], fill=INKA, width=w + 12); d.polygon(hp, fill=INKA, outline=INKA, width=8)
    d.line([(x0, y0), (bx, by)], fill=col + (255,), width=w); d.polygon(hp, fill=col + (255,))
    C.reg("arrow", (min(x0, x1) - 10, min(y0, y1) - 10, max(x0, x1) + 10, max(y0, y1) + 10), "arrow")

def delta(fr, cam, prog=1.0):
    for P in (RIV["volga"][19], RIV["volga"][20]):
        if prog > 0: path_line(fr, cam, P, WATER, prog=prog, w=10)

def caspian(fr, cam, a=0.9, glow=0.0):
    poly_fill(fr, cam, CAS_P, WATER, a)
    if glow > 0:
        Q = [scr(cam, *p) for p in CAS_P]; g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).line(Q + [Q[0]], fill=(255, 214, 90, int(230 * glow)), width=22, joint="curve")
        from PIL import ImageFilter; fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(fr).line(Q + [Q[0]], fill=(255, 200, 60, int(255 * glow)), width=8, joint="curve")

def level_inset(fr, ds):
    """side view: the ocean level line, the Caspian's water below it"""
    if ds < 0: return
    a = ease(ds / 0.4); x0, x1, y0, y1 = 110, 970, 290, 510
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(250, 244, 226, 235), outline=INKA, width=7)
    sea = y0 + 80; low = sea + 55 * ease((ds - 0.4) / 0.5)
    d.rectangle((x0 + 40, sea, x0 + 260, y1 - 20), fill=WATER + (255,))                       # the ocean
    d.polygon([(x0 + 260, y0 + 70), (x0 + 360, y0 + 60), (x0 + 380, y1 - 20), (x0 + 260, y1 - 20)], fill=(214, 190, 140, 255))
    d.rectangle((x0 + 380, low, x1 - 40, y1 - 20), fill=WATER + (255,))                       # the Caspian
    for xx in range(x0 + 40, x1 - 40, 36): d.line([(xx, sea), (xx + 18, sea)], fill=(214, 64, 52, 255), width=6)
    f = C.nunito(32)
    d.text((x0 + 150, sea + 50), "OCEAN", font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text(((x0 + 380 + x1 - 40) / 2, (low + y1 - 20) / 2), "CASPIAN", font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text(((x0 + 380 + x1 - 40) / 2, sea - 28), "SEA LEVEL", font=C.nunito(28), fill=(214, 64, 52, 255), anchor="mm")
    if a < 1: im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    fr.alpha_composite(im); C.reg("profile", (x0, y0, x1, y1), "profile")

# ------------------------------------------------------------------ the scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    glow = 0.0
    if t < WT("Meet"): glow = ease((t - WT("lake") + 0.2) / 0.5)
    if WT("completely") - 0.2 <= t < WT("It") - 0.1: glow = 1.0
    caspian(fr, cam, 0.92, glow)
    if WT("Five") - 0.2 <= t < WT("So", 2) + 0.2:                          # the five shore countries, one by one; faint during the law part
        dim = 1.0 - 0.45 * ease((t - WT("Calling") + 0.2) / 0.6) if t >= WT("Calling") - 0.2 else 1.0
        dim *= 1.0 - ease((t - WT("So", 2) + 0.4) / 0.6)
        for i, (n, p, col) in enumerate(NAMES):
            ts = WT(n) - 0.2
            if t >= ts: fill(fr, cam, CO[n], col, 0.55 * dim * ease((t - ts) / 0.5))
    if WT("Rivers") - 0.3 <= t < WT("Ships") - 0.2:                        # the rivers pour in
        for n in ("ural", "kura"):
            for P in RIV[n]: C.river(fr, cam, P, w=5, col=WATER)
        u = ease((t - WT("Rivers") + 0.1) / 1.6) if t >= WT("Rivers") - 0.1 else 0.0
        if u > 0: path_line(fr, cam, C.smooth(VOLGA, 1), WATER, prog=u, w=14, glow=0.6 if t < WT("None") else 0.0)
        if u >= 1: delta(fr, cam, min(1.0, (t - WT("Rivers") - 1.5) / 0.4))
    if WT("Ships") - 0.3 <= t < WT("So") + 0.6:                            # the Volga-Don route
        path_line(fr, cam, C.smooth(VOLGA, 1), WATER, w=12); delta(fr, cam)
        for P in RIV["don"]: C.river(fr, cam, P, w=10, col=WATER)
        if WT("artificial") - 0.2 <= t:
            path_line(fr, cam, CANAL, (255, 200, 60), prog=ease((t - WT("artificial") + 0.2) / 0.7), w=14, glow=0.8)
    return fr

def characters(fr, t):
    cam = C.NOW["cam"]
    cx, cy = scr(cam, 50.6, 42.0)
    # hook: a lake called a sea
    if t < WT("Look") - 0.1:
        if WT("Caspian") - 0.1 <= t: tag(fr, cx, cy - 40, "CASPIAN SEA", (40, 110, 190), t - WT("Caspian") + 0.1, 50)
        put(fr, "geo_glass", [230, 1355], 0, 0, 290, 0.0, WT("Meet") - 0.3)
        put(fr, "geo_shock", [230, 1355], 0, 0, 290, WT("Meet"), WT("Look") - 0.2)
        p = put(fr, "capt_map", [830, 1355], 0, 0, 290, WT("sea") - 0.3, WT("Look") - 0.2, flip=True)
        if p and WT("sea") <= t < WT("Meet"): bubble(fr, p[0] + 10, p[1], "A SEA?", t - WT("sea"), size=42)
    # surrounded by land, no way to the ocean
    if WT("Look") - 0.1 <= t < WT("Rivers") - 0.3:
        if WT("Europe") - 0.1 <= t:
            x, y = scr(cam, 30.0, 53.0); tag(fr, x, y, "EUROPE", (200, 120, 40), t - WT("Europe") + 0.1, 46)
        if WT("Asia") - 0.1 <= t:
            x, y = scr(cam, 62.0, 50.0); tag(fr, x, y, "ASIA", (200, 120, 40), t - WT("Asia") + 0.1, 46)
        if WT("no") - 0.2 <= t:
            for i, (q, lab) in enumerate((((36.6, 43.4), "BLACK SEA"), ((57.0, 23.5), "OCEAN"))):
                ts = WT("no") - 0.2 + 0.25 * i
                if t < ts: continue
                a, b = scr(cam, *((47.5, 43.5) if i == 0 else (51.5, 37.5))), scr(cam, *q)
                arrow(fr, a, b, (120, 200, 255), ease((t - ts) / 0.5), w=18, head=44)
                lx, ly = scr(cam, 32.6, 43.0) if i == 0 else (b[0] + 110, b[1] - 50)
                tag(fr, lx, ly, lab, (60, 120, 200), t - ts, 38)
                if t >= WT("ocean") - 0.1: red_x(fr, a[0] * 0.65 + b[0] * 0.35, a[1] * 0.65 + b[1] * 0.35, t - WT("ocean") + 0.1 - 0.12 * i, 50)
        put(fr, "geo_point", [230, 1355], 0, 0, 290, WT("Look") - 0.1, WT("It") - 0.3)
        put(fr, "geo_confused", [230, 1355], 0, 0, 290, WT("It"), WT("Rivers") - 0.3)
    # rivers in, nothing out
    if WT("Rivers") - 0.3 <= t < WT("The", 7) - 0.2:
        if WT("Volga") - 0.1 <= t:
            x, y = scr(cam, 45.0, 52.5); tag(fr, x, y, "VOLGA", (40, 110, 190), t - WT("Volga") + 0.1, 46)
        put(fr, "capt_scope", [230, 1355], 0, 0, 290, WT("Rivers") - 0.2, WT("The", 7) - 0.3)
    # the only exit is up
    if WT("The", 7) - 0.2 <= t < WT("Ships") - 0.3:
        put(fr, "icon_sun", [830, 760], 0, 0, 200, WT("up") - 0.4, WT("Ships") - 0.3, shadow=False)
        for i, (lon, lat) in enumerate(((50.0, 43.5), (51.5, 40.5), (50.4, 38.0))):
            ts = WT("evaporates") - 0.3 + 0.2 * i
            if t >= ts:
                k = eout((t - ts) / 1.6); x, y = scr(cam, lon, lat)
                put(fr, "icon_steam", [x, max(y - 90 * k, 480)], 0, 0, 150, ts, WT("Ships") - 0.3, shadow=False)
        put(fr, "geo_thumbs", [230, 1355], 0, 0, 290, WT("The", 7) - 0.2, WT("Ships") - 0.3)
    # the man-made link
    if WT("Ships") - 0.2 <= t < WT("So") - 0.2:
        tc = WT("VolgaDon") - 0.2
        if tc <= t:
            x, y = scr(cam, *VOLGOGRAD); put(fr, "icon_locks", [x - 30, y + 20], 0, 0, 110, tc, WT("So") - 0.3, shadow=False)
            x, y = scr(cam, 44.0, 49.3); tag(fr, x, y - 60, "VOLGA-DON CANAL", (214, 140, 40), t - tc, 40)
        if WT("reach") - 0.1 <= t:
            ta = t - WT("reach") + 0.1
            x, y = scr(cam, 44.8, 47.4); tag(fr, x, y, "VOLGA", (40, 110, 190), ta, 36)
            x, y = scr(cam, 41.2, 48.2); tag(fr, x, y, "DON", (40, 110, 190), ta, 36)
            x, y = scr(cam, 37.6, 46.2); tag(fr, x + 30, y + 50, "SEA OF AZOV", (60, 120, 200), ta, 36)
        put(fr, "capt_thumbs", [830, 1355], 0, 0, 290, WT("Ships") - 0.1, WT("So") - 0.3, flip=True)
    t0, t1, t2 = WT("reach") - 0.1, WT("VolgaDon") - 0.1, WT("So") - 0.1
    if t0 <= t < t2 + 0.5:                                                   # the barge: Volga, canal, Don, Azov
        u = 0.40 + (UC - 0.40) * ease((t - t0) / (t1 - t0)) if t < t1 else UC + (0.97 - UC) * ease((t - t1) / (t2 - t1))
        a = min(1.0, (t - t0) / 0.3, (t2 + 0.5 - t) / 0.4)
        bx, by = scr(cam, *along(u)); C.sprite_at(fr, BARGE, bx, by + 22 + 4 * math.sin(t * 4), 80, shadow=False, alpha=a, label="barge")
    # why a sea: huge, salty, an old name
    if WT("So") - 0.2 <= t < WT("Even") - 0.2:
        if WT("salty") - 0.3 <= t: put(fr, "icon_salt", [cx + 130, cy + 250], 0, 0, 150, WT("salty") - 0.3, WT("ancient") - 0.3, shadow=False)
        if WT("ancient") - 0.3 <= t:
            k = ease((t - WT("ancient") + 0.3) / 2.5); x, y = scr(cam, 50.8 + 0.8 * k, 40.0)
            C.sprite_at(fr, C.spr("icon_ship"), x, y + 4 * math.sin(t * 3.5), 170, shadow=False, label="ship")
        put(fr, "geo_confused", [230, 1355], 0, 0, 290, WT("So") - 0.1, WT("ancient") - 0.3)
        put(fr, "geo_smug", [230, 1355], 0, 0, 290, WT("ancient"), WT("Even") - 0.3)
    # below sea level
    if WT("Even") - 0.2 <= t < WT("On", 2) - 0.2:
        put(fr, "capt_shock", [830, 1355], 0, 0, 290, WT("Even") - 0.2, WT("On", 2) - 0.3, flip=True)
    # Kara-Bogaz-Gol
    if WT("On", 2) - 0.2 <= t < WT("Five") - 0.2:
        if WT("KaraBogazGol") - 0.1 <= t:
            x, y = scr(cam, *KBG); tag(fr, x, y - 230, "KARA-BOGAZ-GOL", (40, 110, 190), t - WT("KaraBogazGol") + 0.1, 44)
        if WT("pulling") - 0.3 <= t:
            a = scr(cam, STRAIT[0] - 0.35, STRAIT[1]); b = scr(cam, STRAIT[0] + 0.35, STRAIT[1] + 0.05)
            arrow(fr, a, b, (120, 200, 255), ease((t - WT("pulling") + 0.3) / 0.5), w=18, head=44)
        if WT("salt") - 0.3 <= t:
            x, y = scr(cam, 53.9, 41.1); put(fr, "icon_salt", [x, y + 60], 0, 0, 160, WT("salt") - 0.3, WT("Five") - 0.3, shadow=False)
        put(fr, "geo_point", [230, 1355], 0, 0, 290, WT("On", 2) - 0.1, WT("Five") - 0.3)
    # five countries, a sea or a lake, a deal
    if WT("Five") - 0.2 <= t < WT("So", 2) + 0.1:
        if t < WT("Calling") - 0.2:
            for n, p, col in NAMES:
                if t >= WT(n) - 0.1: x, y = scr(cam, *p); tag(fr, x, y, n.upper(), tuple(int(c * 0.8) for c in col), t - WT(n) + 0.1, 32 if n == "Turkmenistan" else 38)
            put(fr, "capt_map", [880, 1355], 0, 0, 290, WT("Five") + 0.5, WT("Calling") - 0.3, flip=True)
        else:
            put(fr, "judge_scroll", [830, 1355], 0, 0, 300, WT("Calling") - 0.2, WT("signed") - 0.3, flip=True)
            put(fr, "judge_gavel", [830, 1355], 0, 0, 300, WT("signed"), WT("So", 2) - 0.3, flip=True)
            put(fr, "geo_confused", [230, 1355], 0, 0, 290, WT("Calling") - 0.2, WT("signed") - 0.3)
            put(fr, "geo_thumbs", [230, 1355], 0, 0, 290, WT("signed"), WT("So", 2) - 0.3)
    # one stubborn fact
    if WT("So", 2) - 0.2 <= t:
        tag(fr, cx, cy - 40, "CASPIAN SEA", (40, 110, 190), t - WT("So", 2) + 0.2, 50)
        if WT("fact") - 0.1 <= t: C.stamp(fr, "LAKE", t - WT("fact") + 0.1, x=cx, y=cy + 170, size=90)
        put(fr, "geo_smug", [230, 1355], 0, 0, 290, WT("So", 2) - 0.1)
        put(fr, "capt_thumbs", [830, 1355], 0, 0, 290, WT("stubborn") - 0.3, flip=True)

def frame(t):
    fr = scene(t); characters(fr, t)
    if WT("lake") - 0.1 <= t < WT("sea") - 0.1: sticker(fr, "THE LARGEST LAKE", "b", t - WT("lake") + 0.1, 1)
    if WT("sea") - 0.1 <= t < WT("Meet") - 0.1: sticker(fr, "...CALLED A SEA?!", "r", t - WT("sea") + 0.1, 1)
    if WT("identity") - 0.1 <= t < WT("Look") - 0.1: sticker(fr, "IDENTITY CRISIS", "y", t - WT("identity") + 0.1, 1)
    if WT("surrounded") - 0.1 <= t < WT("no") - 0.1: sticker(fr, "LAND ALL AROUND", "y", t - WT("surrounded") + 0.1, 1)
    if WT("no") - 0.1 <= t < WT("Rivers") - 0.3: sticker(fr, "NO WAY TO THE OCEAN", "r", t - WT("no") + 0.1, 1)
    if WT("most") - 0.1 <= t < WT("None") - 0.1: sticker(fr, "MOST OF THE WATER", "b", t - WT("most") + 0.1, 1)
    if WT("None") - 0.1 <= t < WT("The", 7) - 0.2: sticker(fr, "NOTHING FLOWS OUT", "r", t - WT("None") + 0.1, 1)
    if WT("up") - 0.1 <= t < WT("Ships") - 0.2: sticker(fr, "THE ONLY EXIT: UP", "y", t - WT("up") + 0.1, 1)
    if WT("artificial") - 0.1 <= t < WT("So") - 0.2: sticker(fr, "MAN-MADE LINK", "y", t - WT("artificial") + 0.1, 1)
    if WT("why") - 0.1 <= t < WT("huge") - 0.1: sticker(fr, "SO WHY 'SEA'?", "r", t - WT("why") + 0.1, 1)
    if WT("huge") - 0.1 <= t < WT("ancient") - 0.1: sticker(fr, "HUGE + SALTY", "b", t - WT("huge") + 0.1, 1)
    if WT("ancient") - 0.1 <= t < WT("Even") - 0.2: sticker(fr, "AN ANCIENT NAME", "y", t - WT("ancient") + 0.1, 1)
    if WT("surface") - 0.2 <= t < WT("On", 2) - 0.2: level_inset(fr, t - WT("surface") + 0.2)
    if WT("lower") - 0.1 <= t < WT("salt") - 0.15: sticker(fr, "EVEN LOWER", "r", t - WT("lower") + 0.1, 1)
    if WT("salt") - 0.1 <= t < WT("Five") - 0.2: sticker(fr, "SALT LEFT BEHIND", "y", t - WT("salt") + 0.1, 1)
    if WT("Five") + 0.5 <= t < WT("Calling") - 0.2: sticker(fr, "FIVE SHORES", "y", t - WT("Five") - 0.5, 1)
    if WT("Calling") - 0.1 <= t < WT("seabed") - 0.1: sticker(fr, "SEA OR LAKE?", "r", t - WT("Calling") + 0.1, 1)
    if WT("seabed") - 0.1 <= t < WT("eighteen") - 0.1: sticker(fr, "WHO GETS WHAT?", "b", t - WT("seabed") + 0.1, 1)
    if WT("eighteen") - 0.1 <= t < WT("special") - 0.1: bigtext(fr, "2018", t - WT("eighteen") + 0.1, 99, y=330, size=160, col=C.YEL)
    if WT("special") - 0.1 <= t < WT("So", 2) - 0.2: sticker(fr, "2018: A SPECIAL STATUS", "g", t - WT("special") + 0.1, 1)
    if WT("leaving", 2) - 0.1 <= t < WT("fact") - 0.1: sticker(fr, "ONE STUBBORN FACT...", "y", t - WT("leaving", 2) + 0.1, 1)
    if WT("fact") - 0.1 <= t: sticker(fr, "THE LARGEST LAKE ON EARTH", "b", t - WT("fact") + 0.1, 1)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("sea"), WT("ocean"), WT("None"), WT("level"), WT("lower"), WT("eighteen"), WT("fact")): s.add("thud", at, 1.0)
    for at in (WT("Caspian"), WT("Europe"), WT("Asia"), WT("Volga"), WT("Canal"), WT("salty"), WT("Greeks"), WT("KaraBogazGol"),
               WT("salt"), WT("Azerbaijan"), WT("Iran"), WT("Kazakhstan"), WT("Russia"), WT("Turkmenistan"), WT("special")): s.add("pop", at, 0.9)
    for at in (WT("crisis"), WT("why")): s.add("boing", at, 0.8)
    s.add("ding", WT("up"), 0.8); s.add("waves", 0.0, 0.3, d=4.0); s.add("waves", WT("Ships") - 0.3, 0.3, d=4.5)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "hazar")

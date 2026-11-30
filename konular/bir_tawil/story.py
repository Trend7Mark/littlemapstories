"""Bir Tawil: "The Only Land No Country Wants". Reference story for the house style.

python story.py              -> out/bir_tawil.mp4
python story.py kare 4 30 93 -> stills + out/kareler.jpg
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, flag, fill, stripes, poly_fill, path_line, river, dot

# ------------------------------------------------------------------ map + words
C.setup_map(18.0, 46.0, 36.0, 8.0, fill_holes=("Egypt",))
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ real shapes (Natural Earth) and the story's lines
G = C.V.countries(["Egypt", "Sudan", "Bir Tawil"])
EG, SD, BTG = G["Egypt"], G["Sudan"], G["Bir Tawil"]
BIRT = np.array(max(getattr(BTG, "geoms", [BTG]), key=lambda p: p.area).exterior.coords)
HAL_INLAND = [(34.084, 22.0), (34.55, 22.28), (35.05, 22.62), (35.42, 22.92), (35.70, 23.16)]   # Halaib's inland edge (1902 line)
HALG = Polygon(HAL_INLAND + [(37.5, 23.16), (37.5, 22.0)]).intersection(EG.union(SD))
HAL = np.array(max(getattr(HALG, "geoms", [HALG]), key=lambda p: p.area).exterior.coords)
BT_C = tuple(BTG.centroid.coords[0]); HAL_C = tuple(HALG.centroid.coords[0])
LINE_1899 = [(24.98, 22.0), (36.89, 22.0)]
south_edge = sorted([tuple(p) for p in BIRT if p[1] < 21.995], key=lambda p: p[0])
LINE_1902 = [(24.98, 22.0), (BIRT[:, 0].min(), 22.0)] + south_edge + [(BIRT[:, 0].max(), 22.0)] + HAL_INLAND
L99, L02 = (60, 44, 40), (52, 110, 200)
U = unary_union([EG, SD, BTG]).buffer(0)
NORTH = U.intersection(box(0, 22.0, 60, 40)).difference(HALG.buffer(0.002))
SOUTH = U.intersection(box(0, 0, 60, 22.0)).difference(BTG.buffer(0.002))
EGC, SDC, NONE = (222, 118, 40), (64, 145, 62), (238, 214, 150)
CAIRO, KHART = (31.24, 30.04), (32.53, 15.59)
TOWNS = [(35.59, 23.13), (36.40, 22.37), (36.62, 22.21)]
NILE = [(30.40, 31.45), (30.62, 31.00), (31.00, 30.50), (31.23, 30.05), (31.25, 29.50), (30.95, 28.80), (30.75, 28.10), (31.18, 27.18), (31.69, 26.56),
        (32.30, 26.10), (32.73, 26.16), (32.64, 25.69), (32.87, 24.98), (32.90, 24.09)]
NILE_D2 = [(31.23, 30.05), (31.40, 30.60), (31.80, 31.50)]
NASSER = [(32.90, 23.97), (32.75, 23.55), (32.45, 23.15), (32.05, 22.75), (31.63, 22.34), (31.35, 21.80), (31.00, 21.20)]
NILE_S = [(31.00, 21.20), (30.60, 20.60), (30.45, 19.90), (30.48, 19.17), (31.10, 18.70), (31.85, 18.55), (32.60, 18.90), (33.33, 19.53), (33.70, 18.60),
          (33.98, 17.70), (33.43, 16.69), (32.53, 15.60)]
def rivers(fr, cam):
    for P, w in ((NILE, 5), (NILE_D2, 4), (NILE_S, 5), (NASSER, 11)): river(fr, cam, P, w)

def owners(t):
    """(halaib colour, bir tawil colour) in each story state; None before the countries are introduced"""
    if t < WT("Egypt") - 0.1: return None
    h, b = EGC, NONE
    if WT("straight") <= t < WT("Up"): h, b = EGC, SDC          # line 1 (1899)
    if WT("Up") <= t: h = SDC                                   # line 2 (1902)
    if WT("Down") <= t: b = EGC
    if WT("says") - 0.1 <= t < WT("says", 2) - 0.1: h, b = EGC, SDC     # Egypt's reading
    if WT("says", 2) - 0.1 <= t < WT("problem", 2): h, b = SDC, EGC     # Sudan's reading
    if WT("problem", 2) <= t < WT("point"):                              # the trap, acted out
        b = EGC if t >= WT("claims", 2) else NONE; h = SDC if t >= WT("loses") else EGC
    if t >= WT("point"): h, b = "both", NONE
    return h, b

# ------------------------------------------------------------------ camera (lon, lat, span = width in degrees)
K = C.K
WIDE = (31.6, 22.6, 19.0); BTV = (33.65, 21.9, 2.4); MID = (33.6, 22.3, 8.0); BOTH = (34.7, 22.35, 4.6); CK = (31.8, 22.6, 18.0)
C.KEYS[:] = [K(0.0, (31.6, 22.6, 20.0), "lin"), K(WT("Free") - 0.4, WIDE, "lin"), K(WT("Free") + 0.6, BTV, "ease"), K(WT("Egypt") - 0.4, (33.65, 21.9, 2.2), "lin"),
          K(WT("Egypt") + 0.4, MID, "ease"), K(WT("wrong"), (33.6, 22.3, 7.6), "lin"), K(WT("Line") - 0.2, CK, "ease"), K(WT("Done") + 0.3, (31.6, 22.6, 17.0), "lin"),
          K(WT("1902") + 0.3, (32.8, 22.4, 11.0), "ease"), K(WT("swaps"), (33.2, 22.4, 9.5), "lin"), K(WT("Up") - 0.1, BOTH, "ease"), K(WT("says") - 0.6, (34.7, 22.35, 4.3), "lin"),
          K(WT("says") + 0.4, CK, "ease"), K(WT("problem", 2) - 0.2, (31.8, 22.6, 17.0), "lin"), K(WT("problem", 2) + 0.6, BOTH, "ease"), K(WT("point") - 0.2, (34.7, 22.35, 4.3), "lin"),
          K(WT("point") + 0.6, MID, "ease"), K(WT("adventurers") - 0.2, (33.6, 22.3, 7.6), "lin"), K(WT("adventurers") + 0.7, (33.65, 21.9, 2.0), "ease"),
          K(WT("two", 7) - 0.3, (33.65, 21.9, 1.8), "lin"), K(WT("two", 7) + 0.8, MID, "ease"), K(TOTAL + 5, (33.6, 22.3, 7.4), "lin")]

# ------------------------------------------------------------------ the map scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]; rivers(fr, cam)
    ow = owners(t)
    if ow:
        a = 0.72 * ease((t - WT("Egypt") + 0.1) / 0.5); hc, bc = ow
        fill(fr, cam, NORTH, EGC, a); fill(fr, cam, SOUTH, SDC, a * ease((t - WT("Sudan") + 0.1) / 0.5))
        if hc == "both": stripes(fr, cam, HALG, EGC, SDC, 0.8)
        else: fill(fr, cam, HALG, hc, a)
        if bc == NONE: poly_fill(fr, cam, BIRT, (240, 200, 90), 0.45 + 0.15 * math.sin(t * 5), hatch=True)
        else: fill(fr, cam, BTG, bc, min(1, a + 0.15))
    else:
        poly_fill(fr, cam, BIRT, (240, 200, 90), 0.5 + 0.2 * math.sin(t * 5), hatch=True)
    C.outline(fr, cam, BTG, 4)
    t99, t02 = WT("straight"), WT("wiggly")
    if t >= t99 - 0.2:
        g = 0.85 if WT("says") - 0.1 <= t < WT("says", 2) - 0.1 else 0.0
        path_line(fr, cam, LINE_1899, L99, prog=ease((t - t99 + 0.2) / 2.6), w=9, glow=g)
    if t >= t02 - 0.2:
        g = 0.85 if WT("says", 2) - 0.1 <= t < WT("problem", 2) else 0.0
        path_line(fr, cam, LINE_1902, L02, prog=ease((t - t02 + 0.2) / 2.4), w=9, dash=True, glow=g)
    if WT("coast") - 0.1 <= t < WT("towns"):          # Halaib's coast lights up
        P = sorted([p for p in HAL if p[1] > 22.004 and tuple(p) not in set(HAL_INLAND)], key=lambda p: p[1])
        if len(P) > 1:
            from PIL import Image, ImageDraw, ImageFilter
            Q = [scr(cam, lo, la) for lo, la in P]; g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(Q, fill=(80, 220, 255, 230), width=26)
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(fr).line(Q, fill=(255, 255, 255, 255), width=6)
    if WT("towns") - 0.1 <= t < WT("says") - 0.3:
        for j, p in enumerate(TOWNS):
            k = eback((t - WT("towns") - 0.12 * j) / 0.3)
            if k > 0.05: x, y = scr(cam, *p); dot(fr, x, y, 13 * k)
    # names
    x, y = scr(cam, *BT_C)
    if t >= WT("Bir") - 0.1: tag(fr, x - 60, y + 95, "BIR TAWIL", (150, 110, 40), t - WT("Bir"), 42)
    if t >= WT("Halaib") - 0.1:
        hx, hy = scr(cam, *HAL_C); tag(fr, hx + 110, hy + 60, "HALAIB", (110, 90, 80), t - WT("Halaib"), 40)
    if t < WT("Free") + 0.6 or WT("takers", 2) - 0.2 <= t:
        k = 1 + 0.15 * abs(math.sin(t * 4)); put(fr, "icon_map_pin", BT_C, 0, -10, 110 * k, 0.2 if t < WT("This") else WT("takers", 2) - 0.2, WT("Free") + 0.4 if t < WT("This") else 1e9, shadow=False)
    # capitals: officials with flags and landmarks
    cx, cy = scr(cam, *CAIRO); kx, ky = scr(cam, *KHART)
    if ky > 1320: kx, ky = 790, 1340          # Khartoum is below the safe zone: the Sudanese official stands just above the captions
    if t < WT("Free") - 0.3 or WT("Line") - 0.4 <= t < WT("1902") + 0.3 or WT("says") <= t < WT("problem", 2) + 0.3:
        put(fr, "icon_pyramids", [cx - 120, cy + 10], 0, 0, 90, 0.0, shadow=False); put(fr, "icon_palace", [kx - 120, ky + 10], 0, 0, 80, 0.0, shadow=False)
    if t < WT("Free") - 0.3 or WT("says") <= t < WT("problem", 2) + 0.3:
        flag(fr, cx + 70, cy, "egypt", 0.9); flag(fr, kx + 70, ky, "sudan", 0.9)
        if t < WT("Free"):
            e = put(fr, "egypt_no", [cx, cy], -10, 10, 230, 0.4, WT("Free") - 0.3); s = put(fr, "sudan_no", [kx, ky], -10, 10, 230, 0.6, WT("Free") - 0.3)
            if e: bubble(fr, e[0], e[1] - 40, "NO!", t - WT("not"), burst=True)
            if s: bubble(fr, s[0] + 150, s[1] + 50, "NO!", t - WT("not") - 0.15, burst=True)
        else:
            egp = "egypt_map" if t < WT("says", 2) else "egypt_angry"; sdp = "sudan_angry" if t < WT("says", 2) else "sudan_map"
            e = put(fr, egp, [cx, cy], -10, 10, 240, WT("says"), WT("problem", 2)); s = put(fr, sdp, [kx, ky], -10, 10, 240, WT("says") + 0.2, WT("problem", 2))
            if e and t < WT("says", 2): bubble(fr, e[0], e[1] - 40, "LINE ONE COUNTS!", t - WT("says"), size=38)
            if s and WT("Sudanese") <= t < WT("says", 2): bubble(fr, s[0] + 150, s[1] + 50, "HEY!", t - WT("Sudanese"), burst=True)
            if s and t >= WT("says", 2): bubble(fr, s[0] + 120, s[1] + 50, "NO, LINE TWO!", t - WT("says", 2), size=38)
            if e and t >= WT("Egyptian", 2): bubble(fr, e[0], e[1] - 40, "HEY!", t - WT("Egyptian", 2), burst=True)
    if WT("Egypt") - 0.2 <= t < WT("wrong"):        # 'Egypt doesn't want it. Sudan doesn't want it.'
        e = put(fr, "egypt_no", BT_C, -250, -40, 250, WT("Egypt") - 0.2, WT("wrong")); s = put(fr, "sudan_no", BT_C, 230, 330, 250, WT("Sudan") - 0.2, WT("wrong"))
        if e: bubble(fr, e[0], e[1] - 40, "NOPE", t - WT("Egypt"), burst=True, size=38)
        if s: bubble(fr, s[0], s[1] - 40, "NOPE", t - WT("Sudan"), burst=True, size=38)
    if WT("takers") - 0.2 <= t < WT("Egypt") - 0.2:  # a camel walks past: no takers
        u = ease((t - WT("takers") + 0.2) / 1.6); x2, y2 = scr(cam, *BT_C); C.sprite_at(fr, C.spr("icon_camel"), W * (1.15 - 1.3 * u), y2 + 160, 170)
    if WT("Line") - 0.4 <= t < WT("1902") + 0.3:     # line one: the surveyor
        flag(fr, cx + 70, cy, "uk", 0.9)
        put(fr, "surveyor_map", [cx, cy], -10, 10, 230, WT("Line") - 0.3, t99 - 0.2)
        if WT("grab") <= t < t99: put(fr, "icon_pencil", [cx + 110, cy - 60], 0, 0, 110, WT("grab"), t99 - 0.1, shadow=False)
        if t >= t99 - 0.2:
            lo = LINE_1899[0][0] + (LINE_1899[1][0] - LINE_1899[0][0]) * ease((t - t99 + 0.2) / 2.6)
            put(fr, "surveyor_draw", (lo, 22.0), 0, 8, 240, t99 - 0.1, WT("1902") + 0.3)
    if WT("1902") <= t < WT("Up") - 0.2:             # line two: the tribes
        p = put(fr, "surveyor_point", (29.6, 22.0), 0, 8, 240, WT("look") - 0.2, WT("Up") - 0.3)
        if p and WT("Hmm") <= t < WT("wiggly"): bubble(fr, p[0] + 40, p[1] - 40, "HMM...", t - WT("Hmm"), size=40)
        put(fr, "nomad", BT_C, -40, 40, 220, WT("tribes") - 0.1, WT("Up") - 0.3); put(fr, "icon_tent", BT_C, 90, 10, 90, WT("tribes"), WT("Up") - 0.3, shadow=False)
        put(fr, "icon_camel", HAL_C, 30, 30, 130, WT("tribes") + 0.2, WT("Up") - 0.3, shadow=False)
    if WT("Halaib") <= t < WT("trap"):
        hx, hy = scr(cam, *HAL_C); tag(fr, hx + 110, hy + 130, "TO SUDAN", SDC, t - WT("Sudan", 2), 38)
    if WT("Egypt", 2) - 0.2 <= t < WT("trap"): tag(fr, x - 60, y - 80, "TO EGYPT", EGC, t - WT("Egypt", 2), 38)
    if WT("problem", 2) <= t < WT("point"):
        if t >= WT("claims", 2): bubble(fr, x, y - 110, "MINE?", t - WT("claims", 2))
        if t >= WT("loses"): hx, hy = scr(cam, *HAL_C); red_x(fr, hx, hy, t - WT("loses"), 70)
    if WT("point") <= t < WT("adventurers"):
        e = put(fr, "egypt_no", BT_C, -250, -40, 250, WT("point") + 0.3, WT("adventurers") - 0.2); s = put(fr, "sudan_no", BT_C, 230, 330, 250, WT("point") + 0.5, WT("adventurers") - 0.2)
        if e: bubble(fr, e[0], e[1] - 40, "THAT'S YOURS!", t - WT("yours") + 0.4, burst=True, size=36)
        if s: bubble(fr, s[0], s[1] - 40, "THAT'S YOURS!", t - WT("yours") + 0.2, burst=True, size=36)
    if WT("adventurers") <= t:
        name = "adventurer_crown" if t >= WT("crowned") else "adventurer_flag"
        put(fr, name, BT_C, -50, 30, 300, WT("shown"), bob=t >= WT("crowned"))
        for j, (dx, dy) in enumerate(((120, 10), (230, -20), (40, -70))):
            put(fr, "icon_flagpole", BT_C, dx, dy, 150, WT("planted") + 0.22 * j, shadow=False)
    # ---- the map reacts: faces on the countries (Figma face set)
    pxd = cam.s * C.MAP["K"]
    def mface(p, expr, t0, t1, scale=1.0, lo=70, hi=150, dy=0):
        if t0 <= t < t1:
            x, y = scr(cam, *p); C.face(fr, x, y + dy, max(lo, min(hi, pxd * 0.9 * scale)), expr, t - t0)
    mface((28.3, 28.2), "smug", 0.3, WT("Free") - 0.3, 2.2); mface((29.8, 18.2), "smug", 0.5, WT("Free") - 0.3, 2.2)   # hook: both refuse
    mface(BT_C, "sad", WT("Free") + 0.6, WT("Egypt") - 0.2, 0.6, 90, 170)                                              # free land... nobody wants it
    mface(BT_C, "shocked", WT("wrong"), WT("lines") - 0.1, 0.6, 80, 130, dy=-130)                                     # what's wrong with it? nothing
    mface(HAL_C, "happy", WT("coast") - 0.1, WT("says") - 0.3, 0.5, 80, 120, dy=-110)                                 # Halaib: coast, towns
    mface(BT_C, "sad", WT("rocks", 2) - 0.2, WT("says") - 0.3, 0.5, 80, 120, dy=-120)                                 # Bir Tawil: rocks
    mface((33.6, 23.7), "worried", WT("problem", 2) + 0.4, WT("point"), 0.4, 80, 120); mface((33.6, 20.7), "worried", WT("problem", 2) + 0.6, WT("point"), 0.4, 80, 120)
    mface(BT_C, "sad", WT("yours") - 0.4, WT("adventurers") - 0.2, 0.6, 80, 130, dy=-130)                              # "that's yours"
    return fr

def frame(t):
    fr = scene(t)
    if t < WT("Free") - 0.2: bigtext(fr, "WHO WANTS IT?", t - 0.3, WT("Free") - 0.5, y=920, size=96)
    if WT("Free") <= t < WT("This") - 0.1: sticker(fr, "FREE LAND", "y", t - WT("Free"), 1)
    if WT("catch") <= t < WT("This") - 0.1: sticker(fr, "NO CATCH", "g", t - WT("catch"), 2)
    if WT("nobody") <= t < WT("This") - 0.1: sticker(fr, "NOBODY WANTS IT", "r", t - WT("nobody"), 3)
    if WT("thousand") - 0.3 <= t < WT("Egypt") - 0.2:
        v = int(2060 * eout((t - WT("thousand") + 0.3) / 0.9)); bigtext(fr, f"{v:,} km²", t - WT("thousand") + 0.3, 99, y=360, size=104, col=C.YEL)
        if t >= WT("rocks"): sticker(fr, "SAND + ROCKS", "y", t - WT("rocks"), 2)
        if t >= WT("takers"): sticker(fr, "0 TAKERS", "r", t - WT("takers"), 3)
    if WT("Nobody", 2) <= t < WT("wrong") - 0.1: stamp(fr, "NO OWNER", t - WT("Nobody", 2), x=330, y=1180)
    if WT("Nothing") <= t < WT("problem") - 0.1: sticker(fr, "NOTHING!", "g", t - WT("Nothing"), 1)
    if WT("lines") <= t < WT("Line") - 0.2: bigtext(fr, "2 LINES", t - WT("lines"), 99, size=150)
    bigtext(fr, "1899", t - WT("1899") + 0.1, 2.4); bigtext(fr, "1902", t - WT("1902") + 0.1, 2.4)
    for i, (w, st) in enumerate((("Simple", "b"), ("Neat", "g"), ("Done", "y"))):
        if WT(w) <= t < WT("Line", 2) - 0.2: sticker(fr, w.upper() + ".", st, t - WT(w), 1 + i)
    if WT("wiggly") <= t < WT("swaps") - 0.1: sticker(fr, "WIGGLY LINE", "b", t - WT("wiggly"), 1)
    if WT("trap") <= t < WT("ten") - 0.1: sticker(fr, "THE TRAP", "r", t - WT("trap"), 1)
    if WT("ten") - 0.1 <= t < WT("coast") - 0.1:
        bigtext(fr, "×10", t - WT("ten") + 0.1, 99, y=340, size=130, col=C.YEL)
        for i in range(10):
            ds = t - WT("ten") - 0.07 * i
            if ds > 0: C.mini_shape(fr, BIRT, BT_C, 160 + (i % 5) * 175, 1160 + (i // 5) * 130, 175 * eback(ds / 0.25))
    if WT("coast") <= t < WT("says") - 0.3: sticker(fr, "+ A COAST", "b", t - WT("coast"), 1)
    if WT("towns") <= t < WT("says") - 0.3: sticker(fr, "+ TOWNS", "g", t - WT("towns"), 2)
    if WT("rocks", 2) - 0.3 <= t < WT("says") - 0.3: sticker(fr, "BIR TAWIL: ROCKS", "y", t - WT("rocks", 2) + 0.3, 3)
    if WT("problem", 2) <= t < WT("either") - 0.1: sticker(fr, "SEE THE PROBLEM?", "y", t - WT("problem", 2), 1)
    if WT("loses") <= t < WT("point") - 0.2: sticker(fr, "CLAIM IT = LOSE HALAIB", "r", t - WT("loses"), 1)
    if WT("recognised") <= t < WT("two", 7) - 0.2: stamp(fr, "NOT RECOGNISED", t - WT("recognised"), y=560)
    if WT("even") <= t < WT("two", 7) - 0.2: stamp(fr, "NOT EVEN A LITTLE", t - WT("even"), y=1230, size=60, rot=8)
    if t >= WT("two", 7): sticker(fr, "2 LINES", "b", t - WT("two", 7), 1)
    if t >= WT("two", 8): sticker(fr, "2 TRIANGLES", "y", t - WT("two", 8), 2)
    if t >= WT("nobody", 3) - 0.4: sticker(fr, "0 OWNERS", "r", t - WT("nobody", 3) + 0.4, 3)
    if t >= WT("takers", 2) - 0.1:
        x, y = scr(C.NOW["cam"], *BT_C); bubble(fr, x - 290, y - 10, "ANY TAKERS?", t - WT("takers", 2) + 0.1, size=44)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("not"), WT("not") + 0.15, WT("Egypt"), WT("Sudan"), WT("Sudanese"), WT("Egyptian", 2), WT("yours") - 0.4, WT("yours") - 0.2): s.add("boing", at, 0.9)
    for at in (WT("Free"), WT("catch"), WT("nobody"), WT("rocks"), WT("takers"), WT("Nothing"), WT("lines"), WT("1899"), WT("Simple"), WT("Neat"), WT("Done"), WT("1902"),
               WT("trap"), WT("coast"), WT("towns"), WT("rocks", 2), WT("loses"), WT("two", 7), WT("two", 8), WT("nobody", 3) - 0.4): s.add("thud", at)
    for at in (WT("Nobody", 2), WT("recognised"), WT("even")): s.add("thud", at, 1.3)
    for i in range(10): s.add("pop", WT("ten") + 0.07 * i, 0.5)
    for j in range(3): s.add("pop", WT("planted") + 0.22 * j, 0.8)
    s.add("scratch", WT("straight") - 0.2, d=2.6); s.add("scratch", WT("wiggly") - 0.2, d=2.4); s.add("ding", WT("trap")); s.add("ding", WT("takers", 2), 0.8)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "bir_tawil")

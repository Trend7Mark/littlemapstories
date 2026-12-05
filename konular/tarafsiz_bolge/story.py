"""The Saudi-Iraqi Neutral Zone: "The Diamond That Belonged to Nobody". Python living look (the channel standard).

The diamond's corners (sources in metin.txt):
  E  junction of Wadi al-Aujah with Al-Batin: 29 06' 04.5" N, 46 33' 18.9" E (1975 Baghdad minutes, UNTS vol. 1638;
     IBS 111 gives 29 06' 05" / 46 33' 19")
  N  Al-Amghar: 29 27' 23.35" N, 45 29' 58.14" E (same minutes)
  W  Bir Ansab: 29 11.9' N, 44 43.3' E (US State Dept. Guidance Bulletin 4, 1992: "western vertex of former Neutral Zone")
  S  Al-Wuqubah: no published coordinate found. It lies on the straight line from E through the 1981 turning point
     29 03.7' N, 46 25.6' E (same bulletin), and the 1981 line E - turning point - W splits the zone into two equal
     areas (1981 treaty, agreed minutes I.1). Solving for that gives S ~ 28 45.9' N, 45 27.7' E.

python story.py              -> out/tarafsiz_bolge.mp4 (4 processes)
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from shapely.geometry import Polygon
from PIL import Image, ImageDraw
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, poly_fill, path_line

C.setup_map(33.0, 57.0, 35.5, 21.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ the diamond (lon, lat)
def dms(d, m, s=0.0): return d + m / 60 + s / 3600
E = (dms(46, 33, 18.9), dms(29, 6, 4.5)); NV = (dms(45, 29, 58.14), dms(29, 27, 23.35)); WV = (dms(44, 43.3), dms(29, 11.9))
P81 = (dms(46, 25.6), dms(29, 3.7))                      # 1981 turning point on the line E - Al-Wuqubah
SV = tuple(np.array(E) + 8.5 * (np.array(P81) - np.array(E)))   # Al-Wuqubah (equal-area solution, see above)
DIAM = Polygon([E, NV, WV, SV]); DIA = np.array(DIAM.exterior.coords)
DRAW = [WV, NV, E, SV, WV]                               # the pencil goes round this way
HALF_N = Polygon([E, NV, WV, P81]); HALF_S = Polygon([E, P81, WV, SV])
CUT = [E, P81, WV]
DC = (DIAM.centroid.x, DIAM.centroid.y)

G = C.V.countries(["Saudi Arabia", "Iraq", "Kuwait"])
SA = G["Saudi Arabia"].difference(DIAM).buffer(0); IQ = G["Iraq"].difference(DIAM).buffer(0); KW = G["Kuwait"].difference(DIAM).buffer(0)
SAC, IQC, KWC, NOC = (64, 150, 84), (200, 86, 56), (150, 136, 176), (240, 200, 90)
# the 1922 Iraq - Najd line west of the diamond (Natural Earth's border, from Bir Ansab to the Jordan tripoint)
_b = G["Iraq"].boundary.intersection(G["Saudi Arabia"].buffer(0.01))
_pts = sorted([c for g in getattr(_b, "geoms", [_b]) for c in g.coords if c[0] < WV[0] - 0.01], key=lambda c: -c[0])
LINE22 = [WV] + _pts
UQAIR = (50.21, 25.65)

# ------------------------------------------------------------------ camera (lon, lat, span in degrees across the screen)
K = C.K
DI = (DC[0], DC[1] - 0.15, 3.4)          # the diamond, characters around it
DI2 = (DC[0], DC[1] - 0.15, 3.0)
MID = (DC[0], DC[1] - 0.1, 5.2)          # the desert around it
WIDE = (44.6, 29.4, 13.5)                # Saudi Arabia and Iraq
UQ = (50.0, 26.15, 4.2)                  # Uqair
LINEV = (43.0, 29.9, 10.0)               # the 1922 line
def hop(w, n, a, b, d=0.7, lead=0.1):
    t = WT(w, n) - lead; return [K(t, (a[0], a[1], a[2] * 0.96), "lin"), K(t + d, b, "ease")]
C.KEYS[:] = [K(0.0, (DI[0], DI[1], DI[2] * 1.08), "lin"),
    *hop("This", 1, DI, WIDE, 1.0, 0.3), *hop("Except", 1, WIDE, DI2, 0.9),
    *hop("Back", 1, DI2, MID, 0.9), *hop("meeting", 1, MID, UQ, 1.2, 0.4), *hop("drew", 2, UQ, LINEV, 1.0, 0.3),
    *hop("between", 1, LINEV, DI, 0.9, 0.2), *hop("It", 2, DI, DI2, 0.8), *hop("Then", 2, DI2, DI, 0.8),
    *hop("Finally", 1, DI, DI2, 0.8), *hop("land", 1, DI2, MID, 1.4, 0.3),
    K(TOTAL + 5, (MID[0], MID[1], MID[2] * 1.06), "lin")]
C.LIVE["punches"] = [WT("nobody"), WT("border", 2), WT("diamond", 2), WT("forts"), WT("country"), WT("T"), WT("half"), WT("deleted"), WT("two", 2)]

def lerp(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
def along(P, u):
    """point at fraction u along a lon/lat polyline"""
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P[:-1], P[1:])]; d = u * sum(L)
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if d <= l: return lerp(a, b, d / max(l, 1e-9))
        d -= l
    return P[-1]

# ------------------------------------------------------------------ the map scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    no_borders = WT("Back") - 0.1 <= t < WT("drew", 2) - 0.2           # back then: no lines at all
    split = t >= WT("half") - 0.1
    # owners: on with the names, washed out "back then", back with the pencil
    k = 0.0
    if WT("Saudi") - 0.2 <= t < WT("Back") + 0.5: k = ease((t - WT("Saudi") + 0.2) / 0.5) * (1 - ease((t - WT("Back") + 0.1) / 0.6))
    elif t >= WT("drew", 2) - 0.2: k = ease((t - WT("drew", 2) + 0.2) / 0.8)
    if k > 0.01:
        ki = k if t >= WT("Iraq") - 0.2 or t > WT("Back") else k * ease((t - WT("Iraq") + 0.2) / 0.5)
        fill(fr, cam, SA, SAC, 0.66 * k); fill(fr, cam, KW, KWC, 0.46 * k); fill(fr, cam, IQ, IQC, 0.66 * ki)
    # the diamond
    t_hook, t_left = WT("drew"), WT("left")
    if not no_borders:
        if t < WT("This"):                                             # the hook: drawn by the pencil
            u = ease((t - t_hook + 0.1) / 1.6)
            if t >= WT("nobody") - 0.2: poly_fill(fr, cam, DIA, NOC, (0.45 + 0.12 * math.sin(t * 5)) * ease((t - WT("nobody") + 0.2) / 0.4), hatch=True)
            if u > 0: path_line(fr, cam, DRAW, (214, 48, 40), prog=u, w=9)
        elif t < WT("drew", 2) - 0.2 or t >= WT("left") - 0.1:
            if t >= WT("drew", 2) - 0.2 and t < t_left + 0.9:          # 1922: drawn again at Uqair's word
                u = ease((t - t_left + 0.1) / 1.0)
                if u > 0.98: poly_fill(fr, cam, DIA, NOC, 0.5, hatch=True)
                if u > 0: path_line(fr, cam, DRAW, (214, 48, 40), prog=u, w=9)
            elif not split:
                poly_fill(fr, cam, DIA, NOC, 0.45 + 0.12 * math.sin(t * 5), hatch=True)
            else:                                                      # 1981: cut in half
                k = ease((t - WT("half") + 0.1) / 0.6)
                poly_fill(fr, cam, DIA, NOC, 0.5 * (1 - k), hatch=True)
                fill(fr, cam, HALF_N, IQC, 0.66 * k); fill(fr, cam, HALF_S, SAC, 0.66 * k)
                Q = [scr(cam, *p) for p in DIA]; d = ImageDraw.Draw(fr)
                for i in range(len(Q) - 1):                            # the old diamond, dashed
                    a_, b_ = Q[i], Q[i + 1]
                    for j in range(0, 20, 2): d.line((lerp(a_, b_, j / 20), lerp(a_, b_, (j + 1) / 20)), fill=C.INK + (200,), width=4)
                path_line(fr, cam, CUT, (214, 48, 40), w=8)
    if WT("drew", 2) - 0.2 <= t:                                       # the 1922 line from Bir Ansab westwards
        u = ease((t - WT("drew", 2) + 0.1) / 1.3)
        if u > 0 and t < WT("half") - 0.1: path_line(fr, cam, LINE22, (214, 48, 40), prog=u, w=8)
    if WT("cut", 2) - 0.1 <= t < WT("half") - 0.1:                     # the scissors' cut, as it goes
        u = ease((t - WT("cut", 2) + 0.1) / 1.2); path_line(fr, cam, CUT, (214, 48, 40), prog=u, w=8, dash=True)
    return fr

def characters(fr, t):
    cam = C.NOW["cam"]; x0, y0 = scr(cam, *DC)
    # hook: a pencil draws the diamond, then a herder shrugs inside it
    if t < WT("This") - 0.2:
        u = ease((t - WT("drew") + 0.1) / 1.6)
        if t < WT("And") + 0.2:
            px, py = scr(cam, *along(DRAW, u)); C.sprite_at(fr, C.spr("icon_pencil").rotate(180), px + 44, py + 2, 170, shadow=False)   # point down on the line, eraser up
        p = put(fr, "herder_shrug", DC, 0, 70, 250, WT("nobody") - 0.3, WT("This") - 0.3)
        if p: bubble(fr, p[0], p[1], "WHOSE IS THIS?", t - WT("nobody") - 0.1, size=40)
    # 'Except, right here, there was no border.'
    if WT("Except") <= t < WT("Back") - 0.2:
        put(fr, "herder_point", NV, -40, 40, 230, WT("right") - 0.1, WT("Back") - 0.3, flip=True)
    # back then: nomads, tents, camels, wells
    if WT("Back") <= t < WT("So") - 0.1:
        put(fr, "icon_tent", (44.15, 29.95), 0, 0, 90, WT("desert", 2) - 0.2, WT("So") - 0.3, shadow=False)
        put(fr, "icon_camel", (46.95, 29.8), 0, 0, 120, WT("nomads") - 0.2, WT("So") - 0.3, shadow=False)
        if t < WT("A", 2) - 0.1:                                        # the herder walks from one side to the other
            u = ease((t - WT("from") + 0.2) / 1.4)
            pos = lerp((44.3, 28.7), (45.3, 29.5), u)
            put(fr, "herder_walk", pos, 0, 0, 230, WT("Bedouin") - 0.2, WT("A", 2) - 0.1)
            put(fr, "icon_sheep", pos, -130, 10, 90, WT("tribes"), WT("A", 2) - 0.1, shadow=False)
        else:
            p = put(fr, "herder_shrug", (45.3, 29.5), 0, 0, 230, WT("A", 2) - 0.1, WT("So") - 0.3)
            if p and t >= WT("cut"): bubble(fr, p[0], p[1], "HUH?", t - WT("cut"), burst=True)
        put(fr, "icon_well", (46.45, 28.75), 0, 0, 110, WT("wells") - 0.1, WT("So") - 0.3, shadow=False)
        put(fr, "girl_jug", (46.0, 28.7), 0, 0, 210, WT("wells") + 0.1, WT("So") - 0.3)
        if WT("line") - 0.1 <= t:                                      # a line would cut them off
            u = ease((t - WT("line") + 0.1) / 0.6); path_line(fr, cam, [(44.3, 29.18), (46.9, 29.06)], (214, 48, 40), prog=u, w=9)
    # Uqair: the meeting
    if WT("meeting") <= t < WT("drew", 2) + 0.3:
        x_, y_ = scr(cam, *UQAIR); tag(fr, x_ + 30, y_ - 230, "UQAIR", (150, 110, 70), t - WT("Uqair"), 44)
        n = put(fr, "najd_folded", UQAIR, -250, 80, 240, WT("Uqair") - 0.1, WT("drew", 2) + 0.2)
        i = put(fr, "iraq_scratch", UQAIR, 230, 140, 240, WT("Uqair") + 0.1, WT("drew", 2) + 0.2)
        b = put(fr, "brit_pencil", UQAIR, -20, 170, 260, WT("British") - 0.1, WT("drew", 2) + 0.2)
    # the British official draws the line and the diamond
    if WT("drew", 2) <= t < WT("rules") - 0.2:
        if t < WT("left") - 0.1:
            u = ease((t - WT("drew", 2) + 0.1) / 1.3); tip = along(LINE22, u)
        else:
            u = ease((t - WT("left") + 0.1) / 1.0); tip = along(DRAW, u)
        if t < WT("neutral") - 0.1:
            put(fr, "brit_draw", tip, -55, 70, 230, WT("drew", 2), WT("neutral") - 0.2)
        else:
            p = put(fr, "brit_folded", WV, -90, 60, 240, WT("neutral") - 0.1, WT("rules") - 0.3)
    # the rules
    if WT("rules") - 0.1 <= t < WT("It", 2) - 0.2:
        put(fr, "herder_point", SV, -70, 150, 230, WT("Herders") - 0.1, WT("It", 2) - 0.3)
        put(fr, "girl_jug", E, -30, 70, 210, WT("both") - 0.1, WT("No", 2) - 0.2, flip=True)
        put(fr, "icon_well", DC, -40, 40, 110, WT("wells", 2) - 0.1, WT("No", 2) - 0.45, shadow=False)
        put(fr, "icon_sheep", DC, 150, 50, 90, WT("pastures") - 0.1, WT("It", 2) - 0.3, shadow=False)
        if WT("No", 2) <= t:
            put(fr, "icon_fort", DC, -40, 40, 120, WT("No", 2) - 0.1, WT("It", 2) - 0.3, shadow=False)
            if t >= WT("forts"): red_x(fr, x0 - 40, y0 - 20, t - WT("forts"), 60)
    # almost sixty years: life goes on
    if WT("It", 2) - 0.1 <= t < WT("Then", 2) - 0.2:
        put(fr, "icon_tent", DC, -150, 40, 90, WT("stayed") - 0.1, WT("Then", 2) - 0.3, shadow=False)
        put(fr, "icon_camel", DC, 130, 50, 120, WT("way") - 0.1, WT("Then", 2) - 0.3, shadow=False)
        put(fr, "herder_walk", SV, -40, 150, 220, WT("stayed"), WT("It", 3) - 0.2)
        if WT("It", 3) - 0.1 <= t:
            x, y = scr(cam, *DC); tag(fr, x, y - 60, "NT", (150, 110, 40), t - WT("N"), 60)
    # 1981: the cut
    if WT("Then", 2) - 0.1 <= t < WT("Finally") - 0.2:
        put(fr, "delegates_shake", SV, -40, 160, 240, WT("neighbours") - 0.1, WT("But") - 0.2)
        if WT("cut", 2) - 0.1 <= t < WT("But"):
            u = ease((t - WT("cut", 2) + 0.1) / 1.2); px, py = scr(cam, *along(CUT, u)); C.sprite_at(fr, C.spr("icon_scissors"), px, py + 60, 130, shadow=False)
        if WT("But") <= t:
            p = put(fr, "clerk_shh", SV, -40, 160, 240, WT("But") + 0.25, WT("Finally") - 0.3)
            if p and t >= WT("didn't"): bubble(fr, p[0], p[1], "SHHH...", t - WT("didn't"))
    # 1991: the papers go to the UN
    if WT("Finally") - 0.1 <= t < WT("1993") - 0.3 - 0.1:
        p = put(fr, "clerk_envelope", SV, -40, 160, 240, WT("papers") - 0.2, WT("1993") - 0.3 - 0.3)
        if WT("reached") - 0.1 <= t and p:
            u = eout((t - WT("reached") + 0.1) / 1.2); C.sprite_at(fr, C.spr("icon_envelope"), p[0] + 120 + 300 * u, p[1] + 120 - 1100 * u, 90, shadow=False)
    # 1993: the code is deleted
    if WT("1993") - 0.3 - 0.1 <= t < WT("land") - 0.1:
        if t >= WT("code", 2) - 0.1:
            x, y = scr(cam, *DC); tag(fr, x, y - 60, "NT", (150, 110, 40), t - WT("code", 2) + 0.1, 60)
            if t >= WT("deleted"): red_x(fr, x, y - 60, t - WT("deleted"), 70)
        put(fr, "iraq_scratch", E, 60, 40, 220, WT("1993") - 0.1, WT("land") - 0.2)
    # the end: two owners
    if WT("land") - 0.1 <= t:
        put(fr, "delegates_shake", SV, 120, 40, 230, WT("now") - 0.2)
    # names
    if WT("Saudi") - 0.1 <= t < WT("Except") - 0.1:
        tag(fr, *scr(cam, 43.5, 27.2), "SAUDI ARABIA", SAC, t - WT("Saudi"), 46)
        tag(fr, *scr(cam, 43.5, 32.3), "IRAQ", IQC, t - WT("Iraq"), 46)
    if WT("neutral") - 0.1 <= t < WT("rules") - 0.2:
        tag(fr, *scr(cam, DC[0] + 0.3, DC[1] + 0.55), "NEUTRAL ZONE", (150, 110, 40), t - WT("neutral"), 44)
    if t >= WT("now") - 0.1:
        k = t - WT("now")
        tag(fr, *scr(cam, DC[0], DC[1] + 0.65), "IRAQ", IQC, k, 44)
        tag(fr, *scr(cam, DC[0] - 0.2, DC[1] - 1.0), "SAUDI ARABIA", SAC, k - 0.2, 44)

def frame(t):
    fr = scene(t); characters(fr, t)
    bigtext(fr, "1922", t - 0.1, WT("someone") - 0.1, y=360)
    if WT("nobody") <= t < WT("This") - 0.2: sticker(fr, "IT BELONGED TO NOBODY", "y", t - WT("nobody"), 1)
    if WT("border", 2) <= t < WT("Back") - 0.2: stamp(fr, "NO BORDER", t - WT("border", 2), y=420)
    if WT("nomads") <= t < WT("A", 2) - 0.2: sticker(fr, "NOMADS' LAND", "y", t - WT("nomads"), 1)
    if WT("grass") <= t < WT("A", 2) - 0.2: sticker(fr, "GRASS + WELLS", "g", t - WT("grass"), 2)
    if WT("line") <= t < WT("So") - 0.2: sticker(fr, "A LINE = CUT OFF", "r", t - WT("line"), 1)
    if WT("red") <= t < WT("drew", 2) - 0.2: sticker(fr, "A RED PENCIL", "r", t - WT("red"), 1)
    if WT("diamond", 2) - 0.1 <= t < WT("rules") - 0.2: sticker(fr, "A DIAMOND", "y", t - WT("diamond", 2) + 0.1, 1)
    if WT("rules") <= t < WT("No", 2) - 0.1: sticker(fr, "THE RULES", "b", t - WT("rules"), 1)
    if WT("wells", 2) <= t < WT("pastures"): sticker(fr, "SHARED WELLS", "g", t - WT("wells", 2), 2)
    if WT("pastures") <= t < WT("No", 2) - 0.1: sticker(fr, "+ PASTURES", "g", t - WT("pastures"), 2)
    for i, (w, txt) in enumerate((("forts", "NO FORTS"), ("buildings", "NO BUILDINGS"), ("country", "NO COUNTRY"))):
        if WT(w) <= t < WT("It", 2) - 0.2: sticker(fr, txt, "r", t - WT(w), 1 + i)
    if WT("sixty") - 0.3 <= t < WT("It", 3) - 0.2:
        v = int(59 * eout((t - WT("sixty") + 0.3) / 1.0)); bigtext(fr, f"{v} YEARS", t - WT("sixty") + 0.3, 99, y=360, size=130, col=C.YEL)
        if t >= WT("almost"): sticker(fr, "ALMOST 60", "y", t - WT("almost"), 2)
    if WT("code") <= t < WT("Then", 2) - 0.2: sticker(fr, "ITS OWN COUNTRY CODE", "b", t - WT("code"), 1)
    if WT("N") - 0.1 <= t < WT("Then", 2) - 0.2: bigtext(fr, "NT", t - WT("N") + 0.1, 99, y=640, size=220, col=C.YEL)
    bigtext(fr, "1981", t - WT("1981") + 0.1, 1.6, y=360)
    if WT("quietly") <= t < WT("half") - 0.1: sticker(fr, "QUIETLY...", "note", t - WT("quietly"), 1)
    if WT("half") <= t < WT("But") - 0.1: sticker(fr, "CUT IN HALF", "r", t - WT("half"), 1)
    if WT("else") <= t < WT("Finally") - 0.2: stamp(fr, "SECRET", t - WT("else"), y=560)
    if WT("ten") - 0.1 <= t < WT("Finally") - 0.2:
        v = 1 + int(9 * eout((t - WT("ten") + 0.1) / 0.8)); bigtext(fr, f"{v} YEARS", t - WT("ten") + 0.1, 99, y=360, size=130, col=C.YEL)
    bigtext(fr, "1991", t - WT("1991") + 0.1, 1.5, y=360)
    if WT("United") <= t < WT("1993") - 0.3 - 0.2: sticker(fr, "UNITED NATIONS", "b", t - WT("United"), 2)
    bigtext(fr, "1993", t - WT("1993") + 0.1, 1.3, y=360)
    if WT("deleted") <= t < WT("land") - 0.2: stamp(fr, "DELETED", t - WT("deleted"), y=470)
    if WT("nobody", 2) - 0.2 <= t: sticker(fr, "0 OWNERS", "r", t - WT("nobody", 2) + 0.2, 1)
    if WT("two", 2) - 0.1 <= t: sticker(fr, "NOW: 2 OWNERS", "g", t - WT("two", 2) + 0.1, 2)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    s.add("scratch", WT("drew") - 0.1, 0.6, d=1.7); s.add("scratch", WT("drew", 2) - 0.1, 0.6, d=1.4); s.add("scratch", WT("left") - 0.1, 0.6, d=1.1)
    s.add("scratch", WT("line") - 0.1, 0.5, d=0.6); s.add("scratch", WT("cut", 2) - 0.1, 0.6, d=1.2)
    for at in (WT("1922,"), WT("nobody"), WT("border", 2), WT("1981,"), WT("else"), WT("1991,"), WT("1993,"), WT("deleted")): s.add("thud", at, 1.2)
    for at in (WT("nomads"), WT("grass"), WT("red"), WT("diamond", 2), WT("rules"), WT("wells", 2), WT("pastures"), WT("forts"), WT("buildings"),
               WT("country"), WT("almost"), WT("code"), WT("half"), WT("United"), WT("nobody", 2) - 0.2, WT("two", 2) - 0.1): s.add("pop", at, 0.9)
    for at in (WT("Saudi"), WT("Iraq"), WT("cut"), WT("didn't"), WT("neutral")): s.add("boing", at, 0.8)
    s.add("ding", WT("N"), 0.8); s.add("ding", WT("two", 2), 0.8); s.add("wind", WT("Back"), 0.35, d=6.0)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "tarafsiz_bolge")

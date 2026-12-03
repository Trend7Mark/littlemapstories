"""Suriname: "Why Does Suriname Speak Dutch?". House map style.

python story.py              -> out/surinam.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, path_line

C.setup_map(-85.0, 15.0, 60.0, -30.0, K=60.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

G = C.V.countries(["Suriname", "Guyana", "France", "Brazil", "Venezuela", "Netherlands", "United Kingdom", "Colombia"])
SR, GY, BR, VE, NL, UK = G["Suriname"], G["Guyana"], G["Brazil"], G["Venezuela"], G["Netherlands"], G["United Kingdom"]
GF = max([p for p in G["France"].geoms if p.centroid.x < -50], key=lambda p: p.area)     # French Guiana
NLC, ENC, ESC, PTC, FRC = (225, 115, 35), (60, 80, 160), (200, 55, 45), (40, 130, 80), (130, 80, 170)
NYC_P, PARA, BREDA = (-74.0, 40.71), (-55.17, 5.85), (4.78, 51.59)
SR_C, GY_C, GF_C, VE_C, BR_C = (-55.9, 4.1), (-58.9, 5.4), (-53.1, 3.9), (-65.5, 7.0), (-60.5, -0.5)
NL_C, EN_C = (5.6, 52.3), (-1.6, 52.6)
EN_ROUTE = [(-14.0, 47.0), (-15.0, 47.0), (-35.0, 44.0), (-55.0, 42.0), (-68.0, 40.2), (-73.9, 40.42)]
NL_ROUTE = [(3.3, 51.7), (1.7, 51.1), (0.3, 50.45), (-1.2, 50.15), (-3.0, 49.95), (-6.0, 49.0), (-12.0, 44.0), (-20.0, 30.0),
            (-28.0, 18.0), (-40.0, 12.0), (-48.5, 11.8)]

def flag(fr, x, y, kind, s=1.0):
    w, h = int(70 * s), int(46 * s); im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "nl":
        for i, c in enumerate([(174, 28, 40), (255, 255, 255), (33, 70, 139)]): d.rectangle((4, 4 + i * h / 3, 4 + w, 4 + (i + 1) * h / 3), fill=c)
    elif kind == "en":      # St George's cross (England, 1660s)
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(255, 255, 255)); d.rectangle((4, 4 + h / 2 - 5 * s, 4 + w, 4 + h / 2 + 5 * s), fill=(206, 17, 36))
        d.rectangle((4 + w / 2 - 5 * s, 4, 4 + w / 2 + 5 * s, 4 + h), fill=(206, 17, 36))
    elif kind == "sr":
        for y0, y1, c in ((0, .2, (55, 126, 63)), (.2, .3, (255, 255, 255)), (.3, .7, (180, 10, 26)), (.7, .8, (255, 255, 255)), (.8, 1, (55, 126, 63))):
            d.rectangle((4, 4 + y0 * h, 4 + w, 4 + y1 * h), fill=c)
        cx, cy, r = 4 + w / 2, 4 + h / 2, h * 0.17
        d.polygon([(cx + r * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), cy - r * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)], fill=(236, 200, 26))
    d.rectangle((3, 3, 5 + w, 5 + h), outline=C.INK, width=3)
    ImageDraw.Draw(fr).line((x, y, x, y - 110 * s), fill=C.INK + (255,), width=int(5 * s)); C.paste(fr, im, x, y - 112 * s)
    C.reg("flag", (x - 4, y - 112 * s, x + w + 8, y), kind)

def along(P, u):
    P = np.array(P, float); seg = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)]); s = min(max(u, 0), 1) * L[-1]
    i = min(len(seg) - 1, int(np.searchsorted(L, s, side="right") - 1)); v = (s - L[i]) / max(seg[i], 1e-9); return tuple(P[i] + (P[i + 1] - P[i]) * v)

def voyage(fr, cam, P, col, u, ship, h=130, faces=1, w=6):
    """dashed trail that ends at the ship; the ship turns to face where it sails (faces: 1 = sprite drawn facing right)"""
    u = min(max(u, 0.0), 1.0); lo, la = along(P, u); lo2, la2 = along(P, min(1.0, u + 0.02)) if u < 0.98 else along(P, 1.0)
    if u >= 0.98: lo1, la1 = along(P, 0.96); dx = scr(cam, lo, la)[0] - scr(cam, lo1, la1)[0]
    else: dx = scr(cam, lo2, la2)[0] - scr(cam, lo, la)[0]
    if u > 0.01: path_line(fr, cam, P, col, max(0.02, u), w=w, dash=True)
    im = C.spr(ship)
    if dx * faces < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    x, y = scr(cam, lo, la); C.sprite_at(fr, im, x, y + 10, h, shadow=False)

def fsize(pxd, k=1.0, lo=60, hi=140): return max(lo, min(hi, pxd * k))

# ------------------------------------------------------------------ camera (lon, lat, span in degrees)
K = C.K
NEAR = (-57.5, 3.0, 24.0); ATL = (-35.0, 22.0, 95.0); SURV = (-56.0, 3.6, 9.0); NEIGH = (-59.0, 2.5, 15.5)
EUR = (2.0, 51.0, 14.0); NYV = (-73.6, 40.0, 7.0); BREV = (3.2, 51.0, 8.0); SAV = (-60.0, 5.0, 50.0)
C.KEYS[:] = [K(0.0, (-57.0, 3.4, 22.0), "lin"), K(WT("Because") - 0.2, NEAR, "lin"), K(WT("Because") + 0.5, ATL, "ease"),
    K(WT("This") - 0.2, (-36.0, 22.0, 94.0), "lin"), K(WT("This") + 0.5, SURV, "ease"), K(WT("All") - 0.1, (-56.0, 3.6, 8.6), "lin"),
    K(WT("All") + 0.6, NEIGH, "ease"), K(WT("In", 2) - 0.1, (-59.0, 2.5, 15.0), "lin"), K(WT("In", 2) + 0.7, EUR, "ease"),
    K(WT("In", 3) - 0.1, (2.0, 51.0, 13.5), "lin"), K(WT("In", 3) + 0.7, ATL, "ease"), K(WT("New", 2) - 0.2, (-35.5, 22.0, 94.0), "lin"),
    K(WT("New", 2) + 0.5, NYV, "ease"), K(WT("The", 5) - 0.1, (-73.6, 40.0, 6.6), "lin"), K(WT("The", 5) + 0.6, ATL, "ease"),
    K(WT("Suriname.", 2) - 0.2, (-35.5, 22.0, 94.0), "lin"), K(WT("Suriname.", 2) + 0.4, SURV, "ease"), K(WT("Then") - 0.1, (-56.0, 3.6, 8.6), "lin"),
    K(WT("Then") + 0.7, BREV, "ease"), K(WT("England", 2) - 0.1, (3.2, 51.0, 7.6), "lin"), K(WT("England", 2) + 0.6, ATL, "ease"),
    K(WT("In", 6) - 0.1, (-35.5, 22.0, 94.0), "lin"), K(WT("In", 6) + 0.6, NYV, "ease"), K(WT("Suriname", 4) - 0.1, (-73.6, 40.0, 6.6), "lin"),
    K(WT("Suriname", 4) + 0.6, (-56.0, 3.6, 11.0), "ease"), K(WT("Later", 2) - 0.1, (-56.0, 3.6, 10.5), "lin"), K(WT("Later", 2) + 0.6, ATL, "ease"),
    K(WT("In", 7) - 0.1, (-35.5, 22.0, 94.0), "lin"), K(WT("In", 7) + 0.6, SURV, "ease"), K(WT("So", 2) - 0.1, (-56.0, 3.6, 8.6), "lin"),
    K(WT("So", 2) + 0.6, ATL, "ease"), K(WT("and", 8) - 0.2, (-35.5, 22.0, 94.0), "lin"), K(WT("and", 8) + 0.6, SAV, "ease"),
    K(TOTAL + 5, (-60.0, 5.0, 47.0), "lin")]

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]; pxd = cam.s * C.MAP["K"]
    hist = WT("In", 2) <= t < WT("In", 7)                     # 1600s .. 1975: colonial colours
    grab = WT("grabs")
    # ---- owners / languages
    if not hist:
        fill(fr, cam, VE, ESC, 0.6); fill(fr, cam, BR, PTC, 0.6); fill(fr, cam, GY, ENC, 0.6); fill(fr, cam, GF, FRC, 0.6)
        fill(fr, cam, SR, NLC, 0.75)
    else:
        fill(fr, cam, UK, ENC, 0.72); fill(fr, cam, NL, NLC, 0.72)
        if t < grab + 0.3: fill(fr, cam, SR, ENC, 0.72)
        else: fill(fr, cam, SR, NLC, 0.75 * ease((t - grab - 0.3) / 0.6)); fill(fr, cam, SR, ENC, 0.72 * (1 - ease((t - grab - 0.3) / 0.6)))
    # ---- hook: Suriname is surprised; New York is the reason
    if t < WT("This"):
        x, y = scr(cam, *SR_C); C.face(fr, x, y, fsize(pxd, 1.1, 70, 150), "shocked" if t >= WT("Dutch?") - 0.2 else "calm", t - 0.1)
        if t >= WT("Because") - 0.1:
            nx, ny = scr(cam, *NYC_P); C.dot(fr, nx, ny, 12)
            put(fr, "icon_skyscrapers", (NYC_P[0] - 1.0, NYC_P[1] + 0.6), 0, 0, 170, WT("New") - 0.1, WT("This") - 0.1, shadow=False)
            if t >= WT("York."): tag(fr, nx + 40, ny + 70, "NEW YORK", ENC, t - WT("York."), 40)
            if t >= WT("Seriously."): bubble(fr, x, y - 75, "?!", t - WT("Seriously."), burst=True, size=44)
    # ---- this is Suriname: a local says hallo
    if WT("This") <= t < WT("All"):
        x, y = scr(cam, *SR_C); C.face(fr, x, y + 60, fsize(pxd, 1.0, 80, 140), "happy", t - WT("This"))
        tag(fr, x, y + 230, "SURINAME", NLC, t - WT("Suriname.") + 0.1, 42) if t >= WT("Suriname.") - 0.1 else None
        p = put(fr, "sr_man_wave", [230, 1340], 0, 0, 310, WT("This") + 0.2, WT("All") - 0.1)
        if p and t >= WT("Suriname.") + 0.3: bubble(fr, p[0], p[1], "HALLO!", t - WT("Suriname.") - 0.3, burst=True)
    # ---- the neighbours: every one speaks something else
    if WT("All") <= t < WT("In", 2):
        fs = 72
        for nm, c, w_, txt in (("ve", VE_C, "Spanish,", "¡HOLA!"), ("br", BR_C, "Portuguese,", "OLÁ!"), ("gy", GY_C, "English,", "HELLO!"), ("gf", GF_C, "French.", "BONJOUR!")):
            x, y = scr(cam, *c); C.face(fr, x, y, fs, "happy", t - WT("All") - 0.2)
            w0 = WT(w_); nxt = {"Spanish,": WT("Portuguese,"), "Portuguese,": WT("English,"), "English,": WT("French."), "French.": WT("And")}[w_]
            if w0 - 0.1 <= t < nxt + 0.1: bubble(fr, x, y - fs * 0.45, txt, t - w0 + 0.1, burst=True, size=38)
        x, y = scr(cam, *SR_C); C.face(fr, x, y, 84, "smug" if t >= WT("Dutch", 2) - 0.1 else "calm", t - WT("All"))
        if t >= WT("Dutch", 2) - 0.1: bubble(fr, x, y - 70, "HALLO!", t - WT("Dutch", 2) + 0.1, burst=True, size=42)
    # ---- Europe, 1600s: rivals
    if WT("In", 2) <= t < WT("In", 3):
        ex, ey = scr(cam, *EN_C); nx, ny = scr(cam, *NL_C); fs = fsize(pxd, 1.4, 80, 120)
        ang = t >= WT("bitter") - 0.1
        C.face(fr, ex, ey, fs, "angry" if ang else "calm", t - WT("England") + 0.1) if t >= WT("England") - 0.1 else None
        C.face(fr, nx, ny, fs * 0.85, "angry" if ang else "calm", t - WT("Netherlands") + 0.1) if t >= WT("Netherlands") - 0.1 else None
        put(fr, "en_officer_point", [230, 1340], 0, 0, 300, WT("England") - 0.1, WT("In", 3) - 0.1)
        put(fr, "nl_sailor_point", [560, 1340], 0, 0, 300, WT("Netherlands") - 0.1, WT("In", 3) - 0.1, flip=True)
        for j, (nm, w_) in enumerate((("icon_sugar", "sugar,"), ("icon_fur", "furs"), ("icon_nl_ship", "ports."))):
            put(fr, nm, [220 + j * 300, 600], 0, 0, 170, WT(w_) - 0.1, WT("In", 3) - 0.1, shadow=False)
    # ---- 1664: English warships take New Amsterdam
    if WT("In", 3) <= t < WT("The", 5):
        if t < WT("New", 2) + 0.5:
            if t >= WT("English", 2) - 0.1:
                voyage(fr, cam, EN_ROUTE, (60, 80, 160), ease((t - WT("English", 2) + 0.1) / 2.6), "icon_en_ship", 130, faces=-1)
            x, y = scr(cam, *EN_C); C.face(fr, x, y, 70, "smug", t - WT("In", 3))
        else:
            nx, ny = scr(cam, *NYC_P)
            put(fr, "icon_new_amsterdam", (NYC_P[0] - 0.2, NYC_P[1] + 0.1), 0, 0, 300, WT("New", 2) + 0.2, WT("The", 5) - 0.1, shadow=False)
            flag(fr, int(nx) + 140, int(ny) - 10, "nl" if t < WT("rename") else "en", 1.1)
            if t < WT("rename") + 0.6: tag(fr, nx + 260, ny + 60, "NEW AMSTERDAM", NLC, t - WT("Amsterdam.") + 0.1, 40)
            if WT("rename") <= t < WT("rename") + 0.6: red_x(fr, nx + 260, ny + 60, t - WT("rename"), 60)
            if t >= WT("New", 3) - 0.1: tag(fr, nx + 260, ny + 60, "NEW YORK", ENC, t - WT("New", 3) + 0.1, 46)
            p = put(fr, "nl_merchant_sad", [230, 1340], 0, 0, 300, WT("give") - 0.1, WT("The", 5) - 0.1)
            q = put(fr, "en_officer_laugh", [560, 1340], 0, 0, 300, WT("rename") - 0.2, WT("The", 5) - 0.1)
            if p and WT("give") <= t < WT("English", 3): bubble(fr, p[0], p[1], "OKAY...", t - WT("give"), size=36)
    # ---- 1667: the furious Dutch grab Suriname
    if WT("The", 5) <= t < WT("Then"):
        if t < WT("Suriname.", 2) - 0.1:
            x, y = scr(cam, *NL_C); C.face(fr, x, y, 80, "angry", t - WT("furious.") + 0.2) if t < WT("a", 4) - 0.1 else None
            nx, ny = scr(cam, *NYC_P); C.dot(fr, nx, ny, 10); flag(fr, int(nx) + 20, int(ny), "en", 0.7)
            x, y = scr(cam, *SR_C); C.face(fr, x, y, 70, "calm" if t < WT("grabs") else "shocked", t - WT("The", 5))
            if t >= WT("a", 4) - 0.1:
                voyage(fr, cam, NL_ROUTE, (225, 115, 35), ease((t - WT("a", 4) + 0.1) / 3.0), "icon_nl_ship", 130, faces=1)
            put(fr, "nl_sailor_point", [680, 1340], 0, 0, 290, WT("So") - 0.1, WT("Suriname.", 2) - 0.2)
        else:
            x, y = scr(cam, *SR_C); C.face(fr, x, y + 60, 130, "shocked", t - WT("Suriname.", 2))
            px, py = scr(cam, *PARA); flag(fr, int(px), int(py), "nl", 1.1)
            put(fr, "nl_sailor_cheer", [230, 1340], 0, 0, 310, WT("Suriname.", 2) + 0.3, WT("Then") - 0.1)
    # ---- Breda: keep what you grabbed
    if WT("Then") <= t < WT("England", 2):
        bx, by = scr(cam, *BREDA); C.dot(fr, bx, by, 12)
        if t >= WT("Breda") - 0.1: tag(fr, bx, by + 70, "BREDA", NLC, t - WT("Breda") + 0.1, 40)
        a = put(fr, "en_envoy_scroll", [230, 1340], 0, 0, 300, WT("both", 2) - 0.1, WT("England", 2) - 0.1)
        b = put(fr, "nl_envoy_shake", [560, 1340], 0, 0, 300, WT("sides") - 0.1, WT("England", 2) - 0.1)
        if t >= WT("peace.") - 0.1: put(fr, "icon_treaty", [400, 960], 0, 0, 200, WT("peace.") - 0.1, WT("rule") - 0.1, shadow=False)
    # ---- the result + sugar vs a muddy fur town
    if WT("England", 2) <= t < WT("In", 6):
        nx, ny = scr(cam, *NYC_P); C.dot(fr, nx, ny, 10); flag(fr, int(nx) + 20, int(ny), "en", 0.9)
        if t >= WT("York.", 3) - 0.3: tag(fr, nx + 60, ny + 70, "NEW YORK", ENC, t - WT("York.", 3) + 0.3, 36)
        x, y = scr(cam, *SR_C); C.face(fr, x, y, 75, "happy", t - WT("keep", 2) + 0.2) if t >= WT("keep", 2) - 0.2 else None
        px, py = scr(cam, *PARA); flag(fr, int(px) + 60, int(py) - 40, "nl", 0.9) if t >= WT("keep", 2) - 0.2 else None
        put(fr, "en_envoy_smug", [560, 1340], 0, 0, 290, WT("keeps") - 0.1, WT("And", 2) - 0.1)
        put(fr, "nl_envoy_thumbs", [800, 1340], 0, 0, 290, WT("keep", 2) - 0.1, WT("In", 6) - 0.1)
        if t >= WT("Sugar", 3) - 0.1: put(fr, "icon_sugar", (-38.0, 16.0), 0, 0, 150, WT("Sugar", 3) - 0.1, WT("In", 6) - 0.1, shadow=False)
        if t >= WT("fur") - 0.1: put(fr, "icon_fur", (-55.0, 30.0), 0, 0, 140, WT("fur") - 0.1, WT("In", 6) - 0.1, shadow=False)
    # ---- 1673: New York taken back... and returned
    if WT("In", 6) <= t < WT("Suriname", 4):
        nx, ny = scr(cam, *NYC_P); dutch = WT("back...") - 0.1 <= t < WT("return")
        put(fr, "icon_new_amsterdam", (NYC_P[0] - 0.2, NYC_P[1] + 0.1), 0, 0, 300, WT("In", 6) + 0.3, WT("Suriname", 4) - 0.1, shadow=False)
        flag(fr, int(nx) + 140, int(ny) - 10, "nl" if dutch else "en", 1.1)
        put(fr, "nl_sailor_cheer", [230, 1340], 0, 0, 300, WT("back...") - 0.2, WT("return") - 0.1)
        put(fr, "nl_merchant_shocked", [230, 1340], 0, 0, 300, WT("return"), WT("Suriname", 4) - 0.1)
        q = put(fr, "en_officer_laugh", [560, 1340], 0, 0, 300, WT("return") + 0.1, WT("Suriname", 4) - 0.1)
        if q and t >= WT("later.") - 0.1: bubble(fr, q[0], q[1], "THANKS!", t - WT("later.") + 0.1, burst=True, size=38)
    # ---- 300 years Dutch; plantations; workers from India and Java
    if WT("Suriname", 4) <= t < WT("In", 7):
        x, y = scr(cam, *SR_C); sad = WT("plantations") - 0.1 <= t
        if t < WT("Later", 2):
            C.face(fr, x, y + 40, fsize(pxd, 1.0, 80, 130), "sad" if sad else "happy", t - WT("Suriname", 4))
            px, py = scr(cam, *PARA); flag(fr, int(px), int(py) - 10, "nl", 1.0)
            if sad: put(fr, "icon_sugar", (-53.0, 5.2), 0, 0, 150, WT("plantations") - 0.1, WT("Later", 2) - 0.1, shadow=False)
        else:
            C.face(fr, x, y, 70, "happy", t - WT("Later", 2))
            for (t0, P) in ((WT("Later", 2), [(14.5, -4.0), (-10.0, -2.0), (-36.0, 9.0), (-46.0, 12.5)]), (WT("Later", 2) + 0.35, [(14.5, -9.0), (-12.0, -6.0), (-36.0, 0.5), (-45.0, 2.0)])):
                if t >= t0: voyage(fr, cam, P, (30, 120, 70), ease((t - t0) / 2.7), "icon_nl_ship", 105, faces=1, w=9)
    # ---- 1975: independence, Dutch stays
    if WT("In", 7) <= t < WT("So", 2):
        x, y = scr(cam, *SR_C); C.face(fr, x, y + 60, 130, "happy", t - WT("In", 7))
        px, py = scr(cam, *PARA); flag(fr, int(px), int(py), "sr" if t >= WT("independent.") - 0.1 else "nl", 1.2)
        p = put(fr, "sr_man_talk", [230, 1340], 0, 0, 310, WT("Suriname", 5) - 0.1, WT("So", 2) - 0.1)
        if p and t >= WT("stays.", 2) - 0.1: bubble(fr, p[0], p[1], "HALLO!", t - WT("stays.", 2) + 0.1, burst=True)
    # ---- the trade: skyscrapers vs rainforest
    if WT("So", 2) <= t < WT("and", 8):
        nx, ny = scr(cam, *NYC_P); C.dot(fr, nx, ny, 10)
        put(fr, "icon_skyscrapers", (-65.0, 35.5), 0, 0, 170, WT("skyscrapers.") - 0.2, WT("and", 8) - 0.1, shadow=False)
        put(fr, "icon_rainforest", (-68.0, -5.0), 0, 0, 160, WT("rainforest...") - 0.2, WT("and", 8) - 0.1, shadow=False)
        x, y = scr(cam, *SR_C); C.face(fr, x, y, 75, "worried" if t < WT("skyscrapers.") else "smug", t - WT("So", 2))
    # ---- ending: the only Dutch-speaking country in South America
    if WT("and", 8) <= t:
        x, y = scr(cam, *SR_C); C.face(fr, x, y, fsize(pxd, 2.6, 70, 110), "laugh" if t >= WT("Honestly?") else "happy", t - WT("and", 8))
        p = put(fr, "sr_man_shrug" if t >= WT("Honestly?") else "sr_man_wave", [230, 1340], 0, 0, 300, WT("only") - 0.1)
    return fr

def frame(t):
    fr = scene(t)
    if 0.2 <= t < WT("Because") - 0.1: bigtext(fr, "DUTCH... IN SOUTH AMERICA?!", t - 0.2, 99, y=420, size=64, col=C.YEL)
    if WT("Because") <= t < WT("This") - 0.1: sticker(fr, "BECAUSE OF NEW YORK", "b", t - WT("Because"), 1)
    if WT("Dutch", 2) - 0.1 <= t < WT("In", 2) - 0.1: sticker(fr, "DUTCH?!", "y", t - WT("Dutch", 2) + 0.1, 1)
    bigtext(fr, "1600s", t - WT("1600s,") + 0.1, WT("bitter") - WT("1600s,"), y=400, size=140)
    if WT("rivals.") <= t < WT("Both") - 0.1: sticker(fr, "RIVALS", "r", t - WT("rivals."), 1)
    bigtext(fr, "1664", t - WT("1664,") + 0.1, WT("warships") - WT("1664,"))
    if WT("fight.") <= t < WT("rename") - 0.2: sticker(fr, "NO FIGHT", "y", t - WT("fight."), 1)
    if WT("furious.") <= t < WT("So") - 0.1: sticker(fr, "FURIOUS", "r", t - WT("furious."), 1)
    bigtext(fr, "1667", t - WT("1667,") + 0.1, WT("fleet") - WT("1667,"))
    if WT("sugar", 2) <= t < WT("Suriname.", 2) - 0.1: sticker(fr, "ENGLISH SUGAR COLONY", "b", t - WT("sugar", 2), 1)
    if WT("Suriname.", 2) <= t < WT("Then") - 0.1: sticker(fr, "NOW DUTCH!", "y", t - WT("Suriname.", 2), 1)
    if WT("peace.") <= t < WT("rule") - 0.1: sticker(fr, "PEACE TALKS", "g", t - WT("peace."), 1)
    if WT("simple:") <= t < WT("England", 2) - 0.1: sticker(fr, "KEEP WHAT YOU GRABBED", "y", t - WT("simple:"), 1)
    if WT("keeps") <= t < WT("And", 2) - 0.1: sticker(fr, "ENGLAND: NEW YORK", "b", t - WT("keeps"), 1)
    if WT("keep", 2) <= t < WT("And", 2) - 0.1: sticker(fr, "DUTCH: SURINAME", "y", t - WT("keep", 2), 2)
    if WT("gold") <= t < WT("muddy") - 0.1: sticker(fr, "SUGAR = GOLD", "y", t - WT("gold"), 1)
    if WT("muddy") <= t < WT("In", 6) - 0.1: sticker(fr, "NEW YORK = MUD + FUR", "b", t - WT("muddy"), 1)
    bigtext(fr, "1673", t - WT("1673") + 0.1, WT("even") - WT("1673") + 0.3)
    if WT("Again.") <= t < WT("Suriname", 4) - 0.1: stamp(fr, "AGAIN.", t - WT("Again."), x=W / 2, y=330, size=96)
    if WT("three") <= t < WT("Its") - 0.1: sticker(fr, "300 YEARS DUTCH", "y", t - WT("three"), 1)
    if WT("enslaved") <= t < WT("Later", 2) - 0.1: sticker(fr, "BUILT ON SLAVERY", "r", t - WT("enslaved"), 1)
    if WT("India") <= t < WT("In", 7) - 0.1: sticker(fr, "FROM INDIA", "g", t - WT("India"), 1)
    if WT("Java.") <= t < WT("In", 7) - 0.1: sticker(fr, "FROM JAVA", "g", t - WT("Java."), 2)
    bigtext(fr, "1975: INDEPENDENCE", t - WT("1975") + 0.1, WT("Dutch", 10) - WT("1975") - 0.2, y=400, size=78, col=C.YEL)
    if WT("Dutch", 10) <= t < WT("So", 2) - 0.1: sticker(fr, "DUTCH STAYS", "y", t - WT("Dutch", 10), 1)
    if WT("trade?") <= t < WT("New", 7) - 0.1: sticker(fr, "BAD TRADE?", "r", t - WT("trade?"), 1)
    if WT("skyscrapers.") <= t < WT("and", 8) - 0.1: sticker(fr, "NEW YORK: SKYSCRAPERS", "b", t - WT("skyscrapers."), 1)
    if WT("rainforest...") <= t < WT("and", 8) - 0.1: sticker(fr, "SURINAME: RAINFOREST", "g", t - WT("rainforest..."), 2)
    if t >= WT("only"): sticker(fr, "THE ONLY DUTCH-SPEAKING", "y", t - WT("only"), 1)
    if t >= WT("South", 3): sticker(fr, "COUNTRY IN SOUTH AMERICA", "y", t - WT("South", 3), 2)
    if t >= WT("Both", 3): sticker(fr, "WIN-WIN?", "g", t - WT("Both", 3), 3)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("Dutch?"), WT("Seriously."), WT("Suriname.") + 0.3, WT("Spanish,"), WT("Portuguese,"), WT("English,"), WT("French."), WT("Dutch", 2),
               WT("York.", 2), WT("Suriname.", 2), WT("later.")): s.add("boing", at, 0.9)
    for at in (WT("Because"), WT("1600s,"), WT("rivals."), WT("sugar,"), WT("furs"), WT("ports."), WT("1664,"), WT("fight."), WT("furious."), WT("1667,"),
               WT("sugar", 2), WT("peace."), WT("simple:"), WT("keeps"), WT("keep", 2), WT("gold"), WT("muddy"), WT("1673"), WT("three"), WT("enslaved"),
               WT("India"), WT("Java."), WT("1975"), WT("Dutch", 10), WT("trade?"), WT("skyscrapers."), WT("rainforest..."), WT("only"), WT("South", 3), WT("Both", 3)): s.add("thud", at)
    s.add("thud", WT("Again."), 1.3); s.add("waves", WT("English", 2), 0.5, d=2.5); s.add("waves", WT("a", 4), 0.5, d=3.0)
    s.add("whoosh", WT("rename")); s.add("ding", WT("keep", 2) + 0.2); s.add("ding", WT("Honestly?"), 0.8)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "surinam")

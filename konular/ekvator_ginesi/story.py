"""Equatorial Guinea: "Why Does Equatorial Guinea Speak Spanish?". House map style.

python story.py              -> out/ekvator_ginesi.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import box
import lms.core as C
import lms.kapak as KP
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, fill, path_line

C.setup_map(-80.0, 45.0, 55.0, -40.0, K=60.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

G = C.V.countries(["Equatorial Guinea", "Spain", "Portugal", "Brazil"])
GQ, ES, PT, BR = G["Equatorial Guinea"], G["Spain"], G["Portugal"], G["Brazil"]
_parts = sorted(getattr(GQ, "geoms", [GQ]), key=lambda p: -p.area)
MAINLAND, BIOKO, ANNOBON = _parts[0], _parts[1], _parts[2]
ISLANDS = BIOKO.union(ANNOBON)
BIOKO_C, ANNO_C, MAIN_C = (8.70, 3.50), (5.63, -1.44), (10.35, 1.60)
MADRID, LISBON, MALABO = (-3.70, 40.42), (-9.14, 38.72), (8.78, 3.75)
ESC, PTC, GQC, UKC = (200, 55, 45), (40, 130, 80), (60, 120, 190), (60, 80, 160)
ROUTE = [(-6.9, 36.2), (-11.5, 34.8), (-14.5, 31.5), (-17.0, 30.8), (-20.5, 29.6), (-21.8, 24.0), (-21.8, 19.0), (-21.5, 13.5), (-19.0, 8.0), (-14.5, 3.6), (-8.0, 1.2), (-2.0, 0.8), (4.0, 1.0), (8.2, 3.0)]   # Cadiz -> Gulf of Guinea

def flag(fr, x, y, kind, s=1.0):
    w, h = int(70 * s), int(46 * s); im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "spain":
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(198, 11, 30)); d.rectangle((4, 4 + h / 4, 4 + w, 4 + 3 * h / 4), fill=(255, 196, 0))
    elif kind == "portugal":
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(255, 0, 0)); d.rectangle((4, 4, 4 + w * 0.4, 4 + h), fill=(0, 102, 0))
        r = h * 0.2; d.ellipse((4 + w * 0.4 - r, 4 + h / 2 - r, 4 + w * 0.4 + r, 4 + h / 2 + r), fill=(255, 220, 0))
    elif kind == "uk":
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(1, 33, 105))
        for a, b in (((4, 4), (4 + w, 4 + h)), ((4, 4 + h), (4 + w, 4))): d.line((a, b), fill=(255, 255, 255), width=int(9 * s)); d.line((a, b), fill=(200, 16, 46), width=int(3 * s))
        d.rectangle((4, 4 + h / 2 - 7 * s, 4 + w, 4 + h / 2 + 7 * s), fill=(255, 255, 255)); d.rectangle((4 + w / 2 - 7 * s, 4, 4 + w / 2 + 7 * s, 4 + h), fill=(255, 255, 255))
        d.rectangle((4, 4 + h / 2 - 4 * s, 4 + w, 4 + h / 2 + 4 * s), fill=(200, 16, 46)); d.rectangle((4 + w / 2 - 4 * s, 4, 4 + w / 2 + 4 * s, 4 + h), fill=(200, 16, 46))
    elif kind == "gq":
        for i, c in enumerate([(62, 154, 0), (255, 255, 255), (227, 32, 17)]): d.rectangle((4, 4 + i * h / 3, 4 + w, 4 + (i + 1) * h / 3), fill=c)
        d.polygon([(4, 4), (4 + w * 0.28, 4 + h / 2), (4, 4 + h)], fill=(0, 115, 206))
    d.rectangle((3, 3, 5 + w, 5 + h), outline=C.INK, width=3)
    ImageDraw.Draw(fr).line((x, y, x, y - 110 * s), fill=C.INK + (255,), width=int(5 * s)); C.paste(fr, im, x, y - 112 * s)
    C.reg("flag", (x - 4, y - 112 * s, x + w + 8, y), kind)

def along(P, u):
    P = np.array(P, float); seg = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)]); s = min(max(u, 0), 1) * L[-1]
    i = min(len(seg) - 1, int(np.searchsorted(L, s, side="right") - 1)); v = (s - L[i]) / max(seg[i], 1e-9); return tuple(P[i] + (P[i + 1] - P[i]) * v)

# ------------------------------------------------------------------ camera (lon, lat, span in degrees)
K = C.K
GQV = (9.4, 1.9, 6.0); ISL = (7.4, 1.2, 6.5); ANNV = (5.75, -1.6, 1.6); ATL = (-20.0, 8.0, 82.0); IBER = (-6.0, 36.0, 15.0); ROUTEV = (-4.0, 15.0, 44.0); GULF = (4.0, 10.0, 34.0)
C.KEYS[:] = [K(0.0, (9.4, 2.0, 5.6), "lin"), K(WT("This") - 0.2, (9.4, 1.9, 6.2), "lin"), K(WT("This") + 0.5, GQV, "ease"),
    K(WT("But") - 0.1, GQV, "lin"), K(WT("sailors") - 0.2, ISL, "ease"), K(WT("Annobón,") - 0.3, (7.0, 0.8, 6.2), "lin"), K(WT("Annobón,") + 0.4, ANNV, "ease"),
    K(WT("Then,") + 0.4, (5.75, -1.6, 1.5), "lin"), K(WT("1778,") + 0.6, IBER, "ease"), K(WT("South") - 0.1, (-6.0, 36.2, 14.0), "lin"), K(WT("South") + 0.7, ATL, "ease"), K(WT("So") - 0.2, (-20.0, 8.0, 78.0), "lin"),
    K(WT("So") + 0.5, GULF, "ease"), K(WT("Deal!") + 0.2, GULF, "lin"), K(WT("sends") + 0.3, ROUTEV, "ease"), K(WT("terribly.") + 0.2, ROUTEV, "lin"), K(WT("Fever") - 0.1, GQV, "ease"),
    K(WT("British") - 0.2, (9.4, 1.9, 5.8), "lin"), K(WT("British") + 0.4, (8.7, 4.0, 2.4), "ease"), K(WT("In", 6) - 0.1, (8.7, 4.0, 2.3), "lin"),
    K(WT("In", 6) + 0.5, (9.6, 2.6, 6.0), "ease"), K(WT("twist?") - 0.2, (9.2, 1.9, 5.8), "lin"), K(WT("twist?") + 0.5, ANNV, "ease"),
    K(WT("today") - 0.1, (5.75, -1.6, 1.5), "lin"), K(WT("today") + 0.6, GQV, "ease"), K(WT("A", 8) + 0.2, (9.2, 1.9, 6.2), "lin"),
    K(WT("A", 8) + 0.9, ATL, "ease"), K(TOTAL + 5, (-20.0, 8.0, 78.0), "lin")]

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]; pxd = cam.s * C.MAP["K"]
    deal, back, indep = WT("Fine."), WT("comes"), WT("1968,")
    # owners
    if t < WT("But") or t >= indep:
        fill(fr, cam, GQ, GQC, 0.72 * ease((t - 0.1) / 0.5) if t < WT("But") else 0.72)
    elif t < deal + 0.6:
        fill(fr, cam, ISLANDS, PTC, 0.72 * ease((t - WT("Portuguese") + 0.1) / 0.5)) if t >= WT("Portuguese") - 0.1 else None
    else:
        fill(fr, cam, ISLANDS.union(MAINLAND), ESC, 0.72 * (ease((t - deal - 0.6) / 0.6) if t < back else 1.0))
    if WT("1778,") <= t < WT("It", 2):
        fill(fr, cam, PT, PTC, 0.72); fill(fr, cam, ES, ESC, 0.72)
        fill(fr, cam, BR, PTC, 0.6 * ease((t - WT("Brazil.")) / 0.5)) if t >= WT("Brazil.") - 0.1 else None
    if WT("A", 8) <= t:
        fill(fr, cam, ES, ESC, 0.72); fill(fr, cam, PT, PTC, 0.72); fill(fr, cam, BR, PTC, 0.6)
    # labels
    if t >= WT("Equatorial") - 0.1 and (t < WT("But") or indep <= t < WT("twist?") - 0.2 or WT("today") + 0.6 <= t < WT("A", 8)):
        x, y = scr(cam, *MAIN_C); tag(fr, x, y + 230, "EQUATORIAL GUINEA", GQC, t - WT("Equatorial"), 40)
    if WT("Annobón,") + 0.4 <= t < WT("Then,") + 0.2 or WT("Annobón,", 2) - 0.1 <= t < WT("today"):
        x, y = scr(cam, *ANNO_C); tag(fr, x, y + (260 if t > WT("twist?") else -110), "ANNOBÓN", (150, 110, 40), t - WT("Annobón,", 2 if t > WT("twist?") else 1), 42)
    if WT("British") - 0.2 <= t < WT("In", 6):
        x, y = scr(cam, *BIOKO_C); tag(fr, x, y + 150, "BIOKO", (150, 110, 40), t - WT("British") + 0.2, 40)
    # ---- hook: two crowns swap cards; the country itself is surprised
    if t < WT("This") - 0.1:
        a = put(fr, "pt_envoy_offer", [170, 1340], 0, 0, 290, WT("trade.") - 0.1, WT("This") - 0.2)
        b = put(fr, "es_envoy_deal", [470, 1340], 0, 0, 290, WT("trade.") + 0.2, WT("This") - 0.2)
        if t >= WT("Two") - 0.1:
            u = ease((t - WT("Two") + 0.1) / 1.4); x = 230 + 190 * u; y = 900 - math.sin(math.pi * u) * 140
            C.sprite_at(fr, C.spr("icon_trade_cards"), x, y, 160, shadow=False)
        x, y = scr(cam, 10.4, 1.7); C.face(fr, x, y, max(80, min(140, pxd * 0.8)), "shocked" if t >= WT("Spanish?") else "calm", t - 0.1)
    # ---- "this is Equatorial Guinea" + a local says hola
    if WT("This") <= t < WT("But"):
        p = put(fr, "gq_woman_wave", [230, 1340], 0, 0, 310, WT("Equatorial") - 0.1, WT("But") - 0.2)
        if p: bubble(fr, p[0], p[1], "¡HOLA!", t - WT("Equatorial") - 0.2, burst=True)
        flag(fr, 390, 1330, "gq", 1.1)
        x, y = scr(cam, 10.4, 1.7); C.face(fr, x, y, max(80, min(140, pxd * 0.8)), "happy", t - WT("This"))
    # ---- the Portuguese got here first
    if WT("Portuguese") - 0.1 <= t < WT("Then,") + 0.3:
        p = put(fr, "pt_sailor_spyglass" if t < WT("Annobón,") else "pt_sailor_cheer", [230, 1340], 0, 0, 310, WT("Portuguese") - 0.1, WT("Then,") + 0.2)
        flag(fr, 400, 1330, "portugal", 1.0)
        if p and WT("good") - 0.1 <= t: bubble(fr, p[0], p[1], "ANO BOM!", t - WT("good") + 0.1, burst=True)
        if WT("New") - 0.1 <= t: put(fr, "icon_party", [W - 260, 1300], 0, 0, 220, WT("New") - 0.1, WT("Then,") + 0.2, shadow=False)
    # ---- 1778: the deal over Brazil
    if WT("Spain") - 0.1 <= t < WT("ship.") + 0.6:
        lx, ly = scr(cam, *LISBON); mx, my = scr(cam, *MADRID)
        if t < WT("South"):   # close-up on Iberia: one face per country, flags beside (not on) the other country
            px_, py_ = scr(cam, -8.25, 39.6); sx_, sy_ = scr(cam, -3.0, 40.1); ex = "angry" if t >= WT("arguing") else "smug"
            C.face(fr, sx_, sy_, 130, ex, t - WT("Spain") + 0.1); C.face(fr, px_, py_, 78, ex, t - WT("Portugal") + 0.1)
            fx, fy = scr(cam, -8.3, 41.4); flag(fr, int(fx), int(fy), "portugal", 1.3)
            fx, fy = scr(cam, -4.6, 42.3); flag(fr, int(fx), int(fy), "spain", 1.3)
        nm_p = "pt_envoy_offer" if t >= WT("So") else "pt_envoy_smug"
        nm_s = "es_envoy_deal" if t >= WT("Deal!") - 0.1 else "es_envoy_point"
        a = put(fr, nm_p, [W / 2 - 60, 1340], 0, 0, 300, WT("Spain") - 0.1, WT("sends") - 0.1)
        b = put(fr, nm_s, [W - 290, 1340], 0, 0, 300, WT("Spain") + 0.1, WT("sends") - 0.1)
        if a and WT("keep") <= t < WT("Spain", 2): bubble(fr, a[0] + 60, a[1], "BRAZIL IS MINE!", t - WT("keep"), size=36)
        if b and WT("Spain", 2) <= t < WT("So"): bubble(fr, b[0] - 40, b[1], "AND I GET...?", t - WT("Spain", 2), size=36)
        if a and WT("Fine.") - 0.1 <= t < WT("Spain", 3): bubble(fr, a[0] + 80, a[1], "FINE. TAKE THESE!", t - WT("Fine.") + 0.1, size=36)
        if b and WT("Deal!") - 0.1 <= t: bubble(fr, b[0] - 30, b[1], "DEAL!", t - WT("Deal!") + 0.1, burst=True)
        if WT("Brazil.") - 0.1 <= t < WT("So"):
            x, y = scr(cam, -45.0, -4.0); C.face(fr, x, y, 120, "happy", t - WT("Brazil.") + 0.1)
        if WT("Take") <= t < WT("Spain", 3) + 0.4:
            u = ease((t - WT("Take")) / 1.6); x = 420 + (W - 760) * u; y = 830 - math.sin(math.pi * u) * 60
            C.sprite_at(fr, C.spr("icon_trade_cards"), x, y, 160, shadow=False)
    if WT("sends") <= t < WT("Fever") - 0.1:   # dashed route from Cadiz, then the ship sails along it
        path_line(fr, cam, ROUTE, (150, 40, 35), min(1.0, 0.1 + (t - WT("sends")) / 0.9), w=8, dash=True)
    if WT("sends") <= t < WT("Fever") - 0.1:
        lo, la = along(ROUTE, ease((t - WT("sends")) / 1.8)); x, y = scr(cam, lo, la)
        C.sprite_at(fr, C.spr("icon_galleon"), x, y + 10, 105, shadow=False)
    # ---- it goes terribly
    if WT("It", 2) - 0.1 <= t < WT("So", 2):
        nm = "es_sailor_wave" if t >= WT("survivors") - 0.1 else "es_sailor_sick"
        p = put(fr, nm, [250, 1340], 0, 0, 310, WT("terribly.") + 0.2, WT("So", 2) + 0.1)
        if WT("Fever") - 0.1 <= t < WT("survivors"): put(fr, "icon_sick", [480, 1050], 0, 0, 170, WT("Fever") - 0.1, WT("survivors") - 0.1, shadow=False)
        if t >= WT("sail") - 0.2:
            u = ease((t - WT("sail") + 0.2) / 1.4); C.sprite_at(fr, C.spr("icon_galleon").transpose(Image.FLIP_LEFT_RIGHT), 420 - 600 * u, 800, 140, shadow=False)
        x, y = scr(cam, 10.4, 1.7); C.face(fr, x, y, max(80, min(140, pxd * 0.8)), "worried", t - WT("Fever") + 0.2) if t >= WT("Fever") - 0.2 else None
    # ---- decades of nobody; the British move in
    if WT("So", 2) <= t < WT("In", 6):
        x, y = scr(cam, 10.4, 1.7)
        if t < WT("British") - 0.2: C.face(fr, x, y, max(80, min(140, pxd * 0.8)), "sad", t - WT("So", 2))
    if WT("British") - 0.2 <= t < WT("In", 6) + 0.2:
        u = ease((t - WT("British") + 0.2) / 1.2); bx, by = scr(cam, *BIOKO_C)
        C.sprite_at(fr, C.spr("icon_navy_ship").transpose(Image.FLIP_LEFT_RIGHT), W + 150 - (W + 150 - (bx + 260)) * u, by + 120, 160, shadow=False)
        p = put(fr, "uk_sailor_relax", (8.62, 3.55), 0, 0, 260, WT("move") - 0.1, WT("In", 6))
        flag(fr, int(bx) - 240, int(by) + 60, "uk", 0.9) if t >= WT("move") else None
        if p and t >= WT("base."): bubble(fr, p[0], p[1], "NICE BASE!", t - WT("base."), burst=True, size=40)
    # ---- Spain comes back: plantations, churches, schools
    if WT("Plantations,") - 0.1 <= t < WT("twist?"):
        for j, (nm, p_, w_) in enumerate((("icon_cocoa", (10.55, 2.05), "Plantations,"), ("icon_church", (9.85, 1.15), "churches,"), ("icon_school", (11.05, 1.25), "schools."))):
            put(fr, nm, p_, 0, 0, 150, WT(w_) - 0.1, WT("twist?") - 0.2, shadow=False)
    if WT("comes") - 0.1 <= t < WT("1968,"):
        put(fr, "es_envoy_point", [230, 1340], 0, 0, 300, WT("comes") - 0.1, WT("1968,") - 0.2); flag(fr, 380, 1330, "spain", 1.0)
    if WT("1968,") - 0.1 <= t < WT("twist?"):
        p = put(fr, "gq_woman_talk", [220, 1340], 0, 0, 310, WT("1968,") - 0.1, WT("twist?") - 0.2)
        flag(fr, 390, 1330, "gq", 1.1)
        if p and t >= WT("language", 2): bubble(fr, p[0] + 60, p[1], "¡SEGUIMOS EN ESPAÑOL!", t - WT("language", 2), size=34)
    # ---- the twist: Annobón still speaks a Portuguese creole
    if WT("twist?") <= t < WT("today"):
        x, y = scr(cam, *ANNO_C); C.face(fr, x, y - 10, 150, "smug", t - WT("twist?") - 0.4)
        p = put(fr, "annobon_man_talk" if t >= WT("speak") else "annobon_man_wave", [W - 290, 1340], 0, 0, 310, WT("On", 3) - 0.1, WT("today") - 0.1)
    # ---- three official languages
    if WT("today") <= t < WT("A", 8):
        x, y = scr(cam, 10.4, 1.7); C.face(fr, x, y, max(80, min(140, pxd * 0.8)), "laugh" if t >= WT("Portuguese.", 3) else "happy", t - WT("today"))
        put(fr, "pt_envoy_smug", [230, 1340], 0, 0, 290, WT("Portuguese.", 3) - 0.1, WT("A", 8) - 0.1)
    # ---- ending
    if WT("A", 8) + 0.4 <= t:
        x, y = scr(cam, -45.0, -4.0); C.face(fr, x, y, 110, "smug", t - WT("Brazil.", 2) + 0.2) if t >= WT("Brazil.", 2) - 0.2 else None
        put(fr, "es_envoy_deal", [W - 290, 1340], 0, 0, 290, WT("Thanks") - 0.1)
        put(fr, "pt_envoy_offer", [W / 2 - 60, 1340], 0, 0, 290, WT("Thanks"))
    return fr

def frame(t):
    fr = scene(t)
    if 0.2 <= t < WT("This") - 0.2: bigtext(fr, "SPANISH... IN AFRICA?!", t - 0.2, 99, y=420, size=74, col=C.YEL)
    if WT("only") <= t < WT("But") - 0.1: sticker(fr, "ONLY ONE IN AFRICA", "y", t - WT("only"), 1)
    if WT("Portuguese") <= t < WT("Annobón,") - 0.1: sticker(fr, "PORTUGAL GOT HERE FIRST", "g", t - WT("Portuguese"), 1)
    if WT("year\",") - 0.2 <= t < WT("Then,") + 0.2: sticker(fr, "ANO BOM = GOOD YEAR", "y", t - WT("year\",") + 0.2, 1)
    bigtext(fr, "1778", t - WT("1778,") + 0.1, WT("Spain") - WT("1778,"))
    if WT("Brazil.") <= t < WT("So") - 0.1: sticker(fr, "PORTUGAL KEEPS BRAZIL", "g", t - WT("Brazil."), 1)
    if WT("islands.", 2) <= t < WT("sends"): sticker(fr, "+ 2 ISLANDS", "y", t - WT("islands.", 2), 1)
    if WT("coast.\"") <= t < WT("sends"): sticker(fr, "+ A PIECE OF COAST", "y", t - WT("coast.\""), 2)
    if WT("terribly.") <= t < WT("So", 2) - 0.1: stamp(fr, "FAIL", t - WT("terribly."), x=W / 2 - 60, y=560, size=96)
    if WT("decades,") <= t < WT("British") - 0.1: sticker(fr, "OWNER: SPAIN", "r", t - WT("decades,"), 1)
    if WT("even") <= t < WT("British") - 0.1: sticker(fr, "SPANIARDS THERE: 0", "y", t - WT("even"), 2)
    if WT("navy") <= t < WT("In", 6) - 0.1: sticker(fr, "BRITISH NAVY BASE", "b", t - WT("navy"), 1)
    bigtext(fr, "1800s", t - WT("1800s,") + 0.1, 1.4, y=400, size=140)
    if WT("Plantations,") <= t < WT("All") - 0.1: sticker(fr, "PLANTATIONS", "g", t - WT("Plantations,"), 1)
    if WT("churches,") <= t < WT("All") - 0.1: sticker(fr, "CHURCHES", "y", t - WT("churches,"), 2)
    if WT("schools.") <= t < WT("All") - 0.1: sticker(fr, "SCHOOLS", "b", t - WT("schools."), 3)
    if WT("Spanish.", 4) <= t < WT("When") - 0.1: stamp(fr, "ALL IN SPANISH", t - WT("Spanish.", 4), x=W / 2, y=520, size=72)
    bigtext(fr, "1968: INDEPENDENCE", t - WT("1968,") + 0.1, WT("twist?") - WT("1968,") - 0.2, y=400, size=78, col=C.YEL)
    if WT("twist?") <= t < WT("creole") - 0.1: sticker(fr, "THE TWIST", "r", t - WT("twist?"), 1)
    if WT("creole") <= t < WT("And", 7) - 0.1: sticker(fr, "CREOLE FROM PORTUGUESE", "g", t - WT("creole"), 1)
    if WT("Spanish,", 5) <= t < WT("A", 8) - 0.1: sticker(fr, "1. SPANISH", "r", t - WT("Spanish,", 5), 1)
    if WT("French...") <= t < WT("A", 8) - 0.1: sticker(fr, "2. FRENCH", "b", t - WT("French..."), 2)
    if WT("Portuguese.", 3) <= t < WT("A", 8) - 0.1: sticker(fr, "3. PORTUGUESE?!", "g", t - WT("Portuguese.", 3), 3)
    if t >= WT("A", 8): sticker(fr, "SPANISH IN AFRICA", "r", t - WT("A", 8), 1)
    if t >= WT("Thanks"): sticker(fr, "THANKS TO A DEAL", "y", t - WT("Thanks"), 2)
    if t >= WT("Brazil.", 2) - 0.2: sticker(fr, "ABOUT BRAZIL", "g", t - WT("Brazil.", 2) + 0.2, 3)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("Spanish?"), WT("Equatorial") + 0.2, WT("good"), WT("keep"), WT("Deal!"), WT("base."), WT("language", 2), WT("Portuguese.", 3)): s.add("boing", at, 0.9)
    for at in (WT("only"), WT("Portuguese"), WT("year\","), WT("1778,"), WT("Brazil."), WT("islands.", 2), WT("coast.\""), WT("decades,"), WT("even"), WT("navy"),
               WT("1800s,"), WT("Plantations,"), WT("churches,"), WT("schools."), WT("1968,"), WT("twist?"), WT("creole"), WT("Spanish,", 5), WT("French..."),
               WT("A", 8), WT("Thanks"), WT("Brazil.", 2) - 0.2): s.add("thud", at)
    s.add("thud", WT("terribly."), 1.3); s.add("thud", WT("Spanish.", 4), 1.3); s.add("waves", WT("sends"), 0.5, d=2.5); s.add("pop", WT("New"), 0.9)
    s.add("whoosh", WT("Two")); s.add("whoosh", WT("Take")); s.add("ding", WT("Deal!") + 0.2); s.add("ding", WT("Portuguese.", 3), 0.8)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "ekvator_ginesi")

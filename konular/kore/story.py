"""Korea 1945: "Two Officers Split Korea in 30 Minutes". House map style.

python story.py              -> out/kore.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import box, LineString
from shapely.ops import linemerge, unary_union
import lms.core as C
import lms.kapak as KP
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, fill, stripes, path_line

# ------------------------------------------------------------------ map + words
C.setup_map(95.0, 175.0, 56.0, 18.0, K=100.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

G = C.V.countries(["North Korea", "South Korea", "Japan", "Russia", "China"])
NK, SK, JP, RU = G["North Korea"], G["South Korea"], G["Japan"], G["Russia"]
KOREA = unary_union([NK, SK]).buffer(0)
NORTH38 = KOREA.intersection(box(120, 38.0, 135, 44)); SOUTH38 = KOREA.intersection(box(120, 30, 135, 38.0))
_mdl = NK.boundary.intersection(SK.buffer(0.004))
_mdl = linemerge([g for g in getattr(_mdl, "geoms", [_mdl]) if g.geom_type == "LineString"])
_mdl = max(getattr(_mdl, "geoms", [_mdl]), key=lambda g: g.length)
MDL = list(_mdl.coords); MDL = MDL if MDL[0][0] < MDL[-1][0] else MDL[::-1]          # today's line (armistice), west -> east
DMZ = LineString(MDL).buffer(0.018).intersection(KOREA)                                # ~2 km each side
P38 = [(124.6, 38.0), (129.2, 38.0)]
SEOUL, PYONG, TOKYO = (126.98, 37.57), (125.75, 39.03), (139.69, 35.69)
JPC, SOV, USC = (236, 176, 120), (205, 70, 60), (70, 110, 190)
NKC, SKC = (205, 70, 60), (70, 110, 190)

def flag(fr, x, y, kind, s=1.0):
    w, h = int(70 * s), int(46 * s); im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "japan":
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(255, 255, 255)); r = h * 0.3; d.ellipse((4 + w / 2 - r, 4 + h / 2 - r, 4 + w / 2 + r, 4 + h / 2 + r), fill=(200, 16, 46))
    elif kind == "ussr":
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(204, 0, 0))
        cx, cy, r = 4 + w * 0.2, 4 + h * 0.3, 7 * s
        d.polygon([(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)], fill=(255, 215, 0))
    elif kind == "usa":
        for i in range(7): d.rectangle((4, 4 + i * h / 7, 4 + w, 4 + (i + 0.5) * h / 7), fill=(178, 34, 52))
        d.rectangle((4 + 0, 4 + 3.5 * h / 7, 4 + w, 4 + 3.5 * h / 7), fill=(178, 34, 52))
        d.rectangle((4, 4, 4 + w * 0.42, 4 + h * 0.54), fill=(60, 59, 110))
    d.rectangle((3, 3, 5 + w, 5 + h), outline=C.INK, width=3)
    ImageDraw.Draw(fr).line((x, y, x, y - 110 * s), fill=C.INK + (255,), width=int(5 * s)); C.paste(fr, im, x, y - 112 * s)

def graticule(fr, cam, a, hi=None):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for la in (36, 37, 38, 39, 40, 41):
        x0, y0 = scr(cam, 123.0, la); x1, y1 = scr(cam, 131.5, la)
        n = 40
        for i in range(0, n, 2):
            d.line((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n), fill=(60, 80, 110, int(170 * a)), width=4)
        d.text((x1 - 10, y1 - 6), f"{la}°N", font=C.nunito(30), fill=(60, 80, 110, int(230 * a)), anchor="rm")
    fr.alpha_composite(lay)

def countdown(fr, t):
    t0, t1 = WT("minutes.", 2), WT("Done.")
    if not (t0 - 0.2 <= t < t1 + 1.2): return
    u = min(1, max(0, (t - t0) / (t1 - t0))); sec = int(round(30 * 60 * (1 - u) ** 1.6)); sec = max(sec, 40) if t < t1 else 37
    k = eback((t - t0 + 0.2) / 0.4)
    C.sprite_at(fr, C.spr("icon_clock"), W - 140, 900, 150 * k, shadow=False)
    col = C.RED if sec < 300 else C.CREAM
    ImageDraw.Draw(fr).text((W - 140, 950), f"{sec // 60:02d}:{sec % 60:02d}", font=C.nunito(int(64 * k)), fill=col, anchor="mm", stroke_width=9, stroke_fill=C.INK)

# ------------------------------------------------------------------ camera (lon, lat, span in degrees)
K = C.K
KV = (127.6, 37.6, 9.5); KCLOSE = (127.4, 37.9, 6.5); REG = (131.0, 38.5, 26.0); PAC = (150.0, 37.0, 48.0)
C.KEYS[:] = [K(0.0, (127.6, 37.8, 8.5), "lin"), K(WT("August") - 0.2, KV, "lin"), K(WT("August") + 0.6, REG, "ease"),
    K(WT("Soviet") - 0.3, (130.0, 39.5, 22.0), "lin"), K(WT("Americans") - 0.2, (131.0, 39.0, 22.0), "lin"), K(WT("very") + 0.4, PAC, "ease"),
    K(WT("So,") - 0.2, (150.0, 37.0, 46.0), "lin"), K(WT("late") + 0.5, KV, "ease"), K(WT("magazine.") + 0.3, (127.6, 37.6, 9.0), "lin"),
    K(WT("printed"), KCLOSE, "ease"), K(WT("Neat.") + 0.2, (127.4, 37.9, 6.2), "lin"), K(WT("expect"), KV, "ease"),
    K(WT("twist.") - 0.2, (127.6, 37.6, 9.0), "lin"), K(WT("twist.") + 0.6, (127.3, 38.0, 4.2), "ease"), K(WT("sides.") + 0.2, (127.3, 38.0, 4.0), "lin"),
    K(WT("picked") - 0.2, KV, "ease"), K(TOTAL + 5, (127.6, 37.7, 8.8), "lin")]

# ------------------------------------------------------------------ scene
def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    split, gov, twist = WT("half."), WT("governments."), WT("Today's")
    # owners
    if WT("ruled") - 0.2 <= t < split:
        fill(fr, cam, KOREA, JPC, 0.45 * ease((t - WT("ruled") + 0.2) / 0.6)); fill(fr, cam, JP, JPC, 0.45 * ease((t - WT("ruled") + 0.2) / 0.6))
    elif WT("Japan") - 0.2 <= t < split: fill(fr, cam, JP, JPC, 0.45 * ease((t - WT("Japan") + 0.2) / 0.6))
    if WT("Soviet") - 0.2 <= t: fill(fr, cam, RU.intersection(box(100, 35, 175, 60)), SOV, 0.30 * ease((t - WT("Soviet") + 0.2) / 0.6))
    if split <= t < twist + 0.4:
        a = 0.5 * ease((t - split) / 0.5); fill(fr, cam, NORTH38, SOV if t < gov else NKC, a); fill(fr, cam, SOUTH38, USC if t < gov else SKC, a)
    if t >= twist + 0.4:
        a = 0.5; fill(fr, cam, NK, NKC, a); fill(fr, cam, SK, SKC, a)
    # graticule and the 38th parallel
    ga = ease((t - WT("printed") + 0.2) / 0.5) * (1 - ease((t - WT("thirty-eighth") - 1.2) / 0.6)) if WT("printed") - 0.2 <= t else 0
    graticule(fr, cam, ga)
    if t < WT("August") - 0.3:                                     # hook: a pencil line drawn in seconds
        if t >= WT("split") - 0.2:
            u = ease((t - WT("split") + 0.2) / 1.2); path_line(fr, cam, P38, C.INK, prog=u, w=9)
            x, y = scr(cam, P38[0][0] + (P38[1][0] - P38[0][0]) * u, 38.0); C.sprite_at(fr, C.spr("icon_pencil"), x + 40, y + 10, 140, shadow=False)
    elif t >= WT("thirty-eighth") - 0.1:
        dim = 0.35 if t >= WT("isn't") else 1.0
        g = 0.9 if WT("thirty-eighth") <= t < WT("half.") + 0.8 else 0.0
        u = ease((t - WT("thirty-eighth") + 0.1) / 1.4)
        if dim < 1:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); path_line(lay, cam, P38, C.INK, prog=1, w=7, dash=True); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * dim))); fr.alpha_composite(lay)
        else: path_line(fr, cam, P38, C.INK, prog=u, w=9, glow=g)
        if WT("Done.") + 1.3 <= t < WT("isn't") or WT("thirty-eighth") <= t < WT("minutes.", 2):
            x, y = scr(cam, *P38[1]); tag(fr, x + 20, y - 50, "38°N", (60, 80, 110), t - WT("thirty-eighth"), 40)
    if t >= WT("isn't") - 0.1:                                     # today's line and the DMZ
        g = 0.85 if t < WT("wiggly") + 1.0 else 0.0
        path_line(fr, cam, MDL, (200, 40, 40), prog=ease((t - WT("isn't") + 0.1) / 1.8), w=8, glow=g)
    if t >= WT("strip") - 0.2: stripes(fr, cam, DMZ, (238, 214, 150), (150, 120, 90), 0.85 * ease((t - WT("strip") + 0.2) / 0.5))
    # ---- opening (first ~16 s): something new on every half sentence, the map itself reacts
    aug = WT("August")
    if t < aug + 0.6:
        kx, ky = scr(cam, 127.7, 38.9); fs = max(60, min(150, cam.s * C.MAP["K"] * 0.9))
        ex = "shocked" if WT("split") + 0.6 <= t < WT("map.") else "worried" if t >= WT("map.") else "calm"
        C.face(fr, kx, ky, fs, ex, t - 0.1, look=0.6 if t < WT("split") else 0.0, lidc=(226, 212, 178))
        put(fr, "officer_b_watch", [W - 230, 1700], 0, 0, 360, 0.2, aug - 0.2)
        nm = "officer_a_map" if t >= WT("map.") - 0.1 else "officer_a_pencil"
        p = put(fr, nm, [230, 1700], 0, 0, 360, WT("thirty") - 0.1, aug - 0.2)
        if p and WT("minutes.") <= t < WT("map.") - 0.1: bubble(fr, p[0] + 40, p[1] - 40, "DONE!", t - WT("minutes."), burst=True)
        if WT("thirty") - 0.1 <= t: put(fr, "icon_clock", [W - 230, 1250], 0, 0, 150, WT("thirty") - 0.1, aug - 0.2, shadow=False)
        m = put(fr, "korean_man_what", (127.0, 36.2), 0, 0, 250, WT("two?") - 0.2, aug - 0.2)
        if m: bubble(fr, m[0] + 170, m[1] + 10, "WHAT?!", t - WT("two?"), burst=True)
    if WT("World") - 0.2 <= t < WT("Now"):
        jx, jy = scr(cam, 137.4, 36.5); fs = max(75, min(110, cam.s * C.MAP["K"] * 2.2))
        C.face(fr, jx, jy, fs, "sweat" if t >= WT("surrender,") - 0.1 else "worried", t - WT("World") + 0.2, lidc=(236, 176, 120))
        if WT("surrender,") <= t < WT("and", 2): bubble(fr, jx + 40, jy - 130, "WE GIVE UP...", t - WT("surrender,"), size=36)
    if WT("ruled") - 0.2 <= t < WT("So,"):
        kx, ky = scr(cam, 127.6, 39.6); fs = max(75, min(110, cam.s * C.MAP["K"] * 2.2))
        C.face(fr, kx, ky, fs, "worried" if t >= WT("Soviet") else "sad", t - WT("ruled") + 0.2, lidc=(236, 176, 120))
        if t < WT("Now"):
            jx, jy = scr(cam, 135.2, 35.2); kx2, ky2 = scr(cam, 129.3, 36.6); KP.arrow(fr, jx - 20, jy + 10, kx2 + 30, ky2, w=18)
        put(fr, "korean_woman_worried", (127.6, 35.2), 0, 0, 190, WT("Korea") - 0.1, WT("So,") - 0.2)
    # faces later in the story
    if WT("half.") - 0.1 <= t < WT("Neat."):
        x, y = scr(cam, 127.0, 39.7); C.face(fr, x, y, 120, "shocked", t - WT("half.") + 0.1)
    if WT("okay.") <= t < WT("temporary.") + 0.2:
        x, y = scr(cam, 128.6, 40.6); C.face(fr, x, y, 110, "smug", t - WT("okay."))
    if WT("wiggly") <= t < WT("picked") - 0.1:
        x, y = scr(cam, 126.4, 38.75); C.face(fr, x, y, 110, "sad", t - WT("wiggly"))
        x, y = scr(cam, 128.3, 37.2); C.face(fr, x, y, 120, "sad", t - WT("wiggly") - 0.2)
    # places
    sx, sy = scr(cam, *SEOUL); px, py = scr(cam, *PYONG)
    if WT("Seoul,") - 0.1 <= t:
        put(fr, "icon_gate", SEOUL, 0, 10, 110, WT("Seoul,") - 0.1, shadow=False)
        tag(fr, sx, sy + 50, "SEOUL", (150, 110, 40), t - WT("Seoul,"), 40)
    if gov - 0.1 <= t < twist:
        tag(fr, px, py + 50, "NORTH", NKC, t - gov, 42); tag(fr, sx, sy + 120, "SOUTH", SKC, t - gov, 42)
    if t >= twist:
        tag(fr, px, py + 50, "NORTH KOREA", NKC, t - twist, 40); tag(fr, sx + 40, sy + 120, "SOUTH KOREA", SKC, t - twist, 40)
    # Japan, the surrender
    tx, ty = scr(cam, *TOKYO)
    if WT("Japan") - 0.2 <= t < WT("So,"):
        fx_, fy_ = scr(cam, 137.4, 36.5); flag(fr, fx_ + 120, fy_ + 110, "japan", 0.9)
        put(fr, "icon_white_flag", [fx_ - 150, fy_ + 110], 0, 0, 130, WT("surrender,") - 0.1, WT("So,") - 0.2, shadow=False)
    # the Soviets come down from the north
    if WT("Soviet") - 0.2 <= t < WT("So,"):
        u = ease((t - WT("Soviet") + 0.2) / 2.0); lo, la = 130.5 - 1.6 * u, 44.5 - 2.6 * u
        p = put(fr, "soviet_march", (lo, la), 0, 0, 220, WT("Soviet") - 0.2, WT("So,") - 0.2)
        x, y = scr(cam, lo, la); flag(fr, int(x + 90), int(y), "ussr", 0.8)
    if WT("Americans") - 0.2 <= t < WT("So,"):
        bigtext(fr, "USA", t - WT("very"), 99, y=1020, size=110, col=C.CREAM)
        if t >= WT("very") + 0.2: KP.arrow(fr, W / 2 + 140, 1020, W - 60, 1020)
        bigtext(fr, "11,000 KM AWAY", t - WT("far"), 99, y=1150, size=80, col=C.YEL)
    # Washington: the two officers, a lamp and a clock
    if WT("late") <= t < WT("expect"):
        put(fr, "icon_lamp", [W - 170, 1500], 0, 0, 170, WT("late"), WT("expect") - 0.2, shadow=False)
        nm_a = "officer_a_happy" if t >= WT("Neat.") else "officer_a_map" if t >= WT("Just") else "officer_a_think"
        nm_b = "officer_b_point" if t >= WT("see") else "officer_b_watch"
        a = put(fr, nm_a, [250, 1660], 0, 0, 330, WT("officers") - 0.1, WT("expect") - 0.2)
        b = put(fr, nm_b, [W - 300, 1660], 0, 0, 330, WT("officers"), WT("expect") - 0.2)
        if WT("Just") <= t < WT("need"): put(fr, "icon_map", [W / 2, 1400], 0, 0, 220, WT("magazine.") - 0.1, WT("need") - 0.1, shadow=False)
    if WT("Koreans") - 0.1 <= t < WT("Just"):
        p = put(fr, "korean_man_what", SEOUL, 0, 0, 240, WT("Koreans") - 0.1, WT("Just") - 0.1)
        if p: bubble(fr, p[0] + 40, p[1] - 40, "HELLO?", t - WT("room."), size=40)
    # the Soviets say okay
    if WT("expect") - 0.1 <= t < WT("temporary.") + 0.2:
        nm = "soviet_okay" if t >= WT("okay.") - 0.1 else "soviet_stern"
        p = put(fr, nm, PYONG, 0, -40, 300, WT("expect") - 0.1, WT("temporary."))
        if p and WT("say") <= t < WT("okay.") - 0.1: bubble(fr, p[0] + 40, p[1] - 40, "...", t - WT("say", 2) + 0.4, size=44)
        if p and t >= WT("okay.") - 0.1: bubble(fr, p[0] + 40, p[1] - 40, "OKAY.", t - WT("okay.") + 0.1, burst=True)
        if WT("expect") <= t < WT("okay.") - 0.1:
            put(fr, "officer_a_think", [230, 1660], 0, 0, 300, WT("expect"), WT("okay.") - 0.2)
        if t >= WT("okay."): put(fr, "officer_b_shrug", [230, 1660], 0, 0, 300, WT("okay."), WT("temporary."))
    # 1950-53 and the people
    if WT("war.", 2) - 0.1 <= t < WT("twist."):
        put(fr, "korean_woman_worried", (128.6, 36.4), 0, 0, 260, WT("war.", 2) - 0.1, WT("twist.") - 0.2)
    if WT("ceasefire.") - 0.1 <= t < WT("twist."):
        put(fr, "icon_document", (126.0, 38.2), 0, 0, 140, WT("ceasefire.") - 0.1, WT("twist.") - 0.2, shadow=False)
    if WT("strip") <= t < WT("picked") - 0.1:
        put(fr, "icon_fence", (127.9, 38.3), 0, 30, 140, WT("strip"), WT("picked") - 0.2, shadow=False)
        x, y = scr(cam, 127.9, 38.4); tag(fr, x, y - 170, "NO MAN'S LAND", (120, 100, 80), t - WT("man's"), 38)
    if WT("picked") - 0.1 <= t:
        put(fr, "korean_woman_wave", (129.3, 36.0), 0, 0, 260, WT("still") - 0.1)
        put(fr, "korean_man_point", (126.3, 39.6), 0, 0, 260, WT("picked"))
    return fr

def frame(t):
    fr = scene(t)
    if 0.2 <= t < WT("split"): bigtext(fr, "HOW LONG?", t - 0.2, 99, y=380, size=130)
    if WT("split") <= t < WT("August") - 0.2: bigtext(fr, "30 MIN?!", t - WT("thirty"), 99, y=380, size=150, col=C.YEL)
    if WT("map.") - 0.1 <= t < WT("August") - 0.2: put(fr, "icon_map", [W / 2, 1560], 0, 0, 200, WT("map.") - 0.1, WT("August") - 0.3, shadow=False)
    bigtext(fr, "AUGUST 1945", t - WT("August") + 0.1, 2.2, size=120)
    if WT("thirty-five") <= t < WT("Now") - 0.1: bigtext(fr, "1910 - 1945", t - WT("thirty-five"), 99, y=1430, size=90, col=C.YEL)
    if WT("War") <= t < WT("Now") - 0.1: sticker(fr, "WORLD WAR II: ENDING", "b", t - WT("War"), 1)
    if WT("thirty-five") <= t < WT("Now") - 0.1: sticker(fr, "JAPAN RULED KOREA: 35 YEARS", "r", t - WT("thirty-five"), 2)
    if WT("late") <= t < WT("No") - 0.1: sticker(fr, "WASHINGTON, D.C.", "b", t - WT("late"), 1)
    if WT("Draw") <= t < WT("No") - 0.1: sticker(fr, "\"DRAW A LINE.\"", "y", t - WT("Draw"), 2)
    if WT("Soviets") <= t < WT("No") - 0.1: sticker(fr, "NORTH: SOVIETS / SOUTH: USA", "g", t - WT("Soviets"), 3)
    if WT("experts.") <= t < WT("Just") - 0.1: stamp(fr, "NO EXPERTS", t - WT("experts."), y=1120)
    if WT("magazine.") <= t < WT("Then") - 0.1: sticker(fr, "1 MAGAZINE MAP", "y", t - WT("magazine."), 1)
    if WT("simple.") <= t < WT("Then") - 0.1: sticker(fr, "SIMPLE.", "b", t - WT("simple."), 2)
    if WT("fast.") <= t < WT("Then") - 0.1: sticker(fr, "FAST.", "g", t - WT("fast."), 3)
    if WT("half.") <= t < WT("Neat.") - 0.1: sticker(fr, "ROUGHLY HALF", "y", t - WT("half."), 1)
    if WT("Seoul,") <= t < WT("expect") - 0.1: sticker(fr, "SEOUL: AMERICAN SIDE", "b", t - WT("Seoul,"), 2)
    if WT("Neat.") <= t < WT("expect") - 0.1: sticker(fr, "NEAT.", "g", t - WT("Neat."), 1)
    if WT("Done.") <= t < WT("expect") - 0.1: sticker(fr, "DONE.", "y", t - WT("Done."), 3)
    countdown(fr, t)
    if WT("temporary.") <= t < WT("But") - 0.1: sticker(fr, "TEMPORARY", "y", t - WT("temporary."), 1)
    if WT("governments.") <= t < WT("1950,") - 0.1: sticker(fr, "2 GOVERNMENTS", "r", t - WT("governments."), 1)
    bigtext(fr, "1950", t - WT("1950,") + 0.1, WT("ceasefire.") - WT("1950,") - 0.3)
    bigtext(fr, "1953: CEASEFIRE", t - WT("ceasefire.") + 0.1, WT("twist.") - WT("ceasefire.") + 0.3, size=110, col=C.YEL)
    if WT("twist.") <= t < WT("wiggly") - 0.1: sticker(fr, "THE TWIST", "r", t - WT("twist."), 1)
    if WT("isn't") <= t < WT("wiggly") - 0.1: sticker(fr, "NOT THE 38TH ANYMORE", "y", t - WT("isn't"), 2)
    if WT("wiggly") <= t < WT("picked") - 0.1: sticker(fr, "WIGGLY LINE", "r", t - WT("wiggly"), 1)
    if WT("strip") <= t < WT("picked") - 0.1: sticker(fr, "~4 KM NO MAN'S LAND", "y", t - WT("strip"), 2)
    if t >= WT("picked"): sticker(fr, "30 MINUTES", "y", t - WT("picked"), 1)
    if t >= WT("magazine", 2): sticker(fr, "1 MAGAZINE MAP", "b", t - WT("magazine", 2), 2)
    if t >= WT("eighty"): sticker(fr, "80 YEARS LATER", "r", t - WT("eighty"), 3)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    s.add("scratch", WT("split") - 0.2, d=1.4); s.add("scratch", WT("thirty-eighth") - 0.1, d=1.5); s.add("scratch", WT("isn't") - 0.1, d=1.8)
    for at in (WT("Koreans"), WT("okay."), WT("see")): s.add("boing", at, 0.9)
    for at in (WT("thirty"), WT("map."), WT("August"), WT("War"), WT("thirty-five"), WT("late"), WT("Draw"), WT("Soviets"), WT("magazine."), WT("simple."), WT("fast."),
               WT("half."), WT("Seoul,"), WT("Neat."), WT("Done."), WT("temporary."), WT("governments."), WT("1950,"), WT("ceasefire."), WT("twist."), WT("isn't"),
               WT("wiggly"), WT("strip"), WT("picked"), WT("magazine", 2), WT("eighty")): s.add("thud", at)
    s.add("thud", WT("experts."), 1.3); s.add("ding", WT("Done.") + 0.3); s.add("ding", WT("twist."), 0.8)
    for i in range(12): s.add("pop", WT("minutes.", 2) + 0.4 + i * (WT("Done.") - WT("minutes.", 2)) / 12, 0.25)   # clock ticks
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "kore")

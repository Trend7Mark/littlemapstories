"""Bir Tawil v3 (funny script): one continuous, flat, soft map. No cards. Big-head characters stand at real places,
countries are coloured by owner, numbers count, bubbles and stamps carry the jokes."""
import os, sys, math, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ["BT_LENIENT"] = "1"
import render_bt as B
del os.environ["BT_LENIENT"]
import vecmap as V
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import box
from shapely.ops import unary_union
M, RS, MB = B.M, B.RS, B.MB
W, H, FPS = B.W, B.H, B.FPS
ease, eout, eback, cl = B.ease, B.eout, B.eback, B.cl
WT, scr, TOTAL = B.WT, B.scr, B.TOTAL
RS.CARDS = []

# ------------------------------------------------------------------ soft flat map style
M.TILT = math.radians(10)
M.TOPMASK = Image.new("L", (W, H), 0); M.HAZEMASK = Image.new("L", (W, H), 0)
LANDC = (226, 212, 178)
V.DEEP = np.array([92, 138, 150], np.float32); V.SHAL = np.array([108, 156, 166], np.float32); V.FOAM = np.array([150, 196, 206], np.float32)
V.INKC = np.array([78, 128, 150], np.float32); V.GREEN = np.array(LANDC, np.float32); V.GRAT = 0.0; V.BORDER = 0.0
V.STORY.clear(); V.PAL[:] = [LANDC] * len(V.PAL)
M.SP = os.path.join(B.BT, "bh"); M.spr.cache_clear()

# ------------------------------------------------------------------ regions
EG, SD, BTG, HALG = B._g["Egypt"], B._g["Sudan"], B._g["Bir Tawil"], B._halg
U = unary_union([EG, SD, BTG]).buffer(0)
NORTH = U.intersection(box(0, 22.0, 60, 40)).difference(HALG.buffer(0.002))
SOUTH = U.intersection(box(0, 0, 60, 22.0)).difference(BTG.buffer(0.002))
def rings(g, min_area=0.0):
    gs = g.geoms if hasattr(g, "geoms") else [g]
    return [np.array(p.exterior.coords) for p in gs if p.geom_type == "Polygon" and p.area > min_area]
R_B = rings(BTG)
EGC, SDC, NONE = (232, 140, 60), (96, 170, 90), (238, 214, 150)
CAIRO, KHART = (31.24, 30.04), (32.53, 15.59)
TOWNS = [(35.59, 23.13), (36.40, 22.37), (36.62, 22.21)]

def view_box(cam):
    pts = []
    for x, y in ((0, 0), (W, 0), (W, H), (0, H), (W / 2, 0)):
        u, v = cam.unproj(x, y); lon = u / MB.K + MB.LON0; my = MB.MTOP - v / MB.K
        pts.append((lon, math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)))
    lo = [p[0] for p in pts]; la = [p[1] for p in pts]; mx = (max(lo) - min(lo)) * 0.15 + 0.2; my_ = (max(la) - min(la)) * 0.15 + 0.2
    return box(min(lo) - mx, max(-80, min(la) - my_), max(lo) + mx, min(80, max(la) + my_))
def fill(fr, cam, G, col, a):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for P in rings(G.intersection(view_box(cam))):
        Q = [scr(cam, lo, la) for lo, la in P[::max(1, len(P) // 900)]]
        if len(Q) > 2: d.polygon(Q, fill=col + (int(255 * a),))
    fr.alpha_composite(lay)
def stripes(fr, cam, G, c1, c2, a):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for P in rings(G.intersection(view_box(cam))): d.polygon([scr(cam, lo, la) for lo, la in P], fill=255)
    st = Image.new("RGBA", (W, H), c1 + (255,)); ds = ImageDraw.Draw(st)
    for x in range(-H, W, 44): ds.line((x, H, x + H, 0), fill=c2 + (255,), width=20)
    st.putalpha(m.point(lambda v: int(v * a))); fr.alpha_composite(st)

def owners(t):
    """(halaib colour, bir tawil colour); None before the countries are introduced"""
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

# ------------------------------------------------------------------ small things
def flag(fr, x, y, kind, s=1.0):
    w, h = int(70 * s), int(46 * s); im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind in ("egypt", "sudan"):
        for i, c in enumerate([(206, 17, 38), (255, 255, 255), (20, 20, 20)]): d.rectangle((4, 4 + i * h / 3, 4 + w, 4 + (i + 1) * h / 3), fill=c)
        if kind == "egypt": d.ellipse((4 + w / 2 - 6 * s, 4 + h / 2 - 6 * s, 4 + w / 2 + 6 * s, 4 + h / 2 + 6 * s), fill=(196, 160, 40))
        else: d.polygon([(4, 4), (4 + w * 0.42, 4 + h / 2), (4, 4 + h)], fill=(0, 114, 41))
    else:
        d.rectangle((4, 4, 4 + w, 4 + h), fill=(1, 33, 105))
        for a, b in (((4, 4), (4 + w, 4 + h)), ((4, 4 + h), (4 + w, 4))): d.line((a, b), fill=(255, 255, 255), width=int(9 * s)); d.line((a, b), fill=(200, 16, 46), width=int(3 * s))
        d.rectangle((4, 4 + h / 2 - 7 * s, 4 + w, 4 + h / 2 + 7 * s), fill=(255, 255, 255)); d.rectangle((4 + w / 2 - 7 * s, 4, 4 + w / 2 + 7 * s, 4 + h), fill=(255, 255, 255))
        d.rectangle((4, 4 + h / 2 - 4 * s, 4 + w, 4 + h / 2 + 4 * s), fill=(200, 16, 46)); d.rectangle((4 + w / 2 - 4 * s, 4, 4 + w / 2 + 4 * s, 4 + h), fill=(200, 16, 46))
    d.rectangle((3, 3, 5 + w, 5 + h), outline=M.INK, width=3)
    ImageDraw.Draw(fr).line((x, y, x, y - 110 * s), fill=M.INK + (255,), width=int(5 * s)); M.paste(fr, im, x, y - 112 * s)
NOW = {"t": 0.0}
def put(fr, cam, name, anc, dx, dy, h, t0, t1=1e9, flip=False, bob=False, shadow=True):
    """sprite with its feet at anc (lon/lat tuple or [x, y] screen); pops in and out"""
    t = NOW["t"]
    if not (t0 - 0.05 <= t < t1 + 0.3): return None
    k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3))
    if k < 0.03: return None
    x, y = scr(cam, *anc) if isinstance(anc, tuple) else tuple(anc); x += dx; y += dy
    if bob: y -= abs(math.sin((t - t0) * 7)) * 10
    img = M.spr(name)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    RS.sprite_at(fr, img, x, y, h * k, shadow=shadow); return x, y - h * k
def bubble(fr, x, y, text, ds, burst=False, size=44):
    k = eback(ds / 0.3)
    if k < 0.05: return
    f = M.nunito(int(size * k)); d = ImageDraw.Draw(fr); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 60), W - tw / 2 - 60)
    if burst:
        r1, r2, n = (tw / 2 + 44) * k, (tw / 2 + 14) * k, 14
        P = [(x + (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n), y + (r1 if i % 2 == 0 else r2) * 0.6 * math.sin(math.pi * i / n)) for i in range(2 * n)]
        d.polygon(P, fill=(255, 214, 72, 255), outline=M.INK + (255,), width=5)
    else:
        bw, bh = tw / 2 + 26, size * 0.85 * k
        d.polygon([(x - 18, y + bh - 2), (x + 10, y + bh - 2), (x - 26, y + bh + 34 * k)], fill=(255, 252, 244, 255), outline=M.INK + (255,))
        d.rounded_rectangle((x - bw, y - bh, x + bw, y + bh), 22, fill=(255, 252, 244, 255), outline=M.INK + (255,), width=5)
    d.text((x, y + 2), text, font=f, fill=M.INK, anchor="mm")
def bigtext(fr, text, ds, dur, y=330, size=170, col=(255, 250, 238)):
    if ds < 0 or ds > dur: return
    k = eback(ds / 0.35) * (1 - ease((ds - dur + 0.3) / 0.3))
    if k < 0.03: return
    ImageDraw.Draw(fr).text((W / 2, y), text, font=M.nunito(int(size * k)), fill=col, anchor="mm", stroke_width=12, stroke_fill=M.INK)
def stamp(fr, text, ds, x=W / 2, y=1150, size=84, rot=-12):
    if ds < 0: return
    k = 1 + 1.5 * (1 - eout(ds / 0.25)); f = M.nunito(int(size * k)); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=f)
    im = Image.new("RGBA", (int(tw + 80), int(size * k * 1.8)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), 18, outline=(210, 40, 40, 235), width=int(10 * k))
    d.text((im.width / 2, im.height / 2), text, font=f, fill=(210, 40, 40, 235), anchor="mm")
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC); M.paste(fr, im, x - im.width / 2, y - im.height / 2)
def red_x(fr, x, y, ds, s=70):
    k = eback(ds / 0.25)
    if k < 0.03: return
    d = ImageDraw.Draw(fr); s *= k
    for a_, b_ in (((x - s, y - s), (x + s, y + s)), ((x - s, y + s), (x + s, y - s))):
        d.line((a_, b_), fill=M.INK + (255,), width=30); d.line((a_, b_), fill=(220, 50, 40, 255), width=20)
def mini_bt(fr, cx, cy, s):
    P = (B.BIRT - np.array(B.BT_C)) * np.array([1, -1]) * s
    ImageDraw.Draw(fr).polygon([(cx + p[0], cy + p[1]) for p in P], fill=(240, 200, 90, 255), outline=M.INK + (255,))

# ------------------------------------------------------------------ camera (span = width in degrees)
def K(t, v, mode): return (t, v[0], v[1] + v[2] * 0.02, v[2], mode)
WIDE = (31.6, 22.6, 19.0); BTV = (33.65, 21.9, 2.4); MID = (33.6, 22.3, 8.0); BOTH = (34.7, 22.35, 4.6); CK = (31.8, 22.6, 18.0)
M.KEYS = [K(0.0, (31.6, 22.6, 20.0), "lin"), K(WT("Free") - 0.4, WIDE, "lin"), K(WT("Free") + 0.6, BTV, "ease"), K(WT("Egypt") - 0.4, (33.65, 21.9, 2.2), "lin"),
          K(WT("Egypt") + 0.4, MID, "ease"), K(WT("wrong"), (33.6, 22.3, 7.6), "lin"), K(WT("Line") - 0.2, CK, "ease"), K(WT("Done") + 0.3, (31.6, 22.6, 17.0), "lin"),
          K(WT("1902") + 0.3, (32.8, 22.4, 11.0), "ease"), K(WT("swaps"), (33.2, 22.4, 9.5), "lin"), K(WT("Up") - 0.1, BOTH, "ease"), K(WT("says") - 0.6, (34.7, 22.35, 4.3), "lin"),
          K(WT("says") + 0.4, CK, "ease"), K(WT("problem", 2) - 0.2, (31.8, 22.6, 17.0), "lin"), K(WT("problem", 2) + 0.6, BOTH, "ease"), K(WT("point") - 0.2, (34.7, 22.35, 4.3), "lin"),
          K(WT("point") + 0.6, MID, "ease"), K(WT("adventurers") - 0.2, (33.6, 22.3, 7.6), "lin"), K(WT("adventurers") + 0.7, (33.65, 21.9, 2.0), "ease"),
          K(WT("two", 7) - 0.3, (33.65, 21.9, 1.8), "lin"), K(WT("two", 7) + 0.8, MID, "ease"), K(TOTAL + 5, (33.6, 22.3, 7.4), "lin")]

# ------------------------------------------------------------------ the map scene
def scene(t):
    NOW["t"] = t
    cam = M.camera(t); fr = M.ground(cam).convert("RGBA"); B.rivers(fr, cam)
    ow = owners(t)
    if ow:
        a = 0.55 * ease((t - WT("Egypt") + 0.1) / 0.5); hc, bc = ow
        fill(fr, cam, NORTH, EGC, a); fill(fr, cam, SOUTH, SDC, a * ease((t - WT("Sudan") + 0.1) / 0.5))
        if hc == "both": stripes(fr, cam, HALG, EGC, SDC, 0.65)
        else: fill(fr, cam, HALG, hc, a)
        if bc == NONE: B.poly_fill(fr, cam, B.BIRT, (240, 200, 90), 0.45 + 0.15 * math.sin(t * 5), hatch=True)
        else: fill(fr, cam, BTG, bc, min(1, a + 0.15))
    else:
        B.poly_fill(fr, cam, B.BIRT, (240, 200, 90), 0.5 + 0.2 * math.sin(t * 5), hatch=True)
    d = ImageDraw.Draw(fr)
    for P in R_B: d.line([scr(cam, lo, la) for lo, la in P], fill=M.INK + (255,), width=4)
    t99, t02 = WT("straight"), WT("wiggly")
    if t >= t99 - 0.2:
        g = 0.85 if WT("says") - 0.1 <= t < WT("says", 2) - 0.1 else 0.0
        B.path_line(fr, cam, B.LINE_1899, B.L99, prog=ease((t - t99 + 0.2) / 2.6), w=9, glow=g)
    if t >= t02 - 0.2:
        g = 0.85 if WT("says", 2) - 0.1 <= t < WT("problem", 2) else 0.0
        B.path_line(fr, cam, B.LINE_1902, B.L02, prog=ease((t - t02 + 0.2) / 2.4), w=9, dash=True, glow=g)
    if WT("coast") - 0.1 <= t < WT("towns"):
        P = sorted([p for p in B.HAL if p[1] > 22.004 and tuple(p) not in set(B.HAL_INLAND)], key=lambda p: p[1])
        if len(P) > 1:
            Q = [scr(cam, lo, la) for lo, la in P]; g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(Q, fill=(80, 220, 255, 230), width=26)
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(fr).line(Q, fill=(255, 255, 255, 255), width=6)
    if WT("towns") - 0.1 <= t < WT("says") - 0.3:
        for j, p in enumerate(TOWNS):
            k = eback((t - WT("towns") - 0.12 * j) / 0.3)
            if k > 0.05:
                x, y = scr(cam, *p); r = 13 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=M.INK + (255,), width=4)
    # names
    x, y = scr(cam, *B.BT_C)
    if t >= WT("Bir") - 0.1: B.tag(fr, x - 60, y + 95, "BIR TAWIL", (150, 110, 40), t - WT("Bir"), 42)
    if t >= WT("Halaib") - 0.1:
        hx, hy = scr(cam, *B.HAL_C); B.tag(fr, hx + 110, hy + 60, "HALAIB", (110, 90, 80), t - WT("Halaib"), 40)
    if t < WT("This") or WT("takers", 2) - 0.2 <= t:
        k = 1 + 0.15 * abs(math.sin(t * 4)); put(fr, cam, "icon_map_pin", B.BT_C, 0, -10, 110 * k, 0.2 if t < WT("This") else WT("takers", 2) - 0.2, WT("This") - 0.2 if t < WT("This") else 1e9, shadow=False)
    # capitals: officials with flags, landmarks
    cx, cy = scr(cam, *CAIRO); kx, ky = scr(cam, *KHART)
    capitals = t < WT("Free") - 0.3 or WT("Line") - 0.4 <= t < WT("1902") + 0.3 or WT("says") <= t < WT("problem", 2) + 0.3
    if capitals:
        put(fr, cam, "icon_pyramids", [cx - 120, cy + 10], 0, 0, 90, 0.0, shadow=False); put(fr, cam, "icon_palace", [kx - 120, ky + 10], 0, 0, 80, 0.0, shadow=False)
    if t < WT("Free") - 0.3 or WT("says") <= t < WT("problem", 2) + 0.3:
        flag(fr, cx + 70, cy, "egypt", 0.9); flag(fr, kx + 70, ky, "sudan", 0.9)
        if t < WT("Free"):
            e = put(fr, cam, "egypt_no", [cx, cy], -10, 10, 230, 0.4, WT("Free") - 0.3); s = put(fr, cam, "sudan_no", [kx, ky], -10, 10, 230, 0.6, WT("Free") - 0.3)
            if e: bubble(fr, e[0], e[1] - 40, "NO!", t - WT("not"), burst=True)
            if s: bubble(fr, s[0] + 150, s[1] + 50, "NO!", t - WT("not") - 0.15, burst=True)
        else:
            egp = "egypt_map" if t < WT("says", 2) else "egypt_angry"; sdp = "sudan_angry" if t < WT("says", 2) else "sudan_map"
            e = put(fr, cam, egp, [cx, cy], -10, 10, 240, WT("says"), WT("problem", 2)); s = put(fr, cam, sdp, [kx, ky], -10, 10, 240, WT("says") + 0.2, WT("problem", 2))
            if e and t < WT("says", 2): bubble(fr, e[0], e[1] - 40, "LINE ONE COUNTS!", t - WT("says"), size=38)
            if s and WT("Sudanese") <= t < WT("says", 2): bubble(fr, s[0] + 150, s[1] + 50, "HEY!", t - WT("Sudanese"), burst=True)
            if s and t >= WT("says", 2): bubble(fr, s[0] + 120, s[1] + 50, "NO, LINE TWO!", t - WT("says", 2), size=38)
            if e and t >= WT("Egyptian", 2): bubble(fr, e[0], e[1] - 40, "HEY!", t - WT("Egyptian", 2), burst=True)
    # 'Egypt doesn't want it. Sudan doesn't want it.' near the triangle
    if WT("Egypt") - 0.2 <= t < WT("wrong"):
        e = put(fr, cam, "egypt_no", B.BT_C, -250, -40, 250, WT("Egypt") - 0.2, WT("wrong")); s = put(fr, cam, "sudan_no", B.BT_C, 230, 330, 250, WT("Sudan") - 0.2, WT("wrong"))
        if e: bubble(fr, e[0], e[1] - 40, "NOPE", t - WT("Egypt"), burst=True, size=38)
        if s: bubble(fr, s[0], s[1] - 40, "NOPE", t - WT("Sudan"), burst=True, size=38)
    if WT("takers") - 0.2 <= t < WT("Egypt") - 0.2:
        u = ease((t - WT("takers") + 0.2) / 1.6); put(fr, cam, "icon_camel", [W * (1.15 - 1.3 * u), 0], 0, 0, 170, WT("takers") - 0.2, shadow=False) if False else None
        x2, y2 = scr(cam, *B.BT_C); RS.sprite_at(fr, M.spr("icon_camel"), W * (1.15 - 1.3 * u), y2 + 160, 170)
    # line one: the surveyor
    if WT("Line") - 0.4 <= t < WT("1902") + 0.3:
        flag(fr, cx + 70, cy, "uk", 0.9)
        put(fr, cam, "surveyor_map", [cx, cy], -10, 10, 230, WT("Line") - 0.3, t99 - 0.2)
        if WT("grab") <= t < t99: put(fr, cam, "icon_pencil", [cx + 110, cy - 60], 0, 0, 110, WT("grab"), t99 - 0.1, shadow=False)
        if t >= t99 - 0.2:
            lo = B.LINE_1899[0][0] + (B.LINE_1899[1][0] - B.LINE_1899[0][0]) * ease((t - t99 + 0.2) / 2.6)
            p = put(fr, cam, "surveyor_draw", (lo, 22.0), 0, 8, 240, t99 - 0.1, WT("1902") + 0.3)
    if WT("1902") <= t < WT("Up") - 0.2:
        p = put(fr, cam, "surveyor_point", (29.6, 22.0), 0, 8, 240, WT("look") - 0.2, WT("Up") - 0.3)
        if p and WT("Hmm") <= t < WT("wiggly"): bubble(fr, p[0] + 40, p[1] - 40, "HMM...", t - WT("Hmm"), size=40)
        put(fr, cam, "nomad", B.BT_C, -40, 40, 220, WT("tribes") - 0.1, WT("Up") - 0.3); put(fr, cam, "icon_tent", B.BT_C, 90, 10, 90, WT("tribes"), WT("Up") - 0.3, shadow=False)
        put(fr, cam, "icon_camel", B.HAL_C, 30, 30, 130, WT("tribes") + 0.2, WT("Up") - 0.3, shadow=False)
    if WT("Halaib") <= t < WT("trap"):
        hx, hy = scr(cam, *B.HAL_C); B.tag(fr, hx + 110, hy + 130, "TO SUDAN", SDC, t - WT("Sudan", 2), 38)
    if WT("Egypt", 2) - 0.2 <= t < WT("trap"): B.tag(fr, x - 60, y - 80, "TO EGYPT", EGC, t - WT("Egypt", 2), 38)
    if WT("problem", 2) <= t < WT("point"):
        if t >= WT("claims", 2): bubble(fr, x, y - 110, "MINE?", t - WT("claims", 2))
        if t >= WT("loses"): hx, hy = scr(cam, *B.HAL_C); red_x(fr, hx, hy, t - WT("loses"), 70)
    if WT("point") <= t < WT("adventurers"):
        e = put(fr, cam, "egypt_no", B.BT_C, -250, -40, 250, WT("point") + 0.3, WT("adventurers") - 0.2); s = put(fr, cam, "sudan_no", B.BT_C, 230, 330, 250, WT("point") + 0.5, WT("adventurers") - 0.2)
        if e: bubble(fr, e[0], e[1] - 40, "THAT'S YOURS!", t - WT("yours") + 0.4, burst=True, size=36)
        if s: bubble(fr, s[0], s[1] - 40, "THAT'S YOURS!", t - WT("yours") + 0.2, burst=True, size=36)
    if WT("adventurers") <= t:
        name = "adventurer_crown" if t >= WT("crowned") else "adventurer_flag"
        put(fr, cam, name, B.BT_C, -50, 30, 300, WT("shown"), bob=t >= WT("crowned"))
        for j, (dx, dy) in enumerate(((120, 10), (230, -20), (40, -70))):
            put(fr, cam, "icon_flagpole", B.BT_C, dx, dy, 150, WT("planted") + 0.22 * j, shadow=False)
    return fr

def frame(t):
    fr = scene(t)
    if t < WT("Free") - 0.2: bigtext(fr, "WHO WANTS IT?", t - 0.3, WT("Free") - 0.5, y=1420, size=96)
    if WT("Free") <= t < WT("This") - 0.1: M.sticker(fr, "FREE LAND", "y", t - WT("Free"), 1)
    if WT("catch") <= t < WT("This") - 0.1: M.sticker(fr, "NO CATCH", "g", t - WT("catch"), 2)
    if WT("nobody") <= t < WT("This") - 0.1: M.sticker(fr, "NOBODY WANTS IT", "r", t - WT("nobody"), 3)
    if WT("thousand") - 0.3 <= t < WT("Egypt") - 0.2:
        v = int(2060 * eout((t - WT("thousand") + 0.3) / 0.9)); bigtext(fr, f"{v:,} km²", t - WT("thousand") + 0.3, 99, y=360, size=104, col=(255, 214, 72))
        if t >= WT("rocks"): M.sticker(fr, "SAND + ROCKS", "y", t - WT("rocks"), 2)
        if t >= WT("takers"): M.sticker(fr, "0 TAKERS", "r", t - WT("takers"), 3)
    if WT("Nobody", 2) <= t < WT("wrong") - 0.1: stamp(fr, "NO OWNER", t - WT("Nobody", 2), y=1420)
    if WT("Nothing") <= t < WT("problem") - 0.1: M.sticker(fr, "NOTHING!", "g", t - WT("Nothing"), 1)
    if WT("lines") <= t < WT("Line") - 0.2: bigtext(fr, "2 LINES", t - WT("lines"), 99, size=150)
    bigtext(fr, "1899", t - WT("1899") + 0.1, 2.4); bigtext(fr, "1902", t - WT("1902") + 0.1, 2.4)
    for i, (w, st) in enumerate((("Simple", "b"), ("Neat", "g"), ("Done", "y"))):
        if WT(w) <= t < WT("Line", 2) - 0.2: M.sticker(fr, w.upper() + ".", st, t - WT(w), 1 + i)
    if WT("wiggly") <= t < WT("swaps") - 0.1: M.sticker(fr, "WIGGLY LINE", "b", t - WT("wiggly"), 1)
    if WT("trap") <= t < WT("ten") - 0.1: M.sticker(fr, "THE TRAP", "r", t - WT("trap"), 1)
    if WT("ten") - 0.1 <= t < WT("coast") - 0.1:
        bigtext(fr, "×10", t - WT("ten") + 0.1, 99, y=340, size=130, col=(255, 214, 72))
        for i in range(10):
            ds = t - WT("ten") - 0.07 * i
            if ds > 0: mini_bt(fr, 170 + (i % 5) * 185, 1270 + (i // 5) * 150, 175 * eback(ds / 0.25))
    if WT("coast") <= t < WT("says") - 0.3: M.sticker(fr, "+ A COAST", "b", t - WT("coast"), 1)
    if WT("towns") <= t < WT("says") - 0.3: M.sticker(fr, "+ TOWNS", "g", t - WT("towns"), 2)
    if WT("rocks", 2) - 0.3 <= t < WT("says") - 0.3: M.sticker(fr, "BIR TAWIL: ROCKS", "y", t - WT("rocks", 2) + 0.3, 3)
    if WT("problem", 2) <= t < WT("If") if False else WT("problem", 2) <= t < WT("either") - 0.1: M.sticker(fr, "SEE THE PROBLEM?", "y", t - WT("problem", 2), 1)
    if WT("loses") <= t < WT("point") - 0.2: M.sticker(fr, "CLAIM IT = LOSE HALAIB", "r", t - WT("loses"), 1)
    if WT("recognised") <= t < WT("two", 7) - 0.2: stamp(fr, "NOT RECOGNISED", t - WT("recognised"), y=760)
    if WT("even") <= t < WT("two", 7) - 0.2: stamp(fr, "NOT EVEN A LITTLE", t - WT("even"), y=1420, size=60, rot=8)
    if t >= WT("two", 7): M.sticker(fr, "2 LINES", "b", t - WT("two", 7), 1)
    if t >= WT("two", 8): M.sticker(fr, "2 TRIANGLES", "y", t - WT("two", 8), 2)
    if t >= WT("nobody", 3) - 0.4: M.sticker(fr, "0 OWNERS", "r", t - WT("nobody", 3) + 0.4, 3)
    if t >= WT("takers", 2) - 0.1:
        x, y = scr(M.camera(t), *B.BT_C); bubble(fr, x + 40, y - 190, "ANY TAKERS?", t - WT("takers", 2) + 0.1, size=44)
    M.CUR["fr"] = fr; M.CAP_Y = 1800; M.caption(fr, t)
    return fr.convert("RGB")

def audio():
    SRA = 44100; n = int(TOTAL * SRA); sfx = np.zeros(n, np.float32); r = np.random.default_rng(7)
    def add(sig, at, g=1.0):
        st = int(at * SRA); e = min(n, st + len(sig))
        if 0 <= st < n: sfx[st:e] += g * sig[:e - st]
    def T(d): return np.arange(int(d * SRA)) / SRA
    def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
    def whoosh(d, g=0.1): m = int(d * SRA); return (lp(r.standard_normal(m), 14) * np.sin(np.linspace(0, np.pi, m)) ** 2 * g).astype(np.float32)
    tp = T(0.12); pop = (0.2 * np.sin(2 * np.pi * (500 + 900 * tp) * tp) * np.exp(-tp * 30)).astype(np.float32)
    tq = T(0.3); thud = (0.4 * np.sin(2 * np.pi * (95 - 60 * tq) * tq) * np.exp(-tq * 14)).astype(np.float32)
    def scratch(d):
        m = int(d * SRA); x = r.standard_normal(m) * 0.05; x = x - lp(x, 6); return (x * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.05 * SRA))).astype(np.float32)
    def ding():
        tg = T(1.2); return (0.18 * sum(np.sin(2 * np.pi * f * tg) * np.exp(-tg * k) for f, k in ((880, 4), (1320, 6)))).astype(np.float32)
    def boing():
        tb = T(0.35); return (0.25 * np.sin(2 * np.pi * (300 - 180 * tb) * tb) * np.exp(-tb * 8)).astype(np.float32)
    for k in M.KEYS:
        if k[4] == "ease" and k[0] > 0.5: add(whoosh(0.8, 0.07), k[0] - 0.8)
    for at in (WT("not"), WT("not") + 0.15, WT("Egypt"), WT("Sudan"), WT("Sudanese"), WT("Egyptian", 2), WT("yours") - 0.4, WT("yours") - 0.2): add(boing(), at, 0.9)
    for at in (WT("Free"), WT("catch"), WT("nobody"), WT("rocks"), WT("takers"), WT("Nothing"), WT("lines"), WT("1899"), WT("Simple"), WT("Neat"), WT("Done"), WT("1902"),
               WT("trap"), WT("coast"), WT("towns"), WT("rocks", 2), WT("loses"), WT("two", 7), WT("two", 8), WT("nobody", 3) - 0.4): add(thud, at)
    for at in (WT("Nobody", 2), WT("recognised"), WT("even")): add(thud, at, 1.3)
    for i in range(10): add(pop, WT("ten") + 0.07 * i, 0.5)
    for j in range(3): add(pop, WT("planted") + 0.22 * j, 0.8)
    add(scratch(2.6), WT("straight") - 0.2); add(scratch(2.4), WT("wiggly") - 0.2); add(ding(), WT("trap")); add(ding(), WT("takers", 2), 0.8)
    import soundfile as sf
    sp = os.path.join(B.OUT, "sfx3.wav"); sf.write(sp, np.clip(sfx, -1, 1), SRA); mp = os.path.join(B.OUT, "music3.wav")
    if not os.path.exists(mp): M.R.make_music(TOTAL, mp)
    return sp, mp

if __name__ == "__main__":
    only = os.environ.get("ONLY")
    if only:
        for x in only.split(","):
            frame(float(x)).resize((540, 960), Image.LANCZOS).save(os.path.join(B.OUT, f"n_{float(x):06.2f}.jpg"), quality=88)
    else:
        sp, mp = audio(); mp4 = os.path.join(B.OUT, "bir_tawil_v3.mp4")
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", B.VOICE, "-i", mp, "-i", sp, "-filter_complex",
            "[1:a]aresample=48000,asplit=2[v][vsc];[2:a]aresample=48000,volume=0.13[m];[3:a]aresample=48000,volume=0.75[x];[m][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[md];[v][md][x]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-t", str(TOTAL), mp4], stdin=subprocess.PIPE)
        t0 = time.time()
        for fi in range(int(TOTAL * FPS)):
            proc.stdin.write(frame(fi / FPS).tobytes())
            if fi % 300 == 0: print(fi, round(time.time() - t0), flush=True)
        proc.stdin.close(); proc.wait(); print(mp4, TOTAL)

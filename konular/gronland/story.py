"""N14 "Why Greenland Looks as Big as Africa" (Mercator). Kids' style (lms/cocuk.py) on the Python engine. Facts and sources: metin.txt.

The map IS a Mercator map (the engine draws Web-Mercator style), so what the viewer sees is the very effect the story explains.
Greenland's copy is carried across the globe with KID.move_on_globe (a rotation on the sphere), so it shrinks exactly as
much as it really should at each latitude.

Kids' rules used here (from the Neon / Astra reviews of the first test): one text at a time besides the captions (no banner
that repeats the caption), labels and badges held at least 1.5 s, characters never on the two key shapes or their labels,
calm camera moves that finish before the next character arrives, pose changes as clean swaps, soft sounds only.

python story.py              -> out/gronland.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
python story.py deneme       -> the kids' style test clip (0 .. "In fifteen sixty-nine") -> out/gronland_deneme.mp4
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from shapely.ops import unary_union
from shapely.geometry import MultiPolygon
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr, cl
from lms.cocuk import put, icon, sparkles, wipe, sticker, bigtext, bubble, tag, shape, arrow, waves, CANDY

C.setup_map(-180.0, 180.0, 85.0, -75.0, K=20.0, fill_holes=("Greenland",)); KID.enable()
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ shapes
_d = json.load(open(os.path.join(C.ROOT, "data", "countries10.geojson")))
AF_NAMES = [f["properties"]["ADMIN"] for f in _d["features"] if f["properties"]["CONTINENT"] == "Africa"]
del _d
def _big(G, amin):
    gs = [g for g in (G.geoms if hasattr(G, "geoms") else [G]) if g.area >= amin]
    return MultiPolygon(gs) if len(gs) > 1 else gs[0]
GL = C.V.countries(["Greenland"])["Greenland"].simplify(0.012, preserve_topology=True)
GL = max(GL.geoms, key=lambda g: g.area) if hasattr(GL, "geoms") else GL          # the main island
AF = _big(unary_union(list(C.V.countries(AF_NAMES).values())).buffer(0.02).buffer(-0.02).simplify(0.012, preserve_topology=True), 4.0)
GL_C = (GL.centroid.x, GL.centroid.y)
GL_COL, AF_COL, COPY_COL, COPY_LINE = CANDY["mint"], CANDY["orange"], (178, 242, 208), (46, 150, 110)
EQ_TARGET = (-22.0, 0.0)                    # where the copy of Greenland lands: on the equator, in the Atlantic beside Africa
SEA = [(-40, 30), (-30, -20), (-60, 15), (-140, 10), (-120, -30), (70, -15), (80, -35), (-10, -38), (4, -22), (-48, 44), (160, 20),
       (-25, 52), (-150, 40), (60, 5)]
CLOUDS = [(-128.0, 22.0, 90), (68.0, -40.0, 85), (95.0, 12.0, 70)]
DRYER = (-38.0, 26.0)                       # the dryer stands in open water, above the tiny copy

def merc_n(lat): lat = np.clip(lat, -85, 85); return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))
def imerc_n(y): return np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)
def scrn(cam, P):
    """screen points of an (n, 2) lon/lat array (fast)"""
    U = np.column_stack([(P[:, 0] - C.MAP["LON0"]) * C.MAP["K"], (C.MAP["MTOP"] - merc_n(P[:, 1])) * C.MAP["K"]])
    return cam.projn(U)
GLP = np.array(GL.exterior.coords)
def copy_true(u):
    """the copy after u (0..1) of its trip, at its TRUE size there (carried on the globe)"""
    dlat = (GL_C[1] - EQ_TARGET[1]) * u; dlon = (EQ_TARGET[0] - GL_C[0]) * u
    return np.array(KID.move_on_globe(GL, dlat, dlon).exterior.coords)
def copy_merc(u):
    """the copy after u of its trip, slid on the flat map (keeps its big Mercator look)"""
    dy = (float(merc_n(EQ_TARGET[1])) - float(merc_n(GL_C[1]))) * u; dx = (EQ_TARGET[0] - GL_C[0]) * u
    return np.column_stack([GLP[:, 0] + dx, imerc_n(merc_n(GLP[:, 1]) + dy)])

# ------------------------------------------------------------------ timing
T_COPY = WT("drag") - 0.1                   # the copy appears on top of Greenland
T_GO, T_ARR = WT("copy"), WT("equator") + 0.3   # it is pulled down
T_SH0, T_SH1 = WT("shrinking") - 0.1, WT("shrinking") + 0.42   # ... and shrinks right on "shrinking!"
T_DRY = WT("Who") - 0.1                     # the dryer
T_HOP = T_DRY + 0.25                        # the copy hops into the dryer
WIPE0, WIPE_D = WT("dryer") + 0.42, 0.7     # the bubble wipe: after "dryer?", clear before "So"
CUT = WIPE0 + WIPE_D / 2                    # the camera changes under the bubbles
END = WT("In", 2) - 0.1                        # the test clip ends before "In fifteen sixty-nine"
def go_u(t): return ease((t - T_GO) / (T_ARR - T_GO))
M_ARR = 0.45                                # how much of the shrink has happened on arrival (the rest lands on "shrinking!")
def shrink_m(t):
    if t < T_SH0: return M_ARR * go_u(t)
    v = (t - T_SH0) / (T_SH1 - T_SH0); return M_ARR + (1 - M_ARR) * eback(v)

# ------------------------------------------------------------------ camera (slow, finishes before characters arrive; locked 15.9 .. CUT)
K = C.K
WORLD = (-6.0, 22.0, 150.0)                 # Greenland and Africa both in view, clear of the captions and the right-side buttons
GLV = (-40.0, 70.0, 80.0)                   # Greenland, whole
AFV = (22.0, -2.0, 88.0)                     # Africa
EUR = (4.0, 52.5, 26.0)                     # the mapmaker's corner of Europe, the North Sea above
def mv(t0, d, a, b, mode="ease"): return [K(t0, a, "lin"), K(t0 + d, b, mode)]
C.KEYS[:] = [K(0.0, (WORLD[0], WORLD[1], WORLD[2] * 1.04), "lin"), K(2.0, WORLD, "ease"),
    *mv(WT("Look", 2) + 0.5, 1.6, WORLD, GLV), *mv(WT("Down") - 0.2, 1.5, GLV, AFV),
    *mv(WT("On") - 0.2, 1.7, AFV, WORLD),
    K(CUT - 0.01, WORLD, "lin"), K(CUT, EUR, "lin"), K(END + 3, (EUR[0], EUR[1], EUR[2] * 0.93), "lin"), K(TOTAL + 5, EUR, "lin")]
C.LIVE["punches"] = [WT("fourteen")]
KID.CAP_HIDE[:] = [(WIPE0 - 0.05, WT("So") - 0.03)]; KID.CAP_FX["shrinking!"] = "shrink"        # no punch on "shrinking": a zoom would make the copy look bigger

# ------------------------------------------------------------------ the copy, in screen space
def copy_pts(t, cam):
    """screen ring of the copy at t (None when hidden): slides down, shrinks on "It's shrinking!", hops into the dryer"""
    if t < T_COPY: return None
    u = go_u(t); m = shrink_m(t)
    P = scrn(cam, copy_merc(u)) * (1 - m) + scrn(cam, copy_true(u)) * m
    if t >= T_HOP:                          # jump in an arc into the dryer's window, getting small
        v = ease((t - T_HOP) / 0.45)
        if v >= 1: return None
        c = P.mean(0); wx, wy = dryer_win(cam)[:2]
        k = 1 - 0.85 * v; tgt = c + (np.array([wx, wy]) - c) * v - np.array([0, 160 * math.sin(math.pi * v)])
        P = tgt + (P - c) * k
    return P

def dryer_win(cam):
    x, y = scr(cam, *DRYER); h = 300; w = h * 374 / 481
    return x + (0.47 - 0.5) * w, y - h / 2 + 0.585 * h, 0.27 * w

# ------------------------------------------------------------------ the scene
def jiggle(t, words, amp):
    return max([0.0] + [amp * (1 - (t - x) / 0.8) for x in words if 0 <= t - x < 0.8])

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    waves(fr, cam, t, SEA)
    if t >= CUT: return fr
    if t >= WT("Greenland") - 0.1:
        shape(fr, cam, GL, GL_COL, a=ease((t - WT("Greenland") + 0.1) / 0.3), wob=jiggle(t, [WT("Greenland"), WT("big"), WT("Greenland", 2), WT("match")], 0.07), wt=t,
              glow=0.6 if WT("Greenland", 2) <= t < WT("Greenland", 2) + 1.2 else 0.0)
    if t >= WT("Africa") - 0.1:
        shape(fr, cam, AF, AF_COL, a=ease((t - WT("Africa") + 0.1) / 0.3), wob=jiggle(t, [WT("Africa"), WT("big"), WT("Africa", 3), WT("match"), WT("fourteen")], 0.05), wt=t,
              glow=0.6 if WT("Africa", 3) <= t < WT("Africa", 3) + 1.2 or WT("fourteen") <= t < WT("Look", 2) else 0.0)
    P = copy_pts(t, cam) if t < T_HOP else None
    if T_GO < t < T_ARR + 0.7:              # dotted trail, fading after arrival
        al = 1 - ease((t - T_ARR) / 0.7); d = ImageDraw.Draw(fr); u = go_u(t)
        for v in np.linspace(0, u, 14)[:-1]:
            x, y = scr(cam, GL_C[0] + (EQ_TARGET[0] - GL_C[0]) * v, float(imerc_n(merc_n(GL_C[1]) * (1 - v) + merc_n(EQ_TARGET[1]) * v)))
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 252, 246, int(230 * al)))
    if P is not None:
        sc = 0.6 + 0.4 * eback((t - T_COPY) / 0.4) if t < T_COPY + 0.4 else 1.0
        wob = 0.10 * max(0.0, 1 - (t - T_SH1 + 0.2) / 0.9) if t >= T_SH1 - 0.2 else (0.02 * math.sin(go_u(t) * math.pi) if t < T_SH0 else 0.0)
        shape(fr, cam, None, COPY_COL, a=0.92, wob=wob, wt=t, glow=1.0, scale=sc, line=COPY_LINE, pts=[P])
    return fr

def rope(fr, t, hand):
    """the explorer's dotted rope from her mitten to the nearest edge of the copy (she pulls it down)"""
    if not (T_GO - 0.3 <= t < WT("equator") + 0.15) or hand is None: return
    P = copy_pts(t, C.NOW["cam"])
    if P is None: return
    i = int(np.argmin(np.hypot(P[:, 0] - hand[0], P[:, 1] - hand[1]))); cx, cy = P[i]; d = ImageDraw.Draw(fr)
    n = max(2, int(math.hypot(cx - hand[0], cy - hand[1]) / 24))
    for k in range(n + 1):
        x = hand[0] + (cx - hand[0]) * k / n; y = hand[1] + (cy - hand[1]) * k / n + 10 * math.sin(math.pi * k / n)
        c = CANDY["coral"] if k % 2 == 0 else CANDY["white"]
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c + (255,), outline=KID.PLUM + (255,), width=3)
    d.ellipse((hand[0] - 14, hand[1] - 14, hand[0] + 14, hand[1] + 14), fill=CANDY["coral"] + (255,), outline=KID.PLUM + (255,), width=4)   # the knot

def dryer_window(fr, t, cam):
    """a plain dark window with one clear mint Greenland tumbling slowly, and a few suds"""
    k = KID.LAST.get("k", 1.0); wx, wy, r = dryer_win(cam); r *= k
    d = ImageDraw.Draw(fr); d.ellipse((wx - r, wy - r, wx + r, wy + r), fill=(44, 62, 112, 255), outline=(150, 210, 245, 255), width=5)
    if t < T_HOP + 0.45: return
    P = GLP - GLP.mean(0); P[:, 1] *= -1.6; P = P / np.abs(P).max() * r * 0.74
    a = (t - T_HOP - 0.45) * 2.6; cs, sn = math.cos(a), math.sin(a); ox, oy = r * 0.12 * math.cos(a * 0.7), r * 0.12 * math.sin(a * 0.7)
    Q = [(wx + ox + px * cs - py * sn, wy + oy + px * sn + py * cs) for px, py in P]
    d.polygon(Q, fill=COPY_COL + (255,), outline=COPY_LINE + (255,), width=4)
    for i in range(4):                      # a few suds
        b = a * 0.8 + i * 1.57; rr = r * 0.84; s = r * (0.07 + 0.03 * (i % 2))
        bx, by = wx + rr * math.cos(b), wy + rr * math.sin(b)
        d.ellipse((bx - s, by - s, bx + s, by + s), fill=(240, 250, 255, 235), outline=(170, 210, 240, 255), width=2)
    d.arc((wx - r * 0.8, wy - r * 0.8, wx + r * 0.2, wy + r * 0.2), 200, 250, fill=(255, 255, 255, 170), width=6)

def scroll_doodles(fr, t):
    """little drawings on the mapmaker's scroll: a compass rose, waves and a dotted route"""
    d = ImageDraw.Draw(fr); x0, y0 = KID.at(0.30, 0.52); x1, y1 = KID.at(0.70, 0.72); ink = (150, 110, 80, 255)
    if x1 - x0 < 20: return
    cx, cy, r = x0 + (x1 - x0) * 0.28, y0 + (y1 - y0) * 0.35, (x1 - x0) * 0.13
    for a in range(4):
        q = a * math.pi / 2; d.polygon([(cx + r * math.cos(q), cy + r * math.sin(q)), (cx + r * 0.25 * math.cos(q + 0.8), cy + r * 0.25 * math.sin(q + 0.8)),
                                         (cx, cy), (cx + r * 0.25 * math.cos(q - 0.8), cy + r * 0.25 * math.sin(q - 0.8))], fill=ink)
    for j in range(2):
        yy = y0 + (y1 - y0) * (0.70 + 0.14 * j)
        for i in range(3): xx = x0 + (x1 - x0) * (0.12 + 0.25 * i); d.arc((xx, yy - 6, xx + (x1 - x0) * 0.2, yy + 6), 200, 340, fill=(90, 150, 200, 255), width=3)
    for i in range(6):
        u = i / 5; xx = x0 + (x1 - x0) * (0.5 + 0.38 * u); yy = y0 + (y1 - y0) * (0.25 + 0.3 * math.sin(u * 3))
        d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(220, 90, 80, 255))

def labels(fr, t):
    cam = C.NOW["cam"]
    if t >= CUT: return
    gx, gy = scr(cam, -41.0, 74.0); ax, ay = scr(cam, 20.0, 15.0)
    if WT("Greenland") <= t < WT("Look", 2): tag(fr, gx, gy, "GREENLAND", "mint", t - WT("Greenland"))
    if WT("Greenland", 2) <= t < WT("Down") - 0.2: tag(fr, gx, gy, "GREENLAND", "mint", t - WT("Greenland", 2))
    if WT("On") + 0.6 <= t < WT("look", 3) - 0.05: tag(fr, gx, gy, "GREENLAND", "mint", t - WT("On") - 0.6)
    if WT("Africa") <= t < WT("fourteen") - 0.1: tag(fr, ax, ay, "AFRICA", "orange", t - WT("Africa"))
    if WT("Africa", 3) <= t < WT("On") - 0.2: tag(fr, ax, ay, "AFRICA", "orange", t - WT("Africa", 3))
    if WT("On") + 0.6 <= t < WT("look", 3) - 0.05: tag(fr, ax, ay, "AFRICA", "orange", t - WT("On") - 0.6)
    if WT("fourteen") - 0.1 <= t < WT("Look", 2) + 0.3:          # "14x" beside Africa, "IN REAL LIFE" under it, an arrow onto Africa
        ds = t - WT("fourteen") + 0.1; bx, by = scr(cam, 4.0, 47.0)
        afx, afy = scr(cam, 20.0, 8.0)
        arrow(fr, (bx + 40, by + 150), (afx, afy - 40), CANDY["white"], prog=ease((ds - 0.3) / 0.4), w=28, head=60)
        bigtext(fr, "14x", ds, 99, y=by - 20, size=190, col="orange", x=bx)
        if ds > 0.25: tag(fr, bx, by + 110, "IN REAL LIFE", "sky", ds - 0.25, size=50)
        sparkles(fr, bx, by, ds, n=10, r=200, seed=4)
    if WT("drag") <= t:                                            # the equator line, drawn before the copy arrives
        d = ImageDraw.Draw(fr); p = ease((t - WT("drag")) / 0.8)
        x0, y0 = scr(cam, -110, 0); x1, y1 = scr(cam, 90, 0); xe = x0 + (x1 - x0) * p
        for xx in np.arange(x0, xe, 44): d.line([(xx, y0), (min(xe, xx + 24), y0)], fill=CANDY["yellow"] + (255,), width=9)
        if WT("copy") <= t < T_DRY:
            ex, ey = scr(cam, 17.0, 0.0); r = tag(fr, ex, ey, "EQUATOR", "yellow", t - WT("copy"), size=42)
            if r: KID.sun(fr, r[0] - 10, ey - 4, 34, t, t - WT("copy") - 0.15)

def characters(fr, t):
    cam = C.NOW["cam"]
    if t < CUT:
        L = [190, 1355]; L2 = [140, 1355]
        put(fr, "exp_point", L, 0, 0, 300, 0.0, WT("fourteen"), leave="swap")
        put(fr, "exp_shock", L, 0, 0, 300, WT("fourteen"), WT("Look", 2) - 0.2, enter="swap")
        put(fr, "icon_bear", (-33.0, 65.5), 0, 0, 160, WT("Greenland", 2) - 0.1, WT("Down") - 0.3, shadow=False, hop=10)
        put(fr, "sail_point", [250, 1355], 0, 0, 300, WT("Africa", 3) - 0.1, WT("On") - 0.3)
        p = put(fr, "sail_puzzled", [250, 1355], 0, 0, 300, WT("look", 3) - 0.2, WT("Now") - 0.25)
        if p and WT("look", 3) <= t < WT("Now") - 0.25: bubble(fr, p[0] + 60, p[1], "SAME SIZE?", t - WT("look", 3), size=54)
        put(fr, "exp_point", L2, 0, 0, 250, WT("Now"), T_GO - 0.3, leave="swap")
        if put(fr, "exp_run", [120, 1355], 0, 0, 240, T_GO - 0.3, WT("equator") + 0.15, flip=True, enter="swap", leave="swap", lean=8.0):
            rope(fr, t, KID.at(1 - 0.143, 0.65))                    # her back mitten (the sprite is flipped)
        put(fr, "exp_point", L2, 0, 0, 250, WT("equator") + 0.15, T_SH0, enter="swap", leave="swap")
        put(fr, "exp_shock", L2, 0, 0, 250, T_SH0, WT("Who"), enter="swap", leave="swap")
        put(fr, "exp_slide", [165, 1350], 0, 0, 200, WT("Who"), CUT - 0.3, enter="swap")   # rolling about, giggling
        put(fr, "icon_bear", (-38.0, 66.0), 0, 0, 150, WT("Greenland", 3) + 0.4, WT("equator") + 0.6, shadow=False, rock=7.0)   # waves goodbye
        if T_DRY <= t < CUT:                                       # the dryer, in open water
            x, y = scr(cam, *DRYER)
            if icon(fr, "icon_dryer", x, y, 300, T_DRY, WIPE0 + 0.1, wob=0.0, bob=4.0) and t < WIPE0 + 0.1:
                dryer_window(fr, t, cam)
            if T_HOP <= t < T_HOP + 0.45:                          # the copy hops in, in front of the dryer
                P = copy_pts(t, cam)
                if P is not None: shape(fr, cam, None, COPY_COL, a=1.0, glow=0.6, line=COPY_LINE, pts=[P])
            wx, wy, _ = dryer_win(cam); sparkles(fr, wx, wy, t - T_HOP - 0.45, n=8, r=110, seed=9)
    else:
        x, y = scr(cam, 3.5, 59.0)
        icon(fr, "icon_ship", x, y, 220, CUT + 0.4, bob=9, rock=5.0)
        if put(fr, "mm_map", (4.6, 51.0), 0, 0, 330, CUT + 0.3): scroll_doodles(fr, t)

def frame(t):
    fr = scene(t); KID.clouds(fr, C.NOW["cam"], t, CLOUDS if t < CUT else []); labels(fr, t); characters(fr, t)
    out = C.finish(fr, t)
    wipe(out, (t - WIPE0) / WIPE_D)                                # over everything, the captions too
    return out

def audio():
    s = KID.Sfx(TOTAL)
    for at in (WT("Greenland"), WT("Africa"), WT("Greenland", 2), WT("Africa", 3), T_COPY, WT("look", 3), WT("Now")): s.add("pop2", at, 0.9)
    s.add("twinkle", WT("fourteen"), 1.0); s.add("whoosh", T_GO, 0.7, d=T_ARR - T_GO)
    s.add("slide", T_SH0, 0.9, d=T_SH1 - T_SH0); s.add("boing", T_SH1 - 0.12, 0.35); s.add("twinkle", T_SH1, 0.8)
    s.add("pop2", T_DRY, 0.7); s.add("slideup", T_HOP, 0.5, d=0.4); s.add("pop2", T_HOP + 0.45, 0.6)
    s.add("wobble", T_HOP + 0.5, 0.8, d=WIPE0 - T_HOP - 0.6); s.add("ding", WT("dryer") + 0.56, 0.3)
    s.add("bubbles", WIPE0, 1.0, d=WIPE_D); s.add("pop2", CUT + 0.35, 0.8); s.add("waves", CUT + 0.4, 0.25, d=2.0)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    if sys.argv[1:2] == ["deneme"]:      # kids' style test clip (4 processes), ends before "In fifteen sixty-nine"
        import subprocess
        N = int(END * C.FPS); cut = [round(N * i / 4) for i in range(5)]; parts = [os.path.join(S.out, f"_d{i}.mp4") for i in range(4)]
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "parca", str(cut[i]), str(cut[i + 1]), parts[i]]) for i in range(4)]
        if any(p.wait() for p in ps): raise SystemExit("a part failed")
        sp, mp = audio(); wav = C.mix_audio(S, sp, mp, os.path.join(S.out, "_ses.wav"))
        lst = os.path.join(S.out, "_l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(S.out, "gronland_deneme.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"afade=t=out:st={END - 0.4}:d=0.4", "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", out], check=True)
        for p in parts + [lst]: os.remove(p)
        print(out)
    else:
        C.main(S, frame, audio, "gronland")

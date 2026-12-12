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
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr, cl
from lms.cocuk import put, icon, sparkles, wipe, sticker, bigtext, bubble, tag, shape, arrow, waves, CANDY

C.setup_map(-180.0, 180.0, 85.0, -75.0, K=20.0, fill_holes=("Greenland",)); KID.enable()
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# ------------------------------------------------------------------ shapes
_d = json.load(open(os.path.join(C.ROOT, "data", "countries10.geojson")))
AF_NAMES = [f["properties"]["ADMIN"] for f in _d["features"] if f["properties"]["CONTINENT"] == "Africa"]
del _d
GL = C.V.countries(["Greenland"])["Greenland"].simplify(0.08, preserve_topology=True)
GL = max(GL.geoms, key=lambda g: g.area) if hasattr(GL, "geoms") else GL          # the main island
AF = unary_union(list(C.V.countries(AF_NAMES).values())).simplify(0.08, preserve_topology=True)
AF = max(AF.geoms, key=lambda g: g.area) if hasattr(AF, "geoms") else AF          # the mainland
GL_C = (GL.centroid.x, GL.centroid.y)
GL_COL, AF_COL, COPY_COL = CANDY["mint"], CANDY["orange"], (178, 242, 208)
EQ_TARGET = (-25.0, 0.0)                    # where the copy of Greenland lands: on the equator, beside Africa
SEA = [(-40, 30), (-30, -20), (-60, 15), (-140, 10), (-120, -30), (70, -15), (80, -35), (-10, -38), (4, -22), (-48, 44), (160, 20),
       (-25, 52), (-150, 40), (60, 5)]

def gl_copy(u):
    """the copy of Greenland after u (0..1) of its trip to the equator (true size on the way)"""
    dlat = (GL_C[1] - EQ_TARGET[1]) * u; dlon = (EQ_TARGET[0] - GL_C[0]) * u
    return KID.move_on_globe(GL, dlat, dlon)

# ------------------------------------------------------------------ timing
T_COPY = WT("drag") - 0.1                   # the copy appears on top of Greenland
T_GO, T_ARR = WT("copy"), WT("equator") + 0.5   # it travels down
T_DRY = WT("Who") - 0.1                     # the dryer
CUT = WT("why") - 0.15                      # the bubble wipe covers the screen here
END = WT("In", 2) - 0.1                        # the test clip ends before "In fifteen sixty-nine"
def go_u(t): return ease((t - T_GO) / (T_ARR - T_GO))

# ------------------------------------------------------------------ camera (slow, finishes before characters arrive)
K = C.K
WORLD = (-12.0, 30.0, 150.0)                # Greenland and Africa both in view
GLV = (-42.0, 70.0, 80.0)                   # Greenland, whole
AFV = (16.0, 4.0, 84.0)                     # Africa
SHR = (-6.0, 8.0, 100.0)                    # tiny Greenland next to big Africa
EUR = (4.0, 52.5, 26.0)                     # the mapmaker's corner of Europe, the North Sea above
def mv(t0, d, a, b, mode="ease"): return [K(t0, a, "lin"), K(t0 + d, b, mode)]
C.KEYS[:] = [K(0.0, (WORLD[0], WORLD[1], WORLD[2] * 1.04), "lin"), K(2.0, WORLD, "ease"),
    *mv(WT("Look", 2) + 0.5, 1.6, WORLD, GLV), *mv(WT("Down") - 0.2, 1.5, GLV, AFV),
    *mv(WT("On") - 0.2, 1.7, AFV, WORLD), *mv(WT("drag") - 0.6, 1.4, WORLD, (-14.0, 26.0, 150.0)),
    *mv(WT("shrinking") - 0.3, 1.6, (-14.0, 26.0, 150.0), SHR),
    K(CUT - 0.01, SHR, "lin"), K(CUT, EUR, "lin"), K(END + 3, (EUR[0], EUR[1], EUR[2] * 0.93), "lin"), K(TOTAL + 5, EUR, "lin")]
C.LIVE["punches"] = [WT("fourteen"), WT("shrinking")]

# ------------------------------------------------------------------ the scene
def jiggle(t, words, amp):
    return max([0.0] + [amp * (1 - (t - x) / 0.8) for x in words if 0 <= t - x < 0.8])

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    waves(fr, cam, t, SEA)
    if t >= CUT: return fr
    if t >= WT("Greenland") - 0.1:
        shape(fr, cam, GL, GL_COL, a=ease((t - WT("Greenland") + 0.1) / 0.3), wob=jiggle(t, [WT("Greenland"), WT("Greenland", 2), WT("match")], 0.07), wt=t,
              glow=0.6 if WT("Greenland", 2) <= t < WT("Greenland", 2) + 1.2 else 0.0)
    if t >= WT("Africa") - 0.1:
        shape(fr, cam, AF, AF_COL, a=ease((t - WT("Africa") + 0.1) / 0.3), wob=jiggle(t, [WT("Africa"), WT("Africa", 3), WT("match"), WT("fourteen")], 0.05), wt=t,
              glow=0.6 if WT("Africa", 3) <= t < WT("Africa", 3) + 1.2 or WT("fourteen") <= t < WT("Look", 2) else 0.0)
    if t >= T_COPY:                         # the copy: pops up on Greenland, is pulled down, shrinks, waits beside Africa
        u = go_u(t); G2 = gl_copy(u)
        pop = eback((t - T_COPY) / 0.4); sc = 0.6 + 0.4 * pop if t < T_COPY + 0.4 else 1.0
        wob = 0.09 * max(0.0, 1 - (t - WT("shrinking")) / 1.2) if t >= WT("shrinking") else 0.02 * math.sin(u * math.pi)
        if 0.02 < u:                        # dotted trail
            d = ImageDraw.Draw(fr)
            for v in np.linspace(0, u, 14)[:-1]:
                x, y = scr(cam, *gl_copy(v).centroid.coords[0]); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 252, 246, 230))
        shape(fr, cam, G2, COPY_COL, a=1.0, wob=wob, wt=t, glow=1.0, scale=sc, line=(46, 150, 110))
    return fr

def rope(fr, t, hand):
    """the explorer's dotted rope from her mitten to the copy (she pulls it down)"""
    if not (T_GO - 0.3 <= t < T_ARR + 0.3) or hand is None: return
    cx, cy = scr(C.NOW["cam"], *gl_copy(go_u(t)).centroid.coords[0]); d = ImageDraw.Draw(fr)
    n = max(2, int(math.hypot(cx - hand[0], cy - hand[1]) / 26))
    for i in range(n + 1):
        x = hand[0] + (cx - hand[0]) * i / n; y = hand[1] + (cy - hand[1]) * i / n + 18 * math.sin(math.pi * i / n)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=CANDY["coral"] + (255,), outline=KID.PLUM + (255,), width=2)

def dryer_window(fr, t, x, y, r):
    """a tiny mint Greenland tumbling round inside the dryer's window"""
    if t < WT("Who") + 0.3: return
    P = np.array(GL.exterior.coords); P = P - P.mean(0); P[:, 1] *= -1; P = P / np.abs(P).max() * r * 0.55
    a = (t - WT("Who")) * 7.0; cs, sn = math.cos(a), math.sin(a)
    Q = [(x + px * cs - py * sn + r * 0.18 * math.cos(a * 0.5), y + px * sn + py * cs + r * 0.18 * math.sin(a * 0.5)) for px, py in P]
    d = ImageDraw.Draw(fr); d.polygon(Q, fill=COPY_COL + (255,), outline=(46, 150, 110, 255), width=3)

def labels(fr, t):
    cam = C.NOW["cam"]
    if t >= CUT: return
    gx, gy = scr(cam, -41.0, 74.0); ax, ay = scr(cam, 20.0, 15.0)
    if WT("Greenland") <= t < WT("Look", 2): tag(fr, gx, gy, "GREENLAND", "mint", t - WT("Greenland"))
    if WT("Greenland", 2) <= t < WT("Down") - 0.2: tag(fr, gx, gy, "GREENLAND", "mint", t - WT("Greenland", 2))
    if WT("On") + 1.5 <= t < T_COPY: tag(fr, gx, gy, "GREENLAND", "mint", t - WT("On") - 1.5)
    if WT("Africa") <= t < WT("fourteen") - 0.1: tag(fr, ax, ay, "AFRICA", "orange", t - WT("Africa"))
    if WT("Africa", 3) <= t < WT("On") - 0.2: tag(fr, ax, ay, "AFRICA", "orange", t - WT("Africa", 3))
    if WT("On") + 1.5 <= t < T_COPY: tag(fr, ax, ay, "AFRICA", "orange", t - WT("On") - 1.5)
    if WT("fourteen") - 0.1 <= t < WT("Look", 2) + 0.3:          # "14x" beside Africa, with an arrow onto it
        ds = t - WT("fourteen") + 0.1; bx, by = scr(cam, 6.0, 49.0)
        afx, afy = scr(cam, 20.0, 8.0)
        arrow(fr, (bx + 20, by + 95), (afx, afy - 40), CANDY["white"], prog=ease((ds - 0.2) / 0.4), w=28, head=60)
        bigtext(fr, "14x", ds, 99, y=by, size=200, col="orange", x=bx)
        sparkles(fr, bx, by, ds, n=10, r=200, seed=4)
    if WT("equator") - 0.1 <= t:                                   # the equator line
        d = ImageDraw.Draw(fr); p = ease((t - WT("equator") + 0.1) / 0.6)
        x0, y0 = scr(cam, -110, 0); x1, y1 = scr(cam, 90, 0); xe = x0 + (x1 - x0) * p
        for xx in np.arange(x0, xe, 44): d.line([(xx, y0), (min(xe, xx + 24), y0)], fill=CANDY["yellow"] + (255,), width=9)
        if WT("equator") + 0.3 <= t < T_DRY:
            ex, ey = scr(cam, EQ_TARGET[0] + 2, -16.0); tag(fr, ex, ey, "EQUATOR", "yellow", t - WT("equator") - 0.3, size=40)

def characters(fr, t):
    cam = C.NOW["cam"]
    if t < CUT:
        L = [190, 1355]
        put(fr, "exp_point", L, 0, 0, 300, 0.0, WT("fourteen"), leave="swap")
        put(fr, "exp_shock", L, 0, 0, 300, WT("fourteen"), WT("Look", 2), enter="swap", leave="swap")
        put(fr, "exp_snowball", L, 0, 0, 300, WT("Look", 2), WT("Look", 2) + 0.45)
        put(fr, "icon_bear", (-33.0, 65.5), 0, 0, 160, WT("Greenland", 2) - 0.1, WT("Down") - 0.3, shadow=False, hop=10)
        put(fr, "sail_point", [250, 1355], 0, 0, 300, WT("Africa", 3) - 0.1, WT("On") - 0.3)
        p = put(fr, "sail_puzzled", [250, 1355], 0, 0, 300, WT("look", 3) - 0.2, WT("Now") + 0.2)
        if p and WT("look", 3) <= t < WT("Now") + 0.2: bubble(fr, p[0] + 60, p[1], "SAME SIZE?", t - WT("look", 3))
        h = put(fr, "exp_point", L, 0, 0, 300, WT("Now") + 0.5, WT("shrinking"), leave="swap")
        rope(fr, t, (h[0] + 92, h[1] + 175) if h else None)
        put(fr, "exp_shock", L, 0, 0, 300, WT("shrinking"), WT("Who"), enter="swap", leave="swap")
        put(fr, "exp_snowball", L, 0, 0, 300, WT("Who"), CUT - 0.4, enter="swap")
        if T_DRY <= t < CUT - 0.1:                                 # the tumble dryer next to the tiny Greenland
            cx, cy = scr(cam, *EQ_TARGET); dx, dy = cx + 10, cy - 290
            q = icon(fr, "icon_dryer", dx, dy, 220, T_DRY, CUT - 0.45, wob=2.0)
            if q and t < CUT - 0.45: dryer_window(fr, t, dx - 6, dy + 18, 62)
        if WT("Greenland", 1) <= t < WT("Look", 2) + 0.3:
            x, y = scr(cam, 42.0, 76.0); icon(fr, "icon_compass", x, y, 150, 0.6, WT("Look", 2) + 0.1, spin=0)
    else:
        x, y = scr(cam, 3.0, 56.5)
        icon(fr, "icon_ship", x, y, 220, CUT + 0.6, bob=9)
        put(fr, "mm_wave", [300, 1355], 0, 0, 330, CUT + 0.35)

def frame(t):
    fr = scene(t); labels(fr, t); characters(fr, t)
    out = C.finish(fr, t)
    wipe(out, (t - (CUT - 0.45)) / 0.9)                            # over everything, the captions too
    return out

def audio():
    s = KID.Sfx(TOTAL)
    for at in (WT("Greenland"), WT("Africa"), WT("Greenland", 2), WT("Africa", 3), T_COPY, WT("look", 3)): s.add("pop2", at, 0.9)
    s.add("twinkle", WT("fourteen"), 1.0); s.add("slide", T_GO, 0.9, d=T_ARR - T_GO)
    s.add("twinkle", WT("shrinking"), 1.0); s.add("wobble", T_DRY + 0.1, 0.9, d=CUT - 0.5 - T_DRY)
    s.add("bubbles", CUT - 0.45, 1.0, d=0.9); s.add("pop2", CUT + 0.4, 0.8)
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

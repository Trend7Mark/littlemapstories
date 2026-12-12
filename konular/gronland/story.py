"""N14 "Why Greenland Looks as Big as Africa" (Mercator). Kids' style (lms/cocuk.py) on the Python engine. Facts and sources: metin.txt.

The map IS a Mercator map (the engine draws Web-Mercator style), so what the viewer sees is the very effect the story explains.
Greenland's copy is carried across the globe with KID.move_on_globe (a rotation on the sphere), so it shrinks exactly as
much as it really should at each latitude.

python story.py              -> out/gronland.mp4
python story.py kare 4 30    -> stills + out/kareler.jpg
python story.py denetle      -> overlap audit
python story.py deneme       -> the kids' style test clip (0-26 s) -> out/gronland_deneme.mp4
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from shapely.ops import unary_union
import lms.core as C, lms.cocuk as KID
from lms.core import W, H, ease, eout, eback, scr
from lms.cocuk import put, icon, sparkles, wipe, sticker, bigtext, bubble, tag, shape, CANDY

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
GL_COL, AF_COL = CANDY["mint"], CANDY["orange"]
EQ_TARGET = (-20.0, 1.0)                    # where the copy of Greenland lands: on the equator, beside Africa

def gl_copy(u):
    """the copy of Greenland after u (0..1) of its trip to the equator (true size on the way)"""
    dlat = (GL_C[1] - EQ_TARGET[1]) * u; dlon = (EQ_TARGET[0] - GL_C[0]) * u
    return KID.move_on_globe(GL, dlat, dlon)

# ------------------------------------------------------------------ camera
K = C.K
WORLD = (-12.0, 30.0, 150.0)                # Greenland and Africa both in view
GLV = (-42.0, 66.0, 70.0)                   # Greenland
AFV = (16.0, 4.0, 82.0)                     # Africa
DRAG = (-14.0, 26.0, 150.0)                 # the drag: Greenland, the equator and Africa
SHR = (-6.0, 8.0, 100.0)                   # closer: tiny Greenland next to big Africa
EUR = (5.0, 51.5, 26.0)                     # the mapmaker's corner of Europe (after the bubble wipe)
def hop(w, n, a, b, d=1.2, lead=0.1, mode="ease"):
    t = WT(w, n) - lead; return [K(t, a, "lin"), K(t + d, b, mode)]
CUT = WT("So") - 0.35                       # the bubble wipe covers the screen here
C.KEYS[:] = [K(0.0, (WORLD[0], WORLD[1], WORLD[2] * 1.05), "lin"), K(2.0, WORLD, "ease"),
    *hop("Up", 1, WORLD, GLV, 1.0, 0.3), *hop("Down", 1, GLV, AFV, 1.1, 0.2),
    *hop("On", 1, AFV, WORLD, 1.2, 0.2), *hop("Now", 1, WORLD, DRAG, 1.0, 0.1), *hop("shrinking", 1, DRAG, SHR, 1.1, 0.1),
    K(CUT - 0.01, SHR, "lin"), K(CUT, EUR, "lin"), K(CUT + 2.5, (EUR[0], EUR[1], EUR[2] * 0.94), "lin"),
    K(TOTAL + 5, (EUR[0], EUR[1], EUR[2] * 0.9), "lin")]
C.LIVE["punches"] = [WT("fourteen"), WT("shrinking"), WT("dryer")]

# ------------------------------------------------------------------ the scene
def drag_u(t):
    return ease((t - WT("drag")) / (WT("equator") + 0.5 - WT("drag")))

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    if t < CUT:
        # Greenland and Africa, each pops in on its word and jiggles when named again
        if t >= WT("Greenland") - 0.1:
            u = t - WT("Greenland") + 0.1; ws = [WT("Greenland"), WT("Greenland", 2), WT("match")]
            w = max([0.0] + [0.07 * (1 - (t - x) / 0.8) for x in ws if 0 <= t - x < 0.8])
            shape(fr, cam, GL, GL_COL, a=ease(u / 0.3), wob=w, wt=t, glow=0.5 if 0 <= t - WT("Greenland", 2) < 1.0 else 0.0)
        if t >= WT("Africa") - 0.1:
            u = t - WT("Africa") + 0.1; ws = [WT("Africa"), WT("Africa", 3), WT("match")]
            w = max([0.0] + [0.05 * (1 - (t - x) / 0.8) for x in ws if 0 <= t - x < 0.8])
            shape(fr, cam, AF, AF_COL, a=ease(u / 0.3), wob=w, wt=t, glow=0.5 if 0 <= t - WT("Africa", 3) < 1.0 else 0.0)
        # the copy of Greenland, dragged down to the equator: it shrinks to its true size on the way
        if t >= WT("drag") - 0.3:
            u = drag_u(t); G2 = gl_copy(u)
            wob = 0.09 * max(0.0, 1 - (t - WT("shrinking")) / 1.2) if t >= WT("shrinking") else 0.02 * math.sin(u * math.pi)
            shape(fr, cam, G2, CANDY["mint"], a=1.0, wob=wob, wt=t, glow=0.9)
            if 0.02 < u < 0.98:                                     # a dotted trail behind it
                pts = [scr(cam, *gl_copy(v).centroid.coords[0]) for v in np.linspace(0, u, 12)]
                from PIL import ImageDraw
                d = ImageDraw.Draw(fr)
                for i, (x, y) in enumerate(pts[:-1]): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 252, 246, 230))
    return fr

def labels(fr, t):
    cam = C.NOW["cam"]
    if t >= CUT: return
    gx, gy = scr(cam, -41.0, 74.0); ax, ay = scr(cam, 18.0, 8.0)
    if WT("Greenland") <= t < WT("when") or WT("Greenland", 2) <= t < WT("drag"): tag(fr, gx, gy, "GREENLAND", "mint", t - (WT("Greenland", 2) if t >= WT("Greenland", 2) else WT("Greenland")))
    if WT("Africa") <= t < WT("when") or WT("Africa", 3) <= t < WT("drag"): tag(fr, ax, ay, "AFRICA", "orange", t - (WT("Africa", 3) if t >= WT("Africa", 3) else WT("Africa")))
    if WT("equator") - 0.1 <= t:                                   # the equator line
        from PIL import ImageDraw
        d = ImageDraw.Draw(fr); p = ease((t - WT("equator") + 0.1) / 0.6)
        x0, y0 = scr(cam, -110, 0); x1, y1 = scr(cam, 90, 0); xe = x0 + (x1 - x0) * p
        for xx in np.arange(x0, xe, 44): d.line([(xx, y0), (min(xe, xx + 24), y0)], fill=CANDY["yellow"] + (255,), width=9)
        ex, ey = scr(cam, 62, 0)
        if WT("shrinking") <= t < WT("Who") - 0.2: tag(fr, ex, ey + 62, "EQUATOR", "yellow", t - WT("shrinking"), size=38)

def characters(fr, t):
    if t < CUT:
        put(fr, "exp_point", [250, 1355], 0, 0, 300, 0.0, WT("Look", 2) - 0.3)
        put(fr, "exp_snowball", [250, 1355], 0, 0, 300, WT("Look", 2), WT("Down") - 0.3)
        put(fr, "icon_bear", (-38.0, 70.0), 0, 0, 150, WT("Greenland", 2), WT("Down") - 0.2, shadow=False, hop=10)
        put(fr, "sail_point", [830, 1355], 0, 0, 300, WT("Down"), WT("On") - 0.3, flip=True)
        p = put(fr, "sail_puzzled", [830, 1355], 0, 0, 300, WT("On"), WT("Now") - 0.3, flip=True)
        if p and WT("match") - 0.1 <= t: bubble(fr, p[0] - 40, p[1], "SAME SIZE?", t - WT("match") + 0.1)
        put(fr, "mm_quill", [250, 1355], 0, 0, 300, WT("On"), WT("Now") - 0.3)
        put(fr, "exp_run", [250, 1355], 0, 0, 280, WT("Now"), WT("shrinking") - 0.3, hop=14)
        put(fr, "exp_shock", [250, 1355], 0, 0, 300, WT("shrinking"), CUT - 0.3)
        p = put(fr, "sail_thumbs", [830, 1355], 0, 0, 300, WT("Who"), CUT - 0.3, flip=True)
        if WT("dryer") - 0.1 <= t < CUT - 0.3:                     # the tumble dryer, shaking, next to the tiny Greenland
            cx, cy = scr(C.NOW["cam"], *EQ_TARGET)
            icon(fr, "icon_dryer", cx + 10, cy - 230, 200, WT("dryer") - 0.1, CUT - 0.35, wob=4.0)
    else:
        p = put(fr, "mm_wave", [300, 1355], 0, 0, 320, CUT + 0.35)
        put(fr, "icon_ship", [800, 1240], 0, 0, 230, WT("why") + 0.2, flip=False)

def frame(t):
    fr = scene(t); labels(fr, t); characters(fr, t)
    if WT("fourteen") - 0.1 <= t < WT("Look", 2) - 0.1:
        bigtext(fr, "14x", t - WT("fourteen") + 0.1, 99, y=420, size=220, col="orange")
        sparkles(fr, W / 2, 420, t - WT("fourteen") + 0.1, n=10, r=200, seed=4)
    if WT("match") - 0.1 <= t < WT("Now") - 0.2: sticker(fr, "A FAIR MATCH?", "lilac", t - WT("match") + 0.1, 1)
    if WT("drag") - 0.1 <= t < WT("shrinking") - 0.1: sticker(fr, "TO THE EQUATOR!", "sky", t - WT("drag") + 0.1, 1)
    if WT("shrinking") - 0.1 <= t < WT("Who") - 0.1:
        sticker(fr, "IT'S SHRINKING!", "pink", t - WT("shrinking") + 0.1, 1)
        x, y = scr(C.NOW["cam"], *EQ_TARGET); sparkles(fr, x, y, t - WT("shrinking"), n=10, r=160, seed=9)
    if WT("Who") - 0.1 <= t < CUT - 0.2: sticker(fr, "IN THE DRYER?!", "yellow", t - WT("Who") + 0.1, 1)
    if WT("why") - 0.1 <= t < WT("In") - 0.1: sticker(fr, "WHY DRAW IT LIKE THIS?", "lilac", t - WT("why") + 0.1, 1)
    wipe(fr, (t - (CUT - 0.45)) / 0.9)
    return C.finish(fr, t)

def audio():
    s = KID.Sfx(TOTAL)
    for at in (WT("Greenland"), WT("Africa"), WT("Greenland", 2), WT("Africa", 3), WT("match")): s.add("pop2", at, 1.0)
    for at in (WT("Look", 2) - 0.1, WT("Down") - 0.1, WT("On") - 0.1, WT("Who")): s.add("boing", at, 0.7)
    s.add("twinkle", WT("fourteen"), 1.0); s.add("slide", WT("drag"), 1.0, d=WT("equator") + 0.5 - WT("drag"))
    s.add("twinkle", WT("shrinking"), 1.0); s.add("spin", WT("dryer") - 0.1, 0.9, d=1.6)
    s.add("whoosh", CUT - 0.45, 1.0, d=0.9); s.add("pop2", CUT + 0.35, 1.0)
    return s.write(os.path.join(S.out, "sfx.wav")), KID.music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    if sys.argv[1:2] == ["deneme"]:      # kids' style test clip: 0 .. 2 s after "So why draw a map like this?"
        import subprocess
        end = WT("this", 2) + 1.2; sp, mp = audio(); out = os.path.join(S.out, "gronland_deneme.mp4")
        wav = C.mix_audio(S, sp, mp, os.path.join(S.out, "_ses.wav"))
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(C.FPS), "-i", "-",
                              "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "192k", "-t", str(end), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(int(end * C.FPS)): p.stdin.write(frame(i / C.FPS).tobytes())
        p.stdin.close(); p.wait(); print(out)
    else:
        C.main(S, frame, audio, "gronland")

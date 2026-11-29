"""Bir Tawil short: The Land Nobody Wants. Channel style (tilted illustrated map + scene cards that grow out of the map),
told in the puzzle flow: question -> setup -> two lines -> the swap -> the trap -> nobody claims it -> summary.
Every event is pinned to a word of the script (WT('word', n)), so a new voice re-times the whole video."""
import os, sys, math, json, re, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_map as M, mapbuild as MB, vecmap as V
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape, box
W, H, FPS = M.W, M.H, M.FPS
ease, eout, eback, cl = M.ease, M.eout, M.eback, M.cl
BT = os.path.join(HERE, "..", "birtawil"); OUT = os.path.join(BT, "out"); os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ map extent
MB.K, MB.LON0, MB.LON1 = 100.0, 18.0, 46.0
MB.MTOP, MB.MBOT = MB.R.merc(36.0), MB.R.merc(8.0)
V.STORY.update({"Egypt": (232, 206, 150), "Sudan": (214, 196, 140), "Bir Tawil": (232, 214, 170)})
from shapely.geometry import Polygon as _Poly
_load0 = V._load
V._load = lambda: [(n, _Poly(p.exterior) if n == "Egypt" and p.geom_type == "Polygon" else p) for n, p in _load0()]
V.RAWFILL = True
MB.R.POLY.update(V.setup(M, MB)); M.ground = V.ground
M.SP = os.path.join(BT, "sp"); M.spr.cache_clear(); M.BG = os.path.join(BT, "bg")
import render_scenes as RS
RS.bgimg.cache_clear()
from covers import text_line
def scr(cam, lon, lat): x, y, _ = cam.proj(*MB.uv(lon, lat)); return x, y

# real shapes from Natural Earth: Bir Tawil, and the Halaib triangle (Egypt's land north of 22N, east of 33.9E)
_gj = json.load(open(os.path.join(HERE, "..", "ne10", "countries10.geojson")))
_g = {f["properties"]["ADMIN"]: shape(f["geometry"]) for f in _gj["features"] if f["properties"]["ADMIN"] in ("Egypt", "Sudan", "Bir Tawil")}
def _rings(g):
    gs = g.geoms if hasattr(g, "geoms") else [g]; gs = sorted(gs, key=lambda p: -p.area)
    return [np.array(gs[0].exterior.coords)]
BIRT = _rings(_g["Bir Tawil"])[0]
from shapely.geometry import Polygon as _P
HAL_INLAND = [(34.084, 22.0), (34.55, 22.28), (35.05, 22.62), (35.42, 22.92), (35.70, 23.16)]
_halg = _P(HAL_INLAND + [(37.5, 23.16), (37.5, 22.0)]).intersection(_g["Egypt"].union(_g["Sudan"]))
HAL = _rings(_halg)[0]
BT_C = tuple(_g["Bir Tawil"].centroid.coords[0]); HAL_C = tuple(_halg.centroid.coords[0])
LINE_1899 = [(24.98, 22.0), (36.89, 22.0)]
# 1902: along 22N, around Bir Tawil (giving it to Egypt), then up around Halaib (giving it to Sudan)
_bt = BIRT[np.argsort(BIRT[:, 0])]
west, east = BIRT[:, 0].min(), BIRT[:, 0].max()
south_edge = sorted([tuple(p) for p in BIRT if p[1] < 21.995], key=lambda p: p[0])
hal_inland = HAL_INLAND
LINE_1902 = [(24.98, 22.0), (west, 22.0)] + south_edge + [(east, 22.0)] + hal_inland
EGY, SUD = (214, 64, 52), (56, 140, 84)
L99, L02 = (60, 44, 40), (52, 110, 200)

# ------------------------------------------------------------------ words
TXT = open(os.path.join(BT, "BOLUM_BIR_TAWIL.txt")).read().split("-" * 64)[1].strip()
TOKENS = TXT.split()
WJ = os.path.join(BT, "v", "words.json"); VOICE = os.path.join(BT, "v", "voice.wav")
if os.path.exists(WJ): WORDS = [tuple(w) for w in json.load(open(WJ))]
else:   # placeholder timing until the voice arrives (~2.5 words/s, pauses at punctuation)
    WORDS = []; t = 0.2
    for w in TOKENS:
        d = 0.2 + 0.028 * len(w); WORDS.append((round(t, 2), round(t + d, 2), w)); t += d + (0.4 if w[-1] in ".:!?" else 0.15 if w[-1] == "," else 0.02)
assert len(WORDS) == len(TOKENS), (len(WORDS), len(TOKENS))
M.WORDS = WORDS
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
def WT(word, n=1, end=False):
    k = 0
    for a, b, w in WORDS:
        if norm(w) == norm(word):
            k += 1
            if k == n: return b if end else a
    if os.environ.get("BT_LENIENT"): return 9999.0   # old-script anchors when another cut imports this module
    raise KeyError((word, n))
TOTAL = round((sf.info(VOICE).duration if os.path.exists(VOICE) else WORDS[-1][1]) + 2.2, 2)

# ------------------------------------------------------------------ scenes
F_, HOR, H0 = 1590, 820, 770
def persp(foot): return (foot - HOR) / (F_ - HOR)
LAY = {
 "empty":   ("bg_desert", "NOBODY LIVES HERE", []),
 "office":  ("bg_survey_office", "LINE 1 · 1899", [("surveyor_drawing", 540, F_, 1.0, False)]),
 "tribes":  ("bg_nomad_camp", "LINE 2 · 1902", [("surveyor_pointing", 300, F_, 1.0, False), ("nomad_herder", 650, F_, 0.98, True), ("item_camel", 930, F_ - 40, 0.82, False)]),
 "coast":   ("bg_red_sea_coast", "HALAIB", []),
 "egypt":   ("bg_meeting_room", "EGYPT: LINE 1", [("egypt_official_map", 540, F_, 1.0, False)]),
 "sudan":   ("bg_meeting_room", "SUDAN: LINE 2", [("sudan_official_map", 540, F_, 1.0, False)]),
 "notours": ("bg_meeting_room", "NOT OURS!", [("egypt_official_no", 320, F_, 1.0, False), ("sudan_official_no", 770, F_, 1.0, False)]),
 "flags":   ("bg_desert", "SELF-MADE KINGDOMS", [("adventurer_flag", 400, F_, 1.0, False), ("item_flag_sand", 800, F_ - 60, 0.75, False)]),
}
def build_sub(key):
    bgn, lab, items = LAY[key]; actors = []
    for i, (who, x, foot, size, flip) in enumerate(items):
        h = H0 * size * persp(foot)
        a = RS.SA(who, x, h, [(0, "")], [], 30 + i, foot=foot)
        a.image = (lambda nm=who, fl=flip: (lambda t: (M.spr(nm).transpose(Image.FLIP_LEFT_RIGHT) if fl else M.spr(nm), 9.0)))()
        actors.append(a)
    return dict(bg=bgn, actors=actors, props=[], label=lab, cam=[])
RS.SUBS = {k: build_sub(k) for k in LAY}
def card(place, subs, rise, shrink):
    return dict(place=place, subs=subs, rise=rise, expand=rise + 0.3, shrink=shrink, fold=shrink + 0.4)
CARDS_SPEC = [
    (BT_C, [("empty", WT("No"))], WT("No") - 0.3, (WT("see") - 0.25) - 0.5),
    (BT_C, [("office", WT("Line"))], WT("Line") - 0.3, WT("straight") - 0.3),
    (BT_C, [("tribes", WT("Line", 2))], WT("Line", 2) - 0.3, WT("moves") - 0.3),
    (HAL_C, [("coast", WT("Halaib", 2))], WT("Halaib", 2) - 0.3, WT("Egypt", 3) - 0.3),
    (HAL_C, [("egypt", WT("Egypt", 3))], WT("Egypt", 3) - 0.3, WT("So") - 0.3),
    (HAL_C, [("sudan", WT("Sudan", 4))], WT("Sudan", 4) - 0.3, WT("So", 2) - 0.3),
    (BT_C, [("notours", WT("So", 3))], WT("So", 3) - 0.3, WT("Adventurers") - 0.3),
    (BT_C, [("flags", WT("Adventurers"))], WT("Adventurers") - 0.3, WT("Two", 6) - 0.3),
]
RS.CARDS = [card(*c) for c in CARDS_SPEC]
_rs = RS.render_sub
def render_sub(key, t, t0, t1):
    out = _rs(key, t, t0, t1); text_line(out, 300, [(RS.SUBS[key]["label"], "y")], 92, rot=-2); return out
RS.render_sub = render_sub

# ------------------------------------------------------------------ camera
WIDE = (33.0, 22.5, 9.0); BTV = (33.65, 21.85, 1.7); BOTH = (34.7, 22.3, 4.4); LINES = (31.0, 22.3, 13.0)
def K(t, v, mode): return (t, v[0], v[1] + v[2] * 0.06, v[2], mode)
M.KEYS = [K(0.0, (33.65, 21.85, 2.2), "lin"), K(WT("Free") - 0.3, (33.65, 21.85, 2.6), "lin"), K(WT("This"), WIDE, "ease"), K(WT("Bir"), (33.0, 22.5, 8.4), "lin"), K(WT("Bir") + 1.2, BTV, "ease"), K((WT("see") - 0.25), (33.65, 21.85, 1.5), "lin"),
          K((WT("see") - 0.25) + 1.2, LINES, "ease"), K(WT("moves"), (31.2, 22.3, 12.0), "lin"), K(WT("Up") + 0.2, BOTH, "ease"), K(WT("Down"), (34.7, 22.3, 4.2), "lin"),
          K(WT("Down") + 0.9, BTV, "ease"), K(WT("trap"), (33.65, 21.85, 1.5), "lin"), K(WT("trap") + 1.0, BOTH, "ease"), K(WT("If"), (34.7, 22.3, 4.3), "lin"),
          K(WT("Two", 6), BOTH, "ease"), K(TOTAL + 5, (34.7, 22.3, 4.1), "lin")]

# ------------------------------------------------------------------ map drawing
def poly_fill(fr, cam, P, col, a, hatch=False):
    Q = [scr(cam, lo, la) for lo, la in P]
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(Q, fill=int(255 * a))
    lay = Image.new("RGBA", (W, H), col + (0,)); lay.putalpha(m)
    if hatch:
        st = Image.new("L", (W, H), 0); d = ImageDraw.Draw(st)
        for x in range(-H, W, 34): d.line((x, H, x + H, 0), fill=255, width=10)
        hm = Image.fromarray(np.minimum(np.asarray(st), np.asarray(m)).astype(np.uint8)); lay2 = Image.new("RGBA", (W, H), (255, 250, 236, 0)); lay2.putalpha(hm.point(lambda v: int(v * 0.55)))
        fr.alpha_composite(lay); fr.alpha_composite(lay2)
    else: fr.alpha_composite(lay)
    ImageDraw.Draw(fr).line(Q + [Q[0]], fill=M.INK + (255,), width=5, joint="curve")
def path_line(fr, cam, P, col, prog=1.0, w=12, dash=False, glow=0.0):
    Q = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        n = max(2, int(math.hypot(c - a, d - b) * 12))
        for i in range(n): Q.append(scr(cam, a + (c - a) * i / n, b + (d - b) * i / n))
    Q.append(scr(cam, *P[-1])); Q = Q[:max(2, int(len(Q) * prog))]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(Q, fill=(255, 214, 90, int(220 * glow)), width=w * 4, joint="curve"); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(fr)
    if dash:
        for i in range(0, len(Q) - 2, 6): d.line(Q[i:i + 4], fill=col + (255,), width=w)
    else:
        d.line(Q, fill=(255, 250, 236, 255), width=w + 8, joint="curve"); d.line(Q, fill=col + (255,), width=w, joint="curve")
def tag(fr, x, y, text, col, ds, size=48):
    k = eback(ds / 0.3)
    if k < 0.05: return
    f = M.nunito(int(size * k)); d = ImageDraw.Draw(fr); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 50), W - tw / 2 - 50)
    d.rounded_rectangle((x - tw / 2 - 22, y - size * 0.8 * k, x + tw / 2 + 22, y + size * 0.8 * k), 16, fill=col + (255,), outline=M.INK + (255,), width=5)
    d.text((x, y + 2), text, font=f, fill=(255, 250, 240), anchor="mm")
def owner_cols(t):
    """(halaib, birtawil) colours and alpha at time t"""
    if t < WT("Halaib"): return None, None
    h, b = SUD, EGY                                              # the 1902 swap
    if WT("So") - 0.1 <= t < WT("Sudan", 4): h, b = EGY, SUD       # Egypt's reading (1899)
    if WT("So", 2) - 0.1 <= t < WT("If"): h, b = SUD, EGY          # Sudan's reading (1902)
    if t >= WT("If"): h, b = (150, 140, 130), None
    return h, b
NILE = [(30.40, 31.45), (30.62, 31.00), (31.00, 30.50), (31.23, 30.05), (31.25, 29.50), (30.95, 28.80), (30.75, 28.10), (31.18, 27.18), (31.69, 26.56),
        (32.30, 26.10), (32.73, 26.16), (32.64, 25.69), (32.87, 24.98), (32.90, 24.09)]
NILE_D2 = [(31.23, 30.05), (31.40, 30.60), (31.80, 31.50)]
NASSER = [(32.90, 23.97), (32.75, 23.55), (32.45, 23.15), (32.05, 22.75), (31.63, 22.34), (31.35, 21.80), (31.00, 21.20)]
NILE_S = [(31.00, 21.20), (30.60, 20.60), (30.45, 19.90), (30.48, 19.17), (31.10, 18.70), (31.85, 18.55), (32.60, 18.90), (33.33, 19.53), (33.70, 18.60),
          (33.98, 17.70), (33.43, 16.69), (32.53, 15.60)]
RIVER = (88, 158, 196)
def rivers(fr, cam):
    k = max(0.6, min(1.1, cam.s * MB.K / 110))
    for P, w in ((NILE, 5), (NILE_D2, 4), (NILE_S, 5), (NASSER, 11)):
        A = np.array(P, float)
        for _ in range(3):
            Bq = [A[0]]
            for p, q in zip(A[:-1], A[1:]): Bq += [0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q]
            Bq.append(A[-1]); A = np.array(Bq)
        Q = [scr(cam, lo, la) for lo, la in A]
        d = ImageDraw.Draw(fr); d.line(Q, fill=(70, 120, 150, 255), width=int(w * k) + 4, joint="curve"); d.line(Q, fill=RIVER + (255,), width=int(w * k), joint="curve")
def map_layer(t):
    cam = M.camera(t); fr = M.ground(cam).convert("RGBA"); M.CUR["fr"] = fr
    rivers(fr, cam)
    hc, bc = owner_cols(t)
    if hc:
        a = 0.55 * ease((t - WT("Halaib")) / 0.4); poly_fill(fr, cam, HAL, hc, a)
    if t < WT("Down") - 0.1 or bc is None:
        pulse = 0.35 + 0.15 * math.sin(t * 5) if (t < WT("Line") or t >= WT("If")) else 0.3
        poly_fill(fr, cam, BIRT, (240, 200, 90), pulse, hatch=True)
    else:
        poly_fill(fr, cam, BIRT, bc, 0.6 * ease((t - WT("Down")) / 0.4))
    # the two lines
    t99, t02 = WT("straight"), WT("moves")
    if t >= t99 - 0.2:
        g = 0.0
        if WT("So") - 0.1 <= t < WT("Sudan", 4): g = 0.8
        path_line(fr, cam, LINE_1899, L99, prog=ease((t - t99 + 0.2) / 2.2), w=10, glow=g)
        if t99 + 1.0 < t < WT("Up"): x, y = scr(cam, 27.2, 22.0); tag(fr, x, y - 60, "1899 · 22°N", L99, t - t99 - 1.0, 40)
    if t >= t02 - 0.2:
        g = 0.8 if WT("So", 2) - 0.1 <= t < WT("If") else 0.0
        path_line(fr, cam, LINE_1902, L02, prog=ease((t - t02 + 0.2) / 2.0), w=10, dash=True, glow=g)
        if t > t02 + 1.0 and t < WT("Up"): x, y = scr(cam, 29.0, 22.0); tag(fr, x, y + 60, "1902", L02, t - t02 - 1.0, 40)
    # names
    if t >= WT("Bir") - 0.1:
        x, y = scr(cam, *BT_C); tag(fr, x, y + 110, "BIR TAWIL", (150, 110, 40), t - WT("Bir"), 46)
    if t >= WT("Halaib") - 0.1:
        x, y = scr(cam, *HAL_C); tag(fr, x, y + 90, "HALAIB", (110, 90, 80), t - WT("Halaib"), 46)
    if WT("Egypt") <= t < (WT("see") - 0.25):
        x, y = scr(cam, 33.65, 22.45); tag(fr, x, y, "EGYPT", EGY, t - WT("Egypt"), 50)
        x, y = scr(cam, 33.65, 21.35); tag(fr, x, y, "SUDAN", SUD, t - WT("Sudan"), 50)
    if t < WT("Free"):
        x, y = scr(cam, *BT_C); tag(fr, x, y - 160, "?", (230, 160, 40), t - 0.4, 110)
    if WT("Up") <= t < WT("trap"):
        x, y = scr(cam, *HAL_C); tag(fr, x, y + 170, "TO SUDAN", SUD, t - WT("Sudan", 2), 40)
        x, y = scr(cam, *BT_C); tag(fr, x, y - 90, "TO EGYPT", EGY, t - WT("Egypt", 2), 40)
    if t >= WT("If"):
        x, y = scr(cam, *BT_C); tag(fr, x, y - (470 if t > WT("Two", 6) else 120), "NOBODY'S", (230, 160, 40), t - WT("If") - 0.3, 44)
    # characters standing on the map
    for name, anc, dx, dy, h, t0, t1, flip in MAPCHARS:
        if not (t0 - 0.05 <= t < t1 + 0.3): continue
        k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3))
        if k < 0.03: continue
        if anc == "tip99": lo = LINE_1899[0][0] + (LINE_1899[1][0] - LINE_1899[0][0]) * ease((t - t99 + 0.2) / 2.2); anc = (lo, 22.0)
        if anc == "tip02":
            Pl = LINE_1902; u = ease((t - t02 + 0.2) / 2.0); L = np.cumsum([0] + [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(Pl[:-1], Pl[1:])]); sl = u * L[-1]
            i = min(len(Pl) - 1, max(1, int(np.searchsorted(L, sl)))); v = (sl - L[i - 1]) / max(1e-9, L[i] - L[i - 1]); anc = (Pl[i - 1][0] + (Pl[i][0] - Pl[i - 1][0]) * v, Pl[i - 1][1] + (Pl[i][1] - Pl[i - 1][1]) * v)
        x, y = scr(cam, *anc); img = M.spr(name)
        if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        RS.sprite_at(fr, img, x + dx, y + dy, h * k)
    # cards
    for c in RS.CARDS:
        st = RS.card_state(c, t)
        if st is None: continue
        rk, z = st
        if z >= 0.999 or rk < 0.2: continue
        x, y = scr(cam, *c["place"]); w = 430; h = w * H / W
        x0, y0, x1, y1 = x - w / 2, y - h * rk, x + w / 2, y
        X0, Y0, X1, Y1 = x0 + (0 - x0) * z, y0 + (0 - y0) * z, x1 + (W - x1) * z, y1 + (H - y1) * z
        img = RS.framed(RS.content(c, t), X1 - X0, Y1 - Y0, z)
        M.paste(fr, img, (X0 + X1) / 2 - img.width / 2, Y1 - img.height + (img.height - (Y1 - Y0)) / 2)
    return fr

MAPCHARS = [  # (sprite, anchor lon/lat or moving line tip, dx, dy, height, t_in, t_out, flip)
    ("egypt_official_no", BT_C, -330, -90, 520, WT("two") , WT("This") - 0.2, False),
    ("sudan_official_no", BT_C, 330, 260, 520, WT("refuse"), WT("This") - 0.2, False),
    ("item_camel", BT_C, 230, 60, 300, WT("desert"), WT("No") - 0.3, False),
    ("surveyor_drawing", "tip99", 0, 10, 420, WT("straight") - 0.1, WT("Line", 2) - 0.3, False),
    ("nomad_herder", "tip02", 0, 10, 400, WT("moves") - 0.1, WT("Up") - 0.2, False),
    ("sudan_official_map", HAL_C, 60, 30, 470, WT("Halaib"), WT("Down") - 0.2, False),
    ("egypt_official_map", BT_C, -330, 120, 470, WT("Egypt", 2) - 0.3, WT("trap") - 0.2, False),
    ("egypt_official_map", HAL_C, 60, 30, 470, WT("So"), WT("Sudan", 4) - 0.3, False),
    ("sudan_official_no", BT_C, -190, 300, 440, WT("Sudan", 3) - 0.2, WT("Sudan", 4) - 0.3, False),
    ("sudan_official_map", HAL_C, 60, 30, 470, WT("So", 2), WT("If") - 0.2, False),
    ("egypt_official_no", BT_C, 200, -30, 440, WT("Egypt", 4) - 0.2, WT("If") - 0.2, False),
    ("egypt_official_no", BT_C, 200, -30, 440, WT("If") + 0.2, WT("So", 3) - 0.3, False),
    ("sudan_official_no", HAL_C, 60, 30, 440, WT("If") + 0.5, WT("So", 3) - 0.3, False),
    ("adventurer_flag", BT_C, 0, 20, 420, WT("Two", 6), TOTAL + 9, False),
    ("egypt_official_no", BT_C, 200, -30, 420, WT("Two", 7), TOTAL + 9, False),
    ("sudan_official_no", HAL_C, 60, 30, 420, WT("Two", 7) + 0.3, TOTAL + 9, False),
]
STICKERS = [(0.3, WT("Free") - 0.1, "WHO OWNS THIS?", "y"), (WT("Free"), WT("This") - 0.1, "FREE LAND", "y"), (WT("nobody"), WT("This") - 0.1, "NOBODY WANTS IT", "r"),
            (WT("thousand"), WT("No") - 0.1, "~2,060 km²", "y"), (WT("No"), (WT("see") - 0.25) - 0.4, "NO OWNER", "r"),
            (WT("two", 3), WT("Line") - 0.4, "TWO LINES", "y"),
            (WT("trap"), WT("Halaib", 2) - 0.4, "THE TRAP", "r"),
            (WT("ten"), WT("Egypt", 3) - 0.4, "10× BIGGER", "y"), (WT("coast"), WT("Egypt", 3) - 0.4, "+ A COAST", "b"),
            (WT("loses"), WT("So", 3) - 0.4, "CLAIM IT = LOSE HALAIB", "r"),
            (WT("recognised"), WT("Two", 6) - 0.4, "NOT RECOGNISED", "r"),
            (WT("Two", 6), 999, "2 LINES", "b"), (WT("Two", 7), 999, "2 TRIANGLES", "y"), (WT("nobody", 2) - 0.6, 999, "0 OWNERS", "r")]
def frame(t):
    open_full = None; any_card = False
    for c in RS.CARDS:
        st = RS.card_state(c, t)
        if st is not None: any_card = True
        if st is not None and st[1] >= 0.999: open_full = c
    fr = RS.content(open_full, t) if open_full else map_layer(t)
    if fr.mode != "RGBA": fr = fr.convert("RGBA")
    M.CUR["fr"] = fr; M.CAP_Y = 1800
    slot = 0
    for t0, t1, text, style in STICKERS:
        if t0 <= t < t1 and (not open_full or text in ("10× BIGGER", "+ A COAST", "NOT RECOGNISED", "NO OWNER")):
            M.sticker(fr, text, style, t - t0, slot + (2 if any_card else 0)); slot += 1
    M.caption(fr, t)
    return fr.convert("RGB")

# ------------------------------------------------------------------ sound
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
    def wind(d):
        m = int(d * SRA); x = lp(lp(r.standard_normal(m), 90), 60) * 0.5
        x *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * np.arange(m) / SRA)) * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.6 * SRA)); return x.astype(np.float32)
    def scratch(d):
        m = int(d * SRA); x = r.standard_normal(m) * 0.05; x = x - lp(x, 6); return (x * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.05 * SRA))).astype(np.float32)
    def waves(d):
        m = int(d * SRA); x = lp(lp(r.standard_normal(m), 60), 40) * 0.45
        x *= (0.55 + 0.45 * np.sin(2 * np.pi * 0.4 * np.arange(m) / SRA)) * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.5 * SRA)); return x.astype(np.float32)
    def ding():
        tg = T(1.2); return (0.18 * sum(np.sin(2 * np.pi * f * tg) * np.exp(-tg * k) for f, k in ((880, 4), (1320, 6))) ).astype(np.float32)
    for c in RS.CARDS: add(whoosh(0.5, 0.08), c["expand"]); add(whoosh(0.45, 0.07), c["shrink"]); add(pop, c["rise"], 0.8)
    for t0, t1, *_ in STICKERS: add(thud, t0)
    for k in M.KEYS:
        if k[4] == "ease" and k[0] > 1: add(whoosh(0.9, 0.06), k[0] - 0.9)
    add(wind(5.0), 0.0, 0.8); add(wind(4.0), WT("No"), 0.6)
    add(scratch(2.2), WT("straight") - 0.2); add(scratch(2.0), WT("moves") - 0.2)
    add(waves(3.0), WT("Halaib", 2), 0.7); add(ding(), WT("trap")); add(ding(), WT("loses"), 0.7)
    sp = os.path.join(OUT, "sfx.wav"); sf.write(sp, np.clip(sfx, -1, 1), SRA); mp = os.path.join(OUT, "music.wav"); M.R.make_music(TOTAL, mp)
    return sp, mp

def main():
    only = os.environ.get("ONLY")
    if only:
        for x in only.split(","):
            frame(float(x)).resize((540, 960), Image.LANCZOS).save(os.path.join(OUT, f"v_{float(x):05.2f}.jpg"), quality=88)
        return
    sp, mp = audio(); mp4 = os.path.join(OUT, "bir_tawil.mp4" if os.path.exists(VOICE) else "bir_tawil_sessiz_taslak.mp4")
    ins = ["-i", VOICE] if os.path.exists(VOICE) else ["-f", "lavfi", "-t", str(TOTAL), "-i", "anullsrc=r=48000:cl=mono"]
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        *ins, "-i", mp, "-i", sp, "-filter_complex",
        "[1:a]aresample=48000,asplit=2[v][vsc];[2:a]aresample=48000,volume=0.13[m];[3:a]aresample=48000,volume=0.75[x];[m][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[md];[v][md][x]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-t", str(TOTAL), mp4], stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(int(TOTAL * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
        if fi % 300 == 0: print(fi, round(time.time() - t0), flush=True)
    proc.stdin.close(); proc.wait(); print(mp4, TOTAL)

if __name__ == "__main__":
    main()

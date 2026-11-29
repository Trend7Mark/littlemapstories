"""Tomato short v3: map journey + each country's card grows into its full illustrated scene, then shrinks back to the map."""
import os, sys, math, random, functools, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_map as M
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = M.W, M.H, M.FPS
ease, eout, eback, cl = M.ease, M.eout, M.eback, M.cl
ENG, MEX, ITA, PEN = M.ENG, M.MEX, M.ITA, M.PEN
C = M.C
INK = M.INK

# ---------------- map camera & routes (re-timed)
M.KEYS = [
    C(ENG, 0.0, 19.5, "lin", 0.6), C(ENG, 4.4, 18.5, "lin", -0.3),
    C(MEX, 5.7, 20.0, "fly"), C(MEX, 8.6, 18.6, "lin", 0.8),
    (9.3, "ship", None, 34.0, "ease"), (12.5, "ship", None, 34.0, "lin"),
    C(ENG, 14.1, 20.0, "ease"), C(ENG, 28.45, 18.6, "lin", 0.6),
    C(ITA, 29.7, 19.5, "fly"), C(ITA, 41.55, 18.4, "lin", -0.9),
    C(PEN, 43.15, 19.5, "fly"), C(PEN, 45.9, 18.2, "lin", 0.7),
    (47.6, -43.0, 36.0, 90.0, "ease"), (51.4, -41.0, 36.5, 84.0, "lin"), (53.45, -42.0, 36.5, 82.0, "lin"),
    C(MEX, 55.0, 18.5, "fly"), C(MEX, 58.0, 17.0, "lin", 0.6),
]
ROUTE = [
    (9.0, 12.4, M.ROUTE[0][2]), (12.6, 14.0, M.ROUTE[1][2]), (28.5, 29.7, M.ROUTE[2][2]), (41.6, 43.15, M.ROUTE[3][2]),
]
M.RPATH = [(a, b, M.bez(p)) for a, b, p in ROUTE]

# ---------------- scene contents
@functools.lru_cache(None)
def bgimg(name): return Image.open(os.path.join(M.BG, name + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS)

class SA(M.Actor):  # actor inside a full scene (screen space)
    def __init__(s, who, x, h, poses, speak, seed, hop=None, foot=1720):
        super().__init__(who, ENG, 0, 0, 0, poses, speak, seed=seed); s.x, s.h, s.hop, s.foot = x, h, hop, foot

def sprite_at(fr, img, x, foot, h, shadow=True, sq=1.0, rot=0.0, alpha=1.0, dy=0.0):
    if h < 4: return
    w = h * img.width / img.height
    im = img.resize((max(2, int(w * (2 - sq))), max(2, int(h * sq))), Image.BICUBIC)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: im = M.fade(im, alpha)
    if shadow:
        sh = M._shadow(int(w * 0.75) // 2 * 2, 0.16, 85); M.paste(fr, sh, x - sh.width / 2, foot - sh.height / 2)
    M.paste(fr, im, x - im.width / 2, foot - im.height + dy)

# prop: (name, x, foot, h, t_in, t_out, ex)
SUBS = {
    "eng1": dict(bg="bg_english_garden",
                 actors=[SA("collector", 470, 860, [(0, "surprised")], [], 1)],
                 props=[("item_tomato", 820, 1790, 300, -1, 99, "shake")]),
    "mex": dict(bg="bg_mexican_garden",
                actors=[SA("grower", 540, 860, [(0, "talking"), (6.05, "holding_tomato")], [(4.8, 6.0), (6.1, 8.4)], 2)],
                props=[("item_reed_basket", 180, 1770, 230, 5.9, 99, ""), ("item_tomato_plant", 900, 1760, 360, 6.4, 99, "")]),
    "eng2": dict(bg="bg_english_garden",
                 actors=[SA("collector", 540, 860, [(0, "surprised"), (14.9, "talking"), (19.9, "reading"), (24.9, "displaying_plant")],
                            [(14.9, 19.8), (19.9, 24.8), (24.9, 27.9)], 1)],
                 props=[("item_tomato_plant", 930, 1770, 340, 15.1, 19.85, ""), ("item_belladonna", 150, 1770, 340, 17.4, 19.85, "deadly"),
                        ("item_illustrated_herbal", 920, 1780, 230, 21.4, 24.85, ""), ("item_clay_pot", 140, 1770, 210, 25.3, 99, ""),
                        ("item_potted_tomato", 940, 1770, 280, 27.0, 99, "")]),
    "court": dict(bg="bg_italian_courtyard", actors=[],
                  props=[("item_yellow_tomato", 330, 1760, 360, 30.85, 99, "bounce"), ("item_golden_apple", 750, 1760, 360, 32.45, 99, "bounce")]),
    "kitchen": dict(bg="bg_naples_kitchen",
                    actors=[SA("cook", 500, 860, [(0, "stirring")], [(35.4, 36.1)], 3)],
                    props=[("item_tomato_sauce", 880, 1780, 220, 34.9, 99, ""), ("item_wooden_spoon", 180, 1770, 200, 35.2, 99, "")]),
    "print": dict(bg="bg_naples_print_shop",
                  actors=[SA("cook", 330, 840, [(0, "talking")], [(36.2, 38.4)], 3)],
                  props=[("item_recipe_leaf", 790, 1620, 420, 36.85, 99, "float")]),
    "bake": dict(bg="bg_naples_bakehouse",
                 actors=[SA("cook", 470, 860, [(0, "happy")], [(39.6, 40.9)], 3)],
                 props=[("item_flour_sack", 110, 1770, 210, -1, 99, ""), ("item_pizza", 850, 1800, 280, 40.25, 99, "slide")]),
    "bottle": dict(bg="bg_pennsylvania_bottling_room", actors=[],
                   props=[("item_glass_funnel", 200, 1700, 200, -1, 99, ""), ("item_ketchup_bottle", 560, 1790, 560, 44.15, 99, "bounce"),
                          ("item_tomato_crate", 880, 1790, 240, 44.6, 99, "")]),
    "farm": dict(bg="bg_modern_tomato_farm",
                 actors=[SA("grower", 540, 860, [(0, "happy")], [], 2, hop=55.7)],
                 props=[("item_tomato_crate", 880, 1790, 260, 55.9, 99, ""), ("item_tomato", 190, 1700, 200, 56.1, 99, "float")]),
}

def render_sub(key, t, t0, t1):
    S = SUBS[key]; fr = bgimg(S["bg"]).copy()
    for name, x, foot, h, a, b, ex in S["props"]:
        if t < a or t >= b + 0.25: continue
        k = eback((t - a) / 0.4) if a > 0 else 1.0
        if t >= b: k *= 1 - ease((t - b) / 0.25)
        if k <= 0.01: continue
        img = M.spr(name); dy = 0; rot = 0; xx = x
        if ex == "shake": rot = math.sin(t * 9) * 6; xx += math.sin(t * 40) * 5
        if ex == "float": dy = -abs(math.sin(t * 2.6)) * 40 - 30
        if ex == "bounce" and t - a > 0.4: dy = -abs(math.sin((t - a) * 4)) * 18
        if ex == "slide": xx += (1 - eout((t - a) / 0.5)) * 700
        if ex == "deadly" and t > 18.25:
            pd = 80; g = Image.new("RGBA", (int(h * 0.9) + 2 * pd, int(h * 1.0) + 2 * pd), (230, 40, 40, 0))
            ImageDraw.Draw(g).ellipse((pd, pd, g.width - pd, g.height - pd), fill=(230, 40, 40, int(100 + 50 * math.sin(t * 12))))
            M.paste(fr, g.filter(ImageFilter.GaussianBlur(30)), x - g.width / 2, foot - h * 1.0 - pd)
        sprite_at(fr, img, xx, foot, h * k, shadow=(ex != "float"), rot=rot, dy=dy)
    for A in S["actors"]:
        img, dtp = A.image(t)
        sq = 1 + 0.06 * math.sin(min(1, dtp / 0.25) * math.pi) * (1 - min(1, dtp / 0.25))
        dy = -abs(math.sin((t - A.hop) * 6)) * 70 if (A.hop and t > A.hop) else 0
        for bt in getattr(A, "bumps", []):
            if 0 <= t - bt < 0.4: dy -= math.sin(math.pi * (t - bt) / 0.4) * 55
        sprite_at(fr, img, A.x, A.foot, A.h, sq=sq, dy=dy)
    # slow push-in over the sub-scene
    z = 1 + 0.07 * cl((t - t0) / max(1.0, t1 - t0)); cx, cy = W / 2, H * 0.55
    if S.get("cam"):
        keys = [(t0, 1.0, W / 2, H * 0.55)] + list(S["cam"])
        z, cx, cy = keys[0][1:]
        for (ta, za, xa, ya), (tb, zb, xb, yb) in zip(keys, keys[1:]):
            if t >= tb: z, cx, cy = zb, xb, yb
            elif t > tb - 0.7:
                k = ease((t - (tb - 0.7)) / 0.7); z, cx, cy = za + (zb - za) * k, xa + (xb - xa) * k, ya + (yb - ya) * k
        z *= 1 + 0.02 * cl((t - t0) / max(1.0, t1 - t0))
        w_, h_ = W / z, H / z; cx = min(max(cx, w_ / 2), W - w_ / 2)
    w, h = W / z, H / z; cy = min(max(cy, h / 2), H - h / 2)
    return fr.resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

# card: place, subs [(key, start)], rise, expand(full at +.5), shrink(start), fold
CARDS = [
    dict(place=ENG, subs=[("eng1", -1)], rise=-9, expand=-9, shrink=4.0, fold=4.7),
    dict(place=MEX, subs=[("mex", 4.8)], rise=5.0, expand=5.45, shrink=8.35, fold=9.0),
    dict(place=ENG, subs=[("eng2", 12.9)], rise=13.55, expand=14.0, shrink=27.95, fold=28.55),
    dict(place=ITA, subs=[("court", 29.3), ("kitchen", 34.25), ("print", 36.45), ("bake", 39.4)], rise=29.25, expand=29.6, shrink=41.05, fold=41.7),
    dict(place=PEN, subs=[("bottle", 42.9)], rise=42.85, expand=43.15, shrink=45.5, fold=46.1),
    dict(place=MEX, subs=[("farm", 54.6)], rise=54.75, expand=55.05, shrink=99, fold=99),
]
EXP, SHR, SLIDE = 0.5, 0.45, 0.45

def content(c, t):
    subs = c["subs"]; i = max([j for j, (k, st) in enumerate(subs) if t >= st - SLIDE] + [0])
    end = subs[i + 1][1] - SLIDE if i + 1 < len(subs) else c["shrink"] + SHR
    key, st = subs[i]
    cur = render_sub(key, t, st, end)
    if i > 0 and t < st:  # sliding in from the right
        k = ease((t - (st - SLIDE)) / SLIDE); pk, pst = subs[i - 1]
        prev = render_sub(pk, t, pst, st - SLIDE)
        out = Image.new("RGBA", (W, H)); out.paste(prev, (int(-W * k), 0)); out.paste(cur, (int(W * (1 - k)), 0))
        return out
    return cur

def card_state(c, t):
    """returns (rise_k, z) or None. z: 0 = card on map, 1 = full screen."""
    if t < c["rise"] or t > c["fold"] + 0.3: return None
    rk = eback((t - c["rise"]) / 0.45) if c["rise"] > -5 else 1.0
    if t > c["fold"]: rk = 1 - ease((t - c["fold"]) / 0.3)
    if c["expand"] < -5: z = 1.0
    else: z = ease((t - c["expand"]) / EXP)
    if t >= c["shrink"]: z = 1 - ease((t - c["shrink"]) / SHR)
    return rk, z

CARD_W, CARD_DV = 470, -40
FRAME_CACHE = {}
def framed(img, w, h, z):
    """scene image scaled to w x h with a card border that fades as z -> 1"""
    im = img.resize((max(2, int(w)), max(2, int(h))), Image.BILINEAR)
    b = 1 - z
    if b > 0.01:
        r = int(36 * b + 2); bd = max(1, int(12 * b))
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
        out = Image.new("RGBA", (im.width + 2 * bd, im.height + 2 * bd), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
        d.rounded_rectangle((0, 0, out.width - 1, out.height - 1), r + bd, fill=(252, 246, 232, 255), outline=INK + (255,), width=max(1, int(5 * b)))
        out.paste(im, (bd, bd), m); return out
    return im

def on_card(c, t): return card_state(c, t) is not None

def map_layer(t, hide):
    """map frame with billboards; hide: set of actor names whose card is open"""
    cam = M.camera(t)
    fr = M.ground(cam).convert("RGBA"); M.CUR["fr"] = fr; d = ImageDraw.Draw(fr, "RGBA")
    for a, b, path in M.RPATH:
        if t >= a: M.dashed(d, cam, path, ease((t - a) / (b - a)))
    items = []
    for A in M.ACT:
        if A.who in hide: continue
        if A.who == "cook" and t < 41.3: continue
        img, dtp = A.image(t)
        ap = eback((t - 41.3) / 0.4) if A.who == "cook" else 1.0
        def dr(A=A, img=img, ap=ap):
            x, y, sc = cam.proj(A.u, A.v); h = A.hw * sc * ap
            if h < 6: return
            w = h * img.width / img.height; im = img.resize((max(2, int(w)), max(2, int(h))), Image.BILINEAR)
            M.shadow(d, x, y, w * 0.7); M.paste(fr, im, x - im.width / 2, y - im.height)
        items.append((A.v, dr))
    # ship
    if 8.7 <= t:
        p, ang = M.along(M.RPATH[0][2], ease((t - 9.0) / 3.4))
        def dr(p=p, ang=ang):
            x, y, sc = cam.proj(p[0], p[1]); img = M.spr("item_ship"); h = 300 * sc * eback((t - 8.7) / 0.4)
            if h < 4: return
            im = img.resize((max(2, int(h * img.width / img.height)), max(2, int(h))), Image.BILINEAR)
            if math.cos(ang) < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            im = im.rotate(math.sin(t * 3.1) * 3, expand=True, resample=Image.BICUBIC)
            M.shadow(d, x, y, im.width * 0.7); M.paste(fr, im, x - im.width / 2, y - im.height + math.sin(t * 4) * 6 * sc)
        items.append((p[1], dr))
    for a, b, path in M.RPATH[1:]:
        if a <= t < b + 0.3:
            p, _ = M.along(path, ease((t - a) / (b - a)))
            def dr(p=p):
                x, y, sc = cam.proj(p[0], p[1]); h = max(30, 90 * sc); im = M.spr("item_tomato").resize((int(h), int(h)), Image.BILINEAR)
                M.shadow(d, x, y, h * 0.8); M.paste(fr, im, x - h / 2, y - h - abs(math.sin(t * 9)) * 30)
            items.append((p[1], dr))
    if 47.6 <= t <= 54.6:
        for (u, v, t0) in M.world_tomatoes():
            if t < t0: continue
            k = eback((t - t0) / 0.35) * (1 - ease((t - 54.2) / 0.4))
            def dr(u=u, v=v, k=k):
                x, y, sc = cam.proj(u, v)
                if not (-60 < x < W + 60 and -60 < y < H + 60): return
                h = 42 * k * max(0.6, sc * 4)
                if h < 3: return
                M.paste(fr, M.spr("item_tomato").resize((int(h), int(h)), Image.BILINEAR), x - h / 2, y - h)
            items.append((v, dr))
    # cards on map
    for c in CARDS:
        st = card_state(c, t)
        if st is None: continue
        rk, z = st
        if z >= 0.999: continue
        u, v = M.uv(*c["place"]); v += CARD_DV
        def dr(c=c, u=u, v=v, rk=rk, z=z):
            x, y, sc = cam.proj(u, v); w = CARD_W * sc; h = w * H / W
            if w < 8: return
            # interpolate rect towards full screen
            x0, y0, x1, y1 = x - w / 2, y - h * rk, x + w / 2, y
            zz = z
            X0, Y0, X1, Y1 = x0 + (0 - x0) * zz, y0 + (0 - y0) * zz, x1 + (W - x1) * zz, y1 + (H - y1) * zz
            img = framed(content(c, t), X1 - X0, Y1 - Y0, zz)
            if zz < 0.05: M.shadow(d, x, y, w * 0.95, 0.08, 70)
            M.paste(fr, img, (X0 + X1) / 2 - img.width / 2, Y1 - img.height + (img.height - (Y1 - Y0)) / 2)
        items.append((v + (1e7 if z > 0 else 0), dr))  # an expanding card is drawn on top
    for key_, dr in sorted(items, key=lambda q: q[0]):
        if key_ < 1e6: dr()
    for name, place, t0 in M.PINS: M.pin(fr, d, cam, name, place, t - t0)
    for key_, dr in sorted(items, key=lambda q: q[0]):
        if key_ >= 1e6: dr()
    return fr

STICKERS = [
    (0.35, 4.3, "200 YEARS", "y"), (2.65, 4.3, "OF FEAR", "r"),
    (7.6, 8.5, "“TOMATL”", "y"), (8.95, 12.8, "1500s", "y"),
    (16.05, 19.8, "NIGHTSHADE FAMILY", "y"), (18.25, 19.8, "DEADLY!", "r"),
    (20.05, 24.8, "1597", "y"), (23.0, 24.8, "“rank & stinking”", "note"),
    (27.0, 27.95, "DECORATION", "g"), (28.0, 28.6, "NOT DINNER", "r"),
    (31.35, 33.7, "POMODORO", "y"), (32.5, 33.7, "= GOLDEN APPLE", "note"),
    (34.0, 36.3, "1692", "y"), (37.2, 39.0, "FIRST SAUCE RECIPES", "y"),
    (40.5, 41.1, "PIZZA!", "r"), (41.75, 45.5, "1876", "y"), (44.3, 45.5, "KETCHUP", "r"),
    (47.7, 51.4, "180 MILLION TONS", "y"), (50.1, 51.4, "EVERY YEAR", "g"),
    (55.9, 57.6, "FOLLOW FOR MORE", "y"),
]

def frame(t):
    open_full = None; hide = set()
    for c in CARDS:
        st = card_state(c, t)
        if st is None: continue
        if st[1] >= 0.999: open_full = c
        who = {ENG: "collector", MEX: "grower", ITA: "cook"}.get(c["place"])
        if who: hide.add(who)
    fr = content(open_full, t) if open_full else map_layer(t, hide)
    if fr.mode != "RGBA": fr = fr.convert("RGBA")
    M.CUR["fr"] = fr
    if 51.55 <= t < 53.9:
        k = eback((t - 51.55) / 0.4) * (1 - ease((t - 53.6) / 0.3)); m = ease((t - 52.85) / 0.35); sz = int(520 * k)
        if sz > 4:
            pd = 120; glow = Image.new("RGBA", (sz + 2 * pd, sz + 2 * pd), (255, 246, 220, 0)); ImageDraw.Draw(glow).ellipse((pd, pd, glow.width - pd, glow.height - pd), fill=(255, 246, 220, int(200 * k)))
            M.paste(fr, glow.filter(ImageFilter.GaussianBlur(40)), W / 2 - glow.width / 2, 900 - glow.height / 2)
            for nm, a_ in (("item_belladonna", 1 - m), ("item_yellow_tomato", m)):
                if a_ <= 0.01: continue
                img = M.spr(nm); im = img.resize((sz, int(sz * img.height / img.width)), Image.BICUBIC)
                M.paste(fr, M.fade(im, a_), W / 2 - sz / 2, 900 - im.height / 2)
            if t < 52.85: M.sticker(fr, "POISON APPLE", "r", t - 51.7, 0)
            else: M.sticker(fr, "GOLDEN APPLE", "y", t - 52.85, 0)
    slot = 0
    for t0, t1, text, style in STICKERS:
        if t0 <= t < t1: M.sticker(fr, text, style, t - t0, slot); slot += 1
    M.caption(fr, t)
    return fr.convert("RGB")

TOTAL = 57.6
def audio():
    SRA = 44100; n = int(TOTAL * SRA); sfx = np.zeros(n, np.float32); r = np.random.default_rng(3)
    def add(sig, at):
        st = int(at * SRA); e = min(n, st + len(sig))
        if 0 <= st < n: sfx[st:e] += sig[:e - st]
    def whoosh(dur, g=0.11):
        m = int(dur * SRA); return (np.convolve(r.standard_normal(m), np.ones(14) / 14, "same") * np.sin(np.linspace(0, np.pi, m)) ** 2 * g).astype(np.float32)
    tq = np.arange(int(0.3 * SRA)) / SRA; th = (0.45 * np.sin(2 * np.pi * (95 - 60 * tq) * tq) * np.exp(-tq * 14)).astype(np.float32)
    tp = np.arange(int(0.12 * SRA)) / SRA; pop = (0.22 * np.sin(2 * np.pi * (500 + 900 * tp) * tp) * np.exp(-tp * 30)).astype(np.float32)
    for at, dur in ((4.4, 1.3), (8.7, 0.8), (12.5, 1.6), (28.5, 1.2), (41.6, 1.6), (45.9, 1.7), (53.6, 1.4)): add(whoosh(dur), at)
    for c in CARDS:
        if c["expand"] > 0: add(whoosh(0.5, 0.08), c["expand"])
        if c["shrink"] < 90: add(whoosh(0.45, 0.07), c["shrink"])
        if c["rise"] > 0: add(pop * 0.8, c["rise"])
        for k, st in c["subs"][1:]: add(whoosh(0.45, 0.07), st - SLIDE)
    for t0, *_ in STICKERS: add(th, t0)
    for S in SUBS.values():
        for p in S["props"]:
            if p[4] > 0: add(pop, p[4])
    for (_, _, t0) in M.world_tomatoes(): add(pop * 0.25, t0)
    add(pop, 51.55); add(th, 52.85)
    sp = os.path.join(M.OUT, "sfx3.wav"); sf.write(sp, sfx, SRA); mp = os.path.join(M.OUT, "music3.wav"); M.R.make_music(TOTAL, mp)
    return sp, mp

def main():
    only = os.environ.get("ONLY")
    if only:
        for x in only.split(","):
            frame(float(x)).resize((540, 960), Image.LANCZOS).save(os.path.join(M.OUT, f"v_{float(x):05.2f}.jpg"), quality=88)
        return
    sp, mp = audio()
    mp4 = os.path.join(M.OUT, "domates_harita_sahne.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", os.path.join(M.TOM, "voice.mp3"), "-i", mp, "-i", sp, "-filter_complex",
        "[1:a]aresample=48000,highpass=f=50,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150[v];[2:a]aresample=48000,volume=0.14[m];[3:a]aresample=48000,volume=0.7[x];[v][m][x]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-t", str(TOTAL), mp4], stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(int(TOTAL * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
        if fi % 150 == 0: print(fi, round(time.time() - t0), flush=True)
    proc.stdin.close(); proc.wait(); print(mp4)

if __name__ == "__main__":
    main()

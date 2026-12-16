"""Kids' style for Little Map Stories (from N14 Greenland on): a toy-like map in candy colours, thick round coastlines,
bouncy characters, bubble wipes between scenes, sparkles, big rounded captions with a colourful current word,
ukulele + xylophone music and cartoon sound effects.

    import lms.core as C, lms.cocuk as KID
    C.setup_map(...); KID.enable()
    KID.put(...), KID.sparkles(...), KID.wipe(...), KID.sticker(...), KID.shape(...)
    audio: s = KID.Sfx(total) (adds slide / spin / twinkle), KID.music(total, path)

Nothing here is scary or harsh: no red X, no stamps; question marks, stars and smiling objects instead.
"""
import math, functools
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C
from lms import vecmap as V
from lms.core import W, H, ease, eout, eback, cl

PLUM = (70, 46, 84)                     # the kids' ink: soft plum, never black
CANDY = {"yellow": (255, 206, 72), "mint": (110, 214, 160), "coral": (255, 128, 112), "lilac": (178, 146, 236),
         "sky": (96, 190, 250), "pink": (255, 140, 190), "orange": (255, 162, 64), "white": (255, 252, 246)}
LAND = [(252, 236, 196)]               # picture-book land: one warm cream (greener toward the north); the story's shapes carry the colour
COAST = (78, 128, 150)                 # coastlines exactly as in the channel's earlier videos
ON = {"on": False}
LAST = {}                               # geometry of the last put() / icon() (for hands, windows)

def enable():
    """switch the engine to the kids' look (call after C.setup_map)"""
    ON["on"] = True
    V.PAL[:] = LAND; V.GREEN = np.array((196, 234, 168), np.float32)
    V.DEEP = np.array([52, 156, 226], np.float32); V.SHAL = np.array([104, 200, 240], np.float32); V.FOAM = np.array([214, 244, 255], np.float32)
    V.INKC = np.array(COAST, np.float32); V.INKW = (4, 2); V.TEX_LAND, V.TEX_SEA = 0.07, 0.10; V.MIN_PX = 60.0
    V.BORDER = 0.35; V.BORC = np.array([255, 255, 255], np.float32)
    V.GRAT = 0.20; V.GRATC = np.array([235, 250, 255], np.float32)
    C.grade = grade; C.atmos = atmos; C.caption = caption; C.INK = PLUM

def grade(im):
    """bright and clean: more colour, a lift in the shadows, no warm/cool push"""
    a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    g = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = g + (a - g) * 1.22; a = a * 0.94 + 0.06
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA")

@functools.lru_cache(None)
def _vig():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx / W - 0.5), (yy / H - 0.47) * 0.75)
    v = np.clip((d - 0.38) / 0.6, 0, 1); v = v * v * (3 - 2 * v)
    return 1 - 0.10 * v[..., None]
@functools.lru_cache(None)
def _paper():
    """a still picture-book paper: soft blotches and fine fibres, about 3 % either way"""
    rng = np.random.default_rng(11)
    lo = np.asarray(Image.fromarray((rng.random((24, 14)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - 0.5
    fi = np.asarray(Image.fromarray((rng.random((H // 2, W // 2)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
                    .filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 - 0.5
    return (1 + 0.035 * lo + 0.045 * fi)[..., None]
def atmos(fr, t):
    """a very soft vignette and a still paper texture: no cloud shadows, no film grain"""
    a = np.asarray(fr.convert("RGB"), np.float32) * _vig() * _paper()
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

HL = [CANDY["yellow"], CANDY["mint"], CANDY["pink"], CANDY["sky"]]
CAP_HIDE = []                           # (t0, t1) windows without captions (e.g. under a bubble wipe)
CAP_FX = {}                             # word -> "shrink": the spoken word gets smaller instead of bigger
def caption(fr, t):
    """big rounded captions, 3-word chunks; the spoken word pops a little bigger in a candy colour"""
    if any(a <= t < b for a, b in CAP_HIDE): return
    chunks, cur = [], []
    for w in C.WORDS:
        cur.append(w)
        if len(cur) >= 3 or w[2][-1] in ".,?!" or len(" ".join(x[2] for x in cur)) >= 13: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    k = 0
    for i, c in enumerate(chunks):
        end = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.6
        end = min(end, c[-1][1] + 0.7)
        if c[0][0] - 0.05 <= t < end:
            d = ImageDraw.Draw(fr); fs = 80; f = C.nunito(fs); txt = [w[2] for w in c]
            while d.textlength(" ".join(txt), font=f) + fs * 0.4 * (len(txt) - 1) > 740 and fs > 50: fs -= 4; f = C.nunito(fs)
            gap = fs * 0.4; tot = d.textlength(" ".join(txt), font=f) + gap * (len(txt) - 1); x = W / 2 - tot / 2
            C.reg("caption", (x, C.CAP_Y - fs * 0.6, x + tot, C.CAP_Y + fs * 0.6), " ".join(txt))
            for j, (a, b, w) in enumerate(c):
                ww = d.textlength(w, font=f)
                if a - 0.03 <= t < b + 0.05:
                    p = eback((t - a + 0.03) / 0.18)
                    if CAP_FX.get(w) == "shrink": p = -1.6 * ease((t - a) / (b - a)) + 0.4 * p
                    fb = C.nunito(max(10, int(fs * (1 + 0.14 * p))))
                    col = HL[(k + j) % len(HL)]
                    d.text((x + ww / 2, C.CAP_Y - 4 * p), w, font=fb, fill=col + (255,), anchor="mm", stroke_width=12, stroke_fill=PLUM + (255,))
                else:
                    d.text((x + ww / 2, C.CAP_Y), w, font=f, fill=CANDY["white"] + (255,), anchor="mm", stroke_width=11, stroke_fill=PLUM + (255,))
                x += d.textlength(w + " ", font=f) + gap
            return
        k += len(c)

# ------------------------------------------------------------------ characters: drop in, land with a squash, breathe, pop out with sparkles
def put(fr, name, anc, dx, dy, h, t0, t1=1e9, flip=False, shadow=True, hop=0.0, enter="drop", leave="pop", lean=0.0, rock=0.0):
    """like C.put, kids' motion. Returns the head-top point or None.
    enter: "drop" (falls in from above and lands with a squash) or "swap" (a pose change: appears in place with a little bounce).
    leave: "pop" (a quick bounce up and away in a burst of stars) or "swap" (gone at t1, for the next pose of the same character).
    hop > 0: small hops in place (px). lean: a steady tilt about the feet (degrees, + leans left), e.g. pulling a rope;
    rock: a slow side-to-side rock (degrees), e.g. a wave."""
    t, cam = C.NOW["t"], C.NOW["cam"]
    tail = 0.24 if leave == "pop" else 0.0
    if not ((t0 if enter == "swap" else t0 - 0.02) <= t < t1 + tail): return None
    x, y = C.scr(cam, *anc) if isinstance(anc, tuple) else tuple(anc); x += dx; y += dy
    u = max(0.0, t - t0); k = 1.0
    if t >= t1:                                                                   # pop away
        o = (t - t1) / tail; k = (1 + 0.15 * math.sin(cl(o / 0.4) * math.pi / 2)) * (1 - ease((o - 0.35) / 0.65))
        sparkles(fr, x, y - h * 0.5, t - t1, n=8, r=h * 0.6, seed=len(name))
        if k < 0.05: return None
    if enter == "drop":
        drop = (1 - eout(u / 0.32)) * 140 if u < 0.32 else 0.0
        land = (u - 0.32) / 0.32
        sq = 0.20 * math.sin(cl(land) * math.pi) * (1 - cl(land)) if 0 <= land < 1 else 0.0
    else:
        drop = 0.0; sq = -0.10 * math.sin(cl(u / 0.28) * math.pi) * (1 - cl(u / 0.28))   # a little stretch-and-settle
    br = 0.022 * math.sin(u * 2 * math.pi / 1.6 + len(name))                     # breathing
    ang = 3.0 * math.sin(u * 2.1 + len(name)) + lean * eout(u / 0.3) + rock * math.sin(u * 7.0)
    hopy = abs(math.sin(u * 5.0)) * hop if hop else 0.0
    img = C.spr(name)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    hh = h * k * (1 - sq + br); ww = h * k * img.width / img.height * (1 + sq * 1.3 - br * 0.6)
    if hh < 4: return None
    im = img.resize((max(2, int(ww)), max(2, int(hh))), Image.BICUBIC)
    pad = Image.new("RGBA", (im.width, im.height * 2), (0, 0, 0, 0)); pad.paste(im, (0, 0))
    im = pad.rotate(ang, resample=Image.BICUBIC, expand=True, center=(im.width / 2, im.height))
    yy = y - drop - hopy
    C.reg("sprite", (x - ww * 0.45, yy - hh, x + ww * 0.45, yy), name)
    if shadow:
        sw = int(ww * 0.7 * (1 - 0.4 * (drop + hopy) / 140)) // 2 * 2
        if sw > 4: sh = C._shadow(sw, 0.18, 70); C.paste(fr, sh, x - sh.width / 2, y - sh.height / 2)
    C.paste(fr, im, x - im.width / 2, yy - im.height / 2)
    LAST.update(x=x, y=yy, w=ww, h=hh, ang=ang, flip=flip)
    return x, yy - hh

def at(fx, fy):
    """screen point of the sprite fraction (fx, fy) of the last put() (0..1 from its top-left), following its tilt"""
    L = LAST; px = (fx - 0.5) * L["w"]; py = (fy - 1.0) * L["h"]
    a = math.radians(L["ang"]); return L["x"] + px * math.cos(a) + py * math.sin(a), L["y"] - px * math.sin(a) + py * math.cos(a)

def icon(fr, name, x, y, h, t0, t1=1e9, wob=0.0, spin=0.0, bob=6.0, flip=False, rock=0.0):
    """an object that pops in (scale bounce), bobs gently, optionally shakes (wob, degrees) or spins (deg/s)"""
    t = C.NOW["t"]
    if not (t0 - 0.05 <= t < t1 + 0.35): return None
    u = t - t0; k = eback(u / 0.4) * (1 - ease((t - t1) / 0.3))
    if t > t1 and t < t1 + 0.35: sparkles(fr, x, y, t - t1, n=6, r=h * 0.6, seed=len(name) + 3)
    if k < 0.04: return None
    img = C.spr(name)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    hh = h * k; ww = hh * img.width / img.height
    im = img.resize((max(2, int(ww)), max(2, int(hh))), Image.BICUBIC)
    ang = wob * math.sin(u * 38) + spin * u + 2.5 * math.sin(u * 2.3) + rock * math.sin(u * 2.6)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    yy = y + bob * math.sin(u * 3.1)
    C.paste(fr, im, x - im.width / 2, yy - im.height / 2); C.reg("icon", (x - ww / 2, yy - hh / 2, x + ww / 2, yy + hh / 2), name)
    LAST.update(x=x, y=yy, w=ww, h=hh, k=k, ang=ang)
    return x, yy - hh / 2

# ------------------------------------------------------------------ sparkles, stars, bubble wipe
def star(d, x, y, r, col, rot=0.0, w=5):
    P = [(x + (r if i % 2 == 0 else r * 0.45) * math.cos(rot + math.pi * i / 5 - math.pi / 2),
          y + (r if i % 2 == 0 else r * 0.45) * math.sin(rot + math.pi * i / 5 - math.pi / 2)) for i in range(10)]
    d.polygon(P, fill=col + (255,), outline=PLUM + (255,), width=w)
def sparkles(fr, x, y, ds, n=8, r=120, dur=0.7, seed=0):
    """a burst of little candy stars flying out and fading"""
    if not (0 <= ds < dur): return
    d = ImageDraw.Draw(fr); rng = np.random.default_rng(seed); cols = list(CANDY.values())[:6]
    p = eout(ds / dur)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3); rr = r * (0.5 + 0.6 * p) * rng.uniform(0.8, 1.2)
        s = (14 + 10 * rng.random()) * (1 - ease((ds / dur - 0.55) / 0.45)) * eback(ds / 0.2)
        if s > 1.5: star(d, x + rr * math.cos(a), y + rr * math.sin(a) * 0.9, s, cols[i % len(cols)], rot=ds * 4 + i, w=3)
def twinkles(fr, t, box, n=6, seed=1):
    """little stars that twinkle in place inside box (x0, y0, x1, y1)"""
    d = ImageDraw.Draw(fr); rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(box[0], box[2]); y = rng.uniform(box[1], box[3]); ph = rng.uniform(0, 6.28)
        s = 12 * max(0.0, math.sin(t * 3.2 + ph)) ** 2
        if s > 1.5: star(d, x, y, s, CANDY["white"], rot=ph, w=3)
def wipe(fr, u):
    """bubble wipe between scenes: big, slightly see-through candy bubbles float up from below in two waves and fill the
    screen (u 0..0.5), then drift on up and pop away (0.5..1). Change the camera at u = 0.5. Draw it last (over the captions)."""
    if not (0 < u < 1): return
    cols = [CANDY[c] for c in ("sky", "mint", "yellow", "pink", "lilac")]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(5)
    B = []
    for gy in range(-1, 8):
        for gx in range(-1, 4):
            B.append((gx * 330 + (165 if gy % 2 else 0) + rng.uniform(-60, 60), gy * 280 + rng.uniform(-50, 50),
                      rng.uniform(220, 300), int(rng.integers(0, 2)), rng.uniform(0, 0.08), cols[int(rng.integers(0, 5))]))
    B.sort(key=lambda b: b[3])
    for cx, cy, R, wave, jit, col in B:
        low = 1 - cl(cy / H)                                                       # 0 at the bottom, 1 at the top
        v = (u - wave * 0.10 - low * 0.16 - jit * 0.5) / 0.22 if u < 0.5 else (1 - u - (1 - wave) * 0.10 - (1 - low) * 0.16 - jit * 0.5) / 0.22
        rr = R * eback(cl(v))
        if rr < 3: continue
        yy = cy + (1 - cl(v)) * (420 if u < 0.5 else -420) - 160 * (u - 0.5)       # floats up from below, drifts on up
        d.ellipse((cx - rr, yy - rr, cx + rr, yy + rr), fill=col + (232,), outline=PLUM + (255,), width=6)
        d.ellipse((cx - rr * 0.58, yy - rr * 0.64, cx - rr * 0.18, yy - rr * 0.34), fill=(255, 255, 255, 220))
        d.ellipse((cx - rr * 0.12, yy - rr * 0.70, cx + rr * 0.02, yy - rr * 0.56), fill=(255, 255, 255, 200))
    fr.alpha_composite(lay) if fr.mode == "RGBA" else fr.paste(lay, (0, 0), lay)

def clouds(fr, cam, t, pts, h=1.0):
    """picture-book clouds over the sea at (lon, lat) points, drifting slowly east with a soft shadow"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (lo, la, s) in enumerate(pts):
        x, y = C.scr(cam, lo, la); x += 30 * math.sin(t * 0.09 + i); y += 3 * math.sin(t * 0.8 + i); s *= h
        if not (-300 < x < W + 300 and -200 < y < H + 200): continue
        P = [(-0.55, 0.05, 0.42), (-0.15, -0.18, 0.55), (0.3, -0.05, 0.45), (0.6, 0.12, 0.32), (0.0, 0.15, 0.4)]
        for dx, dy, r in P: d.ellipse((x + (dx - r) * s + 14, y + (dy - r) * s + 26, x + (dx + r) * s + 14, y + (dy + r) * s + 26), fill=(40, 90, 150, 40))
        for dx, dy, r in P: d.ellipse((x + (dx - r) * s - 4, y + (dy - r) * s - 4, x + (dx + r) * s + 4, y + (dy + r) * s + 4), fill=(170, 205, 235, 255))
        for dx, dy, r in P: d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(255, 255, 255, 255))
        d.ellipse((x - 0.5 * s, y - 0.55 * s, x - 0.05 * s, y - 0.3 * s), fill=(255, 255, 255, 255))
    fr.alpha_composite(lay)

def sun(fr, x, y, r, t, ds=1.0):
    """a little smiling sun (pops in over 0.3 s), its rays turning slowly"""
    k = eback(ds / 0.3)
    if k < 0.05: return
    r *= k; d = ImageDraw.Draw(fr)
    for i in range(10):
        a = t * 0.8 + i * math.pi / 5
        d.line([(x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a)), (x + r * 1.55 * math.cos(a), y + r * 1.55 * math.sin(a))],
               fill=CANDY["orange"] + (255,), width=max(2, int(r * 0.2)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=CANDY["yellow"] + (255,), outline=PLUM + (255,), width=max(2, int(r * 0.12)))
    e = r * 0.3
    blink = (t % 2.6) < 0.14
    for sx in (-1, 1):
        if blink: d.line([(x + sx * e - r * 0.1, y - r * 0.15), (x + sx * e + r * 0.1, y - r * 0.15)], fill=PLUM + (255,), width=max(2, int(r * 0.08)))
        else: d.ellipse((x + sx * e - r * 0.09, y - r * 0.28, x + sx * e + r * 0.09, y - r * 0.02), fill=PLUM + (255,))
    d.arc((x - r * 0.42, y - r * 0.3, x + r * 0.42, y + r * 0.5), 20, 160, fill=PLUM + (255,), width=max(2, int(r * 0.1)))
    for sx in (-1, 1): d.ellipse((x + sx * r * 0.6 - r * 0.14, y + r * 0.08, x + sx * r * 0.6 + r * 0.14, y + r * 0.26), fill=(255, 150, 140, 255))

# ------------------------------------------------------------------ text: stickers, big numbers, bubbles
def sticker(fr, text, col, ds, slot=1, y=None):
    """a fat candy pill at the top with a star on its corner; col = CANDY key"""
    if ds < 0: return
    a = eback(ds / 0.35); wig = 2.5 * math.sin(ds * 3.0)
    f = C.nunito(80); dd = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = dd.textlength(text, font=f)
    while tw > W * 0.78: f = C.nunito(f.size - 4); tw = dd.textlength(text, font=f)
    hh = f.size * 1.3; im = Image.new("RGBA", (int(tw + 120), int(hh + 80)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = CANDY[col]
    d.rounded_rectangle((16, 22, im.width - 16, im.height - 10), int(hh / 2), fill=PLUM + (255,))
    d.rounded_rectangle((16, 12, im.width - 16, im.height - 20), int(hh / 2), fill=c + (255,), outline=PLUM + (255,), width=8)
    d.rounded_rectangle((44, 24, im.width - 44, 24 + hh * 0.22), int(hh * 0.11), fill=(255, 255, 255, 90))
    dark = sum(c) > 560
    d.text((im.width / 2, im.height / 2 - 4), text, font=f, fill=(PLUM if dark else CANDY["white"]) + (255,), anchor="mm",
           stroke_width=0 if dark else 6, stroke_fill=PLUM + (255,))
    star(d, im.width - 40, 34, 22, CANDY["yellow"] if col != "yellow" else CANDY["white"], rot=ds * 2, w=4)
    sc = max(0.05, a); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC).rotate(wig, expand=True, resample=Image.BICUBIC)
    yy = y if y is not None else 250 + slot * 150
    C.paste(fr, im, W / 2 - im.width / 2, yy - im.height / 2)
    C.reg("sticker", (W / 2 - im.width / 2, yy - im.height / 2, W / 2 + im.width / 2, yy + im.height / 2), text)
def bigtext(fr, text, ds, dur, y=330, size=190, col="yellow", x=W / 2):
    if ds < 0 or ds > dur: return
    k = eback(ds / 0.35) * (1 - ease((ds - dur + 0.3) / 0.3))
    if k < 0.03: return
    d = ImageDraw.Draw(fr); f = C.nunito(int(size * k)); yy = y + 8 * math.sin(ds * 4)
    d.text((x + 6, yy + 10), text, font=f, fill=PLUM, anchor="mm", stroke_width=14, stroke_fill=PLUM)
    d.text((x, yy), text, font=f, fill=CANDY[col], anchor="mm", stroke_width=14, stroke_fill=PLUM)
    C.reg("bigtext", d.textbbox((x, yy), text, font=f, anchor="mm", stroke_width=14), text)
def bubble(fr, x, y, text, ds, size=48, out=1e9):
    """speech bubble above (x, y) = a head top (shrinks away after `out` seconds)"""
    k = eback(ds / 0.3) * (1 - ease((ds - out) / 0.2))
    if k < 0.05: return
    f = C.nunito(int(size * k)); d = ImageDraw.Draw(fr); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 70), W - tw / 2 - 70)
    bw, bh = tw / 2 + 34, size * 0.95 * k; y = max(180, y - bh - 46 * k)
    d.polygon([(x - 20, y + bh - 4), (x + 14, y + bh - 4), (x - 10, y + bh + 40 * k)], fill=CANDY["white"] + (255,), outline=PLUM + (255,), width=6)
    d.rounded_rectangle((x - bw, y - bh, x + bw, y + bh), int(bh), fill=CANDY["white"] + (255,), outline=PLUM + (255,), width=6)
    d.rectangle((x - 18, y + bh - 8, x + 12, y + bh + 2), fill=CANDY["white"] + (255,))
    C.reg("bubble", (x - bw, y - bh, x + bw, y + bh + 40 * k), text)
    d.text((x, y + 2), text, font=f, fill=PLUM, anchor="mm")
def tag(fr, x, y, text, col, ds, size=50, out=1e9):
    """place name on a candy pill (drawn at full size, then scaled while it pops in; shrinks away after `out` seconds)"""
    k = eback(ds / 0.3) * (1 - ease((ds - out) / 0.25))
    if k < 0.05: return None
    f = C.nunito(size); dd = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = dd.textlength(text, font=f); c = CANDY[col]; hh = size * 0.78
    im = Image.new("RGBA", (int(tw + 52 + 12), int(hh * 2 + 18)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 9, im.width - 3, im.height - 3), int(hh), fill=PLUM + (255,))
    d.rounded_rectangle((3, 3, im.width - 3, im.height - 9), int(hh), fill=c + (255,), outline=PLUM + (255,), width=6)
    dark = sum(c) > 560
    d.text((im.width / 2, (im.height - 6) / 2 + 2), text, font=f, fill=(PLUM if dark else CANDY["white"]) + (255,), anchor="mm",
           stroke_width=0 if dark else 5, stroke_fill=PLUM + (255,))
    im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.BICUBIC)
    x = min(max(x, im.width / 2 + 24), W - im.width / 2 - 24); y = min(y, C.CAP_Y - 110)
    C.paste(fr, im, x - im.width / 2, y - im.height / 2)
    C.reg("tag", (x - im.width / 2, y - im.height / 2, x + im.width / 2, y + im.height / 2), text)
    return x - im.width / 2, y, x + im.width / 2

def arrow(fr, a, b, col, prog=1.0, w=18, head=44):
    """chunky candy arrow from screen point a to b"""
    if prog <= 0: return
    x0, y0 = a; x1, y1 = x0 + (b[0] - x0) * prog, y0 + (b[1] - y0) * prog
    ang = math.atan2(y1 - y0, x1 - x0); d = ImageDraw.Draw(fr)
    bx, by = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    hp = [(x1, y1), (bx + head * 0.62 * math.cos(ang + math.pi / 2), by + head * 0.62 * math.sin(ang + math.pi / 2)),
          (bx - head * 0.62 * math.cos(ang + math.pi / 2), by - head * 0.62 * math.sin(ang + math.pi / 2))]
    gx, gy = sum(p[0] for p in hp) / 3, sum(p[1] for p in hp) / 3     # PIL draws a polygon's outline inside it: grow the dark head instead
    ho = [(gx + (px - gx) * 1.4 + 3 * math.cos(ang), gy + (py - gy) * 1.4 + 3 * math.sin(ang)) for px, py in hp]
    d.line([(x0, y0), (bx, by)], fill=PLUM + (255,), width=w + 12); d.polygon(ho, fill=PLUM + (255,))
    d.line([(x0, y0), (bx, by)], fill=col + (255,), width=w); d.polygon(hp, fill=col + (255,))
    C.reg("arrow", (min(x0, x1) - 10, min(y0, y1) - 10, max(x0, x1) + 10, max(y0, y1) + 10), "arrow")
def waves(fr, cam, t, pts, s=26):
    """little white wave scribbles on the sea (lon, lat points), bobbing gently"""
    d = ImageDraw.Draw(fr)
    for i, (lo, la) in enumerate(pts):
        x, y = C.scr(cam, lo, la); y += 4 * math.sin(t * 2.2 + i)
        if -50 < x < W + 50 and -50 < y < H + 50:
            for j in range(2):
                bb = (x - s + j * s, y - s * 0.45, x + j * s, y + s * 0.45)
                d.arc(bb, 200, 340, fill=(240, 250, 255, 220), width=6)

# ------------------------------------------------------------------ shapes on the map, with jelly wobble
def rings_of(G):
    gs = G.geoms if hasattr(G, "geoms") else [G]
    return [np.array(g.exterior.coords) for g in gs if g.geom_type == "Polygon"]
def shape(fr, cam, G, col, a=1.0, wob=0.0, wt=0.0, outline=6, pivot=None, scale=1.0, glow=0.0, line=None, pts=None):
    """fill a lon/lat geometry in a candy colour with a thick plum outline. wob > 0: jelly wobble (screen space) at time wt.
    scale squeezes the drawing about pivot (screen point) for a squash/bounce."""
    R = pts if pts is not None else [np.array([C.scr(cam, lo, la) for lo, la in P]) for P in rings_of(G)]
    if not R: return
    if pivot is None:
        allp = np.concatenate(R); pivot = allp.mean(0)
    sx = scale * (1 + wob * math.sin(wt * 18)); sy = scale * (1 - wob * math.sin(wt * 18))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    Q = [[(pivot[0] + (x - pivot[0]) * sx, pivot[1] + (y - pivot[1]) * sy) for x, y in P] for P in R]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
        for q in Q:
            if len(q) > 2: dg.line(q + [q[0]], fill=CANDY["white"] + (int(255 * glow),), width=34, joint="curve")
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    for q in Q:
        if len(q) > 2: d.polygon(q, fill=col + (int(255 * a),))
    for q in Q:
        if len(q) > 2 and outline: d.line(q + [q[0]], fill=(line or COAST) + (int(255 * min(1, a * 1.2)),), width=outline, joint="curve")
    fr.alpha_composite(lay)
    allq = np.concatenate([np.array(q) for q in Q]); return allq.min(0), allq.max(0)

def move_on_globe(G, dlat, dlon=0.0):
    """the true-size trick: carry a shape across the globe (a rotation on the sphere, not a shift on the map), so on a
    Mercator map it grows or shrinks to how big it really looks at its new latitude. Moves the shape's centre point
    by dlat degrees along its meridian, then dlon degrees east."""
    from shapely.geometry import Polygon, MultiPolygon
    c = G.centroid; lon0 = math.radians(c.x)
    th = math.radians(dlat)
    ax = np.array([-math.sin(lon0), math.cos(lon0), 0.0])            # axis: east-pointing at the centre's meridian
    K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    Rm = np.eye(3) + math.sin(th) * K_ + (1 - math.cos(th)) * K_ @ K_
    def tr(P):
        lo = np.radians(P[:, 0]); la = np.radians(P[:, 1])
        X = np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]) @ Rm.T
        la2 = np.degrees(np.arcsin(np.clip(X[:, 2], -1, 1))); lo2 = np.degrees(np.arctan2(X[:, 1], X[:, 0])) + dlon
        return np.column_stack([lo2, la2])
    out = [Polygon(tr(P)) for P in rings_of(G)]
    return MultiPolygon(out) if len(out) > 1 else out[0]

# ------------------------------------------------------------------ sound: cartoon effects + a ukulele / xylophone tune
class Sfx(C.Sfx):
    """C.Sfx plus: slide (slide whistle down), slideup, spin (tumble dryer), twinkle (bell sparkle), pop2 (bubble pop)"""
    def sig(s, kind, d=None):
        SR = s.SR
        if kind in ("slide", "slideup"):
            m = int((d or 1.0) * SR); tt = np.arange(m) / SR; u = tt / tt[-1]
            f = (1300 - 900 * u) if kind == "slide" else (450 + 900 * u); f = f * (1 + 0.015 * np.sin(2 * np.pi * 6 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR; env = np.minimum(1, tt / 0.05) * np.minimum(1, (tt[-1] - tt) / 0.12)
            return (0.13 * (np.sin(ph) + 0.15 * np.sin(2 * ph)) * env).astype(np.float32)
        if kind == "spin":
            m = int((d or 1.6) * SR); tt = np.arange(m) / SR
            x = s.lp(s.r.standard_normal(m), 30) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * tt)) + 0.12 * np.sin(2 * np.pi * 70 * tt)
            for k in np.arange(0, tt[-1], 0.32):
                i = int(k * SR); L = min(int(0.08 * SR), m - i); x[i:i + L] += 0.25 * np.sin(2 * np.pi * 110 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 40)
            return (x * np.minimum(1, np.minimum(tt / 0.1, (tt[-1] - tt) / 0.2))).astype(np.float32)
        if kind == "twinkle":
            out = np.zeros(int(0.9 * SR), np.float32)
            for i, f in enumerate((1568, 2093, 2637, 3136)):
                st = int(i * 0.07 * SR); tt = np.arange(len(out) - st) / SR
                out[st:] += 0.06 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9)
            return out
        if kind == "wobble":                       # a soft, silly cartoon wiggle (the dryer)
            m = int((d or 1.4) * SR); tt = np.arange(m) / SR
            f = 330 + 60 * np.sin(2 * np.pi * 7 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
            env = np.minimum(1, tt / 0.08) * np.minimum(1, (tt[-1] - tt) / 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 2.5 * tt))
            return (0.07 * (np.sin(ph) + 0.3 * np.sin(2 * ph)) * env).astype(np.float32)
        if kind == "bubbles":                      # gentle bubble pops rising in pitch (the bubble wipe)
            m = int((d or 0.9) * SR); out = np.zeros(m, np.float32)
            for i, k in enumerate(np.linspace(0, (d or 0.9) - 0.12, 7)):
                st = int(k * SR); tt = np.arange(min(int(0.1 * SR), m - st)) / SR; f0 = 500 + 90 * i
                out[st:st + len(tt)] += 0.07 * np.sin(2 * np.pi * (f0 + 1800 * tt) * tt) * np.exp(-tt * 50)
            return out
        if kind == "pop2":
            tt = s.T(0.09); return (0.22 * np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * np.exp(-tt * 45)).astype(np.float32)
        return super().sig(kind, d)

def _pluck(f, dur, SR, seed=0):
    """Karplus-Strong plucked string (a ukulele-ish note)"""
    n = int(dur * SR); N = max(2, int(SR / f)); rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, N).astype(np.float32); out = np.zeros(n, np.float32)
    for i in range(n):
        out[i] = buf[i % N]; buf[i % N] = 0.497 * (buf[i % N] + buf[(i + 1) % N])
    return out
@functools.lru_cache(None)
def _pluck_c(midi, dur, SR):
    return _pluck(440 * 2 ** ((midi - 69) / 12), dur, SR, midi)
def music(total, path):
    """happy, light kids' tune (generated, royalty-free): ukulele strums (I-V-vi-IV in C), xylophone melody, soft shaker"""
    SR = 44100; n = int(total * SR); out = np.zeros(n, np.float32); bpm = 112; beat = 60 / bpm
    prog = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]
    mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 74, 72, 74, 79, 76, 72]
    for b in range(int(total / beat) + 1):
        st = int(b * beat * SR); ch = prog[(b // 4) % 4]
        if st >= n: break
        if b % 4 in (0, 2, 3):                     # strum
            for j, m in enumerate(ch):
                o = st + int(j * 0.012 * SR); x = _pluck_c(m, 0.9, SR); L = min(len(x), n - o)
                if L > 0: out[o:o + L] += 0.06 * x[:L] * (0.8 if b % 4 else 1.0)
        if b % 2 == 0:                             # xylophone
            m = mel[(b // 2) % len(mel)]; f = 440 * 2 ** ((m - 69) / 12); L = min(int(0.5 * SR), n - st); tt = np.arange(L) / SR
            out[st:st + L] += 0.045 * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 3.98 * f * tt) * np.exp(-tt * 30)) * np.exp(-tt * 7)
        for h_ in (0, 0.5):                         # shaker
            o = st + int(h_ * beat * SR); L = min(int(0.04 * SR), n - o)
            if L > 0:
                x = np.random.default_rng(b * 2 + int(h_ * 2)).standard_normal(L); x = x - np.convolve(x, np.ones(4) / 4, "same")
                out[o:o + L] += 0.018 * x * np.exp(-np.arange(L) / SR * 90)
        if b % 4 == 0:                              # soft bass
            f = 440 * 2 ** ((ch[0] - 24 - 69) / 12); L = min(int(0.6 * SR), n - st); tt = np.arange(L) / SR
            out[st:st + L] += 0.08 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4)
    t = np.arange(n) / SR; fade_ = np.minimum(1, np.minimum(t / 1.5, (t[-1] - t) / 3))
    sf.write(path, (out * fade_).astype(np.float32), SR); return path

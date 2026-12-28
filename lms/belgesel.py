"""Documentary map engine (horizontal 1920x1080): real shaded relief, slow tilted camera, quiet typography.
Plates come from araclar/belgesel/ (karo.py downloads terrain, boya.py paints); coordinates are normalised web mercator."""
import os, math, functools, pickle
import numpy as np, cv2, shapely
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
GOLD, CREAM, INK, RUST = (204, 174, 124), (235, 230, 218), (38, 28, 24), (196, 84, 56)
cl = lambda x: max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - cl(x)) ** 3
def fade(t, a, b, i=.5, o=.5): return min(ease((t - a) / i), ease((b - t) / o)) if a <= t <= b else 0.0
def N(lon, lat): return ((lon + 180) / 360, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2)

# ------------------------------------------------------------------ looks: the default is the grave stone-and-navy one; DAY is the daylight look
DAY = [False]
RICH = [False]      # saturated plates (araclar/belgesel/zengin.py) and sprites, same dark type as the grave look
SUN = {CREAM: (50, 36, 28), GOLD: (142, 30, 22), (216, 194, 152): (128, 52, 36), (255, 206, 130): (214, 84, 34), (255, 214, 140): (214, 84, 34), (255, 244, 214): (140, 30, 20)}      # words become dark ink, the accent barn red, town lights red dots
def tone(c): return SUN.get(tuple(c), c) if DAY[0] else c
WASH = np.array((248, 241, 222), np.float32)
# ------------------------------------------------------------------ plates
class Plate:
    def __init__(s, d, name):
        z, X, Y = map(int, open(f"{d}/{name}.txt").read().split()); im = cv2.imread(f"{d}/{name}.png")[..., ::-1].astype(np.float32); g = im.mean(2, keepdims=True) if not DAY[0] else im; k = np.where(im[..., :1] > im[..., 2:], .62, 1.0).astype(np.float32); im = im.astype(np.uint8) if DAY[0] or RICH[0] else np.clip((g + (im - g) * k - 96) * 1.14 + 98, 0, 255).astype(np.uint8)      # stone-grey land, navy water
        s.name, s.k = name, 256 * 2 ** z; s.o = (X * 256, Y * 256); s.h, s.w = im.shape[:2]; s.pyr = [np.ascontiguousarray(im)]
        while min(s.pyr[-1].shape[:2]) > 500: s.pyr.append(cv2.pyrDown(s.pyr[-1]))
        m = np.zeros((128, 128), np.float32); m[8:-8, 8:-8] = 1; s.m = (cv2.GaussianBlur(m, (0, 0), 3.2) * 255).astype(np.uint8)
        s.edge = np.clip(np.minimum.outer(np.minimum(np.arange(128), 127 - np.arange(128)), np.full(128, 99)) / 14., 0, 1); s.m = (np.minimum(s.edge, s.edge.T) ** 1.0 * 255).astype(np.uint8)
PL = []
def match_sea(p, coarse, n=128):
    """Give plate p the sea depth-shade of the coarser plates under it, so its edge never shows in open water."""
    lo = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32); me = lo(p.pyr[-1]); base = np.full_like(me, -1)
    for q in coarse:
        l = min(len(q.pyr) - 1, max(0, int(math.log2(max(1, p.w / p.k * q.k / n))))); f = 2 ** l; r = q.k / p.k
        A = np.array([[p.w / n * r / f, 0, (p.o[0] * r - q.o[0]) / f], [0, p.h / n * r / f, (p.o[1] * r - q.o[1]) / f]])
        g = cv2.warpAffine(q.pyr[l].astype(np.float32), A, (n, n), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=(-1, -1, -1)); ok = g.min(2) >= 0; base[ok] = g[ok]
    sea = ((me[..., 2] > me[..., 0] + 6) & (base[..., 2] > base[..., 0] + 6) & (base[..., 0] >= 0)).astype(np.float32); B = lambda a: cv2.GaussianBlur(a, (0, 0), 5)
    d = np.clip(B((base - me) * sea[..., None]) / (B(sea)[..., None] + .04), -60, 60)
    for i, im in enumerate(p.pyr):
        h, w = im.shape[:2]
        for y in range(0, h, 1024):                       # in strips: the plates are large
            t = im[y:y + 1024].astype(np.float32); hh = len(t); A = np.array([[n / w, 0, 0], [0, n / h, y * n / h]]); e = cv2.warpAffine(d, A, (w, hh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
            im[y:y + 1024] = np.clip(t + e * np.clip((t[..., 2:] - t[..., :1] - 2) / 12, 0, 1), 0, 255).astype(np.uint8)
def load(d, names):
    PL[:] = [Plate(d, n) for n in names]
    for i, p in enumerate(PL): i and match_sea(p, PL[:i])

# ------------------------------------------------------------------ camera
class Cam:
    def __init__(s, lon, lat, span, tilt=22):
        s.lon, s.lat, s.span, s.tilt = lon, lat, span, tilt; cx, cy = N(lon, lat); s.s = W / (span / 360); a = math.radians(tilt); F = 2100.0
        A = np.array([[s.s, 0, -cx * s.s], [0, s.s, -cy * s.s], [0, 0, 1]]); T = np.array([[F, 0, 0], [0, F * math.cos(a), 0], [0, -math.sin(a), F]])
        s.M = np.array([[1, 0, W / 2], [0, 1, H / 2], [0, 0, 1.0]]) @ T @ A; s.I = np.linalg.inv(s.M)
        q = np.array([[0, 0, 1], [W, 0, 1], [W, H, 1], [0, H, 1.0]]).T; v = s.I @ q; s.view = (v[:2] / v[2]).T; s.box = (s.view[:, 0].min(), s.view[:, 1].min(), s.view[:, 0].max(), s.view[:, 1].max())
    def nn(s, P):
        P = np.asarray(P, float).reshape(-1, 2); v = P @ s.M[:, :2].T + s.M[:, 2]; return v[:, :2] / v[:, 2:]
    def xy(s, lon, lat): return tuple(s.nn([N(lon, lat)])[0])
def zoom_path(a, b, u, rho=1.25):
    """van Wijk & Nuij smooth zoom between two cameras (lon, lat, span, tilt)"""
    (x0, y0), (x1, y1) = N(*a[:2]), N(*b[:2]); w0, w1 = a[2] / 360, b[2] / 360; d = math.hypot(x1 - x0, y1 - y0); tl = a[3] + (b[3] - a[3]) * u
    if d < 1e-9: k = u; w = w0 * (w1 / w0) ** u
    else:
        r = rho; b0 = (w1 * w1 - w0 * w0 + r ** 4 * d * d) / (2 * w0 * r * r * d); b1 = (w1 * w1 - w0 * w0 - r ** 4 * d * d) / (2 * w1 * r * r * d)
        r0, r1 = -math.asinh(b0), -math.asinh(b1); S = (r1 - r0) / r; q = u * S
        w = w0 * math.cosh(r0) / math.cosh(r * q + r0); k = w0 / (r * r) * (math.cosh(r0) * math.tanh(r * q + r0) - math.sinh(r0)) / d
    x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return (x * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y)))), w * 360, tl)

def ground(c):
    use = []; full = False
    for p in reversed(PL):
        r = p.k / c.s; w = ease((3.4 - r) / 1.2)
        if w <= 0 and not (p is PL[0]): continue
        b = (p.o[0] / p.k, p.o[1] / p.k, (p.o[0] + p.w) / p.k, (p.o[1] + p.h) / p.k)
        if c.box[0] > b[2] or c.box[2] < b[0] or c.box[1] > b[3] or c.box[3] < b[1]: continue
        mx, my = (b[2] - b[0]) * .12, (b[3] - b[1]) * .12; inside = c.box[0] > b[0] + mx and c.box[2] < b[2] - mx and c.box[1] > b[1] + my and c.box[3] < b[3] - my
        use.append((p, 1.0 if p is PL[0] else w, inside))
        if inside and w >= 1: break
        if len(use) >= 4: use.append((PL[0], 1.0, False)) if use[-1][0] is not PL[0] else 0; break
    out = None
    for p, w, inside in reversed(use):
        r = p.k / c.s; l = min(len(p.pyr) - 1, max(0, int(math.floor(math.log2(max(r, 1)) + .35)))); f = 2 ** l; im = p.pyr[l]
        P = np.array([[f / p.k, 0, p.o[0] / p.k], [0, f / p.k, p.o[1] / p.k], [0, 0, 1.0]]); A = c.M @ P
        g = cv2.warpPerspective(im, A, (W, H), flags=cv2.INTER_CUBIC if r < .75 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if out is None: out = g; continue
        if inside: out = cv2.addWeighted(g, w, out, 1 - w, 0); continue
        Q = np.array([[p.w / 128 / p.k, 0, p.o[0] / p.k], [0, p.h / 128 / p.k, p.o[1] / p.k], [0, 0, 1.0]])
        m = cv2.warpPerspective(p.m, c.M @ Q, (W, H)).astype(np.float32)[..., None] * (w / 255); out = (out * (1 - m) + g * m).astype(np.uint8)
    return out

# ------------------------------------------------------------------ shapes
def geo(g):   # lon/lat shapely -> normalised, three detail levels
    f = shapely.transform(g, lambda c: np.stack([(c[:, 0] + 180) / 360, (1 - np.arctanh(np.sin(np.radians(c[:, 1]))) / np.pi) / 2], -1)); return [shapely.simplify(f, e) for e in (2e-7, 4e-6, 2.5e-5)]
@functools.lru_cache(1)
def _poly():
    d = {}; back = lambda c: np.stack([c[:, 0], np.degrees(2 * np.arctan(np.exp(np.radians(c[:, 1]))) - np.pi / 2)], -1)
    for n, g in pickle.load(open(os.path.join(ROOT, "data", "poly10.pkl"), "rb")): d.setdefault(n, []).append(g)
    return d, back
def country(n):
    d, back = _poly(); return shapely.transform(shapely.make_valid(shapely.union_all(d[n])), back)
def rings(c, G, line=False):
    g = G[0 if c.span < 9 else 1 if c.span < 50 else 2]; px, py = (c.box[2] - c.box[0]) * .1, (c.box[3] - c.box[1]) * .1
    g = shapely.clip_by_rect(g.boundary if line else g, c.box[0] - px, c.box[1] - py, c.box[2] + px, c.box[3] + py); out = []
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        if q.is_empty: continue
        for r in ([q.exterior, *q.interiors] if q.geom_type == "Polygon" else [q] if "Line" in q.geom_type else []): out.append(np.round(c.nn(np.array(r.coords)) * 16).astype(np.int32))
    return out

class Frame:
    def __init__(s, c, dim=0.0, sat=1.0):
        s.c = c; s.a = ground(c)
        if sat < 1 or dim: s.grade(sat, dim)
    def grade(s, sat=1.0, dim=0.0, tint=(1, 1, 1)):
        if DAY[0]:                      # by day a quiet scene is washed with pale light instead of darkened
            a = s.a.astype(np.float32); g = a.mean(2, keepdims=True); a = g + (a - g) * sat; s.a = np.clip(a * (1 - dim) + WASH * dim, 0, 255).astype(np.uint8); return
        g = cv2.cvtColor(s.a, cv2.COLOR_RGB2GRAY); k = 1 - dim; o = cv2.addWeighted(s.a, sat * k, cv2.merge([g, g, g]), (1 - sat) * k, 0)
        s.a = cv2.multiply(o, (*tint, 1)) if tint != (1, 1, 1) else o
    def roi(s, x0, y0, x1, y1): return max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    def fill(s, G, col, a, edge=.9, ew=2, soft=0):
        if a <= .004: return
        R = rings(s.c, G)
        if not R: return
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, R, 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), soft) if soft else m; A = np.concatenate(R) / 16; x0, y0, x1, y1 = s.roi(A[:, 0].min() - 4, A[:, 1].min() - 4, A[:, 0].max() + 5, A[:, 1].max() + 5)
        if x1 <= x0 or y1 <= y0: return
        b = s.a[y0:y1, x0:x1].astype(np.float32); y = b.mean(2, keepdims=True) / 128; k = (m[y0:y1, x0:x1, None] * (a / 255)).astype(np.float32)
        s.a[y0:y1, x0:x1] = np.clip(b * (1 - k) + np.minimum(y * np.array(col, np.float32), 255) * k, 0, 255).astype(np.uint8)
        if edge: s.outline(G, tuple(min(255, int(v * 1.25 + 20)) for v in col), a * edge, ew)
    def outline(s, G, col, a, w=2):
        if a <= .01: return
        R = rings(s.c, G, True); m = np.zeros((H, W), np.uint8); cv2.polylines(m, R, False, 255, w, cv2.LINE_AA, 4); s.over(m, col, a)
    def over(s, m, col, a=1.0):
        col = tone(col)
        ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
        if not len(ys): return
        y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; k = m[y0:y1, x0:x1, None].astype(np.float32) * (a / 255)
        s.a[y0:y1, x0:x1] = (s.a[y0:y1, x0:x1] * (1 - k) + np.array(col, np.float32) * k).astype(np.uint8)
    def blit(s, im, x, y, a=1.0):
        """premultiplied float RGBA image (h,w,4) with its top left at x, y (sub-pixel)"""
        h, w = im.shape[:2]; ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy
        if fx > .02 or fy > .02: im = cv2.warpAffine(im, np.float32([[1, 0, fx], [0, 1, fy]]), (w + 1, h + 1)); h += 1; w += 1
        x0, y0, x1, y1 = s.roi(ix, iy, ix + w, iy + h)
        if x1 <= x0 or y1 <= y0 or a <= .004: return
        q = im[y0 - iy:y1 - iy, x0 - ix:x1 - ix]; s.a[y0:y1, x0:x1] = np.clip(s.a[y0:y1, x0:x1] * (1 - q[..., 3:] * a) + q[..., :3] * a, 0, 255).astype(np.uint8)
    def glow(s, x, y, r, col, a):
        if a <= .01: return
        col = tone(col); d = _glow(int(r)); h = d.shape[0]; x0, y0, x1, y1 = s.roi(x - h // 2, y - h // 2, x - h // 2 + h, y - h // 2 + h)
        if x1 <= x0 or y1 <= y0: return
        ox, oy = int(x - h // 2), int(y - h // 2); q = d[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None][:y1 - y0, :x1 - x0]
        if DAY[0]: b = s.a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]; k = np.clip(q * a * (1.7 if r < 30 else .9), 0, 1); b[:] = (b * (1 - k) + np.array(col, np.float32) * k).astype(np.uint8); return
        s.a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = np.clip(s.a[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] + q * np.array(col, np.float32) * a, 0, 255).astype(np.uint8)
    # -------------------------------------------------------------- people, words, places
    def sprite(s, name, x, y, h, a=1.0, flip=False, t=0.0, shadow=True, up=0.0):
        if a <= .004: return
        if s.c is not None and not name.startswith(('hat_', 'ikon_', 'road')): h *= .88      # smaller people on the maps
        im = sprite(name, int(h), flip)
        if shadow: s.blit(_shadow(int(im.shape[1] * .8)), x - im.shape[1] * .52, y - im.shape[1] * .20, a * .8)
        s.blit(im, x - im.shape[1] / 2, y - im.shape[0] + 3 + up + 1.2 * math.sin(t * 1.5 + x), a)
    def text(s, x, y, txt, size=48, a=1.0, col=CREAM, font="play", anchor="l", track=0, up=0.0):
        if a <= .004: return 0
        if size > 88: y += size * .08; size = 88 + (size - 88) * .62        # no shouting headings
        im, w = text(txt, size, tone(col), font, track); s.blit(im, x - PAD - (0 if anchor == "l" else w / 2 if anchor == "m" else w), y - PAD + up, a); return w
    def rule(s, x, y, w, a=1.0, col=GOLD, th=3):
        if w < 1 or a <= 0: return
        col = tone(col)
        x0, y0, x1, y1 = s.roi(x, y, x + w, y + th); s.a[y0:y1, x0:x1] = (s.a[y0:y1, x0:x1] * (1 - a) + np.array(col) * a).astype(np.uint8)
    def pin(s, lon, lat, t, t0, name, sub="", side="r", a=1.0, size=44, col=GOLD, t1=1e9, hot=None, font="play"):
        """a town: ring + dot, name in serif, small line under it"""
        k = ease((t - t0) / .45) * a * ease((t1 - t) / .4)
        if k <= 0: return
        x, y = s.c.xy(lon, lat); s.dot(x, y, k, col, t, t0); u = (1 - eout((t - t0) / .6)) * 14
        dx = {"r": 26, "l": -26, "u": 0, "d": 0}[side]; an = {"r": "l", "l": "r", "u": "m", "d": "m"}[side]; hy = size * (1.32 if sub else .72) if side in "rl" else (size * 1.35 + (30 if sub else 0) + 18 if side == "u" else -24)
        s.text(x + dx, y - hy + (0 if side != "d" else 0), name, size, k, CREAM, font, an, up=u)
        if sub: s.text(x + dx, y - hy + size * 1.22, sub, 27, k, (216, 194, 152) if col == GOLD else col, "osw", an, 1.5, up=u)
        return x, y
    def dot(s, x, y, k, col=GOLD, t=0, t0=0, r=8):
        p = cl((t - t0) / 1.1); s.glow(x, y, 60, col, .35 * k); X, Y = int(x * 16), int(y * 16)
        if 0 < p < 1: m = np.zeros((H, W), np.uint8); cv2.circle(m, (X, Y), int((r + 46 * eout(p)) * 16), 255, 3, cv2.LINE_AA, 4); s.over(m, col, k * (1 - p))
        for rr, cc in ((r + 4, INK), (r + 1, CREAM), (r - 2, col)):
            m = np.zeros((H, W), np.uint8); cv2.circle(m, (X, Y), int(rr * 16), 255, -1, cv2.LINE_AA, 4); s.over(m, cc, k * (.55 if cc == INK else 1))
    def route(s, a, b, p, col=GOLD, al=1.0, bend=.18, w=4, head=True, trail=None):
        w = max(2, round(w * .7))
        """a glowing line that grows from a to b (lon, lat); returns the head on screen"""
        if p <= 0 or al <= 0: return
        (x0, y0), (x1, y1) = N(*a), N(*b); d = math.hypot(x1 - x0, y1 - y0); mx, my = (x0 + x1) / 2 - (y1 - y0) * bend * (1 if x1 >= x0 else -1) * -1 * 0, min(y0, y1) * .5 + (y0 + y1) * .25 - d * bend
        u = np.linspace(0 if trail is None else max(0, p - trail), min(p, 1), 90)[:, None]; P = (1 - u) ** 2 * [x0, y0] + 2 * u * (1 - u) * [mx, my] + u * u * [x1, y1]; Q = s.c.nn(P); Q = np.clip(Q, -4000, 6000); q = [np.round(Q * 16).astype(np.int32)]
        m = np.zeros((H, W), np.uint8); cv2.polylines(m, q, False, 255, w + 3, cv2.LINE_AA, 4); s.over(m, INK, .35 * al); m[:] = 0; cv2.polylines(m, q, False, 255, w, cv2.LINE_AA, 4); s.over(m, col, .95 * al)
        x, y = Q[-1]
        if head and p < 1: s.glow(x, y, 26, col, .6 * al)
        return x, y
    def band(s, a, y0=700):
        """soft darkening of the lower part, so that words stay readable on the map"""
        if a <= .01: return
        if DAY[0]: k = np.clip((np.arange(y0 - 40, H) - y0 + 40) / 200, 0, 1)[:, None, None] * .52 * a; s.a[y0 - 40:] = (s.a[y0 - 40:] * (1 - k) + WASH * k).astype(np.uint8); return
        k = 1 - np.clip((np.arange(y0, H) - y0) / 260, 0, 1)[:, None, None] * .36 * a; s.a[y0:] = (s.a[y0:] * k).astype(np.uint8)
    def finish(s, t, vig=1.0):
        c = _clouds(); o = int(t * 7) % 700; m = c[o // 4:o // 4 + H // 8 + 2, o // 2:o // 2 + W // 8 + 2]; k = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR) * _vig(round(vig * (.35 if DAY[0] else 1), 2)); f = int(t * FPS)
        g = _grain(); y, x = (f * 197) % 500, (f * 331) % 500; a = s.a.astype(np.float32); a *= k[..., None] * (1.03 if DAY[0] else 1); a += g[y:y + H, x:x + W, None] * (.45 if DAY[0] else 1)
        return np.clip(a, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ cached pictures
@functools.lru_cache(64)
def _glow(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1] / r; return (np.clip(1 - np.sqrt(x * x + y * y), 0, 1) ** 2.2).astype(np.float32)
@functools.lru_cache(1)
def _clouds():
    r = np.random.default_rng(5); n = sum(cv2.resize(r.normal(0, 1, (400 // k + 2, 700 // k + 2)).astype(np.float32), (700, 400), interpolation=cv2.INTER_CUBIC) * w for k, w in ((90, 1), (40, .5), (18, .25))); n = (n - n.min()) / (n.max() - n.min()); return .90 + .12 * n
@functools.lru_cache(16)
def _vig(v):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .66)) ** 2); return (1 - v * .32 * np.clip(d - .35, 0, 1) ** 1.6 * 1.6).astype(np.float32)
@functools.lru_cache(1)
def _grain(): return cv2.GaussianBlur(np.random.default_rng(1).normal(0, 4.6, (H + 500, W + 500)).astype(np.float32), (0, 0), .7)
def pre(im): a = np.asarray(im.convert("RGBA")).astype(np.float32); a[..., 3] /= 255; a[..., :3] *= a[..., 3:]; return a
SPR = [""]
@functools.lru_cache(160)
def sprite(name, h, flip=False):
    p = os.path.join(SPR[0], name + ".png"); im = Image.open(p).convert("RGBA"); w = max(1, round(im.width * h / im.height)); a = pre(im); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if h < im.height else cv2.INTER_CUBIC)
    if name.startswith('hat_'): a *= np.clip((h - np.arange(h)) / (h * .10), 0, 1)[:, None, None].astype(np.float32)
    g = a[..., :3].mean(2, keepdims=True); a[..., :3] = a[..., :3] if DAY[0] else a[..., :3] * .95 if RICH[0] else (a[..., :3] * .62 + g * .38) * np.array((.90, .88, .85), np.float32) + 7 * a[..., 3:]; a = np.clip(a, 0, 255); a[..., 3] = np.clip(a[..., 3], 0, 1); return np.ascontiguousarray(a[:, ::-1]) if flip else a
@functools.lru_cache(64)
def _shadow(w):
    h = max(8, int(w * .24)); m = np.zeros((h * 2, int(w * 1.3)), np.float32); cv2.ellipse(m, (m.shape[1] // 2, h), (int(w * .46), int(h * .42)), 0, 0, 360, 1, -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), w * .045); a = np.zeros((*m.shape, 4), np.float32); a[..., 3] = m * (.38 if DAY[0] else .70); return a
PAD = 36; FT = ["lnum"]
FONTS = {"play": "PlayfairDisplay-Bold", "osw": "Oswald-Medium", "gar": "EBGaramond-Italic", "gsb": "EBGaramond-SemiBold", "heb": "FrankRuhlLibre-Bold"}
@functools.lru_cache(400)
def text(txt, size, col, font, track):
    f = ImageFont.truetype(os.path.join(ROOT, "fonts", FONTS[font] + ".ttf"), int(size)); w = f.getlength(txt, features=FT) + track * max(0, len(txt) - 1); im = Image.new("RGBA", (int(w) + PAD * 2 + 4, int(size * 1.5) + PAD * 2), (*col, 0)); d = ImageDraw.Draw(im); x = PAD
    if track:
        for ch in txt: d.text((x, PAD), ch, font=f, fill=(*col, 255), features=FT); x += f.getlength(ch, features=FT) + track
    else: d.text((PAD, PAD), txt, font=f, fill=(*col, 255), features=FT)
    if DAY[0]: a = pre(im); m = a[..., 3].copy(); sh = np.clip(cv2.GaussianBlur(m, (0, 0), 8) * .75 + cv2.GaussianBlur(m, (0, 0), 2.4) * .55, 0, .72); a[..., 3] = m + sh * (1 - m); a[..., :3] += np.array((255, 251, 238), np.float32) * (sh * (1 - m))[..., None]; return a, w
    a = pre(im); m = a[..., 3].copy(); sh = np.clip(cv2.GaussianBlur(m, (0, 0), 9) * .62 + cv2.GaussianBlur(m, (0, 0), 2.2) * .50, 0, .52); a[..., 3] = m + sh * (1 - m); a[..., :3] += np.array((20, 15, 12), np.float32) * (sh * (1 - m))[..., None]; return a, w

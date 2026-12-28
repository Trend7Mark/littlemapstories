"""Shared scene helpers for the documentaries (engine lms/belgesel.py): camera track, dark studio, chapter lines, characters, closing card, render commands.
First used by konular/amis/story.py; konular/hasidik/story.py still carries its own copies."""
import os, sys, json, math, functools, subprocess
import numpy as np, cv2
import lms.belgesel as B
from lms.belgesel import W, H, FPS, GOLD, CREAM, INK, RUST, ease, eout, fade, cl, Cam, Frame, zoom_path
def finder(WD):
    LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]
    def at(phrase, n=1, end=False):
        """start (or end) time of the n-th occurrence of a spoken phrase"""
        q = ["".join(c for c in w.lower() if c.isalnum()) for w in phrase.split()]
        for i in range(len(LOW) - len(q) + 1):
            if LOW[i:i + len(q)] == q:
                n -= 1
                if n == 0: return WD[i + len(q) - 1][1] if end else WD[i][0]
        raise KeyError(phrase)
    return at
DARK = [22.5, 49.4, 21]          # the relief behind the studio scenes
class Track:
    """camera keys (t, (lon, lat, span, tilt)); eased van Wijk zooms between them, a slow creep in the holds"""
    def __init__(s, *k): s.k = k
    def __call__(s, t):
        k = s.k
        if t <= k[0][0]: return Cam(*k[0][1])
        for (a, p), (b, q) in zip(k, k[1:]):
            if t < b:
                u = (t - a) / (b - a); d = abs(math.log(q[2] / p[2])) + 2 * math.hypot(q[0] - p[0], q[1] - p[1]) / max(p[2], q[2]); return Cam(*zoom_path(p, q, ease(u) if d > .35 else u))
        return Cam(*k[-1][1])
@functools.lru_cache(1)
def _dark():
    f = B.ground(Cam(*DARK, 0)); a = cv2.resize(f, (2240, 1260), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur(a, (0, 0), 5).astype(np.float32); g = a.mean(2, keepdims=True); a = np.clip((g - 128) * 1.5 + 112, 0, 255); return (a * np.array((.50, .48, .46), np.float32)).astype(np.uint8)
@functools.lru_cache(1)
def _pool():
    y, x = np.mgrid[0:H, 0:W]; return (.50 + .92 * np.exp(-(((x - W / 2) / 760) ** 2 + ((y - H * .50) / 430) ** 2)))[..., None].astype(np.float32)
MOTE = np.random.default_rng(8).random((46, 5))
class Dark(Frame):
    """a quiet studio backdrop: the same relief in the dark, drifting slowly under a pool of warm light, with dust"""
    def __init__(s, t=0.0):
        s.c = None; u = (t % 40) / 40; M = np.float32([[1, 0, -40 - 220 * u], [0, 1, -60 - 60 * u]]); s.a = np.clip(cv2.warpAffine(_dark(), M, (W, H)) * _pool(), 0, 255).astype(np.uint8)
        for a, b, c, d, e in MOTE: x = (a * W + t * (8 + 14 * c)) % W; y = (b * H - t * (5 + 9 * d)) % H; s.glow(x, y, 3 + 5 * e, (255, 220, 160), .16 + .22 * e * (.5 + .5 * math.sin(t * .9 + a * 20)))
# ------------------------------------------------------------------ daylight stages
YO, X0, SUNX, EVEX = (0, 600, 1560, 1500) if H == 1080 else (470, 320, 875, 842)        # vertical Shorts: the same landscape, lower in the frame
def _hill(y0, amp, seed, n=2400):
    x = np.arange(n); r = np.random.default_rng(seed); return y0 + sum(amp / (i + 1) * np.sin(x / (n / (2 * np.pi * (1.3 + 1.1 * i))) + r.uniform(0, 6.3)) for i in range(3))
@functools.lru_cache(8)
def _sky(kind):
    A, C = {"day": ((132, 194, 232), (240, 245, 232)), "morning": ((164, 208, 232), (253, 232, 200)), "evening": ((168, 196, 220), (253, 214, 164)), "grey": ((196, 206, 210), (232, 232, 224))}[kind]
    u = np.clip(np.arange(H) / (640 + YO), 0, 1)[:, None, None] ** .9; return np.repeat((np.array(A, np.float32) * (1 - u) + np.array(C, np.float32) * u), W, 1)
@functools.lru_cache(8)
def _land(kind):
    """rolling farmland, 2400 px wide: far hills, a quilt of fields in perspective, a grass strip in front; premultiplied RGBA float"""
    n = 2400; a = np.zeros((H, n, 4), np.float32); yy = np.arange(H)[:, None] - YO; tint = np.array({"day": (1, 1, 1), "morning": (1.03, 1, .94), "evening": (1.05, .97, .84), "grey": (.93, .95, .97)}[kind], np.float32)
    def lay(top, img): m = np.clip(yy - top[None, :] + .5, 0, 1)[..., None].astype(np.float32); a[..., :3] = a[..., :3] * (1 - m) + img * m; a[..., 3:] = np.maximum(a[..., 3:], m)
    lay(_hill(560, 26, 1), np.array((178, 208, 196), np.float32)); lay(_hill(598, 22, 7), np.array((164, 200, 150), np.float32)); sys.path.insert(0, os.path.join(B.ROOT, "araclar", "belgesel"))
    q = _quilt(); hq, wq = q.shape[:2]; top = 622; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [wq, 0], [wq, hq], [0, hq]]), np.float32([[-300, top + YO], [n + 300, top + YO], [n + 2600, 1010 + YO], [-2600, 1010 + YO]])); g = cv2.warpPerspective(q, M, (n, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    haze = np.clip((yy - top) / 170, 0, 1)[..., None]; g = g * haze + np.array((178, 208, 150), np.float32) * (1 - haze); lay(_hill(626, 12, 3), g)
    r = np.random.default_rng(12)
    for x in np.sort(r.uniform(0, n, 46)):
        y = 640 + r.uniform(0, 70); k = .5 + (y - 640) / 70 * .7; y += YO
        for dx, dy, rr, c in ((0, -9, 13, (92, 138, 78)), (-8, -4, 9, (92, 138, 78)), (8, -4, 9, (92, 138, 78)), (-3, -13, 7, (120, 164, 94))): cv2.circle(a, (int(x + dx * k), int(y + dy * k)), max(2, int(rr * k)), (*c, 1), -1, cv2.LINE_AA)
    gr = np.repeat((np.array((186, 212, 128), np.float32) + (np.array((156, 192, 104), np.float32) - np.array((186, 212, 128), np.float32)) * np.clip((yy - 770) / 300, 0, 1)[..., None]), n, 1); lay(_hill(778, 16, 21), gr)
    a[..., :3] = np.clip(a[..., :3] * tint, 0, 255); return a
@functools.lru_cache(1)
def _quilt():
    ns = {"np": np, "cv2": cv2}; src = open(os.path.join(B.ROOT, "araclar", "belgesel", "gunduz.py")).read(); exec(src[src.index("FIELD ="):src.rindex("def paint(")], ns); return ns["fields"](900, 3000, 120, 0, 6)
@functools.lru_cache(12)
def _cloud(i):
    r = np.random.default_rng(40 + i); w, h = 420, 170; m = np.zeros((h, w), np.float32)
    for k in range(7): cv2.ellipse(m, (int(w * (.18 + .64 * k / 6)), int(h * .62 - 26 * math.sin(k / 6 * math.pi) * r.uniform(.6, 1.5))), (int(r.uniform(46, 74)), int(r.uniform(26, 46))), 0, 0, 360, 1, -1, cv2.LINE_AA)
    m[int(h * .74):] *= 0; m = cv2.GaussianBlur(m, (0, 0), 2.2); a = np.zeros((h, w, 4), np.float32); s = np.clip(np.arange(h) / (h * .74), 0, 1)[:, None, None]; a[..., :3] = (np.array((255, 255, 252), np.float32) * (1 - .10 * s)) * m[..., None]; a[..., 3] = m; return a
@functools.lru_cache(1)
def _room():
    """a plain farmhouse room: cream wall, wainscot, wooden floor, one window"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); a = np.empty((H, W, 3), np.float32); a[:] = (240, 230, 206); a *= (1.03 - .10 * np.clip(np.hypot((x - 330) / 1700, (y - 300) / 1000), 0, 1))[..., None]
    y = y - YO; w = y > 600; a[w] = np.array((206, 218, 206), np.float32); a[(y > 600) & ((x % 96) < 3)] *= .92; a[(y > 592) & (y < 612)] = (188, 202, 190); fl = y > 850; a[fl] = (198, 158, 112); k = (y - 850) / 230 * 2.2 + 1; px = (x - W / 2) / k; a[fl & ((np.abs(px) % 74) < 1.6)] *= .84; a[fl] *= (.92 + .10 * np.clip((y[fl] - 850) / 230, 0, 1))[..., None]; a[(y > 836) & (y < 852)] = (170, 186, 172); a = np.clip(a, 0, 255)
    x0, y0, x1, y1 = W - 270, 130 + YO, W - 60, 450 + YO; v = _sky("day").copy(); q = _land("day")[:, 300:300 + W]; v = v * (1 - q[..., 3:]) + q[..., :3]; v = cv2.resize(v[250 + YO:960 + YO, X0:X0 + 466], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); a[y0 - 14:y1 + 14, x0 - 14:x1 + 14] = (250, 247, 238); a[y0:y1, x0:x1] = v; a[y0:y1, (x0 + x1) // 2 - 4:(x0 + x1) // 2 + 4] = (250, 247, 238); a[(y0 + y1) // 2 - 4:(y0 + y1) // 2 + 4, x0:x1] = (250, 247, 238); a[y1 + 14:y1 + 26, x0 - 26:x1 + 26] = (226, 216, 194)
    return a.astype(np.uint8)
class Day(Frame):
    """a character stage in daylight; kind: day, morning, evening, grey (outside) or room"""
    def __init__(s, t=0.0, kind="day"):
        s.c = None
        if kind == "room":
            s.a = _room().copy(); return
        a = _sky(kind).copy(); s.a = a.astype(np.uint8)
        if kind != "grey": sx, sy = (SUNX, 150 + YO // 3) if kind != "evening" else (EVEX, 470 + YO); s.glow(sx, sy, 420, (255, 246, 206), .8); s.glow(sx, sy, 110, (255, 250, 226), 1)
        for i in range(6): c = _cloud(i); x = (i * 420 + 90 * (i % 2) + t * (7 + 2 * (i % 3))) % (W + 460) - 440; s.blit(c, x, 40 + (i * 137) % 330 * (1 if not YO else 1.9), .85 if kind != "grey" else .6)
        l = _land(kind); x = int(240 + 200 * math.sin(t / 60)); q = l[:, x:x + W]; h0 = 540 + YO; s.a[h0:] = np.clip(s.a[h0:] * (1 - q[h0:, :, 3:]) + q[h0:, :, :3], 0, 255).astype(np.uint8)
def chapter(f, t, t0, t1, big, small, x=110, y=838):
    k = fade(t, t0, t1, .7, .5)
    if k <= 0: return
    if f.c is not None: f.band(k)
    f.rule(x, y - 26, 90 * eout((t - t0) / .8), k); f.text(x, y - 16, big, 74, k); f.text(x + 3, y + 88, small, 30, k, GOLD, "osw", "l", 3)
def note(f, t, t0, t1, txt, x=W / 2, y=930, size=46, col=CREAM, font="gar", anchor="m"):
    f.text(x, y, txt, size, fade(t, t0, t1, .5, .4), col, font, anchor)
def who(f, t, name, x, y, h, t0, t1=1e9, flip=False):
    k = ease((t - t0) / .55) * ease((t1 - t) / .45)
    f.sprite(name, x, y, h, k, flip, t, up=(1 - eout((t - t0) / .7)) * 16)
def onmap(f, t, name, lon, lat, h, t0, t1=1e9, dx=0, dy=0, flip=False):
    x, y = f.c.xy(lon, lat); who(f, t, name, x + dx, y + dy, h, t0, t1, flip)
def ring(f, x, y, r, col, a, k):
    if k <= 0: return
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * 16), int(y * 16)), int(r * eout(k) * 16), 255, -1, cv2.LINE_AA, 4); f.over(m, col, a * ease(k)); m[:] = 0; cv2.circle(m, (int(x * 16), int(y * 16)), int(r * eout(k) * 16), 255, 3, cv2.LINE_AA, 4); f.over(m, tuple(min(255, int(v * 1.5 + 30)) for v in col), .9 * ease(k))
def slot(f, x, y, r, a, col=GOLD, th=3, fill=(18, 17, 16)):
    if B.DAY[0]: col, fill = B.tone(col), (252, 248, 236)
    if a <= .01: return
    x0, y0, x1, y1 = f.roi(x - r - 6, y - r - 6, x + r + 6, y + r + 6); q = f.a[y0:y1, x0:x1]; o = q.copy(); c = (int((x - x0) * 16), int((y - y0) * 16)); cv2.circle(o, c, int(r * 16), fill, -1, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - .62 * a, o, .62 * a, 0); o = q.copy(); cv2.circle(o, c, int(r * 16), col, th, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def panel(f, x, y, w, h, a, col=GOLD, th=3, fill=(18, 17, 16), al=.62):
    if B.DAY[0]: col, fill = B.tone(col), (252, 248, 236)
    if a <= .01: return
    q = f.a[y - 6:y + h + 6, x - 6:x + w + 6]; o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), fill, -1); q[:] = cv2.addWeighted(q, 1 - al * a, o, al * a, 0); o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), col, th, cv2.LINE_AA); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
DIS = .30        # half length of a dissolve
def make_frame(SHOTS, TOTAL):
    def frame(t):
        i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
        if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
        if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
        o = f.finish(t); e = ease((TOTAL - t) / .5); return o if e >= 1 else (o * e + (B.WASH * (1 - e) if B.DAY[0] else 0)).astype(np.uint8)
    return frame
def main(script, OUT, frame, load, TOTAL):
    """story.py kare t ... | video t0 t1 out.mp4 (4 processes) | parca a b part.mp4 (one worker)"""
    if sys.argv[1] != "video": load()
    if sys.argv[1] == "parca":      # one worker: raw frames a..b into a silent h264 part
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if len(sys.argv) > 5 else "medium", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if sys.argv[1] == "video":      # video t0 t1 out.mp4 : parts in 4 processes, then voice + sfx (out/ses.wav)
        t0, t1, o = float(sys.argv[2]), min(TOTAL, float(sys.argv[3])), sys.argv[4]; a, b = round(t0 * FPS), round(t1 * FPS); n = max(4, (b - a) // 450); e = [a + (b - a) * i // n for i in range(n + 1)]; d = o + "_p"; os.makedirs(d, exist_ok=True); Q = [(i, e[i], e[i + 1]) for i in range(n)]
        from concurrent.futures import ThreadPoolExecutor
        def job(q):
            f = f"{d}/{q[0]:03d}.mp4"
            if not os.path.exists(f + ".ok"): subprocess.run([sys.executable, os.path.abspath(script), "parca", str(q[1]), str(q[2]), f], check=True); open(f + ".ok", "w").close()
        with ThreadPoolExecutor(4) as ex: list(ex.map(job, Q))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i:03d}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", o], check=True)
    if sys.argv[1] == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(os.path.join(OUT, f"kare_{t:06.2f}.jpg"), frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])

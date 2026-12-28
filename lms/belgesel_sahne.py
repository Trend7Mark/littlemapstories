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
    if a <= .01: return
    x0, y0, x1, y1 = f.roi(x - r - 6, y - r - 6, x + r + 6, y + r + 6); q = f.a[y0:y1, x0:x1]; o = q.copy(); c = (int((x - x0) * 16), int((y - y0) * 16)); cv2.circle(o, c, int(r * 16), fill, -1, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - .62 * a, o, .62 * a, 0); o = q.copy(); cv2.circle(o, c, int(r * 16), col, th, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def panel(f, x, y, w, h, a, col=GOLD, th=3, fill=(18, 17, 16), al=.62):
    if a <= .01: return
    q = f.a[y - 6:y + h + 6, x - 6:x + w + 6]; o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), fill, -1); q[:] = cv2.addWeighted(q, 1 - al * a, o, al * a, 0); o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), col, th, cv2.LINE_AA); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
DIS = .30        # half length of a dissolve
def make_frame(SHOTS, TOTAL):
    def frame(t):
        i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
        if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
        if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
        o = f.finish(t); e = ease((TOTAL - t) / .5); return o if e >= 1 else (o * e).astype(np.uint8)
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

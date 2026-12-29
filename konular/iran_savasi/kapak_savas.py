"""Cover with the war on the map: Iran glowing, missiles and blasts on the relief, Trump, Netanyahu and Khamenei in front.
PLAKA=<plates> python kapak_savas.py [D E ...] [lang ...]  -> out/kapak/<D>_<lang>.jpg, 1280x720"""
import os, sys, numpy as np, cv2
from PIL import Image
import story as S, kapak as K
from story import Cam
W, H, HERE = K.W, K.H, K.HERE; yy = np.arange(H, dtype=np.float32)[:, None, None]; OR = np.float32((255, 112, 30))
T = {"en": "WHY WON'T IT STOP?", "es": "¿POR QUÉ NO TERMINA?", "pt-BR": "POR QUE NÃO ACABA?", "fr": "POURQUOI ÇA DURE ?", "de": "WARUM KEIN ENDE?", "tr": "NEDEN BİTMİYOR?"}
# each: camera, busts back to front (name, x, top, height), blasts (lon, lat, size), missiles (from, to, bend, progress, flip-colour)
V = {"D": dict(cam=(51.5, 35.0, 44), bust=[("ali_khamenei", 960, 505, 1040), ("trump", 340, 505, 1040), ("netanyahu", 1580, 505, 1040)],
         blast=[(47.0, 36.0, 175), (57.4, 34.8, 165)],
         miss=[((46.6, 37.6), (33, 37.2), -.12, .62), ((71, 33.5), (59.8, 35.3), -.18, .97)]),
     "E": dict(cam=(48.2, 33.0, 40), bust=[("netanyahu", 750, 420, 1000), ("trump", 340, 350, 1200), ("ali_khamenei", 1580, 350, 1200)],
         blast=[(51.6, 35.4, 230), (49.6, 31.3, 165), (54.2, 28.6, 190)],
         miss=[((48.6, 36.4), (34, 36.2), -.10, .62), ((66, 37.2), (55.6, 36.2), -.12, .97), ((58.5, 24.6), (55.3, 27.0), .15, .97)])}
V["dikey"] = dict(cam=(53.2, 29.9, 27), bust=[("netanyahu", 520, 1185, 880), ("trump", 232, 1110, 1010), ("ali_khamenei", 842, 1110, 1010)],
         blast=[(51.4, 35.5, 220), (47.6, 33.6, 160), (57.6, 33.2, 175)], miss=[((49.5, 31.2), (39, 31.6), -.10, .62), ((66, 38.2), (58.7, 34.9), -.10, .97), ((61.5, 27.6), (55.2, 31.2), .12, .9)])
def sprite(n, h):
    s = np.asarray(Image.open(f"{HERE}/sprites/{n}.png").convert("RGBA")).astype(np.float32); s[..., :3] *= s[..., 3:] / 255; w = round(h * s.shape[1] / s.shape[0])
    s = cv2.resize(s, (w, round(h)), interpolation=cv2.INTER_CUBIC if h > s.shape[0] else cv2.INTER_AREA); return np.clip(s + .5 * (s - cv2.GaussianBlur(s, (0, 0), 2)), 0, 255) if h > 600 else s
def place(s, x, y):
    """premultiplied sprite with its top left corner at x, y -> full frame layer"""
    f = np.zeros((H, W, 4), np.float32); x, y = round(x), round(y); a, b, c, d = max(0, y), min(H, y + s.shape[0]), max(0, x), min(W, x + s.shape[1])
    if a < b and c < d: f[a:b, c:d] = s[a - y:b - y, c - x:d - x]
    return np.clip(f, 0, 255)
over = lambda a, f, k=1.: a * (1 - f[..., 3:] / 255) + f[..., :3] * k
def rot(s, ang):
    q = int(np.hypot(*s.shape[:2])) + 4; m = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), ang, 1); m[:, 2] += (q / 2 - s.shape[1] / 2, q / 2 - s.shape[0] / 2); return cv2.warpAffine(s, m, (q, q))
def glow(a, x, y, r, k): X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); g = np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * r * r))[..., None]; return a + g * OR * k
def ground(cam):
    f = S.Frame(Cam(*cam, 0)); a = f.a.astype(np.float32); m = a.mean(-1, keepdims=True); a = np.clip(m + (a - m) * .75, 0, 255); f.a = np.clip((a / 255) ** 1.45 * 255 * np.float32((.60, .68, .86)), 0, 255).astype(np.uint8)       # blue dusk around, then Iran in red
    S.iran(f, .74, (214, 44, 26)); a = f.a.astype(np.float32)
    X, Y = np.meshgrid(np.arange(W), np.arange(H)); return a * (1 - .62 * np.clip((np.hypot((X - W / 2) / (W * .6), (Y - H * .46) / (H * .7)) - .45) / .7, 0, 1))[..., None], f.c
def missile(a, c, p, q, bend, u):
    p, q = np.float32(c.xy(*p)), np.float32(c.xy(*q)); d = q - p; m = (p + q) / 2 + np.float32((d[1], -d[0])) * bend; t = np.linspace(0, u, 90)[:, None]; z = (1 - t) ** 2 * p + 2 * t * (1 - t) * m + t * t * q
    L = np.zeros((H, W), np.float32)
    for i in range(len(z) - 1): cv2.line(L, tuple(int(v * 8) for v in z[i]), tuple(int(v * 8) for v in z[i + 1]), float((i / 89) ** 1.6), int(2 + 9 * i / 89), cv2.LINE_AA, 3)
    a = a + cv2.GaussianBlur(L, (0, 0), 9)[..., None] * OR * .9; a = a * (1 - L[..., None] * .85) + L[..., None] * .85 * np.float32((255, 226, 178)); e = z[-1] - z[-4]; s = rot(sprite("missile", 62), -np.degrees(np.arctan2(e[1], e[0]))); return over(a, place(s, z[-1][0] - s.shape[1] / 2, z[-1][1] - s.shape[0] / 2))
def cover(k, l="en"):
    v = V[k]; a, c = ground(v["cam"])
    for lo, la, r in v["blast"]: x, y = c.xy(lo, la); a = glow(a, x, y, r * .8, .42)
    for lo, la, r in v["blast"][::2]: x, y = c.xy(lo, la); s = sprite("smoke_column", r * 1.25); a = over(a, place(s, x - s.shape[1] / 2 + r * .2, y - s.shape[0] + r * .1), .8)
    for m in v["miss"]: a = missile(a, c, *m)
    for lo, la, r in v["blast"]: x, y = c.xy(lo, la); s = sprite("blast_flash", r * .8); a = over(a, place(s, x - s.shape[1] / 2, y - s.shape[0] * .6), 1.05); a = glow(a, x, y, r * .3, .15)
    a = np.clip(a, 0, 255); a = a * (1 - .72 * np.clip(((340 if H == 1080 else 720) - yy) / 260, 0, 1) ** .8)                   # quiet sky for the title
    for n, x, top, h in v["bust"]:
        s = sprite(n, h); f = place(s, x - s.shape[1] / 2, top); m = f[..., 3:] / 255; a = a * (1 - .6 * cv2.GaussianBlur(m, (0, 0), 30)[..., None]) + cv2.GaussianBlur(m, (0, 0), 9)[..., None] * OR * .42; f[..., :3] *= .97 - .32 * np.clip((yy - (820 if H == 1080 else 1560)) / 260, 0, 1); a = over(a, f)
    if k == "dikey": p, q = ("NEDEN", "BİTMİYOR?") if l == "tr" else ("WHY WON'T", "IT STOP?"); a = K.words(np.clip(a, 0, 255), p, 900, 430); return np.clip(K.words(a, q, 900, 610), 0, 255).astype(np.uint8)
    a = K.words(np.clip(a, 0, 255), T[l]); cv2.imwrite(f"{HERE}/out/kapak/{k}_{l}.jpg", cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 95])
if __name__ == "__main__":
    S.load()
    for k in [a for a in sys.argv[1:] if a in V] or ["E"]:
        for l in [a for a in sys.argv[1:] if a in T] or ["en"]: cover(k, l)

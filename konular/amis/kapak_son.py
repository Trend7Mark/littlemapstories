"""The cover after the design-review (28 Dec): one idea, three large shapes, one drawing style, a calm dark field map.
python kapak_son.py [en es pt-BR fr de tr] -> out/kapak/son_<lang>.jpg"""
import sys, numpy as np, cv2
from PIL import Image
import kapak as K
from kapak_sahne.kapak_sahne import words, fit, TA
W, H = 1920, 1080
def lay(a, n, x, y, h, light=1., flip=False, glow=0., bust=False):
    s = np.asarray(Image.open(f"sprites2/{n}.png").convert("RGBA")).astype(np.float32); s[..., :3] *= s[..., 3:] / 255
    if flip: s = s[:, ::-1]
    w = round(h * s.shape[1] / s.shape[0]); s = cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA if h < s.shape[0] else cv2.INTER_CUBIC); x0, y0 = round(x - w / 2), round(y - h)
    f = np.zeros((H, W, 4), np.float32); a0, b0, a1, b1 = max(0, y0), max(0, x0), min(H, y0 + h), min(W, x0 + w); f[a0:a1, b0:b1] = s[a0 - y0:a1 - y0, b0 - x0:b1 - x0]; m = np.clip(f[..., 3:] / 255, 0, 1)
    if bust:        # the shirt sinks into the dark, so the face leads; no halo round the feathered shoulders
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = np.clip((yy - (y0 + .60 * h)) / (.36 * h), 0, 1); e = np.clip((np.abs(xx - x) / (w * .5) - .55) / .40, 0, 1) * np.clip((yy - (y0 + .55 * h)) / (.08 * h), 0, 1)
        c = f[..., :3]; gr = c.mean(-1, keepdims=True); d = np.clip((yy - (y0 + .60 * h)) / 30, 0, 1)[..., None] * (c[..., 2:3] > c[..., 0:1] + 15); c = c * (1 - .38 * d) + gr * .38 * d; k = ((1 - .72 * u) * (1 - .80 * e))[..., None]; f[..., :3] = c * k
    if glow: a = a + cv2.GaussianBlur(m, (0, 0), 38)[..., None] * np.float32((255, 196, 112)) * glow * ((1 - np.clip((np.arange(H) - y0 - .5 * h) / (.2 * h), 0, 1))[:, None, None] if bust else 1)
    return a * (1 - m) + np.clip(f[..., :3], 0, 255) * light * m
def ground():
    f = K.Frame(K.Cam(K.FARM[0], K.FARM[1], .5, 24), sat=1.); g = cv2.GaussianBlur(f.a.astype(np.float32).mean(-1), (0, 0), 2.2); g = (g - g.mean()) / g.std()
    X, Y = np.meshgrid(np.arange(W), np.arange(H)); v = np.exp(-((X - 1330) / 720) ** 2 - ((Y - 560) / 560) ** 2); return ((26 + 34 * v) + g * (3 + 5 * v))[..., None] * np.float32((1.06, 1., .90))
def cover(l):
    a = np.clip(ground(), 0, 255); Y = np.arange(H)[:, None, None]
    a = lay(a, "yuz_ciftci", 1450, 1110, 1060, 1.04, glow=.34, bust=True)
    p, q = TA[l]; w = 1000; f, g = fit(p, w, 215), fit(q, w, 215); y = 70 + int(f.size * .74); a = words(a, p, f, 70, y, (255, 255, 255), (226, 224, 218)); a = words(a, q, g, 70, y + 40 + int(g.size * .76))
    sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (548, 974), (440, 24), 0, 0, 360, 1, -1); a = a * (1 - .7 * cv2.GaussianBlur(sh, (0, 0), 14)[..., None])
    a = lay(a, "buggy", 548, 985, 402, 1.08, glow=.30); cv2.imwrite(f"out/kapak/son_{l}.jpg", cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 95])
def dikey(l="en"):
    """the Short's vertical cover, 1080x1920; everything that matters stays inside the 3:4 Instagram grid (y 240-1680)"""
    global W, H, words
    import kapak_sahne.kapak_sahne as KS
    a = ground(); a = cv2.resize(a[:, 420:1028], (1080, 1920), interpolation=cv2.INTER_CUBIC); W, H = 1080, 1920; KS.W, KS.H = W, H
    a = lay(np.clip(a, 0, 255), "yuz_ciftci", 540, 1700, 1090, 1.04, glow=.34, bust=True); k = np.clip((np.arange(H) - 1180) / 330, 0, 1)[:, None, None]; a = a * (1 - .93 * k) + np.float32((20, 19, 17)) * .93 * k
    p, q = TA[l]; f, g = fit(p, 960, 215), fit(q, 960, 215); y = 270 + int(f.size * .74); a = words(a, p, f, 540, y, (255, 255, 255), (226, 224, 218), "ms"); a = words(a, q, g, 540, y + 40 + int(g.size * .76), anchor="ms")
    a = lay(a, "buggy", 540, 1650, 372, 1.08, glow=.30); cv2.imwrite(f"out/kapak/son_dikey_{l}.jpg", np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], [1, 95])
if __name__ == "__main__":
    for l in sys.argv[1:] or ["en"]: dikey() if l == "dikey" else cover(l)

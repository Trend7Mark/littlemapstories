"""Cover: one tree, half lights and half smoke; the feast on the left, the war on the right.   PLAKA=<plates> python kapak_gece.py A B -> out/kapak_<k>.jpg, 1080x1920"""
import os, sys, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../iran_savasi"]
import kapak as K
W, H = K.W, K.H = 1080, 1920; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def sprite(n, h):
    s = np.asarray(Image.open(f"{HERE}/sprites/{n}.png").convert("RGBA")).astype(np.float32); s[..., :3] *= s[..., 3:] / 255; s = cv2.resize(s, (round(h * s.shape[1] / s.shape[0]), round(h)), interpolation=cv2.INTER_CUBIC); return np.clip(s + .6 * (s - cv2.GaussianBlur(s, (0, 0), 2.2)), 0, 255)
def place(s, cx, foot):
    f = np.zeros((H, W, 4), np.float32); x, y = round(cx - s.shape[1] / 2), round(foot - s.shape[0]); a, b, c, d = max(0, y), min(H, y + s.shape[0]), max(0, x), min(W, x + s.shape[1]); f[a:b, c:d] = s[a - y:b - y, c - x:d - x]; return f
glow = lambda a, x, y, r, col, k: a + np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * r * r))[..., None] * np.float32(col) * k
def over(a, f, rim=None):
    m = f[..., 3:] / 255
    if rim: a = a * (1 - .5 * cv2.GaussianBlur(m, (0, 0), 26)[..., None]) + cv2.GaussianBlur(m, (0, 0), 9)[..., None] * np.float32(rim) * .5
    return a * (1 - m) + f[..., :3]
def ad(a, l):
    if l == "fa": F0, K.FONT = K.FONT, os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-Bold.ttf"); a = K.words(a, "یک شب", 640, 400); K.FONT = F0; return a
    return K.words(a, {"tr": "AYNI GECE", "en": "SAME NIGHT"}[l], 940, 410)
def cover(k="A", dil="tr"):
    v = (Y / H)[..., None]; warm = np.float32((52, 22, 34)) * (1 - v) + np.float32((168, 84, 30)) * v; cold = np.float32((10, 18, 30)) * (1 - v) + np.float32((24, 52, 66)) * v; cut = X < W / 2; a = np.where(cut[..., None], warm, cold).astype(np.float32); C = W / 2; T, F = 1060, 1560
    a = glow(a, 300, 900, 330, (255, 170, 60), .45); q = glow(np.zeros_like(a), 800, 1100, 330, (255, 80, 24), .55); a = a + q
    r = np.random.default_rng(4)
    if k == "A":
        for x, y, z, c in ((170, 800, 150, (255, 214, 120)), (345, 640, 95, (150, 215, 255))):
            m = np.zeros((H, W), np.float32)
            for j in range(60): g, l = 2 * np.pi * j / 60 + r.uniform(-.04, .04), z * ((1, .72, .45)[j % 3]); cv2.line(m, (int(x + .45 * l * np.cos(g)), int(y + .45 * l * np.sin(g))), (int(x + l * np.cos(g)), int(y + l * np.sin(g))), 1, 4, cv2.LINE_AA); cv2.circle(m, (int(x + l * np.cos(g)), int(y + l * np.sin(g))), 5, 1, -1, cv2.LINE_AA)
            a = a + (m + 1.2 * cv2.GaussianBlur(m, (0, 0), 9))[..., None] * np.float32(c)
        a = over(a, place(sprite("smoke_column", 420), 930, 1240) * .95)
        t1, t2 = place(sprite("festive_tree", T), C, F), place(sprite("smoke_tree", T), C, F); t = np.where(cut[..., None], t1, t2); a = over(a, t, (255, 170, 80)); a = glow(a, 420, 1150, 260, (255, 210, 110), .18)
        a[:, 537:543] = a[:, 537:543] * .25 + np.float32((255, 226, 160)) * .75
        a = over(a, place(sprite("western_family", 500), 250, 1720), (255, 200, 110)); a = over(a, place(sprite("gaza_family", 600), 830, 1730), (255, 120, 50))
    else:
        a = np.broadcast_to(cold, a.shape).astype(np.float32).copy(); a = glow(a, C, 1150, 430, (255, 84, 26), .55); a = over(a, place(sprite("smoke_tree", 1030), C, 1600), (255, 110, 40)); a = over(a, place(sprite("gift_boxes", 330), 175, 1730), (255, 200, 110)); a = over(a, place(sprite("gift_boxes", 330)[:, ::-1], 905, 1730), (255, 200, 110)); a = over(a, place(sprite("gaza_family", 480), C, 1745), (255, 120, 50))
    a = np.clip(a, 0, 255) * (1 - .45 * np.clip((640 - Y) / 300, 0, 1))[..., None]
    return np.clip(ad(np.clip(a, 0, 255), dil), 0, 255).astype(np.uint8) if k == "A" else np.clip(K.words(K.words(np.clip(a, 0, 255), "BU AĞACI", 800, 395), "KİM YAKTI?", 880, 545), 0, 255).astype(np.uint8)
if __name__ == "__main__":
    l = os.environ.get("DIL", "tr")
    for k in sys.argv[1:] or ["A"]: cv2.imwrite(f"{HERE}/out/kapak_{k}{'' if l == 'tr' else '_' + l}.jpg", cover(k, l)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])

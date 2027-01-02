"""python kapak_iran.py -> out/kapak_A.jpg : the same split as the New Year's Eve cover, one night later"""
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
def burst(a, x, y, z, c, r, w=4):
    m = np.zeros((H, W), np.float32)
    for j in range(60): g, l = 2 * np.pi * j / 60 + r.uniform(-.04, .04), z * ((1, .72, .45)[j % 3]); p = (int(x + l * np.cos(g)), int(y + l * np.sin(g))); cv2.line(m, (int(x + .45 * l * np.cos(g)), int(y + .45 * l * np.sin(g))), p, 1, w, cv2.LINE_AA); cv2.circle(m, p, 5, 1, -1, cv2.LINE_AA)
    return a + (m + 1.2 * cv2.GaussianBlur(m, (0, 0), 9))[..., None] * np.float32(c)
def cover(k="A"):
    v = (Y / H)[..., None]; warm = np.float32((52, 22, 34)) * (1 - v) + np.float32((168, 84, 30)) * v; cold = np.float32((8, 15, 26)) * (1 - v) + np.float32((66, 34, 30)) * v; cut = X < W / 2; a = np.where(cut[..., None], warm, cold).astype(np.float32); r = np.random.default_rng(4)
    a = glow(a, 280, 1000, 330, (255, 170, 60), .4); a = burst(a, 290, 840, 180, (255, 214, 120), r); a = burst(a, 130, 1060, 120, (70, 120, 190), r, 3); a = burst(a, 440, 1085, 95, (190, 80, 70), r, 3)
    b = glow(a, 800, 960, 300, (255, 90, 30), .75); b = over(b, place(sprite("smoke_column", 620), 690, 1380)); b = over(b, place(sprite("smoke_column", 760), 930, 1400)); b = over(b, place(sprite("blast_flash", 330), 815, 1010), (255, 150, 60)); a = np.where(cut[..., None], a, b)
    c = over(a, place(sprite("new_year_crowd", 530), 262, 1700), (255, 200, 110)); a = np.where(cut[..., None], c, a); c = over(a, place(sprite("iran_family", 610), 815, 1710), (255, 120, 50)); a = np.where(cut[..., None], a, c); a[:, 536:544] = a[:, 536:544] * .2 + np.float32((255, 226, 160)) * .8
    a = np.clip(a, 0, 255) * (1 - .45 * np.clip((700 - Y) / 300, 0, 1))[..., None]; a = K.words(a, "HAVAİ FİŞEK", 940, 380); return np.clip(K.words(a, "DEĞİL", 560, 585), 0, 255).astype(np.uint8)
if __name__ == "__main__": os.makedirs(HERE + "/out", exist_ok=True); cv2.imwrite(HERE + "/out/kapak_A.jpg", cover()[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])

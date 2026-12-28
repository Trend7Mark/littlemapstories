"""Grown-up documentary covers (28 Dec): a painted scene and one golden headline. python kapak_sahne.py [en es pt-BR fr de tr] -> ../out/kapak/sahne_<yuz|yol>_<lang>.jpg"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(D, "..", "out", "kapak"); os.makedirs(O, exist_ok=True); FT = os.path.join(D, "../../../fonts/PlayfairDisplay-Bold.ttf"); W, H = 1920, 1080
TA = {"en": ("WHY WON'T", "THEY DRIVE?"), "es": ("¿POR QUÉ NO", "CONDUCEN?"), "pt-BR": ("POR QUE NÃO", "DIRIGEM?"), "fr": ("POURQUOI PAS", "DE VOITURE ?"), "de": ("WARUM KEIN", "EIGENES AUTO?"), "tr": ("NEDEN ARABA", "KULLANMIYORLAR?")}
def fit(s, w, mx):
    z = mx
    while ImageFont.truetype(FT, z).getbbox(s)[2] - ImageFont.truetype(FT, z).getbbox(s)[0] > w: z -= 2
    return ImageFont.truetype(FT, z)
def words(a, s, f, x, y, top=(255, 224, 150), low=(222, 160, 62), anchor="ls"):
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).text((x, y), s, font=f, fill=255, anchor=anchor); m = np.asarray(m, np.float32) / 255
    sh = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((7, 7))), (0, 0), 16) * 1.1, 0, .85)[..., None]; a = a * (1 - sh) + np.float32((6, 7, 10)) * sh
    b = f.getbbox("H", anchor="ls"); u = np.clip((np.arange(H) - (y + b[1])) / max(1, b[3] - b[1]), 0, 1)[:, None, None]; c = np.float32(top) * (1 - u) + np.float32(low) * u; return a * (1 - m[..., None]) + c * m[..., None]
def pic(n): return cv2.resize(cv2.imread(f"{D}/{n}.jpg")[..., ::-1], (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
def save(a, n): cv2.imwrite(f"{O}/{n}.jpg", cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
def yuz(l):
    a = np.clip(pic("yuz") * 1.12 + 3, 0, 255); p, q = TA[l]; x0, w = 1035, 845; f, g = fit(p, w, 190), fit(q, w, 210); y = 60 + int(f.size * .74); a = words(a, p, f, x0 + w / 2, y, (255, 255, 255), (222, 222, 226), "ms"); a = words(a, q, g, x0 + w / 2, y + 34 + int(g.size * .76), anchor="ms"); save(a, "sahne_yuz_" + l)
def yol(l):
    s = pic("yol"); d = 150; a = np.zeros_like(s); a[d:] = s[:H - d]; t = cv2.GaussianBlur(cv2.resize(s[:60], (W, d + 60)), (0, 0), 25); k = np.clip((np.arange(d + 60) - d) / 60, 0, 1)[:, None, None]; a[:d + 60] = t * (1 - k) + a[:d + 60] * k
    a = np.clip(a * 1.18 + 4, 0, 255); u = np.clip(1 - np.arange(H) / 330, 0, 1)[:, None, None] * .55; a = a * (1 - u) + np.float32((10, 13, 20)) * u; p = " ".join(TA[l]); f = fit(p, 1800, 210); a = words(a, p, f, W / 2, 34 + int(f.size * .78), anchor="ms"); save(a, "sahne_yol_" + l)
if __name__ == "__main__":
    for l in sys.argv[1:] or ["en"]: yuz(l); yol(l)

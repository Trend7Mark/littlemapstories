"""Covers in the approved documentary layout (as the Hasidic one): dark stone, one golden serif line, three large busts.
PLAKA=<plates> python kapak.py A B C [lang ...]  -> out/kapak/<A>_<lang>.jpg, 1280x720"""
import os, sys, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import story as S; from story import B, Cam
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = B.W, B.H; R = np.random.default_rng(4)
FONT = next(iter(glob.glob(f"{HERE}/../../**/PlayfairDisplay-Bold.ttf", recursive=True)))
T = {"A": {"en": "WHY WON'T IT STOP?"}, "B": {"en": "WHO HOLDS THE KEY?"}, "C": {"en": "HOW DID IT START?"}}
CAST = {"A": [("trump", 350, 1290), ("mojtaba_khamenei", 960, 1290), ("netanyahu", 1570, 1290)],
        "B": [("trump", 350, 1290), ("lock_closed", 960, 660), ("pezeshkian", 1570, 1290)],
        "C": [("trump", 350, 1290), ("ali_khamenei", 960, 1290), ("netanyahu", 1570, 1290)]}
def ground():                       # Iran's own mountains, turned to dark stone
    g = cv2.resize(S.Frame(Cam(53, 31, 13, 0)).a, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32).mean(-1); g = g - cv2.GaussianBlur(g, (0, 0), 60); g = cv2.GaussianBlur(g, (0, 0), 2) / g.std()
    X, Y = np.meshgrid(np.arange(W), np.arange(H)); v = np.exp(-((X - W / 2) / 900) ** 2 - ((Y - 560) / 520) ** 2); g = (24 + 30 * v) + np.clip(g, -2.5, 2.5) * (3 + 8 * v) + cv2.GaussianBlur(R.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1) * 5
    return g[..., None] * np.float32((1.05, 1., .93))
def lay(a, n, x, h):
    s = np.asarray(Image.open(f"{HERE}/sprites/{n}.png").convert("RGBA")).astype(np.float32); s[..., :3] *= s[..., 3:] / 255; bust = n != "lock_closed"; top = 286 if bust else 330
    w = round(h * s.shape[1] / s.shape[0]); s = cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(s, (0, 0), 2.2); s = np.clip(s + .55 * (s - b), 0, 255); m0 = min(h, H - top); x0 = round(x - w / 2)
    f = np.zeros((H, W, 4), np.float32); c0, c1 = max(0, x0), min(W, x0 + w); f[top:top + m0, c0:c1] = s[:m0, c0 - x0:c1 - x0]; m = np.clip(f[..., 3:] / 255, 0, 1); yy = np.arange(H, dtype=np.float32)[:, None, None]
    a = a * (1 - .55 * cv2.GaussianBlur(m, (0, 0), 26)[..., None]) + cv2.GaussianBlur(m, (0, 0), 12)[..., None] * np.float32((255, 186, 96)) * .20      # a soft shadow and a thin warm rim
    c = f[..., :3] * (.95 - .30 * np.clip((yy - 800) / 280, 0, 1) * bust); return a * (1 - m) + np.clip(c, 0, 255) * m
def words(a, t, box=1660, y=196):
    s = 230
    while ImageFont.truetype(FONT, s).getlength(t) > box or s > 196: s -= 2
    f = ImageFont.truetype(FONT, s); m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); q = t.replace("İ", "I").replace("Ğ", "G").replace("Ş", "S"); d.text((W / 2, y), q, font=f, fill=255, anchor="ms"); x0 = W / 2 - f.getlength(q) / 2
    for i, c in enumerate(t):                 # the font has no dotted capital I
        if c == "İ": cx = x0 + f.getlength(q[:i]) + f.getlength("I") / 2; d.ellipse((cx - .075 * s, y - .915 * s, cx + .075 * s, y - .765 * s), fill=255)
        if c == "Ğ": cx = x0 + f.getlength(q[:i]) + f.getlength("G") / 2; d.arc((cx - .15 * s, y - 1.02 * s, cx + .15 * s, y - .78 * s), 15, 165, fill=255, width=max(3, round(.05 * s)))      # nor a breve
        if c == "Ş": cx = x0 + f.getlength(q[:i]) + f.getlength("S") / 2; w = max(3, round(.05 * s)); d.line((cx, y - .01 * s, cx, y + .06 * s), fill=255, width=w); d.arc((cx - .1 * s, y + .03 * s, cx + .09 * s, y + .19 * s), -90, 140, fill=255, width=w)      # nor a cedilla
    m = np.asarray(m).astype(np.float32)[..., None] / 255; yy = np.arange(H, dtype=np.float32)[:, None, None]
    u = np.clip((yy - (y - .72 * s)) / (.72 * s), 0, 1); g = np.float32((250, 214, 128)) * (1 - u) + np.float32((206, 152, 62)) * u; sh = np.roll(cv2.GaussianBlur(m, (0, 0), 9), (6, 0), (0, 1))[..., None]; return a * (1 - .8 * sh) * (1 - m) + g * m
def cover(k, l="en"):
    a = ground()
    for n, x, h in CAST[k]: a = lay(a, n, x, h)
    a = words(a, T[k][l]); os.makedirs(f"{HERE}/out/kapak", exist_ok=True); cv2.imwrite(f"{HERE}/out/kapak/{k}_{l}.jpg", cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 95])
if __name__ == "__main__":
    S.load()
    K = [a for a in sys.argv[1:] if a in T] or list(T)
    for k in K:
        for l in [a for a in sys.argv[1:] if a not in T] or T[k]: cover(k, l)

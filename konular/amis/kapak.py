"""YouTube thumbnails (16:9), daylight look: python kapak.py [A-D] | diller  -> out/kapak/*.jpg (1280x720)"""
import os, sys, cv2, numpy as np
import story as S
from story import *
import lms.belgesel_sahne as Z
import story_resim as R      # the approved painted look
S.load(); D = os.path.join(OUT, "kapak"); os.makedirs(D, exist_ok=True); DARK, RED = (34, 24, 18), (178, 30, 20)
def big(f, x, y, s, size, col=DARK, anchor="l"):
    im, w = B.text(s, size, col, "play", 0); X = x - B.PAD - (0 if anchor == "l" else w / 2 if anchor == "m" else w); a = im[..., 3] if im[..., 3].max() <= 1.01 else im[..., 3] / 255.; a = np.pad(a.astype(np.float32), 60); h = np.clip(cv2.GaussianBlur(a, (0, 0), 16) * 1.5, 0, .9); g = np.dstack([h[..., None] * np.array((255, 252, 240), np.float32), h]).astype(np.float32); f.blit(g, X - 60, y - B.PAD - 60, 1); f.blit(im, X, y - B.PAD, 1); f.blit(im, X, y - B.PAD, 1)
def man(f, n, x, y, h, flip=False): c, f.c = f.c, None; R._sp0(f, n, x, y, h, 1, flip, 0); f.c = c
def save(f, n): cv2.imwrite(f"{D}/{n}.jpg", cv2.resize(f.finish(1.0), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
def fit(s, size, w): return min(size, int(size * w / B.text(s, size, DARK, "play", 0)[1]))
def no(f, x, y, r):                                          # a plain red "not allowed" ring over the car
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (x, y), r, 255, 34, cv2.LINE_AA); d = int(r * .7); cv2.line(m, (x - d, y - d), (x + d, y + d), 255, 34, cv2.LINE_AA); f.over(m, (200, 30, 22), .95)
TA = {"en": ("WHY WON'T", "THEY DRIVE?"), "es": ("¿POR QUÉ NO", "CONDUCEN?"), "pt-BR": ("POR QUE NÃO", "DIRIGEM?"), "fr": ("POURQUOI PAS", "DE VOITURE ?"), "de": ("WARUM KEIN", "EIGENES AUTO?"), "tr": ("NEDEN ARABA", "KULLANMIYORLAR?")}   # chosen: WHY WON'T THEY DRIVE?  (de: "fahren" would also mean riding)
YEL = (242, 196, 104); L1 = {"en": "WHY WON'T THEY DRIVE?", "es": "¿POR QUÉ NO CONDUCEN?", "pt-BR": "POR QUE NÃO DIRIGEM?", "fr": "POURQUOI PAS DE VOITURE ?", "de": "WARUM KEIN EIGENES AUTO?", "tr": "NEDEN ARABA KULLANMIYORLAR?"}
def A(l="en", n="A"):
    """like the Hasidic cover (the user's choice): dark studio, three faces, one golden line"""
    B.DAY[0] = False; f = Z.Dark(4.0); f.a = (f.a * .72).astype(np.uint8); s = L1[l]; z = min(200, int(200 * 1770 / B.text(s, 200, YEL, "play", 0)[1]))
    for q, x, h in (("yuz_ciftci", 296, 806), ("yuz_kadin", 957, 790), ("yuz_yasli", 1612, 800)): f.glow(x, 560, 420, (150, 112, 68), .24); R._sp0(f, q, x, 1082, h, 1, False, 0, shadow=False)
    k = np.clip((np.arange(H) - 860) / 220, 0, 1)[:, None, None]; f.a = (f.a * (1 - .72 * k)).astype(np.uint8); im, w = B.text(s, z, YEL, "play", 0); y = 20 + (200 - z) * .75
    [f.blit(im, W / 2 - w / 2 - B.PAD, y - B.PAD, 1) for _ in (0, 1)]; save(f, n); B.DAY[0] = True
def Bk(l="en", n="B"):
    f = R.Day2(S.RI + 2); man(f, "buggy", 500, 1000, 470); man(f, "car_ride", 1470, 990, 330, True); no(f, 1470, 770, 265); big(f, W / 2, 30, "WHO MADE THE RULE?", fit("WHO MADE THE RULE?", 230, 1760), DARK, "m"); save(f, n)
def C():
    f = R.Day2(S.RI + 2); man(f, "car_ride", 1250, 1010, 480); big(f, 90, 60, "HE CAN RIDE.", 190, DARK); big(f, 90, 290, "NOT", 250, RED); big(f, 90, 560, "OWN.", 250, RED); save(f, "C")
def Dk():
    f = Frame(Cam(*FARM, .62, 0), dim=.05); disc(f, *FARM, 13.4, GOLD, 1, 12, .18, 1); man(f, "buggy", 960, 760, 380); big(f, W / 2, 20, "THE HORSE", 190, DARK, "m"); big(f, W / 2, 800, "CIRCLE", 190, RED, "m"); save(f, "D")
if sys.argv[1:2] == ["diller"]:
    for l in ("es", "pt-BR", "fr", "de", "tr"): A(l, "kapak_" + l)
else:
    for g in (sys.argv[1:] or "ABCD"): {"A": A, "B": Bk, "C": C, "D": Dk}[g]()

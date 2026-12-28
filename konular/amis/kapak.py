"""YouTube thumbnails (16:9), daylight look: python kapak.py [A-D] | diller  -> out/kapak/*.jpg (1280x720)"""
import os, sys, cv2, numpy as np
import story as S
from story import *
S.load(); D = os.path.join(OUT, "kapak"); os.makedirs(D, exist_ok=True); DARK, RED = (34, 24, 18), (178, 30, 20)
def big(f, x, y, s, size, col=DARK, anchor="l"):
    im, w = B.text(s, size, col, "play", 0); X = x - B.PAD - (0 if anchor == "l" else w / 2 if anchor == "m" else w); a = im[..., 3] if im[..., 3].max() <= 1.01 else im[..., 3] / 255.; a = np.pad(a.astype(np.float32), 60); h = np.clip(cv2.GaussianBlur(a, (0, 0), 16) * 1.5, 0, .9); g = np.dstack([h[..., None] * np.array((255, 252, 240), np.float32), h]).astype(np.float32); f.blit(g, X - 60, y - B.PAD - 60, 1); f.blit(im, X, y - B.PAD, 1); f.blit(im, X, y - B.PAD, 1)
def man(f, n, x, y, h, flip=False): c, f.c = f.c, None; f.sprite(n, x, y, h, 1, flip, 0); f.c = c
def save(f, n): cv2.imwrite(f"{D}/{n}.jpg", cv2.resize(f.finish(1.0), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
def fit(s, size, w): return min(size, int(size * w / B.text(s, size, DARK, "play", 0)[1]))
def no(f, x, y, r):                                          # a plain red "not allowed" ring over the car
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (x, y), r, 255, 34, cv2.LINE_AA); d = int(r * .7); cv2.line(m, (x - d, y - d), (x + d, y + d), 255, 34, cv2.LINE_AA); f.over(m, (200, 30, 22), .95)
TA = {"en": ("WHY NO", "CARS?"), "es": ("¿POR QUÉ SIN", "COCHES?"), "pt-BR": ("POR QUE SEM", "CARROS?"), "fr": ("POURQUOI", "SANS VOITURE ?"), "de": ("WARUM", "OHNE AUTO?"), "tr": ("NEDEN", "ARABASIZ?")}
YZ = {"1": ("WHY WON'T", "THEY DRIVE?"), "2": ("WHY DO THEY", "REFUSE CARS?"), "3": ("THEY SAID NO", "TO CARS. WHY?"), "4": ("THEY REFUSE", "CARS")}      # wording options: riding is allowed, so never "refuse to ride"
def A(l="en", n="A"):
    f = Day(4, "morning"); a, b = YZ.get(l) or TA[l]; za, zb = fit(a, 230, 1130), fit(b, 330, 1130); man(f, "eli_think", 380, 1060, 980); man(f, "car_old", 1290, 1050, 390); big(f, 1290, 10, a, za, DARK, "m"); big(f, 1290, 10 + za * 1.02, b, zb, RED, "m"); save(f, n)
def Bk(l="en", n="B"):
    f = Day(4, "day"); man(f, "buggy", 520, 1010, 560); man(f, "car_ride", 1470, 1010, 470, True); no(f, 1470, 770, 265); big(f, W / 2, 30, "WHO MADE THE RULE?", fit("WHO MADE THE RULE?", 230, 1760), DARK, "m"); save(f, n)
def C():
    f = Day(4, "morning"); man(f, "car_ride", 1310, 1050, 700); big(f, 90, 60, "HE CAN RIDE.", 190, DARK); big(f, 90, 290, "NOT", 250, RED); big(f, 90, 560, "OWN.", 250, RED); save(f, "C")
def Dk():
    f = Frame(Cam(*FARM, .62, 0), dim=.05); disc(f, *FARM, 13.4, GOLD, 1, 12, .18, 1); man(f, "buggy", 960, 760, 380); big(f, W / 2, 20, "THE HORSE", 190, DARK, "m"); big(f, W / 2, 800, "CIRCLE", 190, RED, "m"); save(f, "D")
if sys.argv[1:2] == ["diller"]:
    for l in ("es", "pt-BR", "fr", "de", "tr"): A(l, "kapak_" + l)
else:
    for g in (sys.argv[1:] or "ABCD"): A(g, "Y" + g) if g in YZ else {"A": A, "B": Bk, "C": C, "D": Dk}[g]()

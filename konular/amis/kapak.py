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
def studio(l, y0=20, w1=1770, mx=200):
    B.DAY[0] = False; f = Z.Dark(4.0); f.a = (f.a * .72).astype(np.uint8); s = L1[l]; z = min(mx, int(200 * w1 / B.text(s, 200, YEL, "play", 0)[1])); return f, s, z
def line(f, s, z, y=20):
    im, w = B.text(s, z, YEL, "play", 0); y += (200 - z) * .75; [f.blit(im, W / 2 - w / 2 - B.PAD, y - B.PAD, 1) for _ in (0, 1)]
def put(f, q, x, y, h, flip=False, g=.24): f.glow(x, y - h * .62, h * .55, (150, 112, 68), g); R._sp0(f, q, x, y, h, 1, flip, 0, shadow=False)
def low(f): k = np.clip((np.arange(H) - 860) / 220, 0, 1)[:, None, None]; f.a = (f.a * (1 - .6 * k)).astype(np.uint8)
def ban(f, x, y, r, th=40):
    m = np.zeros((H, W), np.uint8); d = int(r * .707); cv2.circle(m, (x, y), r, 255, th, cv2.LINE_AA); cv2.line(m, (x - d, y - d), (x + d, y + d), 255, th, cv2.LINE_AA)
    f.over(cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 9), (10, 8, 8), .6); f.over(m, (222, 36, 26), .97)
def lit(f, x, y): f.glow(x, y, 620, (255, 226, 176), .50)
def K1(l="en", n="K1"):          # two faces, the crossed-out car between them
    f, s, z = studio(l); put(f, "yuz_ciftci", 262, 1082, 790); put(f, "yuz_yasli", 1658, 1082, 790); low(f); lit(f, 960, 700); R._sp0(f, "car_ride0", 960, 850, 262, 1, False, 0); ban(f, 960, 715, 300); line(f, s, z); save(f, n); B.DAY[0] = True
def K2(l="en", n="K2"):          # three faces behind, the car crosses in front
    f, s, z = studio(l)
    for q, x, h in (("yuz_ciftci", 330, 740), ("yuz_kadin", 960, 720), ("yuz_yasli", 1590, 735)): put(f, q, x, 990, h)
    k = np.clip((np.arange(H) - 700) / 250, 0, 1)[:, None, None]; f.a = (f.a * (1 - .85 * k)).astype(np.uint8); f.glow(960, 930, 520, (255, 226, 176), .4); R._sp0(f, "car_ride0", 960, 1050, 250, 1, False, 0); ban(f, 960, 915, 160, 26); line(f, s, z); save(f, n); B.DAY[0] = True
def K3(l="en", n="K3"):          # one big face, the car large and crossed out
    f, s, z = studio(l); put(f, "yuz_ciftci", 400, 1082, 850); low(f); lit(f, 1330, 700); R._sp0(f, "car_ride0", 1330, 890, 380, 1, True, 0); ban(f, 1330, 700, 350, 46); line(f, s, z); save(f, n); B.DAY[0] = True
FC = ("sevimli_ciftci", "sevimli_kadin", "sevimli_yasli")
def dim(f): k = np.clip((np.arange(H) - 900) / 180, 0, 1)[:, None, None]; f.a = (f.a * (1 - .45 * k)).astype(np.uint8)
def full(f, *a): B.DAY[0] = True; R._sp0(f, *a, shadow=False); B.DAY[0] = False      # full colour
def H1(l="en", n="H1"):          # the Hasidic cover: three cheerful faces, the crossed-out car in front of the middle one
    f, s, z = studio(l)
    for q, x in zip(FC, (318, 960, 1602)): f.glow(x, 640, 430, (150, 112, 68), .24); full(f, q, x, 1085, 770, 1, False, 0)
    dim(f); full(f, "sevimli_araba", 960, 1062, 165, 1, False, 0); ban(f, 960, 972, 104, 20); line(f, s, z); save(f, n); B.DAY[0] = True
def H2(l="en", n="H2"):          # the crossed-out car takes the middle seat
    f, s, z = studio(l); [(f.glow(x, 640, 430, (150, 112, 68), .24), full(f, q, x, 1085, 770, 1, False, 0)) for q, x in ((FC[0], 330), (FC[2], 1590))]; dim(f); f.glow(960, 690, 520, (255, 226, 176), .4); full(f, "sevimli_araba", 960, 815, 245, 1, False, 0); ban(f, 960, 690, 285, 42); line(f, s, z); save(f, n); B.DAY[0] = True
def spr(f, q, x, y, h, flip=False, sh=True): c, f.c = f.c, None; R._sp0(f, q, x, y, h, 1, flip, 0, shadow=sh); f.c = c
def head2(f, l, dark):
    s = L1[l]; z = min(200, int(200 * 1780 / B.text(s, 200, DARK, "play", 0)[1])); y = 14 + (200 - z) * .7
    if dark: B.DAY[0] = False; im, w = B.text(s, z, YEL, "play", 0); [f.blit(im, W / 2 - w / 2 - B.PAD, y - B.PAD, 1) for _ in (0, 1)]; B.DAY[0] = True
    else: big(f, W / 2, y, s, z, RED, "m")
def M(l="en", n="M1", dark=False, man_=True):
    """the film's own picture: the field map, the circle a horse can cover, the cars outside it"""
    f = Frame(Cam(FARM[0] + (.045 if man_ else 0), FARM[1] + .028, .66, 24), sat=1.05); cx, cy = f.c.xy(*FARM)
    if dark: f.a = np.clip(f.a.astype(np.float32) * np.float32((.40, .42, .46)), 0, 255).astype(np.uint8)
    P = np.stack([870 + 455 * np.cos(np.linspace(0, 2 * np.pi, 241)), 655 + 385 * np.sin(np.linspace(0, 2 * np.pi, 241))], -1); q = [np.round(P * 16).astype(np.int32)]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, q, 255, cv2.LINE_AA, 4)
    if dark: f.a = np.clip(f.a * (1 + 1.75 * (cv2.GaussianBlur(m, (0, 0), 4).astype(np.float32) / 255)[..., None] + .35 * (cv2.GaussianBlur(m, (0, 0), 60).astype(np.float32) / 255)[..., None]), 0, 255).astype(np.uint8)
    else: f.over(m, (255, 252, 236), .42)
    m[:] = 0; cv2.polylines(m, q, True, 255, 15, cv2.LINE_AA, 4); f.over(m, (242, 192, 92) if dark else RED, 1)
    spr(f, "farmhouse", 735, 520, 205); spr(f, "barn", 1035, 520, 190); spr(f, "buggy", 895, 890, 300)
    if dark: B.DAY[0] = False; f.glow(1610, 760, 430, (120, 150, 190), .38); B.DAY[0] = True
    spr(f, "beyaz_araba", 1622, 960, 325)
    if dark: B.DAY[0] = False; [f.glow(x, y, r, (225, 238, 255), .75) for x, y, r in ((1358, 782, 70), (1582, 786, 105))]; f.glow(300, 520, 520, (150, 112, 68), .30); B.DAY[0] = True
    spr(f, "eli_think", 262, 1362, 1130)
    head2(f, l, dark); save(f, n)
def Bk(l="en", n="B"):
    f = R.Day2(S.RI + 2); man(f, "buggy", 500, 1000, 470); man(f, "car_ride", 1470, 990, 330, True); no(f, 1470, 770, 265); big(f, W / 2, 30, "WHO MADE THE RULE?", fit("WHO MADE THE RULE?", 230, 1760), DARK, "m"); save(f, n)
def C():
    f = R.Day2(S.RI + 2); man(f, "car_ride", 1250, 1010, 480); big(f, 90, 60, "HE CAN RIDE.", 190, DARK); big(f, 90, 290, "NOT", 250, RED); big(f, 90, 560, "OWN.", 250, RED); save(f, "C")
def Dk():
    f = Frame(Cam(*FARM, .62, 0), dim=.05); disc(f, *FARM, 13.4, GOLD, 1, 12, .18, 1); man(f, "buggy", 960, 760, 380); big(f, W / 2, 20, "THE HORSE", 190, DARK, "m"); big(f, W / 2, 800, "CIRCLE", 190, RED, "m"); save(f, "D")
if sys.argv[1:2] == ["diller"]:
    for l in ("es", "pt-BR", "fr", "de", "tr"): A(l, "kapak_" + l)
else:
    for g in ((sys.argv[1:] or "ABCD") if __name__ == "__main__" else ()): {"A": A, "B": Bk, "C": C, "D": Dk, "K1": K1, "K2": K2, "K3": K3, "H1": H1, "H2": H2, "M1": M, "M2": lambda: M(n="M2", dark=True), "M3": lambda: M(n="M3", man_=False)}[g]()

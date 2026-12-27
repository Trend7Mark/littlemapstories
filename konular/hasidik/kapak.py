"""YouTube thumbnails (16:9) in the film's own look: python kapak.py  -> out/kapak/<A-E>.jpg (1280x720)"""
import os, sys, cv2, numpy as np
import story as S
from story import *
B.load(PLAKA, ["dunya", "atlantik", "avrupa", "dogu", "deu", "nyc", "ny2", "brooklyn"])
D = os.path.join(OUT, "kapak"); os.makedirs(D, exist_ok=True); YEL = (242, 196, 104)
def big(f, x, y, s, size, col=CREAM, anchor="l"):          # headline: no size cap
    im, w = B.text(s, size, col, "play", 0); f.blit(im, x - B.PAD - (0 if anchor == "l" else w / 2 if anchor == "m" else w), y - B.PAD, 1); f.blit(im, x - B.PAD - (0 if anchor == "l" else w / 2 if anchor == "m" else w), y - B.PAD, 1)
def man(f, n, x, y, h, flip=False):
    c, f.c = f.c, None; f.sprite(n, x, y, h, 1, flip, 0, shadow=not n.startswith("hat_")); f.c = c
def side(f, left=True, k=.62):                              # darker half behind the words
    u = np.clip(np.linspace(1, -.25, W), 0, 1); u = u if left else u[::-1]; f.a = np.clip(f.a * (1 - k * u[None, :, None]), 0, 255).astype(np.uint8)
def save(f, n): cv2.imwrite(f"{D}/{n}.jpg", cv2.resize(f.finish(1.0), (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
def A():
    f = Frame(Cam(-19, 60.5, 118, 18)); side(f, True, .45)
    for p in (SATU, LYUB, BOBO): f.route(p, NYC, 1, w=11, bend=.10, col=YEL); x, y = f.c.xy(*p); f.glow(x, y, 60, YEL, .8); f.dot(x, y, 1, r=15)
    x, y = f.c.xy(*NYC); f.glow(x, y, 90, YEL, .8); f.dot(x, y, 1, r=18); big(f, 90, 60, "WHY", 200); big(f, 90, 270, "BROOKLYN?", 200, YEL); man(f, "satmar_man", 930, 1070, 500); save(f, "A")
DIL = {"es": "¿QUIÉNES SON?", "pt-BR": "QUEM SÃO ELES?", "fr": "QUI SONT-ILS ?", "de": "WER SIND DIE DREI?", "tr": "ONLAR KİM?"}   # de: "WER SIND SIE?" in capitals would read "who are you?"
def Bk(txt="WHO ARE THEY?", name="B"):
    f = Dark(4.0); z = min(200, int(200 * 1690 / B.text(txt, 200, YEL, "play", 0)[1])); y0 = 26 + (200 - z) * .7; t = txt.replace("İ", "I"); big(f, W / 2, y0, t, z, YEL, "m")
    if "İ" in txt:                                             # the font has no dotted capital I: raise its full stop over the I
        w = lambda q: B.text(q, z, YEL, "play", 0)[1]; i = txt.index("İ"); big(f, W / 2 - w(t) / 2 + (w(t[:i]) + w(t[:i + 1])) / 2, y0 - z * .83, ".", z, YEL, "m")
    for n, x, h in (("hat_shtreimel", 360, 760), ("hat_spodik", 960, 800), ("hat_fedora", 1560, 740)): man(f, n, x, 1085, h)
    save(f, name)
def C():
    f = Frame(Cam(-73.96, 40.683, .25, 30)); g = Frame(Cam(27.5, 50.2, 24, 18)); f.a[:, W // 2:] = g.a[:, W // 2 - 260:W - 260]; cv2.line(f.a, (W // 2, 0), (W // 2, H), GOLD, 8)
    big(f, W / 4, 40, "BROOKLYN", 150, CREAM, "m"); big(f, W * 3 / 4, 40, "ROMANIA", 150, CREAM, "m"); man(f, "satmar_man", W / 4, 1010, 640); man(f, "traveler_man", W * 3 / 4, 1010, 640, True)
    im = np.zeros((H, W), np.uint8); cv2.rectangle(im, (W // 2 - 420, 850), (W // 2 + 420, 1040), 255, -1); f.over(im, (30, 27, 24), .92); big(f, W / 2, 838, "SAME NAME", 140, YEL, "m"); save(f, "C")
def Dk():
    f = Frame(Cam(24.6, 50.6, 25, 18), dim=.12); side(f, True, .55)
    for q in (SATU, LYUB, BOBO, BELZ, SKV, MEDZ, UMAN): x, y = f.c.xy(*q); f.glow(x, y, 70, YEL, .7); f.dot(x, y, 1, r=13)
    man(f, "hat_shtreimel", 1420, 1085, 1010); big(f, 90, 250, "THE MAP", 190); big(f, 90, 460, "BEHIND THE", 150); big(f, 90, 640, "HAT", 260, YEL); save(f, "D")
def E():
    f = Frame(Cam(-73.965, 40.684, .25, 30)); f.band(1.0, 560); big(f, 90, 50, "3 TOWNS", 190, YEL); big(f, 90, 260, "IN 1 CITY", 150)
    for n, x, t in (("satmar_man", 420, "ROMANIA"), ("lubavitch_man", 1010, "RUSSIA"), ("bobov_man", 1580, "POLAND")): man(f, n, x, 945, 560 if n != "satmar_man" else 520); big(f, x, 935, t, 96, CREAM, "m")
    save(f, "E")
if sys.argv[1:2] == ["diller"]:                                 # the chosen cover B in the other languages
    for l, t in DIL.items():
        if len(sys.argv) < 3 or l in sys.argv[2:]: Bk(t, "kapak_" + l)
    sys.exit()
for g in (sys.argv[1:] or "ABCDE"): {"A": A, "B": Bk, "C": C, "D": Dk, "E": E}[g]()

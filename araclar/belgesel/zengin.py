"""Richer documentary plates: cd <plates folder>; python zengin.py name:exaggeration ...   (needs name.npy + name.txt from karo.py)
Deep turquoise-to-navy sea, warm ochre desert, green where it is green, snow on the high ranges. Use with lms/belgesel.py RICH[0]=True."""
import os, sys, numpy as np, cv2
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boya.py")).read(); ns = {}; exec(SRC[:SRC.index("def paint(")], ns); mask = ns["mask"]
LAND = [(0, (196, 158, 98)), (150, (202, 160, 98)), (500, (196, 146, 86)), (1100, (178, 122, 72)), (1900, (156, 102, 66)), (2700, (170, 132, 104)), (3500, (226, 218, 208)), (4800, (250, 248, 244))]
GREEN = [(0, (112, 134, 66)), (300, (118, 132, 66)), (900, (132, 126, 66)), (1700, (140, 118, 68)), (2700, (160, 134, 102)), (3500, (226, 218, 208)), (4800, (250, 248, 244))]
SEA = [(0, (44, 134, 146)), (40, (30, 112, 134)), (150, (20, 90, 118)), (1200, (14, 68, 100)), (4000, (10, 48, 80)), (7000, (8, 38, 66))]
# lon, lat, half widths, strength: rough natural green (Europe, Anatolia, Levant coast, Caspian coast, Mesopotamia, Nile delta, Zagros west, Indus and Punjab, tropics)
G = [(12, 50, 32, 10, 1.), (34, 40.6, 9, 2.2, .75), (35.7, 33.7, .9, 2.6, .9), (51.5, 36.9, 4.2, .75, 1.3), (45.2, 32.9, 2.6, 2.6, .55), (31, 30.7, 1.1, .9, 1.1), (46.5, 35.2, 2.2, 2.2, .5), (73.5, 31.5, 3.6, 3.2, .9), (68.4, 26.6, 1.1, 3, .8), (45, 41.5, 5, 1.6, .9), (80, 22, 9, 9, .8), (100, 10, 26, 18, 1.), (20, 2, 22, 11, 1.), (110, 32, 16, 9, .9), (-60, -8, 20, 14, 1.), (-85, 38, 13, 11, .9), (90, 60, 80, 9, .7), (-100, 55, 40, 8, .6), (38, 9, 5, 6, .6), (140, 37, 8, 6, .9)]
def ramp(st, v): x = [a for a, _ in st]; return np.stack([np.interp(v, x, [c[i] for _, c in st]) for i in range(3)], -1).astype(np.float32)
def paint(name, ex):
    E = np.load(name + ".npy").astype(np.float32); z, X0, Y0 = map(int, open(name + ".txt").read().split()); h, w = E.shape; M, _ = mask(name, z, X0, Y0, h, w); F = 256 * 2 ** z; r = np.random.default_rng(3)
    lon = (np.arange(w) + X0 * 256) / F * 360 - 180; lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(h) + Y0 * 256) / F)))); res = 156543 / 2 ** z * np.cos(np.radians(np.clip(lat, -60, 60)))[:, None].astype(np.float32)
    y0, y1 = np.searchsorted(-lat, (-47.6, -36.3)); x0, x1 = np.searchsorted(lon, (46.2, 55.2))      # the Caspian tiles hold blocks of missing depth: shade it by distance from the shore
    if y1 > y0 and x1 > x0: E[y0:y1, x0:x1] = np.where(M[y0:y1, x0:x1] > 127, E[y0:y1, x0:x1], -np.clip(cv2.distanceTransform((M[y0:y1, x0:x1] <= 127).astype(np.uint8), cv2.DIST_L2, 5) * res[y0:y1] / 110, 3, 900))
    g = np.zeros((h, w), np.float32)
    for a, b, sx, sy, k in G: g += k * np.outer(np.exp(-((lat - b) / sy) ** 2), np.exp(-((lon - a) / sx) ** 2)).astype(np.float32)
    big = cv2.resize(r.normal(0, 1, (h // 90 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g = np.clip(g + .10 * big * (g > .08), 0, 1)[..., None]
    L = cv2.GaussianBlur(np.maximum(np.where(M > 127, E, 0), 0), (0, 0), 1.0)
    def shade(A, ex):
        gx, gy = cv2.Sobel(A, cv2.CV_32F, 1, 0) / 8 / res * ex, cv2.Sobel(A, cv2.CV_32F, 0, 1) / 8 / res * ex; a, l = np.radians(315), np.radians(42); return np.clip((np.sin(l) + np.cos(l) * (-np.sin(a) * gx + np.cos(a) * gy)) / np.sqrt(gx * gx + gy * gy + 1) / np.sin(l), .34, 1.6)
    s = .6 * shade(L, ex) + .4 * shade(cv2.GaussianBlur(L, (0, 0), 5), ex * 1.6); C = (ramp(LAND, L) * (1 - g) + ramp(GREEN, L) * g) * (1 + .045 * big[..., None]); C *= s[..., None] ** np.array((.92, 1.0, 1.10), np.float32)
    D = cv2.GaussianBlur(np.maximum(-np.where(M > 127, 0, np.minimum(E, -3)), 0), (0, 0), 3); near = cv2.GaussianBlur((M > 127).astype(np.float32), (0, 0), 10)[..., None]; O = ramp(SEA, D) * np.clip(shade(cv2.GaussianBlur(np.minimum(E, 0), (0, 0), 3), ex * .35), .86, 1.14)[..., None] * (1 + .30 * near)
    m = (cv2.GaussianBlur(M, (0, 0), .7) / 255.)[..., None].astype(np.float32); I = O * (1 - m) + C * m; n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2); I *= 1 + .028 * (n / n.std())[..., None]
    cv2.imwrite(name + ".png", np.clip(I, 0, 255).astype(np.uint8)[..., ::-1]); print(name, I.shape, flush=True)
for q in sys.argv[1:]: n, e = q.split(":"); paint(n, float(e))

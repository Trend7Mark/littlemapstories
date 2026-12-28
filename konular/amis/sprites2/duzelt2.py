"""python3 duzelt2.py <originals dir> <out dir>: three more shaved upper lips, and an air hose that reaches the floor"""
import sys, numpy as np, cv2
A, B = sys.argv[1:3]; K = 8
def lip(n, polys):          # polys: [(points in sprite pixels, skin BGR)]
    a = cv2.imread(f"{A}/{n}.png", -1); h, w = a.shape[:2]; r = np.random.default_rng(3)
    for p, c in polys:
        m = np.zeros((h * K, w * K), np.uint8); cv2.fillPoly(m, [np.int32(np.float32(p) * K)], 255, cv2.LINE_AA); m = cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), (0, 0), .55)[..., None] / 255.
        g = np.float32(c) + r.normal(0, 2.5, (h, w, 1)); a[..., :3] = np.clip(a[..., :3] * (1 - m) + g * m, 0, 255).astype(np.uint8)
    cv2.imwrite(f"{B}/{n}.png", a)
lip("couple_1700", [([(92, 56), (97, 51), (102, 50.5), (110, 50.5), (112.5, 53), (112, 56), (108, 55.6), (100, 55.6), (96, 57.5), (93, 60)], (112, 146, 200))])
lip("couple_apart", [([(66, 66), (71, 62), (76, 60.5), (79, 63), (84, 64.3), (88, 63.4), (90.5, 65), (90, 68), (86, 67.2), (83, 66), (74, 66), (70.5, 68), (67, 70)], (112, 150, 226))])
lip("family", [([(115, 56), (117.5, 52.5), (121, 51.4), (126, 50.6), (130, 51), (133.5, 54), (132.5, 57), (130, 56.6), (126, 55.2), (121, 55.4), (118.5, 57), (116.5, 59)], (128, 176, 232))])
a = cv2.imread(f"{A}/workshop.png", -1); h, w = a.shape[:2]; P = 130; o = np.zeros((h, w + 2 * P, 4), np.uint8); o[:, P:P + w] = a
hsv = cv2.cvtColor(o[..., :3], cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:h, :w + 2 * P]
z = (xx < P + 36) & (yy > 236) & (yy < 440) & ((xx < P + 22) | ((hsv[..., 1] > 70) & (hsv[..., 0] > 95) & (hsv[..., 0] < 150))); o[z] = 0                                       # the coil that ended in the air
def hose(pts):
    u = np.float32(pts); t = np.linspace(0, 1, 160); n = len(u); q = []
    for s in t * (n - 1):                                                                   # Catmull-Rom
        i = min(int(s), n - 2); f = s - i; p0, p1, p2, p3 = u[max(i - 1, 0)], u[i], u[i + 1], u[min(i + 2, n - 1)]; q.append(.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.float32(q)
L = hose([(P + 50, 232), (P + 30, 262), (P + 12, 330), (P + 4, 430), (P - 6, 530), (P - 30, 588), (P - 78, 600), (P - 112, 584), (P - 84, 568), (P - 38, 574), (P - 30, 592), (P - 70, 606), (P - 122, 596)])
S = 4; big = cv2.resize(o, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for wd, c in ((7.5, (52, 30, 24, 255)), (5, (120, 72, 54, 255)), (1.6, (168, 120, 98, 255))): cv2.polylines(big, [np.int32(L * S * 8)], False, c, max(1, int(wd * S)), cv2.LINE_AA, 3)
cv2.imwrite(f"{B}/workshop.png", cv2.resize(big, (w + 2 * P, h), interpolation=cv2.INTER_AREA))

"""Amish men shave the upper lip: paint skin over the drawn moustaches. Run once on the original cut-outs: python biyik.py <original folder>"""
import sys, cv2, numpy as np
P = {"eli_kol": [(95.5, 84), (97, 79), (101, 75), (107, 71.5), (113, 70.5), (117.4, 72.5), (118, 76), (116.5, 78.6), (110, 79), (104, 81.5), (99, 83.5), (96.5, 88)],
     "konusan": [(133, 90), (133.6, 85), (136, 82), (142, 81), (149, 80.6), (152.6, 81.5), (153, 85), (150.5, 87.4), (143, 86.8), (137, 88), (135, 91.5)],
     "elder2": [(124.5, 101), (126.5, 94), (130, 88.5), (135, 84.6), (141, 83.4), (147, 84.6), (151.6, 86), (151.8, 90), (148, 91), (140, 90.4), (133.5, 90.6), (131, 94), (128.5, 100)],
     "elder": [(133.5, 114), (136, 107), (141, 103), (147, 100.8), (158, 100.6), (164, 104), (167.5, 111), (167, 115), (163.5, 109.5), (156, 108.2), (146, 108.4), (139.5, 109.6), (137, 115)]}
SK = {"eli_kol": (104, 68, 6), "konusan": (133, 74, 5), "elder2": (122, 74, 4), "elder": (125, 92, 5)}      # where the skin colour is taken
S = 8
for n, p in P.items():
    a = cv2.imread(f"{sys.argv[1]}/{n}.png", -1); h, w = a.shape[:2]; m = np.zeros((h * S, w * S), np.uint8); cv2.fillPoly(m, [np.round((np.array(p) + .5) * S).astype(np.int32)], 255); m = cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .7)
    x, y, r = SK[n]; c = np.median(a[y - r:y + r, x - r:x + r, :3].reshape(-1, 3), 0); q = np.array(p); y0, y1 = q[:, 1].min(), q[:, 1].max()
    yy, xx = np.mgrid[0:h, 0:w]; v = np.clip((yy - y0) / (y1 - y0), 0, 1); sh = .96 + .03 * v; cx = q[:, 0].mean() + (6 if n != "elder" else 2); sh = sh - .025 * np.exp(-((xx - cx) / 1.3) ** 2) * (v < .5)      # a little shade under the nose
    f = a[..., :3].astype(np.float32); a[..., :3] = np.clip(f * (1 - m[..., None]) + c * sh[..., None] * m[..., None], 0, 255); cv2.imwrite(f"{n}.png" if len(sys.argv) < 3 else f"{sys.argv[2]}/{n}.png", a)

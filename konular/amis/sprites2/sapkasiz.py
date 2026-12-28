"""Amish men take their hats off for worship: the drawn straw hats become hair. python sapkasiz.py <original worship.png> <out>"""
import sys, cv2, numpy as np
U = 5.647; T = lambda L: np.array([(20 + x / U, (y - 480) / U) for x, y in L], np.float32)      # traced on a zoomed sheet
HAT = [T(p) for p in ([(268,650),(270,620),(300,603),(395,598),(428,530),(470,525),(565,550),(637,597),(639,650),(630,690),(675,740),(690,775),(680,813),(620,826),(545,814),(570,790),(590,750),(585,725),(550,695),(470,650),(400,636),(355,645),(345,712),(300,690)],
 [(850,580),(855,546),(890,536),(950,534),(980,484),(1040,480),(1115,515),(1150,570),(1140,605),(1125,625),(1170,680),(1120,692),(1105,665),(1080,635),(1020,590),(960,570),(925,575),(910,600),(908,645),(880,626)],
 [(1050,720),(1057,690),(1100,677),(1165,677),(1205,610),(1250,605),(1335,635),(1403,688),(1400,750),(1390,765),(1440,830),(1447,860),(1430,895),(1380,902),(1330,888),(1350,850),(1358,815),(1340,780),(1290,740),(1220,718),(1150,725),(1135,750),(1132,804),(1085,768)],
 [(1337,610),(1345,588),(1425,585),(1450,520),(1490,515),(1565,540),(1602,590),(1595,640),(1585,650),(1620,690),(1616,730),(1568,734),(1560,690),(1540,655),(1490,620),(1430,610),(1405,620),(1398,672),(1365,650)],
 [(1603,695),(1616,678),(1680,680),(1710,610),(1760,603),(1835,635),(1871,690),(1860,750),(1840,780),(1873,835),(1855,850),(1798,828),(1815,800),(1800,770),(1760,735),(1700,710),(1665,720),(1655,764),(1628,742)])]
HEAD = [((462,655),(122,86),27), ((1003,592),(104,78),25), ((1246,740),(116,88),25), ((1480,630),(86,64),25), ((1727,729),(78,58),28)]
KEEP = [T(p) for p in ([(1040,752),(1100,790),(1140,812),(1140,840),(1060,840),(1020,770)], [(1392,690),(1345,840),(1320,905),(1460,905),(1460,690)])]      # the men behind the front hat stay solid
a = cv2.imread(sys.argv[1], -1); h, w = a.shape[:2]; S = 4; big = cv2.resize(a, (w * S, h * S), interpolation=cv2.INTER_CUBIC); poly = lambda p: cv2.fillPoly(np.zeros((h * S, w * S), np.uint8), [np.round((p + .5) * S).astype(np.int32)], 255)
hat = np.zeros((h * S, w * S), np.uint8)
for p in HAT: hat |= poly(p)
hat = cv2.dilate(hat, np.ones((3, 3))); keep = np.zeros_like(hat)
for p in KEEP: keep |= poly(p)
bgr = big[..., :3].copy()
fill = cv2.inpaint(cv2.resize(bgr, (w * 2, h * 2)), cv2.resize(hat, (w * 2, h * 2), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); fill = cv2.resize(fill, (w * S, h * S)); dark = np.float32((44, 42, 40))
al = big[..., 3].astype(np.float32); H = hat > 0; K = keep > 0; bgr = bgr.astype(np.float32); bgr[H & K] = fill[H & K] * .4 + dark * .6; al[H & ~K] = 0; ring = (cv2.dilate(hat, np.ones((21, 21))) > 0) & ~H & ~K & (al < 250); al[ring] = 0
rng = np.random.default_rng(3)
for (cx, cy), (rx, ry), an in [HEAD[i] for i in (1, 3, 4, 0, 2)]:
    c = np.array((20 + cx / U + .5, (cy - 480) / U + .5)) * S; r = np.array((rx * .93, ry)) / U * S; e = np.radians(an); m = np.zeros((h * S, w * S), np.uint8); cv2.ellipse(m, (tuple(map(float, c)), (float(2 * r[0]), float(2 * r[1])), an), 255, -1, cv2.LINE_AA)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32); u = ((xx - c[0]) * np.cos(e) + (yy - c[1]) * np.sin(e)) / r[0]; v = (-(xx - c[0]) * np.sin(e) + (yy - c[1]) * np.cos(e)) / r[1]
    ang = np.arctan2(v, u + .75); st = np.interp(ang, np.linspace(-np.pi, np.pi, 170), cv2.GaussianBlur(rng.normal(0, 1, (1, 170)).astype(np.float32), (0, 0), .8)[0]); lum = 1.02 + .13 * st + .42 * np.exp(-((u + .1) / .55) ** 2 - ((v + .45) / .33) ** 2) - .35 * np.clip(u * u + v * v - .55, 0, 1)
    col = np.float32((21, 36, 45))[None, None] * np.clip(lum, .45, 2.2)[..., None]; low = np.where(u < .62, np.clip((v - .22) / .42, 0, 1), 1); k = m.astype(np.float32) / 255 * np.where(H, 1, 1 - low); k = cv2.GaussianBlur(k, (0, 0), 1.8)
    bgr = bgr * (1 - k[..., None]) + col * k[..., None]; al = np.maximum(al, k * 255)
n, lb, st_, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8)); al[np.isin(lb, [i for i in range(1, n) if st_[i, 4] < 4000])] = 0
o = np.dstack([np.clip(bgr, 0, 255), al]).astype(np.float32); o[..., :3] *= o[..., 3:] / 255; o = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:] / 255, .004); 
g = np.zeros((h, w), np.uint8)          # soft contact shadow on the floor under the benches
for p in ([(4, 262), (112, 288), (150, 270), (60, 246)], [(118, 286), (150, 286), (190, 262), (150, 255)], [(176, 296), (326, 332), (338, 306), (214, 272)]): cv2.fillPoly(g, [np.array(p, np.int32)], 255)
g = cv2.GaussianBlur(g, (0, 0), 6).astype(np.float32) / 255 * .42; A = o[..., 3] / 255; T_ = A + g * (1 - A); o[..., :3] = (o[..., :3] * A[..., None] + np.float32((16, 20, 26)) * (g * (1 - A))[..., None]) / np.maximum(T_, .004)[..., None]; o[..., 3] = T_ * 255
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).astype(np.uint8))

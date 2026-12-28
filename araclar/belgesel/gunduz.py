"""Daylight plates for the documentaries: python gunduz.py <plates folder> <out folder> name:exaggeration ...   (needs the .npy elevation next to the .png)
Green farmland, tan highlands, light teal sea. 'lanc' also gets a painted patchwork of fields (stylised, not real parcels) and is written at double size."""
import os, sys, numpy as np, cv2
D, O = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(O, exist_ok=True); SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boya.py")).read(); os.chdir(D)
ns = {}; exec(SRC[:SRC.index("def paint(")], ns); mask = ns["mask"]
LAND = [(0, (178, 203, 134)), (150, (170, 197, 125)), (350, (160, 187, 118)), (800, (182, 184, 130)), (1500, (198, 182, 144)), (2600, (222, 212, 194)), (3800, (248, 246, 240))]
SEA = [(0, (168, 214, 217)), (200, (146, 202, 211)), (1500, (118, 182, 200)), (4500, (96, 163, 188)), (7000, (84, 150, 178))]
FIELD = np.array([(166, 198, 112), (146, 184, 100), (190, 210, 130), (178, 202, 118), (228, 210, 134), (214, 196, 112), (192, 162, 118), (156, 190, 122), (204, 216, 148)], np.float32)
def ramp(st, v): x = [a for a, _ in st]; return np.stack([np.interp(v, x, [c[i] for _, c in st]) for i in range(3)], -1).astype(np.float32)
def fields(h, w, cell=92, ang=24, seed=4):
    """a quilt of fields: a turned grid, split into strips, with hedges and trees"""
    r = np.random.default_rng(seed); n = int(np.hypot(h, w)) + 200; a = np.zeros((n, n, 3), np.float32); e = np.zeros((n, n), np.uint8); T = []; y = 0
    while y < n:
        hh = int(cell * r.uniform(.6, 1.25)); x = 0
        while x < n:
            ww = int(cell * r.uniform(.8, 1.9)); k = int(r.integers(1, 4)); v = r.random() < .5
            for i in range(k):
                x0, x1, y0, y1 = (x + ww * i // k, x + ww * (i + 1) // k, y, y + hh) if v else (x, x + ww, y + hh * i // k, y + hh * (i + 1) // k)
                c = FIELD[r.integers(len(FIELD))] * r.uniform(.96, 1.04); a[y0:y1, x0:x1] = c
                if r.random() < .55:
                    for q in range(0, max(y1 - y0, x1 - x0), 7): s = (slice(y0, y1), slice(min(n, x0 + q), min(n, x0 + q + 2, x1))) if v else (slice(min(n, y0 + q), min(n, y0 + q + 2, y1)), slice(x0, x1)); a[s] *= .955
            cv2.rectangle(e, (x, y), (x + ww, y + hh), 255, 2)
            for q in range(int(r.integers(0, 5))): T.append((x + r.uniform(0, ww), y + r.choice([0, hh]), r.uniform(4, 8)))
            x += ww
        y += hh
    a = a * (1 - e[..., None] / 255. * .40) + np.array((104, 138, 78), np.float32) * (e[..., None] / 255. * .40)
    for x, y, q in T: c = (int(x), int(y)); cv2.circle(a, (c[0] + 2, c[1] + 3), int(q), (112, 142, 82), -1, cv2.LINE_AA); cv2.circle(a, c, int(q), (98, 146, 80), -1, cv2.LINE_AA); cv2.circle(a, (c[0] - 1, c[1] - 2), int(q * .55), (126, 170, 98), -1, cv2.LINE_AA)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = np.radians(ang); wob = 14 * np.sin(x / 260 + y / 410); u = (x - w / 2) * np.cos(t) + (y - h / 2) * np.sin(t) + n / 2 + wob; v = -(x - w / 2) * np.sin(t) + (y - h / 2) * np.cos(t) + n / 2 + 12 * np.sin(x / 330 - y / 290); return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def paint(name, ex):
    E = np.load(name + ".npy"); z, X0, Y0 = map(int, open(name + ".txt").read().split()); h, w = E.shape; M, _ = mask(name, z, X0, Y0, h, w); land = (cv2.GaussianBlur(M, (0, 0), .7) / 255.)[..., None].astype(np.float32); res = 156543 / 2 ** z * .72
    L = cv2.GaussianBlur(np.maximum(E, 0), (0, 0), 1.6 if name != "lanc" else 5); sea = cv2.GaussianBlur(np.maximum(-np.where(M > 127, 0, E), 0), (0, 0), 5)
    gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0) / 8 / res * ex, cv2.Sobel(L, cv2.CV_32F, 0, 1) / 8 / res * ex; s = (1 + .9 * (gx + gy) * .7) / np.sqrt(gx * gx + gy * gy + 1); s = np.clip(s, .66, 1.22)[..., None]
    c = ramp(LAND, L); r = np.random.default_rng(2); m = cv2.resize(r.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]; c *= 1 + .018 * m
    if name == "lanc": h, w = h * 2, w * 2; up = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); f = fields(h, w); c, s, land = up(c), up(s)[..., None], up(land)[..., None]; sea = up(sea); c = c * .22 + f * .78; z, X0, Y0 = z + 1, X0 * 2, Y0 * 2
    elif name == "panc": c = c * .75 + .25 * fields(h, w, 26, 24, 9)
    c = c * s; d = cv2.distanceTransform((land[..., 0] < .5).astype(np.uint8), cv2.DIST_L2, 5); o = ramp(SEA, sea); o += (np.exp(-d / 7) * 16)[..., None]
    a = np.clip(c * land + o * (1 - land), 0, 255).astype(np.uint8); cv2.imwrite(f"{O}/{name}.png", a[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2]); open(f"{O}/{name}.txt", "w").write(f"{z} {X0} {Y0}"); print(name, a.shape)
if __name__ == "__main__":
    for q in sys.argv[3:]: n, e = q.split(":"); paint(n, float(e))

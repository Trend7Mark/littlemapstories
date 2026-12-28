"""The summary Short in the approved painted look (28 Dec): words, voice and timing of short.py with sprites2 and real places.
PLAKA=<plates> python short_resim.py ozet kare t ... | video out.mp4"""
import os, sys, math, functools, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short as Q                      # sets the vertical size first
from short import *
import story_resim as R
R.S.Day = None
# a place for every part: start, name, crossfade; crop centre (0-1), picture height, top offset
PL2 = [(0, "ciftlik", 0), (dr, "yol", 1), (ru, "ciftlik", 1), (z3, "oda", 0), (rid, "yol", 1), (z4, "zemin", 0), (z5, "oda", 0), (z8, "aksam", 0)]
CROP = {"ciftlik": (.60, 1960, -30), "yol": (.60, 2500, -560), "oda": (.50, 1960, -30), "zemin": (.45, 1960, -30), "aksam": (.52, 1960, -30)}
@functools.lru_cache(8)
def pic(n):
    cx, h, y = CROP[n]; a = cv2.imread(os.path.join(R.HERE, "sprites2", n + ".jpg")); w = round(a.shape[1] * h / a.shape[0]); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)[..., ::-1]; x = int(np.clip(cx * w - W / 2 - 40, 0, w - W - 80)); return a[-y:-y + H, x:x + W + 80].astype(np.float32)
def place(n, t, t0): u = min(max(t - t0, 0), 9); z = 1 + .005 * u; a = pic(n); return cv2.warpAffine(a, np.float32([[z, 0, -40 - 3.5 * u + (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
V = np.clip((.36 - np.linspace(0, 1, H, dtype=np.float32)[:, None, None]) / .16, 0, 1) * .5 + np.exp(-((np.linspace(0, 1, H, dtype=np.float32)[:, None, None] - .755) / .035) ** 2) * .42      # light behind the headline and the captions
SPAN = [0, 1e9]                        # the shot being drawn: in a dissolve each shot keeps its own place
class Day(Z.Day):
    def __init__(s, t=0.0, kind="day"):
        s.c, s.t = None, t; q = min(max(t, SPAN[0]), SPAN[1]); j = max(i for i, p in enumerate(PL2) if q >= p[0] - .3 or not i); a, n, x = PL2[j]; a -= .15 * x; f = place(n, t, a); u = ease((t - a) / .35)
        if x and u < 1: f = f * u + place(PL2[j - 1][1], t, PL2[j - 1][0]) * (1 - u)
        g = .55 * ease((t - st) / .4); f = f * (1 - g) + np.float32((250, 244, 232)) * g if g > .01 else f
        s.a = np.clip(f * (1 - V) + np.float32((250, 247, 238)) * V + 3, 0, 255).astype(np.uint8)
    def band(s, *a, **k): pass
def _sprite(s, name, x, y, h, a=1.0, flip=False, t=0.0, **k):
    T = R.NOW[0]
    if s.c is not None:
        if name == "worship": h *= .62; y -= 14
        if name == "car_ride":
            if abs(x - W / 2) < 200: return
            h *= .72
        if name == "buggy" and T < z3: h *= .78
        if name == "farmhouse": h *= .76; y += 14
        if name == "villagers_1525": h *= 1.15
    elif name == "elder": name, h = "elder2", h * 1.03
    elif name == "choice": h *= 1.12
    elif name == "farmhouse": y -= 60
    R._sp(s, name, x, y, h, a, flip, t, **k)
Frame.sprite = _sprite; Q.Day = Day
def s1(t):
    f = Day(t); a = 1 - ease((t - dr + .05) / .3); f.sprite("eli_stand", 540, 1345, 830, a); u = eout((t - dr) / 1.6); f.sprite("car_ride", -500 + 1040 * u + 60 * max(0, t - dr - 1.6), 1375, 430, ease((t - dr) / .2) * (1 - ease((t - ru + .1) / .3)))
    head(f, t, -1, dr + .1, "Won't own", "a car", 200, 140); head(f, t, dr + .1, ru, "Will ride", "in one", 200, 140); head(f, t, ru + .05, hm, "So what's", "the rule?", 200, 140); who(f, t, "eli_think", 540, 1345, 830, ru, hm); who(f, t, "eli_kol", 540, 1345, 830, hm, z2 + .3); head(f, t, hm, z2 + .3, "He's", "Amish", 190, 150); return f
def s3(t):
    f = Day(t); f.sprite("worship", 540, 1330, 560, fade(t, z3, rid, .3, .25)); head(f, t, z3, rid, "Their churches", "drew a line", 270, 118); u = eout((t - rid) / 1.2); f.sprite("car_ride", -500 + 1040 * u + 1500 * ease((t - ow + .1) / .7) ** 2, 1375, 430, ease((t - rid) / .2) * (t < ow + .7)); f.sprite("car_old", 540, 1375, 520, ease((t - ow - .1) / .35))
    k = fade(t, rid, ow, .25, .2); f.text(W / 2, 230, "Riding in one?", 104, k, CREAM, "play", "m"); f.text(W / 2, 360, "Usually fine", 124, k * ease((t - uf) / .25), GOLD, "play", "m"); f.text(W / 2, 230, "Owning one?", 104, ease((t - ow) / .3), CREAM, "play", "m"); f.text(W / 2, 370, "No.", 200, ease((t - no) / .2), GOLD, "play", "m"); return f
Q.s1, Q.s3 = s1, s3; Q.SHOTS = [(a, {"s1": s1, "s3": s3}.get(g.__name__, g)) for a, g in Q.SHOTS]
def cover():                          # the chosen cover (kapak_sahne/uclu.py dikey): farmer and horse on dark stone
    return cv2.imread(os.path.join(R.HERE, "out", "kapak", "uclu_dikey_en.jpg"))[..., ::-1].copy()
def spans(sh):
    def wrap(i):
        a, g = sh[i]; b = sh[i + 1][0] if i + 1 < len(sh) else 1e9
        def h(t): SPAN[:] = [a + .09, b - .25]; r = g(t); SPAN[:] = [0, 1e9]; return r
        return a, h
    return [wrap(i) for i in range(len(sh))]
Q.SHOTS = spans(Q.SHOTS); Q.cover = cover; _f = Q.frame
def frame(t): R.NOW[0] = t; return _f(t)
if __name__ == "__main__":
    Q.frame = frame; src = open(os.path.join(HERE, "short.py")).read().split('if __name__ == "__main__":')[1]; Q.__dict__["__file__"] = os.path.abspath(__file__); import textwrap; exec(compile(textwrap.dedent(src), "short_main", "exec"), Q.__dict__)

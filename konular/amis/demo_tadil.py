"""Trial look for the Amish documentary: the same story.py scenes, with adult-proportion characters, a painted landscape and the real field pattern.
PLAKA=<plates> python3 demo_tadil.py kare t t ... | video t0 t1 out.mp4"""
import os, sys, math, functools, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story as S, lms.belgesel as B, lms.belgesel_sahne as Z
from lms.belgesel import W, H, Frame
B.SPR[0] = os.path.join(HERE, "sprites2")
@functools.lru_cache(1)
def _z():
    """painted landscape: the sky apart from the land, so the clouds can drift behind the hills"""
    a = cv2.resize(cv2.imread(os.path.join(HERE, "sprites2", "zemin.jpg")), (2112, 1188), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32); h, w = a.shape[:2]
    r = a[..., 0]; y0 = int(h * .355); d = cv2.GaussianBlur(r, (0, 0), 1.2)[y0:int(h * .47)] < 160; top = np.where(d.any(0), y0 + d.argmax(0), int(h * .42)); top = cv2.medianBlur(top.astype(np.float32)[None], 5)[0]
    m = np.clip((np.arange(h)[:, None] - top[None] + 1.5) / 2.5, 0, 1).astype(np.float32); sky = a.copy(); q = int(top.min()) - 4; sky[q:] = sky[q - 6:q].mean(0); sky[q - 30:] = cv2.GaussianBlur(sky[q - 30:], (0, 0), 6); return a, m, sky
PLACE = [(0, "ciftlik"), (S.A2, "yol"), (S.A3, "mutfak"), (S.A4, "ciftlik"), (S.A5, "zemin"), (S.A6, "atolye"), (S.A7, "ciftlik")]      # a place for every sentence
@functools.lru_cache(6)
def _p(n): return cv2.resize(cv2.imread(os.path.join(HERE, "sprites2", n + ".jpg")), (2112, 1188), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32)
def place(n, t, t0):
    u = t - t0; z = 1.0 + .0045 * u; w, h = 2112, 1188; A = np.float32([[z, 0, W / 2 - w / 2 * z - 5 * u + 12], [0, z, H / 2 - h / 2 * z]])
    if n != "zemin": return cv2.warpAffine(_p(n), A, (W, H), borderMode=cv2.BORDER_REFLECT)
    a, m, sky = _z(); K = A.copy(); K[0, 2] += -20 + 5 * u; k = cv2.warpAffine(m, A, (W, H))[..., None]; return cv2.warpAffine(a, A, (W, H)) * k + cv2.warpAffine(sky, K, (W, H), borderMode=cv2.BORDER_REFLECT) * (1 - k)
SZ = {"farmhouse": (.98, -70, 0), "workshop": (1.24, 120, 0), "phone_hut": (1.0, 50, 0), "eli_stand": (1.16, 70, 0 ), "car_ride": (.92, 6, 0), "power_pole": (1.08, 10, 0), "eli_think": (1.2, 110, 0)}
class Day2(Z.Day):
    def __init__(s, t=0.0, kind="day"):
        s.c, s.t = None, t; j = max(i for i, (a, _) in enumerate(PLACE) if t >= a - .1 or not i); a, n = PLACE[j]; f = place(n, t, a); u = B.ease((t - a + .1) / .45)
        if j and u < 1: f = f * u + place(PLACE[j - 1][1], t, PLACE[j - 1][0]) * (1 - u)
        s.a = np.clip(f + 4, 0, 255).astype(np.uint8)
    def sprite(s, name, x, y, h, a=1.0, *r, **k):
        if name == "telephone": return      # the empty kitchen says it
        if name == "car_ride" and s.t < S.A3 + 1: x -= 150 * max(0, s.t - S.A2 - .8)      # keeps driving
        if name == "farmhouse": a = a * (1 - B.ease((s.t - S.A6 + .1) / .35))
        if name == "eli_stand" and s.t < S.A3: x += 75; a = a * (1 - B.ease((s.t - S.A2 + .15) / .35))
        if name == "power_pole": a = a * (1 - B.ease((s.t - S.A6 + .1) / .35))
        q, dy, dx = SZ.get(name, (1.2, 80, 0)); super().sprite(name, x + dx, y + dy, h * q, a, *r, **k)
    def text(s, x, y, txt, *a, **k): super().text(x, y - 95 if txt == "Full of power tools." else y - 230 if txt in ("So what is", "the rule?") else y - 740 if y > 830 else y, txt, *a, **k)
    def rule(s, x, y, *a, **k): super().rule(x, y - 740 if y > 820 else y, *a, **k)
_sp = Frame.sprite
def _sprite(s, name, x, y, h, *a, **k):
    if s.c is not None and name == "worship": x, y, h = x - 14, y - 6, h * .60
    _sp(s, name, x, y, h, *a, **k)
Frame.sprite = _sprite
S.Day = Day2
if __name__ == "__main__": Z.main(__file__, S.OUT, S.frame, S.load, S.TOTAL)

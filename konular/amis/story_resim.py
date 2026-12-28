"""The approved look (28 Dec) of the Amish documentary: the shots, words and timing of story.py, with adult-proportion painted characters (sprites2),
a real place behind every sentence and the light map with the real field pattern (sprites2/lanc_plaka.jpg goes into $PLAKA as lanc.png).
PLAKA=<plates> python3 story_resim.py kare t t ... | video t0 t1 out.mp4"""
import os, sys, math, functools, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story as S, lms.belgesel as B, lms.belgesel_sahne as Z
from lms.belgesel import W, H, Frame, ease
NOW = [0.0]; CLK = [0.0]; B.SPR[0] = os.path.join(HERE, "sprites2")
# a place for every sentence: (start, name, crossfade inside the shot)
PLACE = [(0, "ciftlik", 0), (S.A2, "yol", 1), (S.A3, "mutfak", 1), (S.A4, "ciftlik", 1), (S.A5, "zemin", 1), (S.A6, "atolye", 1), (S.A7, "ciftlik", 1), (S.RI, "yol", 0), (S.T5, "oda", 0), (S.T8, "koy", 0), (S.T12, "oda", 0),
         (S.TP, "mutfak", 1), (S.HU, "zemin", 0), (S.RA, "mutfak", 1), (S.BT, "zemin", 1), (S.WS, "atolye", 1), (S.T16, "ciftlik", 0), (S.TV, "duvar", 1), (S.FM, "ciftlik", 1), (S.QU, "aksam", 0), (S.T17, "okul", 0), (S.LEA, "aksam", 1)]
HAZE = [(S.JA, S.AM + .5, "l", .62), (S.AM - .3, S.T9 + 1, "a", .55), (S.WS, S.T15 + 1, "r", .66), (S.STAY, S.T17 + 1, "a", .5), (S.QU - 1, S.STAY, "t", .6), (S.LEA, S.T18 + 1, "t", .6)]        # a pale veil behind longer texts
xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]; VEIL = {"a": np.ones((1, 1, 1), np.float32), "l": np.clip((.70 - xx) / .22, 0, 1), "r": np.clip((xx - .36) / .22, 0, 1), "t": np.clip((.56 - np.linspace(0, 1, H, dtype=np.float32)[:, None, None]) / .28, 0, 1)}
@functools.lru_cache(12)
def _p(n):
    if n == "duvar": a = cv2.imread(os.path.join(HERE, "sprites2", "oda.jpg")); h, w = a.shape[:2]; a = a[int(h * .22):int(h * .68), int(w * .27):int(w * .73)]
    else: a = cv2.imread(os.path.join(HERE, "sprites2", n + ".jpg"))
    return cv2.resize(a, (2112, 1188), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32)
@functools.lru_cache(1)
def _z():
    """the open meadow: the sky apart from the land, so the clouds drift behind the hills"""
    a = _p("zemin"); h, w = a.shape[:2]; r = a[..., 0]; y0 = int(h * .355); d = cv2.GaussianBlur(r, (0, 0), 1.2)[y0:int(h * .47)] < 160; top = np.where(d.any(0), y0 + d.argmax(0), int(h * .42)); top = cv2.medianBlur(top.astype(np.float32)[None], 5)[0]
    m = np.clip((np.arange(h)[:, None] - top[None] + 1.5) / 2.5, 0, 1).astype(np.float32); sky = a.copy(); q = int(top.min()) - 4; sky[q:] = sky[q - 6:q].mean(0); sky[q - 30:] = cv2.GaussianBlur(sky[q - 30:], (0, 0), 6); return a, m, sky
def place(n, t, t0):
    u = min(max(t - t0, 0), 24); z = 1.0 + .0036 * u; w, h = 2112, 1188; A = np.float32([[z, 0, W / 2 - w / 2 * z - 3.4 * u + 14], [0, z, H / 2 - h / 2 * z]])
    if n != "zemin": return cv2.warpAffine(_p(n), A, (W, H), borderMode=cv2.BORDER_REFLECT)
    a, m, sky = _z(); K = A.copy(); K[0, 2] += -20 + 5 * u; k = cv2.warpAffine(m, A, (W, H))[..., None]; return cv2.warpAffine(a, A, (W, H)) * k + cv2.warpAffine(sky, K, (W, H), borderMode=cv2.BORDER_REFLECT) * (1 - k)
_sp0 = Frame.sprite
ALIVE = {"eli_stand", "eli_think", "eli_kol", "elder", "elder2", "ruth", "girl_teen", "boy_teen", "genc_cift", "konusan", "choice", "couple_apart", "family", "villagers_1525", "couple_1700", "workshop", "singing", "worship", "leaving", "family_flee"}
def _sp(s, name, x, y, h, a=1.0, flip=False, t=0.0, shadow=True, up=0.0):
    """people breathe and shift their weight a little; the feet stay on the ground"""
    if name not in ALIVE or a <= .004: return _sp0(s, name, x, y, h, a, flip, t, shadow, up)
    if s.c is not None: h *= .88
    T = NOW[0]; ph = sum(map(ord, name)) % 7; im = B.sprite(name, int(h), flip); hh, w = im.shape[:2]; walk = name in ("leaving", "family_flee")
    k = hh * (.0042 * math.sin(T * 1.15 + ph) + .0020 * math.sin(T * .53 + ph * 2)); z = 1 + .0034 * math.sin(T * 1.7 + ph); dy = -abs(math.sin(T * 5.2)) * hh * .008 if walk else 0
    if name in ("singing", "worship", "workshop"): k *= .4
    X, Y0 = x - w / 2, y - hh + 3 + up + dy; fx, fy = X - math.floor(X), Y0 - math.floor(Y0); m = 12
    A = np.float32([[1, -k / hh, k + m + fx], [0, z, hh * (1 - z) + m + fy]]); im = cv2.warpAffine(im, A, (w + 2 * m, hh + m + 2), flags=cv2.INTER_LINEAR)
    if shadow: q = B._shadow(int(w * .8)); s.blit(q, x - w * .52, y - w * .20, a * .8)
    s.blit(im, math.floor(X) - m, math.floor(Y0) - m, a)
PEOPLE = ("eli_stand", "eli_think", "elder", "ruth", "girl_teen", "boy_teen", "villagers_1525", "couple_1700", "choice", "couple_apart", "family", "eli_kol", "elder2")
class Day2(Z.Day):
    def __init__(s, t=0.0, kind="day"):
        t = CLK[0]; s.c, s.t = None, t; j = max(i for i, p in enumerate(PLACE) if t >= p[0] - .1 - 1e-6 or not i); a, n, x = PLACE[j]; f = place(n, t, a); u = ease((t - a + .1) / .45)
        if x and u < 1: f = f * u + place(PLACE[j - 1][1], t, PLACE[j - 1][0]) * (1 - u)
        for a, b, k, v in HAZE:
            g = v * min(ease((t - a) / .6), ease((b - t) / .5))
            if g > .01: m = VEIL[k] * g; f = f * (1 - m) + np.float32((248, 245, 234)) * m
        s.a = np.clip(f + 4, 0, 255).astype(np.uint8)
    def band(s, *a, **k): pass
    def sprite(s, name, x, y, h, a=1.0, flip=False, t=0.0, **k):
        T = s.t; q, dy = (1.2, 80) if name in PEOPLE else (1.0, 0); put = lambda n, X, Y, h, a: a > .01 and _sp(s, n, X, Y, h, a, flip, t, **k)
        if name == "school": put("girl_teen", 790, 925, 318, a); name, x, y, h, q, dy = "boy_teen", 925, 932, 338, 1, 0      # two pupils; the school is painted into the place
        if T < S.T1:
            if name == "telephone": return                                             # the empty kitchen says it
            if name in ("farmhouse", "power_pole"): a *= 1 - ease((T - S.A6 + .1) / .35)
            if name == "eli_stand": x += 75; a *= 1 - ease((T - S.A2 + .15) / .35)
            if name == "car_ride": x -= 150 * max(0, T - S.A2 - .8); q, dy = .92, 6
            if name == "eli_think":
                if T > S.A7: name = "eli_kol"
                elif T > S.A4 - .2: u = ease((T - S.A4) / .4); put("eli_stand", x, y + 110, h * q, a * u); a *= 1 - u
                dy = 110
            q, dy = {"farmhouse": (.98, -70), "workshop": (1.24, 120), "phone_hut": (1.2, 70), "power_pole": (1.08, 10)}.get(name, (q, dy))
        elif S.RI - 1 < T < S.T5: q, dy = (.68, 60) if name == "car_ride" else (.86, 60)
        elif T < S.T6 and name == "worship": q, dy = 1.0, 60
        elif S.T12 - 1 < T < S.TP + 1 and name == "elder": name = "elder2"
        elif S.TP - 1 < T < S.HU + 1 and name == "telephone": x, y, h = x - 75, 455, 205
        elif S.HU - 1 < T < S.T14 and name == "farmhouse": dy = -40 if h > 400 else 20 if x < 1700 else -95; h = 215 if x > 1700 else h
        elif S.HU - 1 < T < S.T14 and name == "phone_hut": q, dy = .74, 0
        elif name == "radio_tv": x, y, h, q, dy = 1172, 512, 205, 1, 0
        elif S.T14 - 1 < T < S.T15 + 1 and name == "workshop": q, dy = 1.12, 90
        elif S.C16 - .5 < T < S.TV + 1 and name in ("boy_teen", "girl_teen") and h < 600:
            if name == "boy_teen": put("genc_cift", 985, 1010, 690, a)
            return
        elif S.FM - 1 < T < S.QU + 1:
            if name == "boy_teen": put("genc_cift", 1610, 930, 520, a)
            if name in ("boy_teen", "girl_teen"): return
            x, y, h, q, dy = (400, 930, 330, 1, 0) if name == "singing" else (1060, 930, 370, 1, 0) if name == "volleyball" else (x, y, h, q, dy)
        elif S.STAY - .2 < T < S.T17 + .5 and h < 200: q, dy = 1.1, 0
        elif S.T17 - .5 < T and name == "leaving": q, dy = 1.24, 80
        put(name, x, y + dy, h * q, a)
    def text(s, x, y, txt, size=48, *a, **k):
        T = s.t; o = y
        if T < S.T1: y = {"So what is": 130, "the rule?": 250, "Full of power tools.": 70, "At the end of the lane.": 55}.get(txt, y - 740 if y > 830 else y); x += 180 if txt == "Full of power tools." else 0
        elif S.HU < T < S.T16 and o > 830: y = 235 if o < 950 else 150
        elif S.JA < T < S.AM and o > 900: y = 205
        elif txt == "No": a = (a[0], B.GOLD) + a[2:]
        elif S.T12 < T < S.HU + .6: y = {360: 200, 510: 350, 500: 430}.get(o, o); x += 380 if txt == "It can interrupt dinner" else 0
        elif T < S.T5 and o > 830: y = 100
        elif S.T16 - .5 < T < S.C16 + .1: y = {330: 110, 440: 215, 380: 120, 500: 245}.get(o, o)
        elif S.FM - .3 < T < S.QU + .1 and o == 840: y = 250; x = {400: 400, 980: 1060, 1530: 1560}.get(x, x)
        elif S.QU - .1 < T < S.STAY + .1 and x == 880: y -= 130
        elif S.T17 - .1 < T < S.LEA + .1: y = {440: 170, 380: 130, 480: 235}.get(o, o)
        if o in (240, 340, 500) and x == 880 and a: a = (a[0] * (1 - ease((T - S.STAY + .4) / .3)),) + a[1:]
        super().text(x, y, txt, size, *a, **k)
    def glow(s, x, y, *a, **k): super().glow(x, y + 105 * (S.TV - .2 < s.t < S.FM + .3), *a, **k)      # the light on the television's glass
    def rule(s, x, y, *a, **k):
        if S.LEA < s.t < S.T18 + 1: y = 1010
        super().rule(x, y - 740 if y > 820 and s.t < S.T1 else y, *a, **k)
def _sprite(s, name, x, y, h, a=1.0, flip=False, t=0.0, **k):
    if s.c is not None:                       # on the map
        T = CLK[0]; near = S.T3 - 1 < T < S.T4 or S.T19 - 1 < T < S.T20 + 1
        if name == "worship" and near: x, y, h = x - 14, y - 6, h * .60
        if name == "worship" and h > 400: x, h = 1185, h * .74
        if name == "car_ride":
            if T < S.T4 and 700 < x < 1220: return      # the third car would slide sideways
            h *= .74
        if name == "buggy": h *= .68 if S.T15 - 1 < T < S.T16 + 1 else .74; x -= 70 * (S.T3 < T < S.T4)
        if name == "ship":                          # only on the water, not over France or Pennsylvania
            u = (x - s.c.xy(*S.PHI)[0]) / (s.c.xy(*S.PALA)[0] - s.c.xy(*S.PHI)[0]); a *= ease((u - .15) / .07) * ease((.80 - u) / .05)
        if name == "lantern": h *= .62; y -= 22
        if name == "family_flee": x, y, h = 1665, 940, 320
        if name == "elder" and flip: name, flip = "elder2", True
        if S.T11 - 1 < T < S.T12 + 1:
            if name == "ruth": return
            if name == "eli_stand": name, x, h = "konusan", 1600, 500
    _sp(s, name, x, y, h, a, flip, t, **k)
_tx = Frame.text
def _text(s, x, y, txt, size=48, a=1.0, col=B.CREAM, font="play", *r, **k):      # small labels are read on a phone too
    if txt == "usually not written down": col = B.CREAM
    if txt.startswith("Then the radio"): x, y, size = 1306, y + 34, 52      # clear of the window and the lamp
    _tx(s, x, y, txt, size * (1.3 if size <= 30 else 1.2 if size <= 40 else 1.12 if font == "gar" and size <= 56 else 1), a, col, font, *r, **k)
Frame.text = _text
Frame.sprite = _sprite; S.Day = Day2
def _held(fn, t0, t1):
    """a shot that is dissolving in or out keeps its own place and layout"""
    def g(t): CLK[0] = min(max(t, t0), t1 - 1e-3); return fn(t)
    return g
S.SHOTS[:] = [(a, _held(fn, a, S.SHOTS[i + 1][0] if i + 1 < len(S.SHOTS) else 1e9)) for i, (a, fn) in enumerate(S.SHOTS)]
def frame(t): NOW[0] = t; return S.frame(t)
if __name__ == "__main__": Z.main(__file__, S.OUT, frame, S.load, S.TOTAL)

"""How Did the 2026 Iran War Start? The Map Behind the War. Horizontal documentary (1920x1080), engine lms/belgesel.py with the RICH plates.
PLAKA=<plates> python story.py kare 3.2 41 ...  -> out/kare_<t>.jpg   |  python story.py video t0 t1 out.mp4  (4 processes)
Neutral: every claim carries its speaker; no flags or emblems, no blood; the school shot shows only the building, candles and words."""
import os, sys, json, math, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
from lms.belgesel import W, H, FPS, GOLD, CREAM, INK, ease, eout, fade, cl, Cam, Frame, zoom_path, N
B.RICH[0] = True; B.SPR[0] = os.path.join(HERE, "sprites"); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
WD = json.load(open(os.path.join(HERE, "words.json"))); LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]
def at(phrase, n=1, end=False):
    q = ["".join(c for c in w.lower() if c.isalnum()) for w in phrase.split()]
    for i in range(len(LOW) - len(q) + 1):
        if LOW[i:i + len(q)] == q:
            n -= 1
            if n == 0: return WD[i + len(q) - 1][1] if end else WD[i][0]
    raise KeyError(phrase)
TE = WD[-1][1] + .7; TOTAL = TE + 13.0
BLUE, RED, SAND = (120, 184, 226), (232, 112, 72), (216, 186, 130)          # strikes by the US and Israel, strikes by Iran and its allies
# ------------------------------------------------------------------ places
TEH, ISF, QOM, KER, MIN, NAT = (51.39, 35.69), (51.67, 32.65), (50.88, 34.64), (47.07, 34.31), (57.08, 27.11), (51.73, 33.72)
TLV, BEY, DOH, MAN, KWT, ABU, RUH, ISB, GEN, MUS = (34.80, 32.05), (35.50, 33.89), (51.45, 25.30), (50.58, 26.20), (47.98, 29.35), (54.45, 24.40), (46.70, 24.70), (73.05, 33.70), (6.14, 46.20), (58.45, 23.55)
SEA_US = (61.8, 22.4); HRM = (56.45, 26.55)
@functools.lru_cache(None)
def G(n): return B.geo(B.country(n))
NEAR = ("Iran", "Iraq", "Oman", "Qatar", "Bahrain", "Kuwait", "Saudi Arabia", "United Arab Emirates", "Israel", "Palestine", "Lebanon", "Syria", "Jordan", "Pakistan", "Turkey", "Yemen", "Afghanistan", "Turkmenistan", "Azerbaijan", "Armenia", "Egypt")
def borders(f, a=.5, col=(48, 30, 20)):
    for n in NEAR: f.outline(G(n), col, a, 2 if f.c.span < 30 else 1)
def iran(f, a, col=(206, 74, 48)): f.fill(G("Iran"), col, a, .9, 3)
# ------------------------------------------------------------------ helpers
def pins_on_top(fn):
    """place names are drawn last in a shot, so that no blast or smoke hides a letter"""
    @functools.wraps(fn)
    def g(t):
        global LATER
        LATER = []; f = fn(t); L, LATER = LATER, None
        for h, a, k in L: B.Frame.pin(h, *a, **k)
        return f
    return g
LATER = None
class Frame(B.Frame):
    def pin(s, *a, **k): LATER.append((s, a, k)) if LATER is not None else B.Frame.pin(s, *a, **k)
class Track:
    def __init__(s, *k): s.k = k
    def __call__(s, t):
        k = s.k
        if t <= k[0][0]: return Cam(*k[0][1])
        for (a, p), (b, q) in zip(k, k[1:]):
            if t < b: u = (t - a) / (b - a); d = abs(math.log(q[2] / p[2])) + 2 * math.hypot(q[0] - p[0], q[1] - p[1]) / max(p[2], q[2]); return Cam(*zoom_path(p, q, ease(u) if d > .35 else u))
        return Cam(*k[-1][1])
@functools.lru_cache(1)
def _dark():
    a = cv2.resize(B.ground(Cam(51, 30, 26, 0)), (2240, 1260), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur(a, (0, 0), 6).astype(np.float32); g = a.mean(2, keepdims=True); g = np.clip((g - 118) * 1.0 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - a.mean(2, keepdims=True)) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 800) ** 2 + ((y - H * .50) / 450) ** 2)))[..., None].astype(np.float32)
MOTE = np.random.default_rng(8).random((40, 5))
class Dark(Frame):
    """quiet studio backdrop: the same relief in deep petrol blue, drifting under a pool of light"""
    def __init__(s, t=0.0):
        s.c = None; u = .5 - .5 * math.cos(t * math.pi / 45); s.a = np.clip(cv2.warpAffine(_dark(), np.float32([[1, 0, -40 - 220 * u], [0, 1, -60 - 60 * u]]), (W, H)) * _pool(), 0, 255).astype(np.uint8)
        for a, b, c, d, e in MOTE: s.glow((a * W + t * (8 + 14 * c)) % W, (b * H - t * (5 + 9 * d)) % H, 3 + 5 * e, (255, 220, 160), .14 + .2 * e * (.5 + .5 * math.sin(t * .9 + a * 20)))
def chapter(f, t, t0, t1, big, small="", x=110, y=838, size=74):
    k = fade(t, t0, t1, .6, .45)
    if k > 0: f.c is not None and f.band(k); f.rule(x, y - 26, 90 * eout((t - t0) / .8), k); f.text(x, y - 16, big, size, k); f.text(x + 3, y + 88 + max(0, size - 74) * 1.15, small, 30, k, GOLD, "osw", "l", 3)
def who(f, t, name, x, y, h, t0, t1=1e9, flip=False, shadow=True):
    f.sprite(name, x, y, h, ease((t - t0) / .55) * ease((t1 - t) / .45), flip, t, shadow, up=(1 - eout((t - t0) / .7)) * 16)
def onmap(f, t, name, p, h, t0, t1=1e9, dx=0, dy=0, flip=False, shadow=True): x, y = f.c.xy(*p); who(f, t, name, x + dx, y + dy, h, t0, t1, flip, shadow)
def name(f, t, x, y, big, small, t0, t1=1e9, size=50): k = fade(t, t0, t1, .5, .4); f.text(x, y, big, size, k, CREAM, "play", "m"); f.text(x, y + size * 1.36, small, 25, k, GOLD, "osw", "m", 2.5)
def bez(c, a, b, u, bend):
    (x0, y0), (x1, y1) = N(*a), N(*b); d = math.hypot(x1 - x0, y1 - y0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2 * .5 + min(y0, y1) * .5 - d * bend; v = lambda q: ((1 - q) ** 2 * x0 + 2 * q * (1 - q) * mx + q * q * x1, (1 - q) ** 2 * y0 + 2 * q * (1 - q) * my + q * q * y1); P = c.nn([v(u), v(min(1, u + .01)), v(max(0, u - .01))]); return P[0], math.degrees(math.atan2(*(P[1] - P[2])[::-1]))
@functools.lru_cache(600)
def _turned(n, h, ang):
    a = B.sprite(n, h); s = int(math.hypot(*a.shape[:2])) + 4; M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), -ang, 1); M[:, 2] += (s / 2 - a.shape[1] / 2, s / 2 - a.shape[0] / 2); return cv2.warpAffine(a, M, (s, s), flags=cv2.INTER_LINEAR)
def turned(f, n, x, y, h, ang, a): im = _turned(n, int(h), int(round(ang / 2) * 2)); f.blit(im, x - im.shape[1] / 2, y - im.shape[0] / 2, a)
def strike(f, t, a, b, t0, dur=1.6, col=RED, thing="missile", bend=.16, h=None, hit=True, keep=.55, t1=1e9, w=4):
    """a line that grows from a to b with a jet, drone or missile at its head, then a flash where it lands"""
    if t < t0 or t > t1: return
    p = cl((t - t0) / dur); g = ease((t1 - t) / .5); al = g * (1 if p < 1 else keep + (1 - keep) * (1 - ease((t - t0 - dur) / 1.2))); f.route(a, b, p, col, al, bend, w)
    if thing and p < 1: (x, y), an = bez(f.c, a, b, p, bend); turned(f, thing, x, y, h or (26 if thing == "missile" else 74), an + (0 if thing == "missile" else 90), g * ease(p / .12) * ease((1 - p) / .06))
    if hit: blast(f, t, *f.c.xy(*b), t0 + dur - .05, t1=t1)
def blast(f, t, x, y, t0, h=92, t1=1e9, smoke=0):
    u = t - t0
    if u <= 0 or t > t1: return
    g = ease((t1 - t) / .5); f.glow(x, y, 120, (255, 176, 90), .55 * math.exp(-u * 1.7) * g + .13 * g)
    if smoke: f.sprite("smoke_column", x, y + 6, smoke, ease((u - .25) / .7) * g, t=t, shadow=False)
    if u < 1.1: s = h * (.55 + .5 * eout(u / .5)); f.sprite("blast_flash", x, y + s * .42, s, ease(u / .08) * (1 - ease((u - .45) / .6)) * g, shadow=False)
def wide(f, x, y, lines, t, t0, t1=1e9, size=60, col=CREAM, anchor="l", gap=1.28, font="play"):
    for i, l in enumerate(lines): f.text(x, y + i * size * gap, l, size, fade(t, t0 + i * .18, t1, .5, .4), col, font, anchor)
def ship(f, t, n, p, h, a=1.0, flip=False): x, y = f.c.xy(*p); f.sprite(n, x, y + 2 * math.sin(t * 1.3 + x), h, a, flip, t, shadow=False)
LANE = [(50.3, 28.3), (51.9, 27.0), (53.6, 26.0), (55.1, 26.15), (56.15, 26.62), (56.72, 26.42), (56.86, 25.75), (58.6, 24.9), (60.6, 23.6)]
def lane(u):
    P = np.array(LANE); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 200); k = np.ones(15) / 15; S = [np.convolve(np.pad(np.interp(q, d, P[:, i]), 7, mode="edge"), k, "valid") for i in (0, 1)]; return float(np.interp(u * d[-1], q, S[0])), float(np.interp(u * d[-1], q, S[1]))
def laneline(f, a, u0=0.0, u1=1.0, col=(240, 214, 150), w=3):
    if a > .01 and u1 > u0: P = np.array([N(*lane(u)) for u in np.linspace(u0, u1, 80)]); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(np.clip(f.c.nn(P), -4000, 6000) * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4); f.over(m, col, a)
def line(f, a, b, col, w, al):
    if al > .01: m = np.zeros((H, W), np.uint8); P = f.c.nn([N(*a), N(*b)]); cv2.polylines(m, [np.round(P * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4); f.over(m, col, al)
def label(f, p, s, size, a, col=(150, 208, 222), track=4): x, y = f.c.xy(*p); f.text(x, y - size * .7, s, size, a, col, "gar", "m", track)
def country(f, p, s, size, a): x, y = f.c.xy(*p); f.text(x, y - size * .7, s, size, a, CREAM, "play", "m", 1)
def key(f, t, t0, t1, n=2):      # who strikes in which colour
    k = fade(t, t0, t1, .5, .4); [(f.rule(1500, 72 + i * 44, 56, k, c, 5), f.text(1574, 52 + i * 44, s, 27, k, CREAM, "osw", "l", 1)) for i, (c, s) in enumerate(((BLUE, "UNITED STATES AND ISRAEL"), (RED, "IRAN AND ALLIES"))[:n])]
# ------------------------------------------------------------------ shots
D1 = at("Within days"); D2 = at("And a strip of water"); D3 = at("How did it start"); T2 = at("Iran and the United States were"); RV = at("That ended with"); NP = at("For more than twenty"); SY = at("Iran says it is"); US = at("The United States and Israel say")
T3 = at("In June 2025"); U25 = at("The United States then"); L12 = at("It lasted twelve"); T4 = at("In early 2026"); SP = at("Oman spoke"); AP = at("Washington and Tehran were"); T5 = at("Two days later")
CA = Track((-1, (52.5, 32.6, 30, 24)), (D1 - .5, (53, 32.4, 25, 24)), (D1 + 1.6, (47.5, 30.4, 42, 22)), (D2 - .3, (48, 30.2, 40, 22)), (D2 + 2.2, (56.35, 26.35, 5.4, 32)), (T2, (56.4, 26.4, 4.9, 32)))
HIT = [(TEH, TLV), (ISF, DOH), (TEH, KWT), (ISF, ABU), (KER, TLV)]
def sA(t):
    c = CA(t); f = Frame(c); far = ease((c.span - 12) / 8); borders(f, .45); q = ease((t - at("here in Iran") + .2) / .6) * far; iran(f, .38 * q); f.outline(G("Iran"), (255, 214, 150), .8 * q, 3)
    country(f, (56.6, 31.2), "Iran", 92 if c.span < 34 else 70, q); chapter(f, t, .3, D1 - .1, "28 February 2026", "THE FIRST DAY OF THE WAR")
    for i, b in enumerate((TEH, ISF)): strike(f, t, (TLV, SEA_US)[i], b, D1 + .3 + i * .3, 1.2, BLUE, "jet_top", t1=D2 + 1)
    for i, (a, b) in enumerate(HIT): strike(f, t, a, b, D1 + .8 + i * .28, 1.2, RED, t1=D2 + 1)
    near = ease((9 - c.span) / 3); country(f, (56.9, 27.42), "Iran", 58, near); country(f, (56.27, 26.02), "Oman", 48, near); label(f, (55.2, 25.95), "Strait of Hormuz", 46, near * ease((t - D2 - 1.6) / .5), (190, 236, 244), 1)
    k = near * ease((t - at("about thirty-four")) / .6); a, b = (56.51, 26.50), (56.39, 26.81); line(f, a, b, INK, 11, k * .6); line(f, a, b, (255, 224, 150), 6, k); x, y = c.xy(56.62, 26.68); f.text(x + 10, y - 60, "34 km", 84, k, GOLD)
    for i in range(4): u = .30 + .14 * i + .012 * (t - D2); ship(f, t, "tanker", lane(u), 78, near * ease((t - D2 - 1.9 - i * .15) / .5))
    return f
def sT(t):
    f = Frame(CA(t), dim=.55, sat=.8); k = ease((t - D3) / .6); f.text(W / 2, 372, "How Did the 2026 Iran War Start?", 112, k, CREAM, "play", "m"); f.rule(W / 2 - 170 * eout((t - D3 - .2) / .9), 548, 340 * eout((t - D3 - .2) / .9), k); f.text(W / 2, 576, "THE MAP BEHIND THE WAR", 44, ease((t - D3 - .4) / .6), GOLD, "osw", "m", 7); return f
def sB(t):
    f = Dark(t); g = 1 - ease((t - RV - .2) / .8); e = ease((t - RV - .2) / 1.2); dx = 190 * e
    who(f, t, "iran_delegate", 700 - dx, 880, 560, T2 + .1); who(f, t, "us_delegate", 1220 + dx, 880, 560, T2 + .2); f.rule(840, 610, 240 * eout((t - T2 - .4) / .8), g, GOLD, 4); name(f, t, 700 - dx, 900, "Iran", "", T2 + .3); name(f, t, 1220 + dx, 900, "United States", "", T2 + .4)
    f.text(W / 2, 120, "Once, close partners", 72, fade(t, T2 + .4, RV, .5, .4), CREAM, "play", "m"); who(f, t, "crowd_1979", W / 2, 850, 500, RV + .5); f.text(W / 2, 120, "1979", 150, ease((t - at("1979") + .2) / .5), GOLD, "play", "m"); f.text(W / 2, 880, "THE REVOLUTION", 30, ease((t - at("1979")) / .5), CREAM, "osw", "m", 4); return f
CC = Track((NP - .5, (52.6, 33.0, 15, 28)), (T3 + .5, (52.8, 33.0, 12.8, 28)))
def sC(t):
    f = Frame(CC(t), dim=.10 + .22 * ease((t - SY) / .6)); borders(f, .4); iran(f, .16); q = 1 - ease((t - SY) / .5); chapter(f, t, NP + .2, SY, "Iran's nuclear program", "THE BIGGEST ARGUMENT"); onmap(f, t, "nuclear_site", NAT, 300, at("this Iran's nuclear") - .2, SY + .2, 330, 60)
    for p, n, s in ((NAT, "Natanz", "l"), ((50.99, 34.88), "Fordow", "l"), (ISF, "Isfahan", "l")): f.pin(*p, t, at("this Iran's nuclear") - .1, n, "", s, q, 44)
    who(f, t, "iran_delegate", 330, 960, 600, SY); wide(f, 520, 300, ("Iran says:", "it is peaceful."), t, SY + .1, size=62); who(f, t, "us_delegate", 1600, 960, 600, US); wide(f, 1430, 560, ("The US and Israel say:", "Iran must never be able", "to build a nuclear weapon."), t, US + .2, size=54, anchor="r"); return f
CD = Track((T3 - .5, (46.5, 32.0, 32, 22)), (T4 + .5, (46.8, 32.0, 28.5, 22)))
def sD(t):
    f = Frame(CD(t)); borders(f, .45); iran(f, .24); chapter(f, t, T3 + .1, T4, "June 2025", "TWELVE DAYS OF WAR"); f.pin(*TLV, t, T3 + .4, "Israel", "", "l", 1, 50, BLUE); country(f, (56.3, 32.0), "Iran", 84, 1); A = at("Israel attacked first")
    for i, b in enumerate((TEH, NAT, KER)): strike(f, t, TLV, b, A + .1 + i * .25, 1.3, BLUE, "jet_top", .14 + .03 * i)
    for i, b in enumerate(((50.99, 34.88), NAT, ISF)): strike(f, t, (34, 41.5), b, U25 + .2 + i * .22, 1.6, BLUE, "jet_top", .10)
    X, Y = f.c.xy(34, 41.5); f.text(X + 30, Y + 20, "from the United States", 40, ease((t - U25 - .3) / .5), (190, 224, 246), "gar"); [strike(f, t, TEH, TLV, A + 2.2 + i * .5, 1.4, RED, bend=.24 + .05 * i) for i in range(2)]; f.text(1800, 850, "12 days", 118, ease((t - L12 - .4) / .5), GOLD, "play", "r"); return f
def sE(t):
    f = Dark(t); G26 = at("On February 26"); e = ease((t - AP - .1) / 1.4); dx = 130 * e; f.text(W / 2, 74, "Geneva, 26 February 2026", 74, ease((t - G26) / .6), CREAM, "play", "m"); f.text(W / 2, 184, "OMAN IN THE MIDDLE", 30, ease((t - at("with Oman")) / .5), GOLD, "osw", "m", 4)
    who(f, t, "oman_mediator", W / 2, 770, 410, at("with Oman") - .1); who(f, t, "us_delegate", 430 - dx, 940, 590, T4 + .3); who(f, t, "iran_delegate", 1490 + dx, 940, 590, T4 + .5); who(f, t, "talks_table", W / 2, 950, 330, T4 + .2)
    f.text(W / 2, 236, "“significant progress”", 56, fade(t, at("significant progress") - .1, AP + .1, .4, .4), CREAM, "gar", "m"); f.text(W / 2, 236, "still far apart", 56, ease((t - at("far apart") + .2) / .5), CREAM, "gar", "m"); return f
MO = at("On the morning"); KH = at("Iran's supreme leader"); L89 = at("He had led"); TR = at("President Donald Trump"); T6 = at("And in the southern"); C28 = [at(x) for x in ("Tehran Isfahan", "Isfahan Qom", "Qom Kermanshah", "Kermanshah Iran's")]
CF = Track((T5 - .5, (49, 31.6, 30, 22)), (MO, (49, 31.4, 28, 22)), (C28[0], (50.6, 32.8, 18, 26)), (KH + .3, (50.9, 32.9, 16, 26)), (KH + 2.0, (52.6, 34.7, 10, 28)), (TR + .5, (52.6, 34.7, 9.3, 28)))
def sF(t):
    f = Frame(CF(t), dim=.12 * ease((t - T5) / .8) + .16 * ease((t - KH) / .8)); borders(f, .45); iran(f, .22); chapter(f, t, T5 + .2, C28[0] - .1, "28 February 2026", "TWO DAYS AFTER THE TALKS", size=84); far = ease((f.c.span - 17) / 4); key(f, t, MO + .2, C28[0], 1)
    f.pin(*TLV, t, MO, "Israel", "", "l", far, 44, BLUE); S = [(TLV, TEH), (SEA_US, ISF), (TLV, KER), (SEA_US, QOM), (TLV, ISF)]
    for i, (a, b) in enumerate(S): strike(f, t, a, b, MO + 2.2 + i * .3, 1.7, BLUE, "jet_top", .12 + .02 * i, t1=KH + .4)
    for (p, n, s), t0 in zip(((TEH, "Tehran", "l"), (ISF, "Isfahan", "r"), (QOM, "Qom", "l"), (KER, "Kermanshah", "l")), C28): f.pin(*p, t, t0, n, "", s, 1, 54, RED, t1=KH + (99 if n == "Tehran" else .3)); blast(f, t, *f.c.xy(*p), t0 + .1, 120, t1=KH + .6, smoke=110)
    who(f, t, "ali_khamenei", 1430, 940, 620, KH + .3); wide(f, 1230, 440, ("Ali Khamenei",), t, KH + .5, size=70, anchor="r"); f.text(1228, 540, "IRAN'S SUPREME LEADER", 28, ease((t - KH - .7) / .5), GOLD, "osw", "r", 2.5); f.text(1230, 588, "1989 – 2026", 58, ease((t - at("since 1989")) / .5), CREAM, "gar", "r"); return f
CO, IS2, IR2, PRM = at("He also called"), at("Israel called it"), at("Iran said it was"), at("and promised to answer")
def sG(t):
    f = Dark(t); X = (330, 960, 1590); f.text(W / 2, 60, "What each side said", 66, ease((t - TR - .1) / .6), CREAM, "play", "m")
    for x, n, l, s, t0, ls in ((X[0], "trump", "Donald Trump", "PRESIDENT, UNITED STATES", TR, (("Destroy Iran's missiles.", at("destroy Iran's missiles")), ("No nuclear weapon for Iran.", at("and stop it from")), ("To Iranians: take over.", CO + .6))), (X[1], "netanyahu", "Benjamin Netanyahu", "PRIME MINISTER, ISRAEL", IS2 - .1, (("“A pre-emptive strike.”", at("a pre-emptive")),)), (X[2], "iran_delegate", "Iran", "GOVERNMENT STATEMENT", IR2 - .1, (("Not seeking a", at("not seeking a nuclear")), ("nuclear weapon.", at("not seeking a nuclear") + .3), ("We will answer.", PRM + .2)))):
        who(f, t, n, x, 690, 490, t0); name(f, t, x, 706, l, s, t0 + .2, size=44); [f.text(x, 826 + i * 62, w, 46, ease((t - q) / .4), (236, 214, 170), "gar", "m") for i, (w, q) in enumerate(ls)]
    return f
MT, UNI, WHR = at("More than one hundred and fifty"), at("United Nations investigators"), at("The White House rejected"); T7 = at("Iran answered within")
CH = Track((T6 - .5, (54.6, 29.6, 14, 26)), (T6 + 2.6, (57.0, 27.2, 5.2, 30)), (T7 + .5, (57.0, 27.2, 4.7, 30)))
def sH(t):
    f = Frame(CH(t), dim=.24 + .20 * ease((t - T6 - 2) / 1.5), sat=1 - .45 * ease((t - T6 - 2) / 1.5)); borders(f, .3); X, Y = f.c.xy(*MIN); f.pin(*MIN, t, at("Minab"), "Minab", "SOUTHERN IRAN", "r", 1, 56, RED)
    who(f, t, "school_damaged", 470, 700, 430, at("a missile hit") + .3, UNI + .1); who(f, t, "memorial", 470, 930, 230, MT, UNI + .1); k = fade(t, MT, UNI, .7, .5); f.text(1810, 720, "More than 150 people were killed.", 60, k, CREAM, "play", "r"); f.text(1810, 806, "Most of them were children.", 60, k * ease((t - at("Most of them")) / .6), CREAM, "play", "r")
    who(f, t, "un_investigator", 360, 950, 600, UNI); f.text(560, 640, "UN INVESTIGATORS", 30, ease((t - UNI - .2) / .5), GOLD, "osw", "l", 3); f.text(558, 690, "An American strike,", 60, ease((t - UNI - 1.5) / .5)); f.text(558, 767, "possibly a war crime.", 60, ease((t - at("war crime") + .5) / .5)); k = ease((t - WHR) / .5); f.text(1810, 880, "THE WHITE HOUSE", 30, k, GOLD, "osw", "r", 3); f.text(1810, 926, "rejected the report.", 60, k, CREAM, "play", "r"); return f
FI, TC, SQ, HZ, LBN = at("First Israel"), at("Then countries around"), at("This is why the war"), at("On March 2"), at("Israel bombed Beirut"); BA = at("American bases stand"); MJ = at("In Iran a new")
CI = Track((T7 - .5, (47.4, 30.0, 34, 22)), (TC, (47.4, 29.8, 32, 22)), (TC + 1.6, (50.2, 27.3, 17.5, 26)), (SQ + 1, (50.4, 27.3, 16.5, 26)), (HZ + .5, (50.6, 27.4, 15, 26)))
GULF = [(MAN, "Bahrain", "Bahrain", at("Bahrain Qatar"), "l"), (DOH, "Qatar", "Qatar", at("Qatar Kuwait"), "d"), (KWT, "Kuwait", "Kuwait", at("Kuwait The"), "l"), (ABU, "United Arab Emirates", "United Arab Emirates", at("The United Arab"), "d"), (RUH, "Saudi Arabia", "Saudi Arabia", at("Saudi Arabia This"), "l")]
BASE = [(51.32, 25.12), (50.61, 26.21), (48.08, 28.93), (54.55, 24.25), (47.58, 24.06)]; FROM = [(51.0, 28.9), (52.6, 28.0), (49.4, 31.0), (55.4, 27.4), (50.6, 29.9)]
def sI(t):
    f = Frame(CI(t)); borders(f, .5); iran(f, .34); far = ease((f.c.span - 22) / 6); near = 1 - far; country(f, (53.8, 32.6 if far > .5 else 29.9), "Iran", 80, ease(abs(2 * far - 1))); chapter(f, t, T7 + .1, TC, "Within hours", "IRAN ANSWERS"); f.pin(*TLV, t, FI - .1, "Israel", "", "l", 1, 60, t1=TC + .8)
    for i, a in enumerate((KER, TEH, ISF)): strike(f, t, a, TLV, FI - .7 + i * .3, 1.1, RED, bend=.12 + .05 * i, t1=TC + 1)
    for (p, g, n, t0, s), a in zip(GULF, FROM): f.fill(G(g), (238, 178, 88), .42 * ease((t - t0) / .5), .9, 2); strike(f, t, a, p, t0 - .5, .9, RED, h=30, keep=.35); f.pin(*p, t, t0, n, "", s, near, 46 if len(n) < 15 else 40, RED)
    k = ease((t - BA) / .6)
    for i, p in enumerate(BASE): x, y = f.c.xy(*p); j = ease((t - BA - i * .13) / .4); f.glow(x, y, 46, BLUE, .7 * j); f.rule(x - 11, y - 11, 22, j, INK, 22); f.rule(x - 8, y - 8, 16, j, BLUE, 16)
    f.rule(112, 122, 24, k, BLUE, 24); f.text(156, 102, "American bases (examples)", 44, k, CREAM, "play"); label(f, (51.2, 27.35), "The Gulf", 42, near * .9, (196, 238, 246), 2); f.text(110, 176, "Within reach of Iran's missiles", 52, ease((t - at("and many are within")) / .5)); return f
CJ = Track((HZ - .5, (36.4, 33.0, 9.5, 28)), (HZ + 2, (35.9, 33.2, 5.4, 30)), (MJ + .5, (35.9, 33.25, 4.9, 30)))
def sJ(t):
    f = Frame(CJ(t)); borders(f, .6); f.fill(G("Lebanon"), (226, 150, 78), .34, .9, 3); country(f, (35.25, 32.45), "Israel", 52, ease((t - HZ) / .6)); x, y = f.c.xy(34.95, 34.30); f.text(x, y - 30, "Lebanon", 60, ease((t - HZ) / .6), anchor="m"); chapter(f, t, HZ + .1, LBN, "2 March", "HEZBOLLAH FIRES ON ISRAEL", 1250); [strike(f, t, (35.45, 33.25), (35.05 + .12 * i, 32.75 - .05 * i), at("fired on Israel") - .5 + i * .25, .9, RED, bend=.25) for i in range(3)]
    f.pin(*BEY, t, LBN - .2, "Beirut", "", "l", 1, 64, RED); [strike(f, t, (34.75, 32.35), (35.50 + .02 * i, 33.86 - .03 * i), LBN - .2 + i * .35, 1.1, BLUE, "jet_top", .10 + .06 * i, 84) for i in range(2)]; onmap(f, t, "beirut_block", BEY, 330, LBN + .5, dx=700, dy=110); S = at("and sent troops"); x, y = f.c.xy(35.35, 33.22)
    u = ease((t - S - .1) / 2.2); who(f, t, "armored_vehicle", x - 40 + 46 * u, y + 150 - 60 * u, 120, S, flip=True); who(f, t, "soldier", x + 150 + 26 * u, y + 170 - 50 * u, 200, S + .3); who(f, t, "lebanon_family", 1560, 925, 390, S + .4); [f.text(1560, 940 + 58 * i, l, 46, ease((t - S - .5) / .5), CREAM, "play", "m") for i, l in enumerate(("Families leave", "southern Lebanon"))]; return f
T8 = at("But Iran had something")
CK = Track((MJ - .5, (52.6, 34.6, 11, 28)), (T8 + .5, (52.6, 34.6, 9.6, 28)))
def sK(t):
    f = Frame(CK(t), dim=.20); borders(f, .4); iran(f, .22); f.pin(*TEH, t, MJ, "Tehran", "", "l", 1, 54); who(f, t, "ali_khamenei", 1130, 860, 400, MJ + .3); who(f, t, "mojtaba_khamenei", 1520, 940, 600, at("Mojtaba") - .2); f.rule(1230, 640, 130 * eout((t - at("Mojtaba")) / .7), 1, GOLD, 4)
    q = ease((t - at("Mojtaba")) / .5); f.text(110, 800, "Mojtaba Khamenei", 84, q); f.text(113, 916, "THE NEW SUPREME LEADER, SON OF ALI KHAMENEI", 30, q, GOLD, "osw", "l", 2.5); return f
HZ1, FIF, NOW, CLS = at("This is the Strait"), at("about a fifth of"), at("For much of it"), at("In early March"); SHA, MNS, TRF, OIL, SAI, GAS, T9 = at("Ships were attacked"), at("Mines were laid"), at("Traffic fell"), at("Oil rose above"), at("Thousands of sailors"), at("And people far"), at("On April 7")
CL = Track((T8 - .5, (52.6, 29.5, 22, 24)), (HZ1 - .2, (55.0, 27.0, 11, 28)), (HZ1 + 1.6, (56.2, 26.45, 5.6, 32)), (at("Before the war"), (56.2, 26.45, 5.3, 32)), (FIF + .4, (54.2, 26.7, 13.5, 28)), (CLS - .4, (54.2, 26.7, 12.6, 28)), (CLS + 1.6, (56.2, 26.4, 5.8, 32)), (OIL + .5, (56.2, 26.4, 5.2, 32)))
def sL(t):
    f = Frame(CL(t)); borders(f, .5); s = f.c.span; near = ease((8.5 - s) / 2); mid = 1 - near; iran(f, .20); K = ease((t - CLS) / 1.0); chapter(f, t, T8 + .1, HZ1 - .1, "Geography", "IRAN'S OTHER WEAPON", size=96)
    country(f, (56.9, 27.42), "Iran", 64, near * ease((t - at("Iran on one")) / .4)); country(f, (56.27, 26.0), "Oman", 54, near * ease((t - at("Oman on the")) / .4)); label(f, (55.15, 26.0), "Strait of Hormuz", 50, near * ease((t - HZ1 - .5) / .5) * (1 - K), (200, 240, 246), 1)
    laneline(f, .85 * ease((t - at("Before the war")) / .6) * (1 - ease((t - TRF) / 1.2)), 0, ease((t - at("Before the war")) / 2.2)); go = min(t, CLS + .6) - T8; halt = ease((t - TRF) / 1.0)
    for i in range(11):
        u = (i / 11 + .016 * go + .004) % 1; h = 62 if s > 8.5 else 92; a = ease((t - HZ1 - 1.2 - .08 * i) / .5) * ease(u / .05) * ease((1 - u) / .05); burn = i in (4, 6) and t > SHA + .1 + .3 * (i == 6); gone = halt * (0 if burn or i % 4 == 0 else 1); ship(f, t, "tanker_smoke" if burn else ("cargo_ship" if i % 3 == 1 else "tanker"), lane(u), h * (1.5 if burn else 1), a * (1 - gone))
        if burn: x, y = f.c.xy(*lane(u)); blast(f, t, x, y - 10, SHA + .1 + .3 * (i == 6), 110)
    for i, p in enumerate(((56.35, 26.75), (56.72, 26.62), (56.05, 26.52), (56.98, 26.3), (56.55, 26.92))): onmap(f, t, "sea_mine", p, 78, MNS + i * .14, shadow=False)
    k = fade(t, FIF - .1, CLS, .5, .4); f.band(k); f.text(110, 756, "About 1/5 of the world's oil", 80, k); f.text(113, 872, "PASSED THROUGH HERE BEFORE THE WAR", 30, k, GOLD, "osw", "l", 3); [f.sprite("oil_barrel", 1290 + i * 118, 236, 170, k * ease((t - FIF - .1 * i) / .4) * (1 if i == 0 else .28), t=0) for i in range(5)]; f.text(1810, 262, "For much of it, no other way out", 52, fade(t, NOW, CLS, .5, .4), CREAM, "gar", "r")
    q = ease((t - CLS - 1.0) / .5); chapter(f, t, CLS + .1, OIL, "Early March: closed", "DECLARED BY IRAN"); x, y = f.c.xy(56.62, 26.35); f.sprite("lock_closed", 1560, 470, 300, q, t=t); f.text(1560, 490, "Traffic: almost nothing", 46, ease((t - TRF) / .5), CREAM, "play", "m"); return f
def sM(t):
    f = Dark(t); k = fade(t, OIL, SAI, .4, .4); P = np.array([(980, 760), (1090, 742), (1180, 752), (1270, 700), (1360, 590), (1450, 470), (1540, 380), (1640, 330)], float); u = ease((t - OIL - .1) / 1.6); n = max(2, int(u * 100)); q = np.linspace(0, len(P) - 1, 100)[:n]; Q = np.stack([np.interp(q, range(len(P)), P[:, i]) for i in (0, 1)], -1); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(Q * 16).astype(np.int32)], False, 255, 9, cv2.LINE_AA, 4); f.over(m, RED, k); f.glow(*Q[-1], 60, RED, .7 * k)
    who(f, t, "oil_barrel", 560, 830, 520, OIL - .1, SAI); f.text(1310, 150, "More than $100", 110, k * ease((t - at("one hundred dollars")) / .4), GOLD, "play", "m"); f.text(1310, 800, "A BARREL OF OIL", 32, k, CREAM, "osw", "m", 4); return f
CN = Track((SAI - .5, (52.2, 27.0, 13.5, 26)), (GAS + .5, (52.3, 27.0, 12.2, 26)))
WAITS = [(49.6, 28.9), (50.5, 28.0), (51.4, 27.3), (50.9, 26.9), (52.4, 26.6), (53.3, 26.2), (52.3, 25.7), (54.2, 25.6), (53.3, 25.2), (54.9, 26.0), (49.9, 27.7), (52.9, 27.0)]
def sN(t):
    f = Frame(CN(t)); borders(f, .5); iran(f, .16)
    for i, p in enumerate(WAITS): ship(f, t, ("tanker", "cargo_ship")[i % 3 == 1], p, 66, ease((t - SAI + .2 - .05 * i) / .4), i % 2 == 1)
    onmap(f, t, "lock_closed", HRM, 120, SAI, shadow=False, dy=50); who(f, t, "sailor_wait", 220, 960, 480, SAI + .1); who(f, t, "sailor_older", 1790, 960, 470, SAI + .3); f.band(ease((t - SAI) / .5)); f.text(W / 2, 880, "Thousands of sailors, stuck inside the Gulf", 56, ease((t - SAI - .2) / .5), CREAM, "play", "m"); return f
def sO(t):
    f = Dark(t); who(f, t, "driver_pump", 660, 930, 680, GAS); wide(f, 1080, 420, ("Far from any battlefield,", "people felt the war", "at the gas station."), t, GAS + .4, size=66); return f
PB, COV, NOT, NXT, T10 = at("But there was a problem"), at("Pakistan and Iran said"), at("Israel and the United States said it did"), at("The next day"), at("American and Iranian officials")
CP = Track((T9 - .5, (62, 31.5, 33, 22)), (PB + .5, (62.5, 31.6, 30, 22)))
def sP(t):
    f = Frame(CP(t)); borders(f, .45); iran(f, .18); f.pin(*ISB, t, at("Pakistan's prime"), "Islamabad", "PAKISTAN", "l", 1, 52); chapter(f, t, T9 + .1, PB, "7 April", "A TWO-WEEK CEASEFIRE", size=90); who(f, t, "sharif", 1000, 960, 520, at("Shehbaz") - .2); name(f, t, 1290, 860, "Shehbaz Sharif", "PRIME MINISTER, PAKISTAN", at("Shehbaz"), size=46); return f
def sQ(t):
    f = Dark(t); f.text(W / 2, 90, "Does the ceasefire cover Lebanon?", 78, ease((t - PB - .1) / .6), CREAM, "play", "m"); f.rule(959, 270, 3, ease((t - PB) / .6) * .7, GOLD, 640)
    who(f, t, "sharif", 330, 800, 480, COV); who(f, t, "iran_delegate", 650, 800, 480, COV + .3); f.text(490, 830, "Pakistan and Iran", 48, ease((t - COV) / .5), CREAM, "play", "m"); f.text(490, 906, "It does.", 64, ease((t - at("it covered Lebanon")) / .4), GOLD, "gar", "m")
    who(f, t, "netanyahu", 1270, 800, 480, NOT); who(f, t, "us_delegate", 1590, 800, 480, NOT + .3); f.text(1430, 830, "Israel and the United States", 48, ease((t - NOT) / .5), CREAM, "play", "m"); f.text(1430, 906, "It does not.", 64, ease((t - at("it did not")) / .4), GOLD, "gar", "m"); return f
CR = Track((NXT - .5, (35.9, 33.3, 5.2, 30)), (T10 + .5, (35.9, 33.35, 4.8, 30)))
def sR(t):
    f = Frame(CR(t), dim=.12); borders(f, .6); f.fill(G("Lebanon"), (226, 150, 78), .30, .9, 3); x, y = f.c.xy(34.95, 34.30); f.text(x, y - 30, "Lebanon", 60, 1, anchor="m"); f.pin(*BEY, t, NXT, "Beirut", "", "l", 1, 58, RED); chapter(f, t, NXT + .1, T10, "The next day", "ISRAEL STRIKES LEBANON", 1240)
    for i, p in enumerate((BEY, (35.58, 33.55), (36.15, 33.95), (35.45, 33.3))): strike(f, t, (34.75, 32.35), p, NXT + .5 + i * .3, 1.2, BLUE, "jet_top", .1 + .03 * i, 84); X, Y = f.c.xy(*p); blast(f, t, X + 16, Y, NXT + 1.7 + i * .3, 100, smoke=118)
    return f
B13, LK2, T11 = at("On April 13"), at("So now there were"), at("On June 17"); HR21 = at("After about twenty-one"); IH, AH = at("Iran was holding back"), at("And America was holding")
def sS(t):
    f = Dark(t); e = ease((t - at("they left without")) / 1.3); f.text(W / 2, 74, "Islamabad", 82, ease((t - T10) / .5), CREAM, "play", "m"); who(f, t, "talks_table", W / 2, 900, 430, T10 + .1); who(f, t, "us_delegate", 400 - 150 * e, 940, 580, T10 + .2); who(f, t, "iran_delegate", 1520 + 150 * e, 940, 580, T10 + .4)
    f.text(W / 2, 260, "21 hours", 130, ease((t - HR21) / .5), GOLD, "play", "m"); f.text(W / 2, 430, "no deal", 66, ease((t - at("without a deal") + .1) / .4), CREAM, "gar", "m"); return f
CT = Track((B13 - .5, (57.0, 26.0, 14, 26)), (LK2 - .3, (57.4, 25.6, 11, 28)), (T11 + .5, (57.4, 25.6, 9.8, 28)))
def locks(f, t, a, b, o=0.0, h=150):
    for p, q, dx in ((HRM, a, 0), ((58.95, 24.55), b, 0)): x, y = f.c.xy(*p); f.glow(x, y - h / 2, h, GOLD, .35 * q); f.sprite("lock_closed", x, y + h * .4, h, q * (1 - o), t=t, shadow=False); f.sprite("lock_open", x, y + h * .4, h * 1.08, q * o, t=t, shadow=False)
def sU(t):
    f = Frame(CT(t)); borders(f, .5); iran(f, .24); country(f, (57.6, 28.0), "Iran", 66, 1); country(f, (57.3, 23.5), "Oman", 54, .9 * (1 - ease((t - LK2 + .6) / .5))); chapter(f, t, B13 + .1, LK2, "13 April: the blockade", "UNITED STATES NAVY, IRAN'S PORTS"); q = 1 - ease((t - LK2) / .5) * .35
    for i, p in enumerate(((58.0, 24.75), (59.7, 23.9), (60.3, 24.45), (61.2, 24.2))): ship(f, t, "destroyer", p, 84, ease((t - B13 - .3 - i * .2) / .5) * q, i % 2 == 0)
    [ship(f, t, "tanker", p, 62, ease((t - B13) / .5) * q) for p in ((56.62, 26.97), (57.3, 25.35), (54.6, 26.35), (53.6, 25.9), (54.2, 25.4))]; line(f, (57.2, 24.9), (61.6, 24.95), BLUE, 5, .85 * ease((t - at("began to blockade")) / .7)); locks(f, t, ease((t - LK2 - .2) / .5), ease((t - LK2 - .7) / .5))
    f.band(ease((t - LK2) / .5)); f.text(110, 850, "Two locks, one water", 84, fade(t, LK2 + .1, IH, .5, .3)); x, y = f.c.xy(*HRM); k = ease((t - IH) / .5); f.text(110, 830, "Iran holds back the Gulf's ships.", 60, k); k = ease((t - AH) / .5); f.text(110, 920, "America holds back Iran's.", 60, k, (170, 214, 242)); return f
DL = [at("Stop fighting"), at("End the blockade"), at("Open the strait"), at("And take sixty")]; L3, T12 = at("It lasted three weeks"), at("Before June was over")
def sV(t):
    f = Dark(t); g = 1 - ease((t - L3) / .5); f.text(W / 2, 70, "17 June 2026", 82, ease((t - T11) / .5) * g, CREAM, "play", "m"); who(f, t, "trump", 330, 860, 560, at("Trump and Iran's") - .1, L3 + .3); name(f, t, 330, 880, "Donald Trump", "UNITED STATES", at("Trump and Iran's"), L3 + .2, 44); who(f, t, "pezeshkian", 1590, 860, 560, at("Masoud") - .4, L3 + .3); name(f, t, 1590, 880, "Masoud Pezeshkian", "PRESIDENT, IRAN", at("Masoud") - .2, L3 + .2, 44)
    s = 1 - ease((t - DL[0] + .1) / .4); f.sprite("document_pen", W / 2, 800, 500, ease((t - at("signed a memorandum") + .3) / .5) * s, t=t)
    for i, (w, t0) in enumerate(zip(("Stop fighting", "End the blockade", "Open the strait", "60 days to settle the rest"), DL)): k = ease((t - t0) / .35) * g; f.rule(600, 330 + i * 118, 26, k, GOLD, 5); f.text(646, 300 + i * 118, w, 58, k)
    k = ease((t - L3) / .4); f.sprite("document_torn", W / 2, 740, 480, k, t=t); f.text(W / 2, 800, "Three weeks", 100, k, GOLD, "play", "m"); return f
UB, IA, EJ, E80, IF2, TO, BB, T13 = at("The United States blamed"), at("Iran accused America"), at("In early July"), at("The United States hit more"), at("Iran fired at American"), at("Trump said the ceasefire"), at("Days later the blockade"), at("No one agrees")
CW = Track((T12 - .5, (56.0, 26.5, 9.5, 28)), (EJ - .4, (55.6, 26.6, 8.8, 28)), (EJ + 1.4, (53.4, 27.6, 15.5, 26)), (TO, (53.4, 27.6, 14.6, 26)), (BB + 1.0, (57.0, 25.9, 11, 28)), (T13 + .5, (57.0, 25.9, 10.4, 28)))
TG = [(56.3, 27.2), (54.9, 26.95), (52.5, 27.6), (50.9, 28.95), (56.0, 27.0), (57.8, 25.65), (53.5, 28.6), (51.7, 29.7), (49.2, 30.5), (54.3, 30.1), (52.6, 31.2), (58.0, 27.3)]
def sW(t):
    f = Frame(CW(t)); borders(f, .5); iran(f, .24); chapter(f, t, T12 + .1, EJ, "Late June", "SHIPS ATTACKED AGAIN"); chapter(f, t, EJ + .1, TO, "Early July", "THE AGREEMENT BREAKS")
    for i, u in enumerate((.42, .50, .60)): p = lane(u); b = i != 1; ship(f, t, "tanker_smoke" if b and t > T12 + .9 + .3 * i else "tanker", p, 130 if b and t > T12 + .9 + .3 * i else 84, 1 - ease((t - EJ - .4) / .6)); b and blast(f, t, *f.c.xy(*p), T12 + .9 + .3 * i, 120, t1=EJ + .5)
    [strike(f, t, (59.6, 24.0), p, at("and struck back") - .2 + i * .25, .9, BLUE, "missile", t1=EJ + .6, h=30) for i, p in enumerate(TG[:2])]; k = fade(t, IA, EJ, .5, .4); f.text(110, 110, "Iran: America broke the agreement.", 52, k, CREAM, "play"); k = fade(t, UB, IA, .4, .3); f.text(110, 110, "United States: Iran is to blame.", 52, k, CREAM, "play")
    for i, p in enumerate(TG): blast(f, t, *f.c.xy(*p), E80 + .1 + i * .13, 104, t1=TO + .8, smoke=84 if i % 2 else 0)
    f.text(1810, 800, "80+ targets hit", 80, fade(t, at("more than eighty"), IF2, .4, .3), (170, 214, 242), "play", "r"); [strike(f, t, a, b, IF2 + .2 + i * .3, 1.1, RED, t1=TO + .6, h=30) for i, (a, b) in enumerate((((51.0, 28.9), MAN), ((49.4, 31.0), KWT)))]; f.pin(*MAN, t, IF2 + .8, "Bahrain", "", "l", 1, 46, RED, t1=TO + .5); f.pin(*KWT, t, IF2 + 1.2, "Kuwait", "", "l", 1, 46, RED, t1=TO + .5)
    f.band(ease((t - TO) / .5)); who(f, t, "trump", 330, 960, 520, TO, T13 + .2); f.text(520, 800, "Trump: the ceasefire is over.", 50, ease((t - TO - .2) / .5)); [ship(f, t, "destroyer", p, 84, ease((t - BB - .2 - i * .15) / .5), i % 2 == 0) for i, p in enumerate(((57.95, 24.65), (59.9, 24.1), (61.0, 24.35)))]; locks(f, t, ease((t - BB) / .5), ease((t - BB - .3) / .5)); f.text(521, 876, "Days later, the blockade was back.", 48, ease((t - BB) / .5), CREAM, "play"); return f
C1, C2, C3, C4, C5, C6, C7, T14 = at("In Iran the health"), at("One human rights"), at("In Lebanon the health"), at("Israel has lost"), at("and the United States more than"), at("People have also"), at("And in the first weeks"), at("As of December")
def sX(t):
    f = Dark(t); f.a = (f.a * .78).astype(np.uint8); f.text(1180, 74, "Death toll estimates vary by source", 62, ease((t - T13 - .1) / .7), CREAM, "play", "m"); who(f, t, "candle_woman", 270, 940, 560, T13 + .1)
    for i, (p, n, s, t0) in enumerate((("Iran", "about 3,500", "HEALTH MINISTRY", C1), ("", "more than 7,000", "ONE HUMAN RIGHTS GROUP", C2), ("Lebanon", "more than 4,000", "HEALTH MINISTRY", C3), ("Israel", "about 70", "", C4), ("United States", "more than 20", "", C5))): k = ease((t - t0) / .5); y = 220 + i * 124; f.rule(560, y + 98, 1240, .30 * k, GOLD, 1); f.text(560, y, p, 56, k); f.text(960, y, n, 56, k, GOLD); f.text(1800, y + 26, s, 24, k, CREAM, "osw", "r", 2)
    f.text(1180, 880, "Also: the Gulf countries, Iraq, and ships at sea", 50, ease((t - C6) / .6), CREAM, "gar", "m"); return f
CY = Track((C7 - .5, (44.5, 33.2, 27, 22)), (T14 + .5, (44.6, 33.2, 25, 22)))
def sY(t):
    f = Frame(CY(t), dim=.10); borders(f, .5); iran(f, .22, (214, 132, 76)); f.fill(G("Lebanon"), (226, 150, 78), .5, .9, 3); x, y = f.c.xy(*TEH); u = t - C7; who(f, t, "iran_family", x + 110 - 9 * u, y + 330, 430, C7 + .2); x, y = f.c.xy(*BEY); who(f, t, "lebanon_family", x - 40 + 5 * u, y - 14, 370, C7 + .4, flip=True); f.pin(*BEY, t, C7 + .4, "Lebanon", "", "r", 1, 54); a = f.c.xy(*TEH); f.text(a[0] + 150, a[1] + 336, "Iran", 54, ease((t - C7 - .2) / .5), anchor="m"); f.band(1); f.text(W / 2, 920, "Millions had to leave their homes", 74, ease((t - at("millions of people") + .1) / .6), CREAM, "play", "m"); return f
TK, BL, WP, IQ, T15, MU, WHO, T16 = at("Tankers are still"), at("The American blockade is"), at("Washington has proposed"), at("Iran says the blockade"), at("Ten months ago"), at("Today much of it"), at("And on who gets"), at("This story is still")
CZ = Track((T14 - .5, (57.4, 25.9, 12, 28)), (WP, (57.4, 25.9, 11, 28)), (T15 + .5, (57.4, 25.9, 10.6, 28)))
def sZ(t):
    g = ease((t - WP) / .6); f = Frame(CZ(t), dim=.40 * g); borders(f, .5); iran(f, .22); chapter(f, t, T14 + .1, WP - .1, "28 December 2026", "THE WAR IS NOT OVER", size=90)
    for i, u in enumerate((.40, .62)): p = lane(u); b = t > TK + .1 + .4 * i; ship(f, t, "tanker_smoke" if b else "tanker", p, 140 if b else 88, 1 - .5 * g); blast(f, t, *f.c.xy(*p), TK + .1 + .4 * i, 120, t1=WP + .4)
    [ship(f, t, "destroyer", p, 88, ease((t - BL + .1 - i * .12) / .5) * (1 - .5 * g), i % 2 == 0) for i, p in enumerate(((57.95, 24.65), (59.9, 24.1), (61.0, 24.35)))]
    who(f, t, "us_delegate", 330, 960, 580, WP); wide(f, 520, 330, ("Washington:", "direct talks."), t, WP + .2, size=62); who(f, t, "iran_delegate", 1590, 960, 580, IQ); wide(f, 1400, 600, ("Iran:", "first, end the blockade", "and the sanctions."), t, IQ + .1, size=56, anchor="r"); return f
CV = Track((T15 - .5, (52.4, 33.2, 16, 26)), (MU - .6, (52.6, 33.0, 14.5, 26)), (MU + 2.0, (56.6, 26.4, 7.5, 30)), (T16 - .2, (56.8, 26.2, 7.0, 30)), (T16 + 2.4, (51, 30.2, 34, 22)), (TOTAL + 1, (51, 30.2, 30, 22)))
def sLast(t):
    e = ease((t - T16) / 1.5); f = Frame(CV(t), dim=.12 * e); borders(f, .45); iran(f, .24); near = ease((9.5 - f.c.span) / 2); onmap(f, t, "nuclear_site", NAT, 330, T15 + .2, MU + .2, 150, 80); f.text(110, 850, "It began with a question about nuclear weapons.", 60, fade(t, T15 + 1.2, MU, .5, .4)); label(f, (55.3, 25.95), "Strait of Hormuz", 50, near, (200, 240, 246), 1)
    q = ease((t - MU - 1.6) / .5) * near; x, y = f.c.xy(56.75, 26.5); o = ease((t - at("open it")) / .5) * .0; f.glow(x, y - 60, 190, GOLD, .35 * q); f.sprite("lock_closed", x, y + 90, 250, q, t=t, shadow=False); f.text(110, 850, "Who gets to open it?", 88, fade(t, WHO, T16, .4, .3))
    k = ease((t - T16 - .3) / .6); f.band(k); f.text(W / 2, 800, "This story is still changing.", 76, k, CREAM, "play", "m"); f.text(W / 2, 912, "INFORMATION AS OF 28 DECEMBER 2026", 32, ease((t - at("So check the date")) / .5), GOLD, "osw", "m", 4); return f
def slot(f, x, y, r, a):
    x0, y0, x1, y1 = f.roi(x - r - 6, y - r - 6, x + r + 6, y + r + 6); q = f.a[y0:y1, x0:x1]; c = (int((x - x0) * 16), int((y - y0) * 16)); o = q.copy(); cv2.circle(o, c, int(r * 16), (12, 22, 30), -1, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - .6 * a, o, .6 * a, 0); o = q.copy(); cv2.circle(o, c, int(r * 16), GOLD, 3, cv2.LINE_AA, 4); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def panel(f, x, y, w, h, a):
    q = f.a[y - 6:y + h + 6, x - 6:x + w + 6]; o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), (12, 22, 30), -1); q[:] = cv2.addWeighted(q, 1 - .6 * a, o, .6 * a, 0); o = q.copy(); cv2.rectangle(o, (6, 6), (6 + w, 6 + h), GOLD, 3, cv2.LINE_AA); q[:] = cv2.addWeighted(q, 1 - a, o, a, 0)
def sEnd(t):
    f = Frame(CV(t), dim=.45, sat=.85); borders(f, .25); a = ease((t - TE - .3) / .8); f.text(130, 92, "Thank you for watching", 76, a); f.rule(133, 204, 170 * eout((t - TE - .4) / .9), a); b = ease((t - TE - .8) / .8); f.text(130, 262, "WATCH NEXT", 38, b, GOLD, "osw", "l", 5); panel(f, 130, 330, 896, 504, b); f.text(1450, 262, "SUBSCRIBE", 38, b, GOLD, "osw", "m", 5); slot(f, 1450, 560, 190, b)
    f.text(W / 2, 915, "Sources and dates are in the description.", 50, ease((t - TE - 1.6) / .7), CREAM, "gar", "m"); return f
SHOTS = [(0, sA), (D3 - .1, sT), (T2 - .1, sB), (NP - .1, sC), (T3 - .1, sD), (T4 - .1, sE), (T5 - .15, sF), (TR - .15, sG), (T6 - .15, sH), (T7 - .1, sI), (HZ - .15, sJ), (MJ - .15, sK), (T8 - .15, sL), (OIL - .1, sM), (SAI - .1, sN), (GAS - .1, sO), (T9 - .15, sP), (PB - .1, sQ), (NXT - .1, sR), (T10 - .15, sS), (B13 - .1, sU), (T11 - .15, sV), (T12 - .15, sW), (T13 - .15, sX), (C7 - .1, sY), (T14 - .15, sZ), (T15 - .15, sLast), (TE - .1, sEnd)]
SHOTS = [(a, pins_on_top(s)) for a, s in SHOTS]
DIS = .30
def frame(t):
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
    o = f.finish(t); e = ease((TOTAL - t) / .5); return o if e >= 1 else (o * e).astype(np.uint8)
def load(): B.load(PLAKA, ["dunya", "orta", "iran", "hurmuz"])
if __name__ == "__main__":
    if sys.argv[1] != "video": load()
    if sys.argv[1] == "parca":
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "11M", "-bufsize", "22M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if sys.argv[1] == "video":
        t0, t1, o = float(sys.argv[2]), min(TOTAL, float(sys.argv[3])), sys.argv[4]; a, b = round(t0 * FPS), round(t1 * FPS); n = max(4, (b - a) // 450); e = [a + (b - a) * i // n for i in range(n + 1)]; d = o + "_p"; os.makedirs(d, exist_ok=True); Q = [(i, e[i], e[i + 1]) for i in range(n)]
        from concurrent.futures import ThreadPoolExecutor
        def job(q):
            f = f"{d}/{q[0]:03d}.mp4"
            if not os.path.exists(f + ".ok"): subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(q[1]), str(q[2]), f], check=True); open(f + ".ok", "w").close()
        with ThreadPoolExecutor(4) as ex: list(ex.map(job, Q))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i:03d}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", o], check=True)
    if sys.argv[1] == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(os.path.join(OUT, f"kare_{t:06.2f}.jpg"), frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])

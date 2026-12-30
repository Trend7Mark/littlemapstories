"""The Other Strait: Who Controls the Red Sea? Vertical (1080x1920) for YouTube Shorts and Instagram Reels, burned captions without a box.
PLAKA=<plates: dunya orta yemen hurmuz bab> python short.py kare t1 t2 ... | kapak | video out.mp4 | sure.   Sound: ../iran_savasi/ses.py konu=<this folder>
Neutral: every claim carries its speaker. The front line and the state of Perim are not certain: no territory is painted, only the push down the coast.
Strike lines are symbolic; targets are places both sides or the press named."""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "iran_savasi")); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
import story as S
from story import Track, who, onmap, ship, strike, blast, line, label, country, G, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, BLUE, RED
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); B.SPR[0] = os.path.join(HERE, "sprites"); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
S.NEAR = ("Yemen", "Saudi Arabia", "Oman", "United Arab Emirates", "Qatar", "Bahrain", "Kuwait", "Iraq", "Iran", "Jordan", "Israel", "Egypt", "Sudan", "Eritrea", "Ethiopia", "Djibouti", "Somalia", "Somaliland"); borders = S.borders
def load(): B.load(PLAKA, ["dunya", "orta", "yemen", "hurmuz", "bab"])
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(46, 18, 15, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(HERE, "words.json"))); S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at; TALK = WD[-1][1]; TOTAL = TALK + 2.4
# ---------------------------------------------------------------- captions, as in the Hasidic summary
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if (w[2][-1] in ".,?!" and w[2] != "29,") or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
    return o + ([c] if c else [])
PH = phrases(); CAPW, CAPG = (252, 249, 240), (246, 200, 96)
@functools.lru_cache(400)
def letters(txt, size, col):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(B.ROOT, "fonts", B.FONTS["osw"] + ".ttf"), size); im = Image.new("L", (int(f.getlength(txt, features=B.FT)) + len(txt) + 60, int(size * 1.5) + 48), 0); d = ImageDraw.Draw(im); x = 24
    for ch in txt: d.text((x, 24), ch, font=f, fill=255, features=B.FT); x += f.getlength(ch, features=B.FT) + 1
    m = np.asarray(im).astype(np.float32) / 255; o = cv2.GaussianBlur(np.roll(m, 3, 0), (0, 0), 2.5) * .95; return np.dstack([m[..., None] * np.array(col, np.float32) + (o * (1 - m))[..., None] * np.array((18, 16, 15), np.float32), m + o * (1 - m)]).astype(np.float32)
def caption(f, t):
    for i, p in reversed(list(enumerate(PH))):
        e = min(PH[i + 1][0][0] if i + 1 < len(PH) else p[-1][1] + .5, p[-1][1] + .5)
        if p[0][0] - .04 <= t < e:
            ws = [B.text(w[2], 82, CREAM, "osw", 1)[1] for w in p]; x = W / 2 - (sum(ws) + 20 * (len(p) - 1)) / 2
            for w, l in zip(p, ws): f.blit(letters(w[2], 82, CAPG if w[0] - .03 <= t < w[1] + .12 else CAPW), x - 24, 1400 - 24); x += l + 20
            return
def top(f, k, h=780):
    if k > 0: f.a[:h] = (f.a[:h] * (1 - .66 * k * np.clip(1 - np.arange(h) / h, 0, 1) ** .8)[:, None, None]).astype(np.uint8)
def title(f, t, t0, t1, a, b="", y=215, s=112, sb=44, band=True, col=CREAM):
    k = fade(t, t0, t1, .35, .3); band and top(f, k); f.text(W / 2, y, a, s, k, col, "play", "m"); b and f.text(W / 2, y + s * 1.34, b, sb, k, GOLD, "osw", "m", 4)
def two(f, t, t0, t1, a, b, y=215, s=100): k = fade(t, t0, t1, .35, .3); top(f, k); f.text(W / 2, y, a, s, k, CREAM, "play", "m"); f.text(W / 2, y + s * 1.2, b, s, k, GOLD, "play", "m")
def more(f, t, t0): k = ease((t - t0) / .5); f.rule(W / 2 - 120 * k, 1590, 240 * k, k); f.text(W / 2, 1610, "FOLLOW FOR MORE MAP STORIES", 42, k, CREAM, "osw", "m", 3)
BAB, SAN, MOK, HOD, YAN, ABQ, RUH, JED, JIZ, KHM, HRM = (43.38, 12.58), (44.21, 15.40), (43.25, 13.32), (42.96, 14.80), (38.06, 24.09), (49.68, 25.93), (46.70, 24.70), (39.18, 21.49), (42.55, 16.89), (42.73, 18.30), (56.45, 26.55)
a1, a2, a3, a4, a5, a6, a7, a8 = [at(p) for p in ("This is Bab", "At its narrowest", "When the war", "by pipeline", "To reach Asia", "But on this shore", "They hold Yemen's", "In July")]
b1, b2, b3, b4, b5, b6, b7, b8 = [at(p) for p in ("The Houthis blamed", "Yemen's government said", "A week later", "In September", "Now they hold", "Their rule", "Saudi ships may not", "Saudi jets")]
c1, c2, c3, c4, c5, c6, c7 = [at(p) for p in ("Houthi drones", "More than a thousand", "Hundreds of thousands", "The Houthis say they", "The Saudi-led", "As of December", "Two straits")]
def yemen(f, a=.32, col=(214, 92, 52)): f.fill(G("Yemen"), col, a, .9, 3)
def saudi(f, a=.3): f.fill(G("Saudi Arabia"), (246, 190, 62), a, .9, 3)
SEA = [(38.0, 23.6), (38.6, 21.6), (39.6, 19.4), (41.0, 16.8), (42.2, 14.6), (42.95, 13.3), (43.32, 12.62), (43.9, 12.2), (45.4, 12.0), (48.5, 12.6), (52.0, 13.4)]
def path(P, u):
    P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 200); k = np.ones(15) / 15; s = [np.convolve(np.pad(np.interp(q, d, P[:, i]), 7, mode="edge"), k, "valid") for i in (0, 1)]; return float(np.interp(u * d[-1], q, s[0])), float(np.interp(u * d[-1], q, s[1]))
def trail(f, P, a, u1=1.0, col=GOLD, w=6, u0=0.0):
    if a > .01 and u1 > u0 + .001: q = np.array([S.N(*path(P, u)) for u in np.linspace(u0, u1, 80)]); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(np.clip(f.c.nn(q), -4000, 6000) * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4); f.over(m, col, a)
def lock(f, t, p, t0, h=220, dy=60, t1=1e9):
    x, y = f.c.xy(*p); q = ease((t - t0) / .35) * ease((t1 - t) / .3); f.glow(x, y - 60, 200, GOLD, .35 * q); f.sprite("lock_closed", x, y + dy, h, q, t=t, shadow=False)
s2 = at("But there is a second"); KA = Track((-1, (56.4, 26.3, 6.4, 26)), (s2 - .1, (56.4, 26.3, 5.8, 26)), (s2 + 1.9, (43.6, 15.2, 8.2, 22)), (a1 + .4, (43.5, 14.9, 7.6, 22)))
def v0(t):
    f = Frame(KA(t)); borders(f, .5); f.fill(G("Iran"), (206, 74, 48), .28, .9, 3); yemen(f); n = ease((s2 + .5 - t) / .4); m = ease((t - s2 - 1.3) / .4)
    two(f, t, -2, s2 + .3, "The world", "watches Hormuz", s=118); two(f, t, s2 + .5, a1 + .1, "A second strait,", "a second war", s=112); country(f, (57.0, 27.75), "Iran", 84, n); label(f, (54.85, 25.55), "Strait of Hormuz", 54, n, (200, 240, 246), 1); country(f, (44.9, 14.6), "Yemen", 84, m); label(f, (41.7, 14.9), "Red Sea", 60, m, (200, 240, 246), 1)
    for i, p in enumerate(((56.15, 26.62), (56.86, 25.75), (54.9, 26.1))): ship(f, t, "tanker_smoke" if i == 1 else "tanker", p, 150 if i == 1 else 92, n)
    for i, (a, b) in enumerate(((KHM, SAN), (SAN, JIZ))): strike(f, t, a, b, at("a second war") - .5 + i * .35, 1.0, (BLUE, RED)[i], ("jet_top", "missile")[i], .14)
    return f
KB = Track((a1 - .5, (43.4, 12.75, 3.4, 26)), (a2 + .1, (43.4, 12.7, 2.3, 28)), (a3 + .4, (43.4, 12.68, 1.9, 28)))
def v1(t):
    f = Frame(KB(t)); borders(f, .6); yemen(f, .3); title(f, t, a1 + .05, a2 + .1, "Bab el-Mandeb", "SOUTHERN GATE OF THE RED SEA", s=122, sb=46); title(f, t, a2 + .2, a3 + .3, "About 18 miles", "AT ITS NARROWEST (29 KM)", s=122, sb=48)
    x, y = f.c.xy(43.86, 12.98); f.text(x, y, "Yemen", 84, 1, CREAM, "play", "m"); x, y = f.c.xy(42.98, 12.32); f.text(x, y, "Djibouti", 70, 1, CREAM, "play", "m"); f.text(*f.c.xy(43.02, 13.02), "Red Sea", 60, 1, (200, 240, 246), "gar", "m", 1)
    e = ease((t - at("about eighteen") + .3) / .8); p, q = (43.475, 12.69), (43.325, 12.485); e > .01 and line(f, p, (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e), (255, 214, 96), 14, 1.0); f.text(*[v + d for v, d in zip(f.c.xy(43.40, 12.58), (40, 70))], "18 miles", 60, ease((t - at("eighteen miles")) / .35), GOLD)
    for i, u in enumerate((.0, .34)): v = .60 + u * .3 + .012 * (t - a1); ship(f, t, ("cargo_ship", "tanker")[i], path(SEA, v), 96)
    return f
KC = Track((a3 - .5, (48.2, 21.0, 24.5, 20)), (a5 - .2, (47.2, 21.0, 23.5, 20)), (a5 + 1.4, (44.6, 18.0, 19.0, 20)), (a6 + .4, (44.6, 17.8, 18.0, 20)))
def v2(t):
    f = Frame(KC(t)); borders(f, .5); saudi(f, .3); yemen(f, .28); title(f, t, a3 + .05, a4 + .1, "Hormuz is choked", "SAUDI ARABIA NEEDS ANOTHER WAY OUT", s=112, sb=44); title(f, t, a4 + .2, a5 + .05, "Across the desert", "OIL FLOWS TO THE RED SEA", s=112, sb=46); title(f, t, a5 + .15, a6 + .3, "Through this gate", "THE WAY TO ASIA", s=112, sb=48)
    g = 1 - ease((t - a5) / .5); lock(f, t, HRM, at("choked") - .1, 150, 40, a5 - .1); country(f, (45.2, 21.4), "Saudi Arabia", 60, 1); country(f, (47.6, 15.6), "Yemen", 50, 1); country(f, (54.6, 30.2), "Iran", 60, g); u = ease((t - a4) / 1.9); trail(f, [ABQ, (47.0, 24.9), (42.6, 24.3), YAN], .95 if t > a4 else 0, u, (112, 44, 22), 13)
    x, y = f.c.xy(44.2, 25.0); who(f, t, "pipeline", x, y - 20, 150, a4 + .4, a5 + .4, shadow=False); x, y = f.c.xy(*YAN); f.pin(*YAN, t, at("to the Red Sea") - .5, "Yanbu", "", "r", 1, 48); trail(f, SEA, .8 if t > a5 else 0, ease((t - a5) / 2.2), GOLD, 6)
    for i in range(4): v = .06 + .2 * i + .02 * (t - a5); ship(f, t, "tanker", path(SEA, v), 66, ease((t - at("those tankers") - .12 * i + .3) / .4))
    x, y = f.c.xy(*BAB); r = ease((t - at("this gate") + .2) / .4); f.glow(x, y, 150, GOLD, .7 * r * (1 + .25 * np.sin(t * 6))); return f
KD = Track((a6 - .5, (45.6, 16.2, 7.4, 22)), (a8 + .4, (45.5, 16.2, 6.8, 22)))
def v3(t):
    f = Frame(KD(t), dim=.10); borders(f, .5); yemen(f, .3); title(f, t, a6 + .1, a7 + .1, "The Houthis", "AN ARMED GROUP BACKED BY IRAN", s=128, sb=46); title(f, t, a7 + .2, a8 + .3, "They hold Sanaa", "THE CAPITAL OF YEMEN", s=118, sb=48); x, y = f.c.xy(*SAN)
    f.pin(*SAN, t, a7 - .3, "Sanaa", "", "r", 1, 62, RED); country(f, (46.9, 17.5), "Yemen", 76, 1); who(f, t, "abdul_malik_al_houthi", 830, 1330, 600, at("the Houthis") - .2, flip=True); who(f, t, "sanaa_houses", 370, y + 285, 270, a7 - .1); k = ease((t - at("the Houthis") - .2) / .4) * (1 - ease((t - a7) / .4)); f.text(660, 1130, "Abdul-Malik", 50, k, CREAM, "play", "r"); f.text(660, 1190, "al-Houthi", 50, k, CREAM, "play", "r"); f.text(658, 1262, "HOUTHI LEADER", 36, k, GOLD, "osw", "r", 2); return f
def says(f, t, rows):
    for y, h, l, t0 in rows: k = ease((t - t0) / .4); f.text(W / 2, y, h, 56, k, GOLD, "play", "m"); f.text(W / 2, y + 78, l, 64, k, CREAM, "play", "m")
def cap2(f, t, x, y, n, s, t0): k = ease((t - t0) / .4); f.text(x, y - 6, n, 45, k, CREAM, "play", "m"); f.text(x, y + 52, s, 33, k, GOLD, "osw", "m", 2)
def v4(t):
    f = Dark(t); title(f, t, a8 + .05, b1 + .1, "July 2026", "SANAA AIRPORT IS BOMBED", s=128, sb=48, band=False); X = at("was bombed"); m = b1 - .05; who(f, t, "sanaa_houses", W / 2, 1230, 520, a8 - .1, X - .2); who(f, t, "runway_damaged", W / 2, 1230, 620, X - .12, m + .3); t < m + .3 and blast(f, t, W / 2 - 10, 1160, X - .28, 460, m + .3)
    who(f, t, "mahdi_al_mashat", 290, 1290, 600, b1 - .05); who(f, t, "rashad_al_alimi", 800, 1290, 600, b2 - .05); says(f, t, ((190, "The Houthis:", "Saudi Arabia did it.", b1 + .1), (400, "Yemen's government:", "we did it, to stop", b2 + .1))); f.text(W / 2, 558, "an Iranian plane.", 64, ease((t - b2 - .3) / .4), CREAM, "play", "m"); cap2(f, t, 290, 1296, "Mahdi al-Mashat", "HOUTHI OFFICIAL", b1 + .2); cap2(f, t, 800, 1296, "Rashad al-Alimi", "YEMEN'S GOVERNMENT", b2 + .2); return f
KF = Track((b3 - .5, (43.1, 13.5, 6.4, 24)), (b4 + .4, (43.2, 13.2, 4.8, 24)))
def v5(t):
    f = Frame(KF(t)); borders(f, .5); yemen(f, .3); title(f, t, b3 + .05, b4 + .3, "A blockade", "ON SAUDI SHIPS, JULY 2026", s=130, sb=48); country(f, (44.6, 14.2), "Yemen", 76, 1)
    for i in range(3): ship(f, t, "tanker", path(SEA, (.47, .55, .68)[i] - .004 * (t - b3)), 80)
    lock(f, t, (43.36, 12.55), at("a blockade") - .1, 260, 90); return f
COAST = [(42.90, 15.0), (43.02, 14.5), (43.24, 14.0), (43.30, 13.5), (43.34, 13.1), (43.50, 12.74)]
KG = Track((b4 - .5, (43.7, 13.9, 5.0, 22)), (b6 + .4, (43.6, 13.5, 4.2, 22)))
def v6(t):
    f = Frame(KG(t)); borders(f, .5); yemen(f, .26); title(f, t, b4 + .05, b5 + .05, "September", "THE HOUTHIS PUSH DOWN THE COAST", s=130, sb=46); title(f, t, b5 + .15, b6 + .3, "Most of this shore", "IS NOW IN HOUTHI HANDS", s=112, sb=48); u = ease((t - at("they pushed") + .1) / 1.8); trail(f, COAST, .95 if t > b4 else 0, u, RED, 14 if t < b5 else 14 + round(5 * ease((t - b5) / .4)))
    p, q = f.c.xy(*path(COAST, u)), f.c.xy(*path(COAST, max(0, u - .04))); an = np.arctan2(p[1] - q[1], p[0] - q[0]); u > .05 and f.over(cv2.fillPoly(np.zeros((H, W), np.uint8), [np.int32([(p[0] + 46 * np.cos(an), p[1] + 46 * np.sin(an)), (p[0] + 34 * np.cos(an + 2.2), p[1] + 34 * np.sin(an + 2.2)), (p[0] + 34 * np.cos(an - 2.2), p[1] + 34 * np.sin(an - 2.2))])], 255, cv2.LINE_AA), RED, .95)
    f.pin(*HOD, t, b4, "Hodeidah", "", "r", 1, 50); f.pin(*MOK, t, b4 + .3, "Mokha", "", "r", 1, 50); label(f, (42.2, 13.75), "Red Sea", 54, 1, (200, 240, 246), 1); who(f, t, "yemen_fighter", 860, 1070, 430, b4 + .1); return f
KH = Track((b6 - .5, (43.35, 12.8, 3.6, 26)), (b8 + .4, (43.35, 12.75, 3.1, 26)))
def v7(t):
    f = Frame(KH(t)); borders(f, .5); yemen(f, .28); title(f, t, b6 + .05, b7 + .02, "Other ships", "MAY PASS", s=130, sb=60); title(f, t, b7 + .1, b8 + .3, "Saudi ships", "MAY NOT", s=130, sb=60, col=(246, 170, 130)); x, y = f.c.xy(44.1, 13.35); f.text(x, y, "Yemen", 80, 1, CREAM, "play", "m"); x, y = f.c.xy(42.75, 12.12); f.text(x, y, "Djibouti", 62, 1, CREAM, "play", "m"); r = 1 - .45 * ease((t - b7) / .4)
    ship(f, t, "cargo_ship", path(SEA, .565 + .055 * (t - b6)), 120, r); q = min(t, b7 + .5) - b6; ship(f, t, "tanker", path(SEA, .505 + .016 * q), 130); lock(f, t, path(SEA, .505 + .016 * q), b7 + .25, 170, -20); return f
KI = Track((b8 - .5, (43.3, 18.6, 13.6, 18)), (c2 + .4, (43.4, 18.9, 12.8, 18)))
def v8(t):
    f = Frame(KI(t), dim=.06); borders(f, .5); yemen(f, .34); saudi(f, .34); title(f, t, b8 + .05, c1 + .02, "Saudi jets", "STRIKE YEMEN", s=130, sb=54, col=(178, 214, 240)); title(f, t, c1 + .1, c2 + .3, "Drones and missiles", "STRIKE SAUDI ARABIA", s=108, sb=54, col=(248, 176, 140)); country(f, (44.9, 20.6), "Saudi Arabia", 60, 1); country(f, (47.2, 16.6), "Yemen", 56, 1)
    for i, (a, b) in enumerate(((KHM, SAN), ((41.0, 18.6), HOD), ((44.6, 18.6), (44.9, 15.0)))): strike(f, t, a, b, b8 - .1 + i * .3, 1.1, BLUE, "jet_top", .10 + .03 * i, h=84, t1=c1 + .25); blast(f, t, *f.c.xy(*b), b8 + 1.0 + i * .3, 120, c1 + .25, 120 if i == 0 else 0)
    for i, (a, b, n) in enumerate(((SAN, JED, "missile"), ((43.8, 15.8), RUH, "drone_top"), ((43.6, 16.0), JIZ, "missile"))): strike(f, t, a, b, c1 - .1 + i * .35, 1.25, RED, n, .16, h=70 if n == "drone_top" else 34)
    f.pin(*SAN, t, b8 - 1, "Sanaa", "", "r", 1, 46, RED); f.pin(*RUH, t, c1, "Riyadh", "", "r", 1, 46, BLUE); f.pin(*JED, t, c1, "Jeddah", "", "r", 1, 46, BLUE); return f
def v9(t):
    f = Dark(t); f.a = (f.a * .82).astype(np.uint8); k = fade(t, c2 + .1, c3 + .05, .5, .3); f.text(W / 2, 250, "More than 1,000", 104, k, CREAM, "play", "m"); f.text(W / 2, 385, "people killed", 84, k, CREAM, "play", "m"); k = fade(t, c3 + .15, c4 + .3, .4, .3); f.text(W / 2, 250, "Hundreds of thousands", 92, k, CREAM, "play", "m"); f.text(W / 2, 375, "have fled", 84, k, CREAM, "play", "m"); who(f, t, "candle_woman", W / 2, 1330, 720, c2 - .2, c3 + .1); who(f, t, "yemen_family", W / 2 - 40 + 9 * (t - c3), 1330, 780, c3); return f
def v10(t):
    f = Dark(t); who(f, t, "abdul_malik_al_houthi", 290, 1290, 620, c4 - .1); who(f, t, "mohammed_bin_salman", 800, 1290, 620, c5 - .1, flip=True); says(f, t, ((190, "The Houthis:", "we offered a truce.", c4 + .1), (400, "Saudi-led coalition:", "first join a UN-backed", c5 + .1))); f.text(W / 2, 558, "peace plan.", 64, ease((t - c5 - .3) / .4), CREAM, "play", "m"); cap2(f, t, 290, 1296, "Abdul-Malik al-Houthi", "HOUTHI LEADER", c4 + .2); cap2(f, t, 800, 1296, "Mohammed bin Salman", "SAUDI CROWN PRINCE", c5 + .2); return f
KJ = Track((c6 - .5, (49.4, 20.9, 22.5, 18)), (TOTAL + 1, (49.4, 20.9, 21.5, 18)))
def v11(t):
    f = Frame(KJ(t), dim=.08); borders(f, .5); yemen(f, .34); saudi(f, .2); f.fill(G("Iran"), (206, 74, 48), .3, .9, 3); title(f, t, c6 + .05, c7 + .02, "No deal", "AS OF 29 DECEMBER 2026", s=136, sb=50); two(f, t, c7 + .12, 99, "Two straits,", "both still at war", s=112); country(f, (45.0, 22.6), "Saudi Arabia", 54, 1); country(f, (47.8, 15.7), "Yemen", 50, 1); country(f, (53.6, 29.6), "Iran", 58, 1)
    for i, p in enumerate((HRM, BAB)): x, y = f.c.xy(*p); q = ease((t - c7 + .1 - .5 * i) / .35); f.glow(x, y, 170, (255, 150, 80), .6 * q * (1 + .2 * np.sin(t * 5 + i))); ship(f, t, "tanker_smoke", p, 150, q); blast(f, t, x, y, c7 + .5 * i, 130); f.text((x + 70, x + 95)[i], (y + 34, y - 96)[i], ("Hormuz", "Bab el-Mandeb")[i], 50, q, CREAM, "play", "rl"[i])
    f.band(ease((t - at("Both still")) / .5), 1380); more(f, t, at("Both still") + .3); return f
SHOTS = [(0, v0), (a1, v1), (a3, v2), (a6, v3), (a8, v4), (b3, v5), (b4, v6), (b6, v7), (b8, v8), (c2, v9), (c4, v10), (c6, v11)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def beds(put):
    """quiet war beds for ses.py; returns the stretches where the voice is alone"""
    put("siren", b8, -34, 5.0, 2, pan=-.3, i=.8, o=2)
    for t, d in ((.2, 3.6), (a1, a3 - a1), (a5, a6 - a5), (b3, b4 - b3), (b6, b8 - b6), (c6, TOTAL - c6)): put("dalga", t, -37, min(d, 12), i=.8, o=1.2)
    return [(c2 - .1, c6 - .1)]
def cover(k="B"):
    """approved Iran cover style: the glowing land on the map, two large busts face to face, a short gold question"""
    import kapak_savas as KS, kapak as K
    KS.HERE = HERE; KS.S.iran = lambda f, a, col: (f.fill(G("Yemen"), col, a, .9, 3), S.borders(f, .35)); p, q, lo, thing = {"A": ("THE NEXT", "HORMUZ?", "lock_closed", 330), "B": ("WHO CONTROLS", "THE RED SEA?", "tanker_smoke", 330)}[k]
    a, c = KS.ground((44.6, 13.6, 13.5)); x, y = c.xy(*BAB)
    for g, h, z in ((43.9, 15.9, 190), (46.6, 15.2, 150)): X, Y = c.xy(g, h); a = KS.glow(a, X, Y, z * .8, .42); e = KS.sprite("smoke_column", z * 1.25); a = KS.over(a, KS.place(e, X - e.shape[1] / 2 + z * .2, Y - e.shape[0]), .8)
    a = KS.missile(a, c, (45.6, 17.4), (39.6, 20.0), -.12, .8); a = KS.missile(a, c, (50.4, 18.6), (47.0, 16.0), .12, .85)
    for g, h, z in ((43.9, 15.9, 190), (46.6, 15.2, 150)): X, Y = c.xy(g, h); e = KS.sprite("blast_flash", z * .8); a = KS.over(a, KS.place(e, X - e.shape[1] / 2, Y - e.shape[0] * .6), 1.05)
    a = KS.glow(a, x, y, 170, .6); e = KS.sprite(lo, thing); a = KS.over(a, KS.place(e, x - e.shape[1] / 2, y - e.shape[0] * .62)); yy = np.arange(H, dtype=np.float32)[:, None, None]; a = np.clip(a, 0, 255) * (1 - .72 * np.clip((720 - yy) / 260, 0, 1) ** .8)
    for n, X, flip in (("abdul_malik_al_houthi", 255, 0), ("mohammed_bin_salman", 825, 1)):
        e = KS.sprite(n, 1180); e = e[:, ::-1] if flip else e; g = KS.place(e, X - e.shape[1] / 2, 1130); m = g[..., 3:] / 255; a = a * (1 - .6 * cv2.GaussianBlur(m, (0, 0), 30)[..., None]) + cv2.GaussianBlur(m, (0, 0), 9)[..., None] * KS.OR * .42; g[..., :3] *= .97 - .32 * np.clip((yy - 1600) / 260, 0, 1); a = KS.over(a, g)
    a = K.words(np.clip(a, 0, 255), p, 900, 430); return np.clip(K.words(a, q, 900, 610), 0, 255).astype(np.uint8)
def frame(t):
    if t < .09: return cover()                    # three frames: YouTube and Instagram take the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g_ = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g_.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g_ = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g_.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "sure": print(round(TOTAL, 1), [round(a, 1) for a, _ in SHOTS]); sys.exit()
    if m != "video": load()
    if m == "kapak":
        for k in sys.argv[2:] or ["B"]: cv2.imwrite(f"{OUT}/kapak_{k}.jpg", cover(k)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    if m == "kare":
        for s in sys.argv[2:]: t = float(s); cv2.imwrite(f"{OUT}/s_{t:05.2f}.jpg", frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if m == "parca":
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m == "video":
        from concurrent.futures import ThreadPoolExecutor
        o = sys.argv[2]; d = o + "_p"; os.makedirs(d, exist_ok=True); n = round(TOTAL * FPS); e = [n * i // 8 for i in range(9)]
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(e[i]), str(e[i + 1]), f"{d}/{i}.mp4"], check=True), range(8)))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i}.mp4'\n" for i in range(8)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", os.path.join(OUT, "ses.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)

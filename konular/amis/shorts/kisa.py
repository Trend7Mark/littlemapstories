"""Two small Shorts from the Amish documentary, painted look (28 Dec).
PLAKA=<plates> python kisa.py <kulube|dutch> kare t ... | video out.mp4      sound: ses.py <name>"""
import os, sys, math, textwrap
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); N_ = sys.argv[1]
import short_resim as P, kisa_sure as M
from short_resim import *
M.yukle(N_); T = M.T; at = M.at; TOTAL = M.TOTAL; J = type("J", (), T)
Q.NAME, Q.WD, Q.TALK, Q.TOTAL = N_, M.WD, M.TALK, M.TOTAL; Q.PH = Q.phrases()
P.st = 1e9; P.CROP.update(mutfak=(.50, 1960, -30), koy=(.40, 1960, -30), kulube_yakin=(.60, 1960, -30))
C_, G_ = CREAM, GOLD
def son(f, t, a, b, t0, s=112): head(f, t, t0, 1e9, a, b, 225, s); e = ease((t - M.TALK - .2) / .5); f.text(W / 2, 505, os.environ.get("SON", "FULL DOCUMENTARY ON THE CHANNEL"), 44, e, C_, "osw", "m", 3)
def hut(f, x, y, h, a=1.0): R._sp(f, "phone_hut", x, y, h, a, False, 0)
if N_ == "kulube":
    P.PL2 = [(0, "ciftlik", 0), (J.wy, "zemin", 0), (J.bc, "oda", 0), (J.ki, "mutfak", 0), (J.so, "zemin", 0), (J.wa, "ciftlik", 1), (J.en, "mutfak", 0)]
    def a1(t):
        f = Day(t); u = ease((t - J.op) / 2.6); hut(f, 540, 1350 + 40 * u, 800 + 110 * u); head(f, t, -1, J.op + .1, "A garden", "shed?", 210, 140); head(f, t, J.op + .1, J.be + .2, "There's a phone", "inside", 215, 116); return f
    def a2(t):
        f = Day(t); hut(f, 760, 1345, 700); who(f, t, "family", 300, 1355, 620, J.be + .1); head(f, t, J.be + .1, J.sv, "One Amish", "family", 215, 128); head(f, t, J.sv, J.wy + .3, "Sometimes", "several", 215, 128); return f
    @functools.lru_cache(1)
    def track():                       # a worn dirt lane from the porch to the hut, wider toward the viewer
        u = np.linspace(0, 1, 60); x = 330 + 400 * u ** 1.25 - 70 * np.sin(u * math.pi); y = 1222 + 128 * u; w = 9 + 34 * u; m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(np.r_[np.c_[x - w, y], np.c_[x + w, y][::-1]])], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 4).astype(np.float32) / 255
        n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3); return m * np.clip(.80 + n * 1.6, .45, 1)
    def lane(f, t, t0): f.over((track() * 255).astype(np.uint8), (176, 146, 108), .9); R._sp(f, "farmhouse", 300, 1235, 330, 1, False, 0); hut(f, 810, 1372, 520)
    def a3(t): f = Day(t); lane(f, t, J.wy); head(f, t, J.wy, J.bc + .2, "Why is it", "out here?", 215, 128); return f
    def a4(t):
        f = Day(t); who(f, t, "elder", 540, 1340, 690, J.bc); head(f, t, J.bc, J.im + .05, "Something new", "comes along", 215, 120); f.text(W / 2, 180, "“Is it modern?”", 104, ease((t - J.im) / .25) * (1 - .55 * ease((t - J.iw) / .3)), C_, "play", "m"); strike(f, 200, 880, 248, (t - J.iw + .1) / .35, th=11)
        for y, s in ((340, "“What will it"), (455, "do to us?”")): f.text(W / 2, y, s, 104, ease((t - J.iw - .1) / .3), G_, "play", "m")
        return f
    def a5(t):
        f = Day(t); r = 4 * math.sin(t * 34) * (J.ki + .4 < t < J.so); f.sprite("telephone", 745 + r, 800, 300, ease((t - J.ki - .1) / .3)); who(f, t, "family", 420, 1360, 640, J.ki); head(f, t, J.ki + .1, J.di, "A phone in", "the kitchen", 205, 120); head(f, t, J.di, J.so + .3, "It can", "interrupt dinner", 205, 112); return f
    def a6(t): f = Day(t); lane(f, t, J.so - 1); head(f, t, J.so, J.jn, "The phone", "stayed", 215, 128); head(f, t, J.jn, J.wa + .3, "Just not", "in the house", 215, 120); return f
    def a7(t):
        f = Day(t); hut(f, 790, 1345, 660); f.sprite("eli_think", 290, 1350, 760, 1 - ease((t - J.tw) / .3)); f.sprite("eli_stand", 290, 1350, 760, ease((t - J.tw + .05) / .3)); head(f, t, J.wa, J.tw, "Want to make", "a call?", 215, 120); head(f, t, J.tw, J.en + .3, "Take", "a walk", 205, 140); return f
    def a8(t): f = Day(t); who(f, t, "family", 420, 1360, 640, J.en - .3); son(f, t, "Where does your phone", "sit at dinner?", J.en, 100); return f
    SH = [(0, a1), (J.be, a2), (J.wy, a3), (J.bc, a4), (J.ki, a5), (J.so, a6), (J.wa, a7), (J.en, a8)]
    CV = ("Why Is the Phone", "in a Hut?")
else:
    P.PL2 = [(0, "mutfak", 0), (J.wy, "zemin", 0), (J.en, "aksam", 0)]
    K1 = Track((-.5, (6.6, 51.0, 10.5, 16)), (J.hm + .5, (6.9, 50.8, 9.8, 16)))
    def b1(t):
        f = Frame(K1(t), sat=.95); borders(f, .5); nd, kg = ease((t - J.nd) / .35), ease((t - J.kg) / .4); f.fill(G("Netherlands"), (150, 96, 80), .5 * (1 - .75 * kg), .9, 3); x, y = f.c.xy(5.6, 52.3); f.text(x - 60, y - 40, "Netherlands", 60, 1 - .45 * kg, C_, "play", "m"); strike(f, x - 235, x + 115, y - 2, (t - J.nd) / .35, th=8)
        f.fill(G("Germany"), (220, 176, 100), .45 * kg, .9, 3); x, y = f.c.xy(9.0, 50.2); f.text(x, y, "German", 84, kg, G_, "play", "m"); head(f, t, -1, J.kg, "Pennsylvania", "Dutch", 215, 134); head(f, t, J.kg, J.hm + .2, "A kind of", "German", 215, 134); return f
    def b2(t): f = Day(t); who(f, t, "konusan", 330, 1360, 700, J.hm); who(f, t, "ruth", 760, 1360, 660, J.hm + .1); head(f, t, J.hm, J.ce + .3, "Spoken", "at home", 205, 134); return f
    K2 = Track((J.ce - .5, (-34, 26, 106, 0)), (J.fr - .1, (-34, 26, 104, 0)), (J.fr + 1.0, (7.9, 48.9, 5.4, 16)), (J.la + .1, (7.9, 48.9, 4.8, 16)), (J.la + 1.3, (-34, 26, 104, 0)), (J.wy + .5, (-34, 26, 102, 0)))
    def b3(t):
        c = K2(t); f = Frame(c, sat=.95); s = ease((c.span - 20) / 40); g = 1 - s; borders(f, .5 * g); u = .5 * ease((t - J.ce - .3) / 3.6) if t < J.la else .5 + .5 * ease((t - J.la - .3) / 1.7); u = min(u, .999)
        if s > 0:
            q = f.route(PALA, PHI, u, bend=.14, w=6, al=s); px, py = c.xy(*PHI); f.pin(*PHI, t, J.ce + .3, "", "", "r", s, 56); f.text(max(px, 190), py + 34, "Pennsylvania", 54, s * ease((t - J.ce - .4) / .3), C_, "play", "m"); q and f.sprite("ship", q[0], q[1] + 60, 210, s, t=t)
        f.fill(G("ALS"), (220, 176, 100), .7 * g * ease((t - J.al) / .4), 1, 3); f.fill(G("PAL"), (220, 176, 100), .7 * g * ease((t - J.pl) / .4), 1, 3)
        for p, l, m, k in (((7.55, 48.35), "Alsace", "TODAY IN FRANCE", J.al), ((7.9, 49.9), "Palatinate", "GERMANY", J.pl)): x, y = c.xy(*p); a = g * ease((t - k) / .3); f.text(x, y - 40, l, 78, a, C_, "play", "m"); f.text(x, y + 56, m, 36, a, G_, "osw", "m", 3)
        head(f, t, J.ce, J.fr + .3, "The 1700s", "across the Atlantic", 220, 104); head(f, t, J.fr + .3, J.la + .2, "They came", "from here", 220, 120); head(f, t, J.la + .2, J.wy + .3, "Their language", "came too", 220, 116); return f
    def b4(t):
        f = Day(t); who(f, t, "couple_1700", 540, 1360, 660, J.wy); head(f, t, J.wy, J.oe, "Why call it", "Dutch?", 215, 134); k = fade(t, J.oe, J.ns, .3, .25); f.text(W / 2, 170, "IN OLDER ENGLISH", 46, k, C_, "osw", "m", 4); f.text(W / 2, 250, "“Dutch”", 140, k, C_, "play", "m"); f.text(W / 2, 425, "= German speakers", 92, k * ease((t - J.oe - 1.0) / .3), G_, "play", "m"); head(f, t, J.ns, J.no + .3, "The name", "stuck", 215, 140); return f
    K3 = Track((J.no - .5, (8.6, 48.6, 9.5, 14)), (J.am - .3, (8.6, 48.6, 8.6, 14)), (J.am + .9, (-81.3, 40.6, 13.6, 14)), (J.en + .5, (-81.3, 40.6, 12.8, 14)))
    def b5(t):
        c = K3(t); e = 1 - ease((t - J.am + .2) / .5); f = Frame(c, dim=.40 * e, sat=1 - .6 * e); e > 0 and borders(f, .5 * e); k = fade(t, J.no + .1, J.am, .4, .3); f.text(W / 2, 600, "No Amish", 124, k, C_, "play", "m"); f.text(W / 2, 740, "left in Europe", 116, k, G_, "play", "m"); a = ease((t - J.am - .3) / .5); states(f, .5 * a)
        for n, p, l, z in (("PA", (-77.6, 41.0), "Pennsylvania", J.am + .4), ("OH", (-82.7, 40.35), "Ohio", J.oh), ("IN", (-86.2, 40.0), "Indiana", J.ind)): q = a * ease((t - z) / .35); f.fill(G(n), (220, 176, 100), .6 * q, .9, 3); x, y = c.xy(*p); f.text(x, y - 30, l, 58, q, C_, "play", "m")
        head(f, t, J.st, J.en + .3, "Still", "spoken here", 220, 128); return f
    def b6(t): f = Day(t); who(f, t, "family", 540, 1360, 700, J.en - .3); son(f, t, "What do you speak", "at home?", J.en, 116); return f
    SH = [(0, b1), (J.hm, b2), (J.ce, b3), (J.wy, b4), (J.no, b5), (J.en, b6)]
    CV = ("Pennsylvania Dutch", "Is Not Dutch")
Q.SHOTS = [(max(0, a - .08), f) for a, f in SH]
def cover():
    f = Day(J.be + 1.5 if N_ == "kulube" else J.hm + 1)
    if N_ == "kulube": hut(f, 740, 1420, 860); f.sprite("eli_think", 265, 1430, 880)
    else: R._sp(f, "konusan", 320, 1430, 860, 1, False, 0); R._sp(f, "ruth", 780, 1430, 800, 1, False, 0)
    f.text(W / 2, 190, CV[0], 100, 1, C_, "play", "m"); f.text(W / 2, 310, CV[1], 140, 1, G_, "play", "m"); return f.finish(0)
Q.cover = cover
if __name__ == "__main__":
    Q.frame = P.frame; src = open(os.path.join(HERE, "short.py")).read().split('if __name__ == "__main__":')[1]; Q.__dict__["__file__"] = os.path.abspath(__file__); exec(compile(textwrap.dedent(src), "kisa_main", "exec"), Q.__dict__)

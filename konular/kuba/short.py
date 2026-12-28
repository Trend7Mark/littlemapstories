"""Why Did America Attack Cuba? Vertical (1080x1920) for YouTube Shorts and Instagram Reels, burned captions without a box.
PLAKA=<plates: dunya karayip kuba> python short.py kare t1 t2 ... | kapak | video out.mp4 | sure.   Sound: ../iran_savasi/ses.py konu=<this folder>
Neutral: every claim carries its speaker. The jets' real route is not public: the lines only start over open sea."""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "iran_savasi")); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
import story as S
from story import Track, who, onmap, ship, strike, blast, line, label, country, G, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, BLUE, RED
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); B.SPR[0] = os.path.join(HERE, "sprites"); PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka"))
S.NEAR = ("Cuba", "United States of America", "Mexico", "Venezuela", "Colombia", "Jamaica", "Haiti", "Dominican Republic", "Guatemala", "Belize", "Honduras", "Nicaragua", "Costa Rica", "Panama", "Guyana", "Brazil", "Canada"); borders = S.borders
def load(): B.load(PLAKA, ["dunya", "karayip", "kuba"])
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(-81, 22.5, 15, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(HERE, "words.json"))); S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at; TALK = WD[-1][1]; TOTAL = TALK + 2.4
# ---------------------------------------------------------------- captions, as in the Hasidic summary
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if (w[2][-1] in ".,?!" and w[2] != "28,") or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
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
HAV, KW, CCS, MIA, MEX = (-82.35, 23.13), (-81.78, 24.55), (-66.9, 10.5), (-80.2, 25.8), (-94.4, 18.2)
a1, a2, a3, a4, a5, a6, a7, a8, a9 = [at(p) for p in ("The target was", "Cuba is only", "President Trump said", "He posted images", "Cuba says it has", "So how did", "In January", "Venezuela was one", "Then Washington")]
b1, b2, b3, b4, b5, b6, b7, b8 = [at(p) for p in ("Almost no tankers", "By May", "Cuba had confirmed", "Then came the", "Cuba says one", "It cut diplomatic", "Trump says", "Cuba says it will")]; c1, c2 = at("This is what"), at("The story is")
def cuba(f, a=.42, col=(214, 92, 52)): f.fill(G("Cuba"), col, a, .9, 3)
def usa(f, a=.22): f.fill(G("United States of America"), (66, 120, 178), a, .8, 2)
def salvo(f, t, t0, n=3):
    for i in range(n): p = (HAV[0] + (.03, -.10, .12)[i], HAV[1] - (0, .06, .08)[i]); strike(f, t, (-83.6 + .6 * i, 24.9 + .15 * i), p, t0 + i * .3, 1.15, BLUE, "jet_top", .05, h=92, hit=False); blast(f, t, *f.c.xy(*p), t0 + 1.12 + i * .3, 200, smoke=230 if i == 0 else 0)
KA = Track((-1, (-81.6, 22.9, 8.6, 24)), (a1 + .3, (-82.0, 23.0, 6.6, 24)))
def v0(t, cap=False):
    f = Frame(KA(t), dim=.10); borders(f, .5); cuba(f); usa(f)
    if not cap: two(f, t, -2, a1 + .2, "American jets", "bomb Havana", s=118); country(f, (-80.0, 21.35), "Cuba", 88, 1); f.text(*f.c.xy(-81.0, 25.75), "Florida", 60, 1, CREAM, "play", "m"); f.pin(*HAV, t, -1, "Havana", "", "l", 1, 60, RED); salvo(f, t, at("bombed Havana") - 1.0)
    return f
KB = Track((a1 - .5, (-82.2, 23.05, 5.0, 26)), (a2 + .4, (-82.25, 23.05, 3.6, 26)))
def v1(t):
    f = Frame(KB(t)); borders(f, .5); cuba(f, .3); title(f, t, a1 + .05, a2 + .3, "The target", "A NAVAL SHIPYARD IN HAVANA HARBOR", s=124, sb=44); x, y = f.c.xy(*HAV); k = ease((t - at("in the harbor") + .1) / .3)
    f.pin(*HAV, t, a1, "", "", "l", 1, 60, RED); f.text(x, y + 40, "Havana", 66, 1, CREAM, "play", "m"); who(f, t, "shipyard", W / 2, y - 25, 430, a1, 1e9); f.sprite("shipyard_damaged", W / 2, y - 25, 430, k, t=t); blast(f, t, W / 2 + 130, y - 110, at("in the harbor") - .1, 300); return f
KC = Track((a2 - .5, (-81.5, 24.2, 5.6, 22)), (a3 + .4, (-81.5, 24.2, 5.2, 22)))
def v2(t):
    f = Frame(KC(t)); borders(f, .5); cuba(f); usa(f, .3); title(f, t, a2 + .05, a3 + .3, "About 90 miles", "FROM FLORIDA TO CUBA (145 KM)", s=118, sb=46); country(f, (-81.0, 22.55), "Cuba", 84, 1); f.text(*f.c.xy(-81.05, 26.1), "Florida", 76, 1, CREAM, "play", "m"); f.pin(*HAV, t, a2, "Havana", "", "l", 1, 54, RED)
    e = ease((t - at("about ninety") + .3) / .8); p, q = KW, (-81.6, 23.12); line(f, p, (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e), GOLD, 9, 1.0 if e > .01 else 0); x, y = f.c.xy(-81.69, 23.95); f.text(x + 34, y - 40, "90 miles", 64, ease((t - at("ninety miles")) / .35), GOLD); return f
def says(f, t, rows):
    for y, h, l, t0 in rows: k = ease((t - t0) / .4); f.text(W / 2, y, h, 54, k, GOLD, "play", "m"); f.text(W / 2, y + 76, l, 64, k, CREAM, "play", "m")
def v3(t):
    f = Dark(t); k = ease((t - a5 + .1) / .5); who(f, t, "trump", W / 2 - 250 * k, 1330, 700 - 60 * k, a3 - .1); who(f, t, "diaz_canel", 800, 1330, 640, a5); [f.text(x, 1345, n, 36, ease((t - q) / .4), CREAM, "play", "m") for x, n, q in ((W / 2 - 250 * k, "Donald Trump", a3), (800, "Miguel Díaz-Canel", a5 + .2))]
    says(f, t, ((150, "Trump:", "Cuba built drones and missiles.", a3 + .2), (330, "Reporters:", "could not verify his images.", a4), (510, "Cuba:", "no weapons to attack America.", a5))); return f
KD = Track((a6 - .5, (-80.5, 23.0, 14, 20)), (a6 + .5, (-80, 22.5, 16, 20)), (a7 + .7, (-73.6, 14.6, 27, 18)), (a9 + .4, (-73.8, 14.8, 25.5, 18)))
def v4(t):
    f = Frame(KD(t)); borders(f, .5); cuba(f); f.fill(G("Venezuela"), (226, 168, 78), .42 * ease((t - a7) / .6), .9, 3); two(f, t, a6 + .02, a7 + .05, "How did it", "come to this?", s=112); title(f, t, a7 + .15, a8 + .1, "January 2026", "US FORCES CAPTURE VENEZUELA'S PRESIDENT", s=116, sb=42); title(f, t, a8 + .2, a9 + .3, "Cuba's oil", "VENEZUELA WAS A MAIN SOURCE", s=124, sb=46)
    far = ease((f.c.span - 20) / 5); x, y = f.c.xy(-79.2, 22.1); f.text(x - 30, y - 100, "Cuba", 60, 1, CREAM, "play", "m"); country(f, (-66.0, 7.6), "Venezuela", 62, far); m = 1 - ease((t - a8) / .4); X = at("Nicolás Maduro") - .3; mx, my = f.c.xy(-66.6, 9.9); who(f, t, "maduro", 720, my + 10, 480, a7 + .5, a8 + .4); f.text(465, my - 150, "Nicolás", 48, ease((t - X) / .3) * m, CREAM, "play", "m"); f.text(465, my - 95, "Maduro", 48, ease((t - X) / .3) * m, CREAM, "play", "m")
    f.route((-68.5, 11.8), (-80.0, 21.6), ease((t - a8) / 1.4), GOLD, .9 if t > a8 else 0, 0, 6)
    for i in range(3): u = (t - a8) / 7 + .12 + .3 * i; q = ease((t - a8 - .3 - .15 * i) / .4); q > .01 and u < 1 and ship(f, t, "tanker", oil((-68.5, 11.8), (-80.0, 21.6), u), 84, q, True)
    return f
def oil(a, b, u): return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
KE = Track((a9 - .5, (-77.6, 17.2, 28, 18)), (b2 + .4, (-77.6, 17.4, 26.5, 18)))
def v5(t):
    f = Frame(KE(t)); borders(f, .5); cuba(f); usa(f, .3); title(f, t, a9 + .1, b1 + .05, "A tariff threat", "FOR ANY COUNTRY SENDING OIL", s=116, sb=46); title(f, t, b1 + .15, b2 + .3, "Almost no oil", "TANKERS STOP COMING", s=120, sb=46); x, y = f.c.xy(-79.2, 22.1); f.text(x - 60, y - 108, "Cuba", 58, 1, CREAM, "play", "m"); country(f, (-68.3, 8.4), "Venezuela", 46, 1); f.text(120, f.c.xy(-90, 19.4)[1], "Mexico", 50, 1, CREAM, "play", "m"); f.text(*f.c.xy(-85.2, 30.7), "United States", 52, 1, CREAM, "play", "m")
    s = ease((t - b1 + .1) / 1.2)
    for i, (p, q) in enumerate((((-89.6, 22.2), (-85.4, 22.9)), ((-68.5, 12.4), (-79.4, 21.2)), ((-66.2, 22.8), (-73.4, 21.6)))):
        u = min(1, .25 + (t - a9) / 7); u = u * (1 - s) + .02 * s; P = (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u); line(f, p, q, GOLD, 5, .7 * (1 - s)); ship(f, t, "tanker", P, 84, 1 - .75 * s, (q[0] < p[0]) != (t > b1))
    return f
def v6(t):
    f = Dark(t); title(f, t, b2 + .05, b3 + .1, "May: no fuel", "CUBA RUNS OUT OF DIESEL AND FUEL OIL", s=124, sb=44, band=False); k = 1 - ease((t - b3 + .1) / .35)
    f.sprite("havana_block", W / 2, 1050, 520, .92 * k, t=t, shadow=False); who(f, t, "cuban_family", 350, 1345, 500, b2 - .1, b3 + .2); who(f, t, "cuban_driver", 850, 1345, 560, b2 + .1, b3 + .2)
    title(f, t, b3 + .1, 99, "Talks", "BUT NO DEAL", s=140, sb=54, band=False); who(f, t, "embassy_door", W / 2, 1330, 760, b3 - .05); return f
KF = Track((b4 - .5, (-82.0, 23.0, 7.0, 24)), (b6 + .4, (-82.2, 23.0, 5.0, 24)))
def v7(t):
    f = Frame(KF(t), dim=.08); borders(f, .5); cuba(f); usa(f); title(f, t, b4 + .05, b5 + .1, "The strike", "28 DECEMBER 2026, BEFORE DAWN", s=130, sb=46); title(f, t, b5 + .2, b6 + .3, "One person injured", "SAYS CUBA'S PRESIDENT", s=106, sb=46); f.pin(*HAV, t, b4 - 1, "Havana", "", "l", 1, 64, RED); country(f, (-80.6, 21.75), "Cuba", 84, 1); salvo(f, t, b4 - .2); return f
def v8(t):
    f = Dark(t); title(f, t, b6 + .05, 99, "Ties cut", "CUBA ENDS DIPLOMATIC RELATIONS WITH THE US", s=140, sb=42, band=False); who(f, t, "embassy_door", 400, 1180, 640, b6 - .1); who(f, t, "bruno_rodriguez", 800, 1290, 580, b6 + .15); f.text(800, 1300, "Bruno Rodríguez", 40, ease((t - b6 - .3) / .4), CREAM, "play", "m"); f.text(800, 1356, "CUBA'S FOREIGN MINISTER", 28, ease((t - b6 - .3) / .4), GOLD, "osw", "m", 2); return f
def v9(t):
    f = Dark(t); who(f, t, "trump", 290, 1330, 640, b7 - .1); who(f, t, "diaz_canel", 800, 1330, 640, b8 - .1); says(f, t, ((200, "Trump:", "“We're not finished.”", b7 + .1), (420, "Cuba:", "we will defend ourselves.", b8))); [f.text(x, 1345, n, 36, ease((t - q) / .4), CREAM, "play", "m") for x, n, q in ((290, "Donald Trump", b7), (800, "Miguel Díaz-Canel", b8))]; return f
KG = Track((c1 - .5, (-80.4, 22.6, 11, 22)), (TOTAL + 1, (-80.4, 22.6, 9.8, 22)))
def v10(t):
    f = Frame(KG(t), dim=.08); borders(f, .5); cuba(f); usa(f); title(f, t, c1 + .05, c2 + .05, "What we know", "AS OF 28 DECEMBER 2026", s=122, sb=48); title(f, t, c2 + .15, 99, "Still changing", "AS OF 28 DECEMBER 2026", s=122, sb=48); f.pin(*HAV, t, c1, "Havana", "", "l", 1, 58, RED); who(f, t, "cuban_woman", 790, 1330, 560, c1 - .1); country(f, (-81.9, 21.0), "Cuba", 80, 1); f.band(ease((t - c2) / .5), 1380); more(f, t, c2 + .6); return f
SHOTS = [(0, v0), (a1, v1), (a2, v2), (a3, v3), (a6, v4), (a9, v5), (b2, v6), (b4, v7), (b6, v8), (b7, v9), (c1, v10)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def beds(put):
    """quiet war beds for ses.py; returns the stretches where the voice is alone"""
    put("siren", .3, -33, 5.5, 1.5, i=1.0, o=2.0); put("siren", b4 + .2, -34, 5.0, 2, pan=-.3, i=.8, o=2); put("yangin", at("in the harbor") + .3, -34, a2 - at("in the harbor") - .2, 1.5, i=.6, o=.8)
    for t, d in ((a2, a3 - a2), (a8, b2 - a8), (c1, TOTAL - c1)): put("dalga", t, -37, min(d, 14), i=.8, o=1.4)
    put("deniz", a8 + .4, -37, 3.4, 4.2, i=.3, o=1.0); return [(b2 - .1, b4 - .3), (b6 - .1, c1 - .1)]
def cover():
    f = v0(1.2, True); top(f, 1, 800); [f.sprite(n, x, 1640, h, 1, t=0) for n, x, h in (("shipyard_damaged", W / 2, 640), ("trump", 235, 660), ("diaz_canel", 845, 660))]; [f.text(W / 2, 250 + i * 155, l, 134, 1, c, "play", "m") for i, (l, c) in enumerate((("Why Did America", CREAM), ("Attack Cuba?", GOLD)))]; return f.finish(1.2)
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
    if m == "kapak": cv2.imwrite(f"{OUT}/kapak.jpg", cover()[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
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

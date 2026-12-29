"""The Iran war documentary in one minute: vertical (1080x1920) for YouTube Shorts and Instagram Reels, burned captions without a box.
PLAKA=<plates> python short.py kare t1 t2 ... | kapak | video out.mp4 | sure.   Words: ../ozet.json, voice: ../ozet.flac, sound: ses.py"""
import os, sys, json, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, UP); sys.path.insert(0, os.path.dirname(os.path.dirname(UP)))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
TR = os.environ.get("DIL") == "tr"            # private Turkish version (never published): Turkish captions and screen texts, same picture
if TR:
    B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR"); _text = B.text; CEV = {
        "Iran": "İran", "Oman": "Umman", "Israel": "İsrail", "Lebanon": "Lübnan", "Tehran": "Tahran", "Strait of": "Hürmüz", "Hormuz": "Boğazı", "Strait of Hormuz": "Hürmüz Boğazı", "Bahrain": "Bahreyn", "Qatar": "Katar", "Kuwait": "Kuveyt", "UAE": "BAE", "Saudi Arabia": "Suudi Arabistan", "Islamabad": "İslamabad", "PAKISTAN": "PAKİSTAN",
        "One strait,": "Tek boğaz,", "one war": "tek savaş", "28 February 2026": "28 Şubat 2026", "TWO DAYS AFTER THE TALKS": "GÖRÜŞMELERDEN İKİ GÜN SONRA", "Ali Khamenei": "Ali Hamaney", "IRAN'S SUPREME LEADER, 1989 – 2026": "İRAN'IN DİNÎ LİDERİ, 1989 – 2026",
        "The US and Israel say:": "ABD ve İsrail:", "no nuclear weapon for Iran.": "İran'a nükleer silah yok.", "Iran says:": "İran:", "we are not seeking one.": "peşinde değiliz.", "Iran fires back": "İran'dan karşılık", "WITHIN HOURS": "SAATLER İÇİNDE", "The map": "Harita", "IRAN'S OTHER WEAPON": "İRAN'IN DİĞER SİLAHI",
        "Closed": "Kapalı", "THE STRAIT OF HORMUZ, EARLY MARCH": "HÜRMÜZ BOĞAZI, MART BAŞI", "1/5 of the world's oil": "Dünya petrolünün", "USED TO PASS HERE": "BEŞTE BİRİ BURADAN GEÇİYORDU", "Prices jumped": "Fiyatlar fırladı", "AROUND THE WORLD": "BÜTÜN DÜNYADA", "April: a ceasefire": "Nisan: ateşkes", "PAKISTAN IN THE MIDDLE": "ARABULUCU PAKİSTAN",
        "Shehbaz Sharif": "Şahbaz Şerif", "PRIME MINISTER, PAKISTAN": "PAKİSTAN BAŞBAKANI", "Talks fail": "Görüşme sonuçsuz", "AMERICA BLOCKADES IRAN'S PORTS": "AMERİKA İRAN LİMANLARINI ABLUKAYA ALIYOR", "Two locks,": "İki kilit,", "one water": "tek su", "June: a deal": "Haziran: anlaşma", "SIGNED BY BOTH PRESIDENTS": "İKİ CUMHURBAŞKANI İMZALADI",
        "Masoud Pezeshkian": "Mesud Pezeşkiyan", "Three weeks": "Üç hafta", "THEN IT FELL APART": "SONRA DAĞILDI", "Thousands were killed": "Binlerce insan öldü", "Millions": "Milyonlar", "left their homes": "evini terk etti", "The war is not over": "Savaş bitmedi", "AS OF 28 DECEMBER 2026": "28 ARALIK 2026 İTİBARIYLA", "FULL DOCUMENTARY ON THE CHANNEL": "BELGESELİN TAMAMI KANALDA"}
    def text(txt, *a, **k):
        if txt not in CEV and txt not in ("Donald Trump", "Pakistan", "Katar") and any(c.isalpha() for c in txt) and txt not in SEEN: SEEN.add(txt)
        return _text(CEV.get(txt, txt), *a, **k)
    SEEN = set(); B.text = text
import story as S
from story import Track, who, onmap, ship, strike, blast, line, laneline, lane, label, country, borders, iran, G, Frame, Cam, ease, eout, fade, GOLD, CREAM, BLUE, RED, TEH, ISF, QOM, KER, NAT, TLV, DOH, MAN, KWT, ABU, RUH, ISB, BEY, SEA_US, HRM, GULF, FROM, WAITS
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
@functools.lru_cache(1)
def _dark():
    a = cv2.GaussianBlur(cv2.resize(B.ground(Cam(52, 29.5, 15, 0)), (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32); m = a.mean(2, keepdims=True); g = np.clip(m - 118 + 120, 0, 255); return (g * np.array((.24, .40, .50), np.float32) + (a - m) * .10).clip(0, 255).astype(np.uint8)
@functools.lru_cache(1)
def _pool(): y, x = np.mgrid[0:H, 0:W]; return (.52 + .86 * np.exp(-(((x - W / 2) / 600) ** 2 + ((y - H * .47) / 700) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
WD = json.load(open(os.path.join(UP, "ozet.json"))); S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at; TALK = WD[-1][1]; TOTAL = TALK + 2.4
# ---------------------------------------------------------------- captions, as in the Hasidic summary
def phrases():
    o, c = [], []
    for w in json.load(open(os.path.join(UP, "ozet_tr.json"))) if TR else WD:
        c.append(w)
        if w[2][-1] in ".,?!" or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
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
def more(f, t, t0): k = ease((t - t0) / .5); f.rule(W / 2 - 120 * k, 1590, 240 * k, k); f.text(W / 2, 1610, "FULL DOCUMENTARY ON THE CHANNEL", 42, k, CREAM, "osw", "m", 3)
a1, a2, a3, a4, a5, a6, a7, a8, a9 = [at(p) for p in ("On February 28", "Its supreme leader", "They said Iran must", "Iran said it was", "Within hours", "Then it used", "Iran declared the", "About a fifth", "Prices jumped")]
b1, b2, b3, b4, b5, b6, c1, c2, c3, c4 = [at(p) for p in ("In April", "But talks failed", "Two locks", "In June", "It lasted three", "Each blamed", "Thousands of", "Millions had", "And as of", "The full story")]
KA = Track((-1, (56.35, 26.35, 3.5, 30)), (a1 + .3, (56.4, 26.4, 3.1, 30)))
def v0(t, cap=False):
    f = Frame(KA(t)); borders(f, .5); iran(f, .16); cap or country(f, (57.0, 27.35), "Iran", 84, 1); cap or country(f, (56.27, 25.98), "Oman", 62, 1); cap or label(f, (55.42, 25.98), "Strait of", 56, 1, (200, 240, 246), 1); cap or label(f, (55.42, 25.80), "Hormuz", 56, 1, (200, 240, 246), 1); laneline(f, .7, 0, 1, w=5)
    for i in range(7): ship(f, t, ("tanker", "cargo_ship")[i % 3 == 1], lane(.34 + .066 * i + .006 * t), 92)
    not cap and two(f, t, -2, a1 + .2, "One strait,", "one war", s=124); return f
KB = Track((a1 - .5, (45.6, 31.0, 28, 18)), (a2 + .4, (45.9, 31.2, 26.5, 18)))
def v1(t):
    f = Frame(KB(t)); borders(f, .5); iran(f, .34); title(f, t, a1 + .05, a2 + .3, "28 February 2026", "TWO DAYS AFTER THE TALKS", s=104); f.pin(*TLV, t, a1 + .3, "Israel", "", "r", 1, 54, BLUE); country(f, (55.0, 30.6), "Iran", 92, 1); X = at("attacked Iran") - 1.1
    for i, (a, b) in enumerate(((TLV, TEH), (SEA_US, ISF), (TLV, KER), (SEA_US, QOM), (TLV, ISF))): strike(f, t, a, b, X + i * .22, 1.3, BLUE, "jet_top", .14 + .02 * i); blast(f, t, *f.c.xy(*b), X + 1.3 + i * .22, 120, smoke=110)
    return f
KC = Track((a2 - .5, (53.4, 34.4, 9, 26)), (a3 + .4, (53.4, 34.4, 8.4, 26)))
def v2(t):
    f = Frame(KC(t), dim=.18); borders(f, .4); iran(f, .2); title(f, t, a2 + .1, a3 + .3, "Ali Khamenei", "IRAN'S SUPREME LEADER, 1989 – 2026", s=118, sb=42); f.pin(*TEH, t, a2, "Tehran", "", "l", 1, 56, RED); who(f, t, "ali_khamenei", W / 2 + 90, 1350, 780, a2 + .05); return f
def v3(t):
    f = Dark(t); who(f, t, "us_delegate", 290, 1340, 660, a3 - .1); who(f, t, "iran_delegate", 800, 1340, 660, a4 - .1)
    for y, h, l, t0 in ((190, "The US and Israel say:", "no nuclear weapon for Iran.", a3), (420, "Iran says:", "we are not seeking one.", a4)): k = ease((t - t0) / .4); f.text(W / 2, y, h, 58, k, GOLD, "play", "m"); f.text(W / 2, y + 84, l, 66, k, CREAM, "play", "m")
    return f
g = at("and at Gulf"); KD = Track((a5 - .5, (45.5, 30.5, 26, 18)), (g - .1, (45.5, 30.5, 24.5, 18)), (g + 1.3, (51.2, 27.3, 12.5, 22)), (a6 + .4, (51.3, 27.3, 11.6, 22)))
def v4(t):
    f = Frame(KD(t)); borders(f, .5); iran(f, .36); near = ease((15.5 - f.c.span) / 2.5); title(f, t, a5 + .05, a6 + .3, "Iran fires back", "WITHIN HOURS", s=112); country(f, (53.4, 29.9), "Iran", 84, near); country(f, (54.6, 32.0), "Iran", 90, ease((f.c.span - 19) / 3)); f.pin(*TLV, t, a5, "Israel", "", "r", ease((f.c.span - 19) / 3), 54, t1=g + 1)
    for i, a in enumerate((KER, TEH, ISF)): strike(f, t, a, TLV, at("fired at Israel") - .6 + i * .25, 1.0, RED, bend=.12 + .05 * i, t1=g + 1)
    for i, ((p, n, nm, _, s), a) in enumerate(zip(GULF[:4], FROM)): t0 = g + .9 + i * .42; f.fill(G(n), (238, 178, 88), .42 * ease((t - t0) / .4), .9, 2); strike(f, t, a, p, t0 - .5, .9, RED, h=34, keep=.35); f.pin(*p, t, t0, "UAE" if len(nm) > 15 else nm, "", s, near, 54, RED)
    return f
KE = Track((a6 - .5, (53.6, 27.4, 15, 22)), (a7 - .2, (55.6, 26.6, 6.5, 28)), (a7 + 1.0, (56.35, 26.4, 3.9, 30)), (a8 - .1, (56.35, 26.4, 3.7, 30)), (a8 + 1.3, (54.4, 26.7, 9.6, 24)), (a9 + .4, (54.4, 26.7, 9.0, 24)))
def v5(t):
    f = Frame(KE(t)); borders(f, .5); iran(f, .22); s = f.c.span; near = ease((6.5 - s) / 2); K = at("closed") - .1; title(f, t, a6 + .05, a7 + .1, "The map", "IRAN'S OTHER WEAPON", s=130); title(f, t, a7 + .3, a8, "Closed", "THE STRAIT OF HORMUZ, EARLY MARCH", s=130, sb=42); title(f, t, a8 + .1, a9 + .3, "1/5 of the world's oil", "USED TO PASS HERE", s=100)
    laneline(f, .85 * ease((t - a8) / .5), 0, ease((t - a8) / 1.8), w=5); country(f, (57.0, 27.35), "Iran", 76, near); country(f, (56.27, 25.98), "Oman", 60, near * (1 - ease((t - K + .3) / .3)))
    for i in range(9): u = (i / 9 + .02) % 1; p = lane(u); ship(f, t, ("tanker", "cargo_ship")[i % 3 == 1], p, 92 if s < 6.5 else 66, 1 - (ease((t - K) / .35) if abs(p[0] - 56.5) < .55 else 0))
    x, y = f.c.xy(56.5, 26.55); q = ease((t - K) / .35); h = 300 if s < 6 else 190; f.glow(x, y, 220, GOLD, .35 * q); f.sprite("lock_closed", x, y + h * .45, h, q, t=t, shadow=False); return f
def v6(t): f = Dark(t); title(f, t, a9 + .05, b1 + .3, "Prices jumped", "AROUND THE WORLD", s=120, band=False); who(f, t, "driver_pump", W / 2, 1340, 860, a9 - .1); return f
KF = Track((b1 - .5, (65.5, 30.6, 23, 18)), (b2 + .4, (66.2, 30.8, 21.5, 18)))
def v7(t): f = Frame(KF(t)); borders(f, .45); iran(f, .2); title(f, t, b1 + .05, b2 + .3, "April: a ceasefire", "PAKISTAN IN THE MIDDLE", s=108); f.pin(*ISB, t, b1 + .2, "Islamabad", "PAKISTAN", "l", 1, 58); who(f, t, "sharif", 500, 1360, 600, at("Pakistan") - .1); f.text(660, 1230, "Shehbaz Sharif", 50, ease((t - at("Pakistan")) / .4)); f.text(662, 1300, "PRIME MINISTER, PAKISTAN", 33, ease((t - at("Pakistan")) / .4), CREAM, "osw", "l", 2); return f
KG = Track((b2 - .5, (57.6, 25.6, 8.6, 24)), (b4 + .4, (57.7, 25.6, 7.6, 24)))
def v8(t):
    f = Frame(KG(t)); borders(f, .5); iran(f, .26); country(f, (58.0, 28.1), "Iran", 84, 1); country(f, (57.4, 22.9), "Oman", 66, .9); title(f, t, b2 + .1, b3 + .05, "Talks fail", "AMERICA BLOCKADES IRAN'S PORTS", s=124, sb=42); two(f, t, b3 + .1, b4 + .3, "Two locks,", "one water", s=118); Z = at("America blockaded")
    line(f, (56.9, 24.75), (61.2, 24.85), BLUE, 7, .85 * ease((t - Z) / .6)); [ship(f, t, "destroyer", p, 88, ease((t - Z + .2 - i * .15) / .4), i % 2 == 0) for i, p in enumerate(((57.6, 24.4), (58.9, 23.45), (60.3, 24.1)))]; [ship(f, t, "tanker", p, 70) for p in ((54.9, 26.2), (54.3, 25.6), (57.35, 25.35), (55.5, 25.75))]
    for p, t0 in ((HRM, b3 - .1), ((58.9, 24.6), b3 + .35)): x, y = f.c.xy(*p); q = ease((t - t0) / .35); f.glow(x, y - 90, 190, GOLD, .35 * q); f.sprite("lock_closed", x, y + 80, 220, q, t=t, shadow=False)
    return f
def v9(t):
    f = Dark(t); title(f, t, b4 + .05, b5 + .1, "June: a deal", "SIGNED BY BOTH PRESIDENTS", s=124, band=False); k = 1 - ease((t - b5 + .1) / .3); who(f, t, "trump", 235, 1240, 600, b4); who(f, t, "pezeshkian", 845, 1240, 600, b4 + .1)
    [f.text(x, 1262, n, 40, ease((t - b4 - .2) / .4), CREAM, "play", "m") for x, n in ((235, "Donald Trump"), (845, "Masoud Pezeshkian"))]; f.sprite("document_pen", W / 2, 960, 285, ease((t - at("signed a deal") + .2) / .4) * k, t=t); f.sprite("document_torn", W / 2, 960, 285, 1 - k, t=t); title(f, t, b5 + .1, 99, "Three weeks", "THEN IT FELL APART", s=124, band=False, col=GOLD); return f
def v10(t): f = Dark(t); f.a = (f.a * .78).astype(np.uint8); who(f, t, "candle_woman", W / 2, 1330, 780, c1 - .2); f.text(W / 2, 270, "Thousands were killed", 88, fade(t, c1 + .1, c2 + .3, .6, .4), CREAM, "play", "m"); return f
KH = Track((c2 - .5, (43.0, 32.4, 24, 16)), (c3 + .4, (43.0, 32.4, 23, 16)))
def v11(t):
    f = Frame(KH(t), dim=.14); borders(f, .5); iran(f, .22, (214, 132, 76)); f.fill(G("Lebanon"), (226, 150, 78), .5, .9, 3); top(f, 1); k = fade(t, c2 + .1, c3 + .3, .5, .3); f.text(W / 2, 240, "Millions", 130, k, CREAM, "play", "m"); f.text(W / 2, 400, "left their homes", 88, k, CREAM, "play", "m")
    u = t - c2; x, y = f.c.xy(*BEY); who(f, t, "lebanon_family", x + 20 + 5 * u, y - 14, 400, c2 + .1, flip=True); f.pin(*BEY, t, c2 + .1, "Lebanon", "", "r", 1, 60); x, y = f.c.xy(50.4, 31.6); who(f, t, "iran_family", x - 8 * u, y, 400, c2 - .1); f.text(x + 20, y + 8, "Iran", 60, ease((t - c2) / .4), anchor="m"); return f
KI = Track((c3 - .5, (56.5, 26.2, 7.5, 24)), (TOTAL + 1, (56.6, 26.2, 6.4, 24)))
def v12(t):
    f = Frame(KI(t)); borders(f, .5); iran(f, .24); title(f, t, c3 + .05, 99, "The war is not over", "AS OF 28 DECEMBER 2026", s=100); label(f, (54.7, 25.35), "Strait of Hormuz", 50, 1, (200, 240, 246), 1)
    for i, u in enumerate((.42, .62)): p = lane(u); b = t > c3 + .5 + .4 * i; ship(f, t, "tanker_smoke" if b else "tanker", p, 150 if b else 96); blast(f, t, *f.c.xy(*p), c3 + .5 + .4 * i, 120)
    [ship(f, t, "destroyer", p, 88, 1, i % 2 == 0) for i, p in enumerate(((57.6, 24.4), (58.7, 24.2)))]; f.band(ease((t - c4) / .5), 1380); more(f, t, c4); return f
SHOTS = [(0, v0), (a1, v1), (a2, v2), (a3, v3), (a5, v4), (a6, v5), (a9, v6), (b1, v7), (b2, v8), (b4, v9), (c1, v10), (c2, v11), (c3, v12)]; SHOTS = [(a, S.pins_on_top(s)) for a, s in SHOTS]; DIS = .18
def cover():
    import kapak_savas; return kapak_savas.cover("dikey", "tr" if TR else "en")          # the approved battle map cover, upright
def frame(t):
    if t < .09: return cover()                    # three frames: YouTube and Instagram take the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g_ = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g_.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g_ = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g_.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "sure": print(round(TOTAL, 1), [round(a, 1) for a, _ in SHOTS]); sys.exit()
    if m != "video": S.load()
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

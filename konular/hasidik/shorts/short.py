"""Vertical Shorts cut from the documentary's world (1080x1920, burned captions).
python short.py <yazim|sapka|ozet>[_tr] kare t1 t2 ...   |   parca a b out.mp4   |   video out.mp4   |   sure
Word times: <name>.json (from the voice); until the voice exists they are estimated from metin.txt."""
import os, sys, json, re, math, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
import story as S
from story import Track, who, G, borders, Frame, Cam, ease, eout, fade, cl, GOLD, CREAM, INK, SATU, LYUB, BELZ, BOBO, SKV, NSQ, NYC
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); WHITE = (250, 250, 244); GER = (21.24, 52.03)
@functools.lru_cache(1)
def _dark():
    f = B.ground(Cam(22.5, 49.4, 13, 0)); a = cv2.GaussianBlur(cv2.resize(f, (1360, 2418), interpolation=cv2.INTER_CUBIC), (0, 0), 5).astype(np.float32); g = a.mean(2, keepdims=True); return np.clip((g - 128) * 1.5 + 112, 0, 255) * np.array([.34, .325, .31], np.float32)
@functools.lru_cache(1)
def _pool():
    y, x = np.mgrid[0:H, 0:W]; return (.55 + .95 * np.exp(-(((x - W / 2) / 560) ** 2 + ((y - H * .47) / 640) ** 2)))[..., None].astype(np.float32)
S._dark, S._pool = _dark, _pool; Dark = S.Dark
NAME = sys.argv[1]; TR = NAME.endswith("_tr"); KEY = NAME.removesuffix("_tr")        # yazim | sapka | ozet (+ _tr)
TXT = re.search(rf"== {NAME} .*?==\n(.+?)\n\n", open(os.path.join(HERE, "metin.txt"), encoding="utf-8").read(), re.S).group(1).split()
def words():
    p = os.path.join(HERE, NAME + ".json")
    if os.path.exists(p): return json.load(open(p))
    t, o = .1, []
    for w in TXT: d = .13 + .043 * len(w); o.append([t, t + d, w]); t += d + (.42 if w[-1] in ".?!" else .18 if w[-1] == "," else .03)
    return o
WD = words(); S.WD = WD; S.LOW = ["".join(c for c in w[2].lower() if c.isalnum()) for w in WD]; at = S.at
if TR:                              # the Turkish version: the same scenes, pinned to the Turkish words, with Turkish words on screen
    AT = {"But the story starts": "Ama hikâye burada", "After the Second": "İkinci Dünya", "In the 1950s": "1950'lerde", "They wanted to call": "Adını New Skvir", "But the village says": "Ama köye göre", "And New Skvir": "Ve New Skvir", "So it's not about": "Yani adın", "It's about a town": "Bir kasabayla",
          "Skvyra": "Skvira", "In Yiddish": "Yidişçesi", "A group of": "Bir grup", "village They": "köylerini", "got it wrong": "yanlış yazmış", "New Skvir": "New Skvir", "New Square": "New Square",
          "All three": "Üçü de", "The big fur": "Büyük kürk", "Not on a normal": "Sıradan bir", "The tall one": "Uzun olanı", "And the last one": "Peki ya sonuncusu", "So where do": "Peki kürk şapkalar", "So sometimes": "Yani bazen", "That's Lubavitch": "O Lubaviç", "But they were once": "Ama bir zamanlar", "Fashion changed": "Moda değişti", "The hat became": "Şapka gelenek", "Nobody knows": "Kimse kesin",
          "One named after": "Biri adını", "And one after": "Biri de", "So how did": "Peki Doğu", "These are Hasidic": "Bunlar Hasidik", "Their story starts": "Hikâyeleri 1700'lerde", "A healer": "Baal Şem", "You can get": "Tanrı'ya günlük", "With prayer": "Duayla", "With joy": "Neşeyle", "Even with": "Hatta dansla", "The movement spread": "Hareket Doğu", "People gathered": "İnsanlar rebbe", "called rebbes": "rebbe denen", "And many groups": "Ve birçok", "In Yiddish Bobowa": "Yidişçede Bobowa", "Lyubavichi was": "Lyubaviçi Lubaviç'ti", "And Satu Mare": "Satu Mare ise",
          "Then came": "Sonra İkinci", "murdered six": "altı milyon", "Most of": "Avrupa'daki Hasidiklerin", "Hundreds of": "Yüzlerce topluluk", "Some people": "Bazıları kaçmıştı", "And in Brooklyn": "Ve Brooklyn'de", "They brought": "Geleneklerini dilleri", "and the names": "ve kasabalarının", "Today these": "Bugün bu", "an ocean away": "başladıkları yerden", "So where does": "Peki senin"}
    SAY = {"Named": "Adı bir", "by a typo?": "yazım hatası mı?", "Ukraine": "Ukrayna", "Kyiv": "Kiev", "Skvyra": "Skvira", "UKRAINE": "UKRAYNA", "in Yiddish: Skvir": "Yidişçesi: Skvir", "New York City": "New York", "a new village": "yeni bir köy", "1950s": "1950'LER", "One wrong key?": "Tek yanlış tuş mu?", "Not a square.": "Meydan değil.", "A town.": "Bir kasaba.",
           "Shtreimel": "Ştreymel", "Fedora": "Fötr", "LYUBAVICHI": "LYUBAVİÇİ", "Who is": "Hangisi", "Hasidic?": "Hasidik?", "All three.": "Üçü de.", "MARRIED MEN, IN MANY GROUPS": "BİRÇOK GRUPTA, EVLİ ERKEKLER", "POLAND": "POLONYA", "ROMANIA": "ROMANYA", "RUSSIA": "RUSYA", "A normal Tuesday": "Sıradan bir salı", "SOME GROUPS WITH POLISH ROOTS": "POLONYA KÖKENLİ BAZI GRUPLAR", "LUBAVITCH": "LUBAVİÇ", "Lyubavichi": "Lyubaviçi",
           "Where from?": "Nereden geliyor?", "Nobody knows": "Kimse bilmiyor", "a fashion": "moda", "a tradition": "gelenek", "Once in fashion": "Bir zamanlar moda", "A hat can be": "Bir şapka,", "a clue to a town": "bir kasabanın ipucu", "FULL DOCUMENTARY ON THE CHANNEL": "LITTLE MAP STORIES",
           "Hasidic Jews?": "Kimdir?", "Who Are": "Hasidikler", "THE MAP BEHIND THE NAMES": "ADLARIN ARKASINDAKİ HARİTA", "SATU MARE, ROMANIA": "SATU MARE, ROMANYA", "LYUBAVICHI, RUSSIA": "LYUBAVİÇİ, RUSYA", "BOBOWA, POLAND": "BOBOWA, POLONYA", "Lubavitch": "Lubaviç", "Hasidic Jews": "Hasidik Yahudiler", "The 1700s": "1700'ler", "WHERE THE STORY BEGINS": "HİKÂYENİN BAŞLADIĞI YER", "TODAY'S WESTERN UKRAINE": "BUGÜNKÜ BATI UKRAYNA", "Closer to God": "Tanrı'ya yakın,", "in everyday life": "günlük hayatta", "prayer": "dua", "joy": "neşe", "dance": "dans",
           "Chernobyl": "Çernobil", "Poland": "Polonya", "Romania": "Romanya", "Hungary": "Macaristan", "the leader of a Hasidic group": "bir Hasidik grubun önderi", "in Yiddish: Bobov": "Yidişçesi: Bobov", "in Yiddish: Lubavitch": "Yidişçesi: Lubaviç", "in Yiddish: Satmar": "Yidişçesi: Satmar", "Six million Jews": "Altı milyon Yahudi", "were murdered": "öldürüldü", "Starting again": "Yeniden başlangıç", "BROOKLYN, AFTER THE WAR": "SAVAŞTAN SONRA BROOKLYN", "FROM SATU MARE": "SATU MARE'DEN", "FROM LYUBAVICHI": "LYUBAVİÇİ'DEN", "FROM BOBOWA": "BOBOWA'DAN", "Where does your": "Senin kasabanın", "town's name come from?": "adı nereden geliyor?"}
    at = lambda p, n=1, end=False: S.at(AT[p], 2 if p == "New Square" else 1, end)
    for k in ("play", "osw", "gar", "gsb"): B.FONTS[k] = "tam/" + B.FONTS[k]
    _text = B.text; B.text = functools.lru_cache(400)(lambda txt, *a: _text(SAY.get(txt, txt), *a))
TALK = WD[-1][1]; TOTAL = TALK + 2.6
# ---------------------------------------------------------------- captions: short phrases, the spoken word in gold
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if w[2][-1] in ".,?!" or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
    return o + ([c] if c else [])
PH = phrases()
CAPW, CAPG, CAP = (252, 249, 240), (246, 200, 96), os.environ.get("CAP", "B")
@functools.lru_cache(400)
def letters(txt, size, col):        # caption word without any box: a thin dark edge that follows the letters (the user found the shaded box disturbing)
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(B.ROOT, "fonts", B.FONTS["osw"] + ".ttf"), size); n = (int(f.getlength(txt, features=B.FT)) + len(txt) + 60, int(size * 1.5) + 48); L = []
    for sw in (0, 5):
        im = Image.new("L", n, 0); d = ImageDraw.Draw(im); x = 24
        for ch in txt: d.text((x, 24), ch, font=f, fill=255, stroke_width=sw, features=B.FT); x += f.getlength(ch, features=B.FT) + 1
        L.append(np.asarray(im).astype(np.float32) / 255)
    m, o = L; sh = np.clip(np.roll(o if CAP == "A" else m, 3, 0), 0, 1); sh = cv2.GaussianBlur(sh, (0, 0), 2.5) * (.45 if CAP == "A" else .95); o = np.maximum(o * .92, sh) if CAP == "A" else sh
    a = m + o * (1 - m); return np.dstack([m[..., None] * np.array(col, np.float32) + (o * (1 - m))[..., None] * np.array((18, 16, 15), np.float32), a]).astype(np.float32)
def caption(f, t):
    for i, p in reversed(list(enumerate(PH))):
        e = min(PH[i + 1][0][0] if i + 1 < len(PH) else p[-1][1] + .5, p[-1][1] + .5)
        if p[0][0] - .04 <= t < e:
            sz = 82; ws = [B.text(w[2], sz, CREAM, "osw", 1)[1] for w in p]; x = W / 2 - (sum(ws) + 20 * (len(p) - 1)) / 2; tot = sum(ws) + 20 * (len(p) - 1)
            for w, l in zip(p, ws): im = letters(w[2], sz, CAPG if w[0] - .03 <= t < w[1] + .12 else CAPW); f.blit(im, x - 24, 1400 - 24); x += l + 20
            return
def head(f, t, t0, t1, a, b="", y=250, s=130):
    k = fade(t, t0, t1, .35, .3); f.text(W / 2, y, a, s, k, CREAM, "play", "m"); b and f.text(W / 2, y + s * 1.02, b, s, k, GOLD, "play", "m")
def tag(f, x, y, big, small, k): f.text(x, y, big, 76, k, CREAM, "play", "m"); f.text(x, y + 104, small, 34, k, GOLD, "osw", "m", 3)
def north(f):                       # no map data beyond 80 N: the far north sinks into dark blue
    y = f.c.xy(f.c.lon, 80)[1]
    if y > -160: k = np.clip((np.arange(H) - y - 10) / 170, 0, 1)[:, None, None]; f.a = (f.a * k + np.array((17, 26, 36)) * (1 - k)).astype(np.uint8)
def more(f, t, t0):
    k = ease((t - t0) / .5); f.rule(W / 2 - 120 * k, 1590, 240 * k, k); f.text(W / 2, 1610, os.environ.get("SON", "FULL DOCUMENTARY ON THE CHANNEL"), 42, k, CREAM, "osw", "m", 3)
def sign(f, txt, k=1.0, a=1.0, y=1300, h=850): f.sprite("road_sign", W / 2, y, h, a, t=0, shadow=False); f.text(W / 2, y - h + h * .132, txt, 106, k * a, WHITE, "osw", "m", 4)
# ---------------------------------------------------------------- 1: the typo
if KEY == "yazim":
    a1, a2, a3, a4, a5, a6, a7, a8 = at("But the story starts"), at("After the Second"), at("In the 1950s"), at("They wanted to call"), at("But the village says"), at("And New Skvir"), at("So it's not about"), at("It's about a town")
    C = Track((a1 - .5, (27.5, 48.6, 9.5, 24)), (a2 - .1, (28.9, 48.55, 7.6, 24)), (a3 - .1, (-73.95, 41.02, 1.25, 26)), (a4 + .5, (-73.98, 41.03, 1.1, 26)))
    CZ = Track((a8 - .6, (-22, 40, 126, 8)), (TOTAL + 1, (-22, 41, 120, 8)))
    def s0(t): f = Dark(t); sign(f, "NEW SQUARE"); head(f, t, -1, a1, "Named", "by a typo?", 120, 134); return f
    def s1(t):
        f = Frame(C(t)); north(f); borders(f, .35); f.outline(G("Ukraine"), GOLD, .8 * (1 - ease((t - a2) / .5)), 2); f.band(1 - ease((t - a2) / .5), 1150); q = 1 - ease((t - a2) / .5)
        head(f, t, a1 + .2, a2, "Ukraine", "", 230); f.pin(30.52, 50.45, t, a1, "Kyiv", "", "r", .8 * q, 40); x, y = f.c.xy(*SKV); f.pin(*SKV, t, at("Skvyra") - .3, "Skvyra", "UKRAINE", "l", q, 74); f.text(x - 26, y + 34, "in Yiddish: Skvir", 60, q * ease((t - at("In Yiddish")) / .4), GOLD, "gar", "r")
        g = at("A group of"); [who(f, t, n, 250 + 290 * i, 1360, 400, g + .15 * i, a2) for i, n in enumerate(("traveler_man", "scholar_book", "woman_scarf"))]
        if t > a2: f.route(SKV, NSQ, eout((t - a2) / ((a3 - a2) * .62)), bend=.10, w=6)
        n = at("village They") - .2; f.pin(-73.97, 40.72, t, a3 - .1, "New York City", "", "r", 1, 46); f.pin(*NSQ, t, n, "a new village", "1950s", "r", 1, 66); x, y = f.c.xy(*NSQ); who(f, t, "family_arrive", x - 150, y + 420, 420, n + .2); return f
    def s2(t):
        f = Dark(t); q = ease((t - a5) / .4) * (1 - ease((t - a6 + .1) / .4)); w = at("New Square", 2); g = at("got it wrong") - .1; sign(f, "NEW SKVIR", ease((t - at("New Skvir") + .1) / .3) * (1 - ease((t - w + .25) / .25)), 1 - q); t > w - .1 and f.text(W / 2, 1300 - 850 + 850 * .132, "NEW SQUARE", 106, ease((t - w) / .2) * (1 - q), WHITE, "osw", "m", 4)
        f.sprite("typist", W / 2, 1260, 820, q * (1 - ease((t - g) / .25)), t=t); f.sprite("typist_oops", W / 2, 1260, 820, q * ease((t - g) / .25), t=t); head(f, t, a5 + .1, a6 - .1, "One wrong key?", "", 210, 120); return f
    def s3(t): f = Dark(t); f.text(W / 2, 470, "Not a square.", 140, ease((t - a7) / .3), CREAM, "play", "m"); return f
    def s4(t):
        f = Frame(CZ(t)); north(f); f.route(NSQ, SKV, ease((t - a8 + .1) / 1.6), bend=.13, w=7); f.text(W / 2, 300, "A town.", 150, ease((t - a8 - .1) / .4), CREAM, "play", "m"); x, y = f.c.xy(*NSQ); f.dot(x, y, 1, r=12); f.text(x - 30, y + 34, "New Square", 58, 1); k = ease((t - a8 - 1.1) / .4); x, y = f.c.xy(*SKV); f.dot(x, y, k, r=12); f.text(x + 30, y + 34, "Skvyra", 58, k, anchor="r"); more(f, t, TALK - .2); return f
    SHOTS = [(0, s0), (a1, s1), (a4, s2), (a7, s3), (a8, s4)]
# ---------------------------------------------------------------- 2: the hats
elif KEY == "sapka":
    b0, b1, b2, b3, b4, b5, b6 = at("All three"), at("The big fur"), at("Not on a normal"), at("The tall one"), at("And the last one"), at("So where do"), at("So sometimes")
    H3 = (("hat_shtreimel", 200, 500, "Shtreimel", "SATU MARE"), ("hat_spodik", 545, 540, "Spodik", "GER"), ("hat_fedora", 890, 480, "Fedora", "LYUBAVICHI"))
    def trio(f, t, y): [f.sprite(n, x, y, h, 1, t=t, shadow=False) for n, x, h, _, _ in H3]
    def h0(t):
        f = Dark(t); trio(f, t, 1150); head(f, t, -1, b0 - .1, "Who is", "Hasidic?", 230, 150); head(f, t, b0, b1 + .3, "All three.", "", 330, 170); return f
    CM = Track((b1 - .5, (22.6, 46.4, 10.5, 22)), (b2 + .3, (22.7, 46.9, 9.2, 22))); CP = Track((b3 - .5, (20.6, 49.5, 12.5, 22)), (b4 + .3, (20.9, 49.9, 11, 22))); CL = Track((b4 - .5, (30.4, 52.6, 13, 22)), (b5 + .3, (30.7, 52.9, 11.5, 22)))
    def hat(t, cam, spr, name, sub, t0, t1, pins, land):
        f = Frame(cam(t), dim=.12); borders(f, .35); [f.fill(G(n), (178, 152, 106), .22, .6, 2) for n in land]; f.band(1.0, 1100); tag(f, W / 2, 200, name, sub, fade(t, t0, t1 + .4, .35, .3))
        for i, (p, n, s, d) in enumerate(pins): f.pin(*p, t, t0 + .5 + .25 * i, n, s, d, 1, 54)
        f.sprite(spr, W / 2, 1385, 540, ease((t - t0 + .3) / .4), t=t, shadow=False); return f
    def h1(t): return hat(t, CM, "hat_shtreimel", "Shtreimel", "MARRIED MEN, IN MANY GROUPS", b1, b2, ((BELZ, "Belz", "UKRAINE", "r"), (BOBO, "Bobowa", "POLAND", "l"), (SATU, "Satu Mare", "ROMANIA", "r")), ("Romania", "Poland", "Ukraine"))
    def h2(t): f = Dark(t); who(f, t, "satmar_man", W / 2, 1290, 760, b2 - .1); head(f, t, b2, b3 + .3, "A normal Tuesday", "", 300, 116); return f
    def h3(t): return hat(t, CP, "hat_spodik", "Spodik", "SOME GROUPS WITH POLISH ROOTS", b3, b4, ((GER, "Ger", "POLAND", "r"),), ("Poland",))
    def h4(t): return hat(t, CL, "hat_fedora", "Fedora", "LUBAVITCH", at("That's Lubavitch") - .1, b5, ((LYUB, "Lyubavichi", "RUSSIA", "l"),), ("Russia",))
    def h5(t):
        f = Dark(t); a, b, c = at("But they were once"), at("Fashion changed"), at("The hat became"); head(f, t, b5, a, "Where from?", "", 260, 140); head(f, t, at("Nobody knows") - .1, a, "", "Nobody knows", 330, 116); f.sprite("fur_hat", W / 2, 1000, 330, fade(t, b5, a + .1, .35, .3), t=t, shadow=False)
        k = ease((t - a) / .4); q = ease((t - b) / .6); f.sprite("hat_noble", W / 2 - 260 * q, 1180, 640 - 120 * q, k, t=t, shadow=False); f.sprite("hat_shtreimel", W / 2 + 270, 1180, 520, ease((t - c + .3) / .4), t=t, shadow=False); f.text(W / 2 - 260 * q, 1200, "a fashion", 64, k, CREAM, "gar", "m"); f.text(W / 2 + 270, 1200, "a tradition", 64, ease((t - c) / .4), GOLD, "gar", "m"); head(f, t, a + .1, b6, "Once in fashion", "", 280, 116); return f
    def h6(t):
        f = Dark(t); trio(f, t, 1080); head(f, t, b6, 99, "A hat can be", "a clue to a town", 230, 112)
        for i, (_, x, _, n, s) in enumerate(H3): k = ease((t - b6 - .3 - .2 * i) / .4); f.text(x, 1105, n, 56, k, CREAM, "play", "m"); f.text(x, 1185, s, 36, k, GOLD, "osw", "m", 2)
        more(f, t, TALK - .2); return f
    SHOTS = [(0, h0), (b1, h1), (b2, h2), (b3, h3), (b4, h4), (b5, h5), (b6, h6)]
# ---------------------------------------------------------------- 3: the whole documentary in one minute
else:
    from story import WIL, CRH, BOP, MEDZ, LIGHTS, NAMES
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15 = [at(p) for p in ("One named after", "And one after", "So how did", "These are Hasidic", "Their story starts", "The movement spread", "People gathered", "And many groups", "Then came", "Some people", "And in Brooklyn", "and the names", "Today these", "an ocean away", "So where does")]
    TOWNS = ((WIL, SATU, "Satu Mare", "ROMANIA", "r", "Satmar", "SATU MARE"), (CRH, LYUB, "Lyubavichi", "RUSSIA", "l", "Lubavitch", "LYUBAVICHI"), (BOP, BOBO, "Bobowa", "POLAND", "l", "Bobov", "BOBOWA"))
    def top(f, k, h=760):           # a soft dark band behind a title at the top
        if k > 0: m = (1 - .72 * k * np.clip(1 - np.arange(h) / h, 0, 1) ** .8)[:, None, None]; f.a[:h] = (f.a[:h] * m).astype(np.uint8)
    def title(f, t, t0, t1, a, sub, y=230, s=120): k = fade(t, t0, t1, .35, .35); top(f, k); f.text(W / 2, y, a, s, k, CREAM, "play", "m"); f.text(W / 2, y + s * 1.32, sub, 40, k, GOLD, "osw", "m", 4)
    KA = Track((-1, (-73.961, 40.668, .150, 26)), (c3 - .2, (-73.961, 40.667, .145, 26)), (c4 - .3, (23.4, 50.0, 17, 20)))
    def z0(t):
        f = Frame(KA(t)); near = ease((.5 - f.c.span) / .3); far = ease((t - c3 - .3) / (c4 - c3 - .6)); north(f); f.c.span > 8 and borders(f, .3)
        if near > 0:
            for (p, _, _, _, _, m, s), t0, n, sd in zip(TOWNS, (-2, c1, c2), ("satmar_man", "lubavitch_man", "bobov_man"), ("r", "r", "r")): f.pin(*p, t, t0, m, {"SATU MARE": "SATU MARE, ROMANIA", "LYUBAVICHI": "LYUBAVICHI, RUSSIA", "BOBOWA": "BOBOWA, POLAND"}[s], sd, near, 70); x, y = f.c.xy(*p); who(f, t, n, x - 130, y + 90, 330, t0, c3 + .1)
            k = fade(t, -2, c1 + .4, .3, .4); top(f, k, 620); f.text(W / 2, 120, "Who Are", 112, k, CREAM, "play", "m"); f.text(W / 2, 238, "Hasidic Jews?", 112, k, GOLD, "play", "m")
        if t > c3:
            for a, b, n, s, sd, _, _ in TOWNS: f.route(a, b, far, bend=.10, w=6); f.pin(*b, t, c4 - 1.3, n, s, sd, 1, 62)
        return f
    def z1(t):
        f = Dark(t); head(f, t, c4, c5 + .4, "Hasidic Jews", "", 330, 132)
        for i, (n, h) in enumerate((("satmar_man", 720), ("woman_scarf", 670), ("lubavitch_man", 700))): who(f, t, n, 205 + 335 * i, 1290, h, c4 - .3 + .14 * i)
        return f
    pr, jo, da, he, yo = at("With prayer"), at("With joy"), at("Even with"), at("A healer"), at("You can get")
    KB = Track((c5 - .6, (26.4, 49.6, 17, 22)), (c5 + 2.6, (27.7, 48.55, 6.4, 28)), (c6 - .1, (27.7, 48.5, 5.9, 28)), (c6 + 1.8, (25.0, 48.6, 19, 20)), (c7 + .4, (25.0, 48.6, 18, 20)))
    LANDS = (("Ukraine", (31.0, 49.0)), ("Belarus", (28.0, 53.5)), ("Poland", (19.6, 52.3)), ("Hungary", (19.3, 47.0)), ("Romania", (25.0, 45.7)))
    def z2(t):
        f = Frame(KB(t)); borders(f, .4); f.outline(G("Ukraine"), GOLD, .55 * ease((t - c5 - .8) / .8) * ease((c6 - t) / .5), 2); title(f, t, c5 + .1, yo - .1, "The 1700s", "WHERE THE STORY BEGINS")
        q = ease((c6 + .3 - t) / .5); f.pin(*MEDZ, t, c5 + 1.4, "Medzhybizh", "TODAY'S WESTERN UKRAINE", "r", 1 if t < c6 else q, 58); x, y = f.c.xy(*MEDZ); who(f, t, "healer_teach", x + 40, 1360, 560, he - .1, c6)
        k = fade(t, yo, c6 + .1, .4, .3); top(f, k); f.text(W / 2, 200, "Closer to God", 112, k, CREAM, "play", "m"); f.text(W / 2, 326, "in everyday life", 78, k, GOLD, "gar", "m")
        for i, (p, w) in enumerate(((pr, "prayer"), (jo, "joy"), (da, "dance"))): f.text(W / 2 + (i - 1) * 270, 452, w, 74, ease((t - p + .05) / .25) * k, CREAM, "gar", "m")
        who(f, t, "scholar_book", x - 330, 1360, 420, pr - .1, jo); who(f, t, "villager_joy", x - 330, 1360, 420, jo - .1, da); who(f, t, "villager_dance", x - 330, 1360, 420, da - .1, c6)
        if t > c6:
            for i, (n, p) in enumerate(LANDS):
                a = ease((t - c6 - .7 - .18 * i) / .6); f.fill(G(n), (178, 152, 106), .30 * a, .7, 2); f.route(MEDZ, p, ease((t - c6 - .2) / 1.4), bend=.12, w=5, col=CREAM, al=.9 * (1 - a)); X, Y = f.c.xy(*p); f.text(X, Y - 36, n, 62, a, anchor="m")
        return f
    def z3(t):
        f = Dark(t); k = fade(t, at("called rebbes") - .15, c8 + .4, .4, .3); f.text(W / 2, 250, "rebbe", 170, k, GOLD, "play", "m"); f.text(W / 2, 460, "the leader of a Hasidic group", 66, k, CREAM, "gar", "m")
        who(f, t, "scholar_book", 170, 1300, 470, c7 + .2); who(f, t, "traveler_man", 915, 1300, 480, c7 + .4, flip=True); who(f, t, "rebbe_seated", W / 2, 1290, 700, c7 - .3); return f
    yi = (at("And Satu Mare"), at("Lyubavichi was"), at("In Yiddish Bobowa")); KC = Track((c8 - .6, (22.6, 49.4, 19, 20)), (c9 + .4, (22.4, 49.6, 17.4, 20)))
    def z4(t):
        f = Frame(KC(t), sat=.95); borders(f, .35)
        for i, ((_, b, n, s, sd, m, _), t0) in enumerate(zip(TOWNS, yi)): f.pin(*b, t, c8 + .3 + .3 * i, n, s, sd, 1, 66); x, y = f.c.xy(*b); g = 1 if sd == "r" else -1; f.text(x + 26 * g, y + 44, "in Yiddish: " + m, 52, ease((t - t0) / .35), GOLD, "gar", sd == "r" and "l" or "r")
        return f
    six, most, hun = at("murdered six"), at("Most of"), at("Hundreds of"); KD = Track((c9 - .5, (24.8, 50.6, 18, 14)), (c10, (24.9, 50.7, 16.4, 14)), (c10 + 1.6, (-22, 40, 126, 10)), (c11 + .4, (-24, 40, 121, 10)))
    def z5(t):                      # the war: only the map, the lights and the names; no characters, no effects
        e = ease((t - c9) / 1.4); b = ease((t - c10) / 1.6); f = Frame(KD(t), dim=.60 * e - .22 * b, sat=1 - .82 * e + .4 * b); north(f); wide = ease((f.c.span - 26) / 20)
        for i, (x, y) in enumerate(LIGHTS):
            r = (i * 37 % len(LIGHTS)) / len(LIGHTS); off = six + r * (c10 - .8 - six); k = ease((t - c9 - .3) / .9) * (1 - ease((t - off) / 1.2) * (0 if r > .94 else 1)); X, Y = f.c.xy(x, y); k *= max(wide, cl((1370 - Y) / 60) * cl((Y - 460) / 60)); f.glow(X, Y, 30 - 18 * wide, (255, 206, 130), .8 * k); f.glow(X, Y, 7, (255, 244, 214), .9 * k)
        for i, (n, x, y) in enumerate(q for q in NAMES if q[0] not in ("Ger", "Vyzhnytsia", "Medzhybizh")): k = ease((t - c9 - .3 - i * .06) / .7) * (1 - .8 * ease((t - hun - i * .12) / 1)) * (1 - ease((t - c10) / .5)); X, Y = f.c.xy(x, y); f.text(X, Y - 54, n, 44, k, CREAM, "gar", "m")
        k = fade(t, six - .1, hun, .7, .6); f.text(W / 2, 190, "Six million Jews", 100, k, CREAM, "play", "m"); f.text(W / 2, 306, "were murdered", 100, k, CREAM, "play", "m")
        if t > c10: [f.route(a, NYC, ease((t - c10 - .5 - .1 * i) / 2.0), bend=-.10, w=5) for i, a in enumerate((SATU, LYUB, BOBO))]
        return f
    br = at("They brought"); KE = Track((c11 - .5, (-73.962, 40.655, .150, 26)), (c13, (-73.964, 40.659, .142, 26)), (c14 + 1.0, (-22, 40, 126, 8)), (TOTAL + 1, (-22, 41, 120, 8)))
    def z6(t):
        f = Frame(KE(t)); north(f); near = ease((.5 - f.c.span) / .3); far = ease((f.c.span - 8) / 30)
        if near > 0:
            title(f, t, c11 + .1, br + .2, "Starting again", "BROOKLYN, AFTER THE WAR"); who(f, t, "house_brooklyn", 300, 1080, 470, c11 + .3, c12); who(f, t, "house_brooklyn", 790, 1040, 440, c11 + .55, c12); who(f, t, "family_arrive", 560, 1370, 560, c11 + .1, c12)
            for i, ((p, _, _, _, _, m, s), sd) in enumerate(zip(TOWNS, ("r", "r", "r"))): f.pin(*p, t, c12 + .05 + i * .3, m, "FROM " + s, sd, near, 78)
        if t > c13:
            p = ease((t - c13 - .5) / (c14 + 1.4 - c13)); [f.route(a, b, p, bend=.10 + .03 * i, w=6) for i, (a, b, *_) in enumerate(TOWNS)]; k = ease((t - c14 - .9) / .4); x, y = f.c.xy(*NYC); f.dot(x, y, far, r=12); f.text(x - 30, y + 34, "Brooklyn", 58, far)
            for (_, b, n, *_), (dx, dy, an) in zip(TOWNS, ((34, 24, "r"), (20, -84, "m"), (-24, -34, "r"))): x, y = f.c.xy(*b); f.dot(x, y, k, r=9); f.text(min(x + dx, 1050 if an == "r" else 900), y + dy, n, 46, k, anchor=an)
        k = ease((t - c15) / .4); top(f, k * .8); f.text(W / 2, 250, "Where does your", 92, k, CREAM, "play", "m"); f.text(W / 2, 362, "town's name come from?", 82, k, GOLD, "play", "m"); more(f, t, TALK - .2); return f
    SHOTS = [(0, z0), (c4, z1), (c5, z2), (c7, z3), (c8, z4), (c9, z5), (c11, z6)]
DIS = .18
def cover():                        # ozet: the opening map with all three groups, no captions
    t = c3 - .3; f = z0(t); top(f, 1, 640); f.text(W / 2, 96, "Who Are", 134, 1, CREAM, "play", "m"); f.text(W / 2, 236, "Hasidic Jews?", 134, 1, GOLD, "play", "m"); return f.finish(t)
def frame(t):
    if KEY == "ozet" and t < .09: return cover()        # three frames: YouTube and Instagram take the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[2]
    if m == "sure": print(NAME, len(TXT), "kelime", round(TOTAL, 1), "s", [round(a, 1) for a, _ in SHOTS]); sys.exit()
    if m != "video": S.load()
    if m == "kare":
        for s in sys.argv[3:]: t = float(s) if s != "son" else TOTAL - .3; cv2.imwrite(f"{OUT}/{NAME}_{t:05.2f}.jpg", frame(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if m == "parca":
        a, b, o = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m == "video":                    # eight parts in four processes, then out/<name>_ses.wav (shorts/ses.py)
        o = sys.argv[3]; n = round(TOTAL * FPS); e = [n * i // 8 for i in range(9)]; d = o + "_p"; os.makedirs(d, exist_ok=True)
        from concurrent.futures import ThreadPoolExecutor
        def job(i):
            f = f"{d}/{i}.mp4"
            if not os.path.exists(f + ".ok"): subprocess.run([sys.executable, os.path.abspath(__file__), NAME, "parca", str(e[i]), str(e[i + 1]), f], check=True); open(f + ".ok", "w").close()
        with ThreadPoolExecutor(4) as ex: list(ex.map(job, range(8)))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i}.mp4'\n" for i in range(8)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", f"{OUT}/{NAME}_ses.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", o], check=True)

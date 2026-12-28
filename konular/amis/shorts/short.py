"""Vertical summary Short of the Amish documentary (1080x1920, burned captions, daylight look).
python short.py ozet kare t1 t2 ... | video out.mp4 | sure     Word times: ozet.json (shorts/ses.py)."""
import os, sys, json, math, functools, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
import numpy as np, cv2, lms.belgesel as B
B.W, B.H = 1080, 1920
import lms.belgesel_sahne as Z, story as S
from story import Track, who, G, borders, states, disc, strike, dots, Frame, Day, ease, eout, fade, cl, GOLD, CREAM, INK, RUST, FARM, ZUR, PALA, PHI, HOMES
W, H, FPS = 1080, 1920, 30; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); NAME = KEY = "ozet"; WD = json.load(open(os.path.join(HERE, "ozet.json"))); at = Z.finder(WD); TALK = WD[-1][1]; TOTAL = TALK + 2.4
# ---------------------------------------------------------------- captions: short phrases, dark ink with a light halo, the spoken word in barn red, no box
def phrases():
    o, c = [], []
    for w in WD:
        c.append(w)
        if w[2].rstrip('"')[-1] in ".,?!:" or len(c) >= 4 or sum(len(x[2]) + 1 for x in c) > 20: o.append(c); c = []
    return o + ([c] if c else [])
PH = phrases()
@functools.lru_cache(400)
def letters(txt, size, col):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(B.ROOT, "fonts", B.FONTS["osw"] + ".ttf"), size); im = Image.new("L", (int(f.getlength(txt, features=B.FT)) + len(txt) + 60, int(size * 1.5) + 48), 0); d = ImageDraw.Draw(im); x = 24
    for ch in txt: d.text((x, 24), ch, font=f, fill=255, features=B.FT); x += f.getlength(ch, features=B.FT) + 1
    m = np.asarray(im).astype(np.float32) / 255; o = np.clip(cv2.GaussianBlur(m, (0, 0), 7) * .9 + cv2.GaussianBlur(m, (0, 0), 2.6) * .9, 0, .85); a = m + o * (1 - m)
    return np.dstack([m[..., None] * np.array(col, np.float32) + (o * (1 - m))[..., None] * np.array((255, 252, 240), np.float32), a]).astype(np.float32)
def caption(f, t):
    for i, p in reversed(list(enumerate(PH))):
        e = min(PH[i + 1][0][0] if i + 1 < len(PH) else p[-1][1] + .5, p[-1][1] + .5)
        if p[0][0] - .04 <= t < e:
            sz = 84; ws = [B.text(w[2], sz, CREAM, "osw", 1)[1] for w in p]; tot = sum(ws) + 20 * (len(p) - 1); x = W / 2 - tot / 2
            for w, l in zip(p, ws): f.blit(letters(w[2], sz, (176, 34, 22) if w[0] - .03 <= t < w[1] + .12 else (38, 26, 20)), x - 24, 1400 - 24); x += l + 20
            return
def head(f, t, t0, t1, a, b="", y=250, s=124):
    k = fade(t, t0, t1, .3, .25); f.text(W / 2, y, a, s, k, CREAM, "play", "m"); b and f.text(W / 2, y + s * 1.05, b, s, k, GOLD, "play", "m")
def tag(f, x, y, big, small, k): f.text(x, y, big, 76, k, CREAM, "play", "m"); f.text(x, y + 104, small, 34, k, GOLD, "osw", "m", 3)
# ---------------------------------------------------------------- times
dr, ru, hm, z2 = at("But he may"), at("So what's the"), at("He's Amish"), at("And the reason"); ci, hr, ins, gv, ex, wo, ne, di = at("Draw a circle"), at("as far as a"), at("Inside it family"), at("Now give everyone"), at("The circle explodes"), at("That's what the"), at("Not the engine"), at("The distance"); INS = [at("family school"), at("school church"), at("church Now")]
z3, rid, uf, ow, no = at("So their churches"), at("Riding in one"), at("Usually fine"), at("Owning one"), at("No A phone"); z4, hu, gr, gn, ba, of = at("A phone"), at("outside in a"), at("Power from the"), at("No A battery"), at("A battery"), at("Often fine"); z5, iw = at("The question isn't"), at("It's what will"); z6, pe, oc = at("Their story began"), at("They were persecuted"), at("and many crossed"); z7, am, k19, nw = at("Today there are"), at("But in America"), at("Around 1900"), at("Now more than"); z8, st, p85 = at("And when they"), at("On average"), at("about eighty-five"); z9, wh = at("Now draw your"), at("Who's inside")
# ---------------------------------------------------------------- shots
def s1(t):
    f = Day(t, "morning"); u = ease((t - dr) / .6); q = 1 - ease((t - ru + .05) / .35); f.sprite("eli_stand", 540 - 250 * u, 1330, 740 - 110 * u, q * (1 - ease((t - dr - .35) / .4)), t=t); f.sprite("car_ride", 1600 - 1060 * eout((t - dr - .1) / 1.5), 1335, 470, ease((t - dr) / .3) * q, True, t)
    head(f, t, -1, dr + .1, "Won't own", "a car", 200, 140); head(f, t, dr + .1, ru, "Will ride", "in one", 200, 140); head(f, t, ru + .05, hm, "So what's", "the rule?", 200, 140); who(f, t, "eli_think", 540, 1330, 770, ru, z2 + .3); head(f, t, hm, z2 + .3, "He's", "Amish", 190, 150); return f
MAP = (-76.105, 40.045)
C2 = Track((z2 - .5, (*MAP, .62, 18)), (ci + .4, (*MAP, .46, 18)), (ex + .1, (*MAP, .44, 18)), (ex + 1.7, (-76.1, 40.0, 3.0, 14)), (z3 + .5, (-76.1, 40.0, 2.7, 14)))
PL = (("family", .0, -.070, 200, INS[0], "family"), ("school", -.075, .078, 230, INS[1], "school"), ("worship", .072, .078, 235, INS[2], "church"))
def s2(t):
    c = C2(t); f = Frame(c, dim=.10, sat=.95); near = 1 - ease((t - ex - .1) / .45); xk = ease((t - ex) / 1.4); states(f, .4 * (1 - near)); km = 13.4 * max(1, c.span / .44 * (1 + .04 * xk)); disc(f, *FARM, km, GOLD, 1 - .4 * xk, 5, .15 * (1 - .4 * xk), ease((t - ci - .1) / 1.6), dash=xk > .02)
    head(f, t, z2 + .05, ci + .3, "The reason is", "on the map", 230, 112)
    if near > .01:
        x, y = c.xy(FARM[0], FARM[1] - .022); f.sprite("farmhouse", x, y, 230, near * ease((t - z2 - .5) / .5), t=0)
        for n, dx, dy, h, a, w in PL: X, Y = c.xy(FARM[0] + dx, FARM[1] + dy); k = near * ease((t - a + .05) / .35); f.sprite(n, X, Y + 90, h, k, t=t); f.text(X, Y + 96, w, 46, k, CREAM, "play", "m")
        u = (t - hr) / 3.4; a = -2.3 + 2.25 * u; X, Y = c.xy(FARM[0] + .150 * math.cos(a) * .86, FARM[1] + .112 * math.sin(a) * .86); f.sprite("buggy", X, Y + 20, 150, fade(t, hr, ins + 1.2) * near, False, 0)
        for a, d in ((.35, 0), (2.8, .15), (1.57, .3)): u = ease((t - gv - .1 - d) / 1.6); X, Y = c.xy(FARM[0] + (.150 + .06 * u) * math.cos(a), FARM[1] + (.112 + .07 * u) * math.sin(a)); f.sprite("car_ride", X, Y + 40, 135, near * ease((t - gv - d) / .3), math.cos(a) < 0, 0)
    dm = ease((t - ne + .1) / .4); dm > 0 and f.grade(1 - .3 * dm, .5 * dm); head(f, t, wo, ne, "What were they", "worried about?", 230, 108); f.text(W / 2, 760, "Not the engine.", 112, ease((t - ne) / .3), CREAM, "play", "m"); f.text(W / 2, 910, "The distance.", 138, ease((t - di) / .3), GOLD, "play", "m"); return f
def s3(t):
    f = Day(t, "day"); f.sprite("worship", 540, 1330, 560, fade(t, z3, rid, .3, .25), t=t); head(f, t, z3, rid, "Their churches", "drew a line", 270, 118); a, b = ease((t - rid + .05) / .3), ease((t - ow + .05) / .3); f.sprite("car_ride", 540, 760, 400, a, t=t); f.text(W / 2, 200, "Riding in one?", 84, a, CREAM, "play", "m"); f.text(W / 2, 755, "Usually fine", 88, ease((t - uf) / .25), GOLD, "play", "m"); f.sprite("car_old", 400, 1310, 330, b, t=t); f.text(W / 2, 880, "Owning one?", 84, b, CREAM, "play", "m")
    f.text(860, 1080, "No.", 160, ease((t - no) / .2), GOLD, "play", "m"); return f
def s4(t):
    f = Day(t, "day"); q = 1 - ease((t - gr + .1) / .3); head(f, t, z4, gr, "A phone?", "", 230, 112); f.text(W / 2, 360, "Outside, in a hut", 104, fade(t, hu - .1, gr, .3, .25), GOLD, "play", "m"); f.sprite("farmhouse", 300, 1230, 430, q * ease((t - z4) / .3), t=0); f.sprite("phone_hut", 780, 1330, 560, q * ease((t - hu + .2) / .35), t=0)
    q = 1 - ease((t - ba + .1) / .3); f.sprite("power_pole", 540, 1330, 800, q * ease((t - gr) / .3), t=0); head(f, t, gr, ba, "Grid power?", "", 230, 112); f.text(840, 700, "No.", 170, q * ease((t - gn) / .2), GOLD, "play", "m"); f.sprite("solar", 540, 1300, 560, ease((t - ba) / .3), t=t); head(f, t, ba, z5 + .3, "A battery?", "", 230, 112); f.text(W / 2, 360, "Often fine", 112, ease((t - of) / .25), GOLD, "play", "m"); return f
def s5(t):
    f = Day(t, "room"); who(f, t, "elder", 540, 1340, 690, z5); m = at("is it modern"); f.text(W / 2, 180, "“Is it modern?”", 104, ease((t - m) / .25) * (1 - .55 * ease((t - iw) / .3)), CREAM, "play", "m"); strike(f, 200, 880, 248, (t - iw + .1) / .35, th=11); f.text(W / 2, 340, "“What will it", 104, ease((t - iw - .1) / .3), GOLD, "play", "m"); f.text(W / 2, 455, "do to us?”", 104, ease((t - iw - .1) / .3), GOLD, "play", "m"); return f
C6 = Track((z6 - .5, (8.4, 47.6, 4.6, 20)), (pe, (8.3, 47.5, 3.6, 20)), (oc - .1, (8.2, 47.6, 3.8, 20)), (oc + 1.15, (-34, 26, 106, 0)), (z7 + .5, (-34, 26, 104, 0)))
def s6(t):
    d = ease((t - pe) / .5) * (1 - ease((t - oc) / .8)); c = C6(t); f = Frame(c, dim=.45 * d, sat=1 - .6 * d); g = 1 - ease((t - oc) / .7); borders(f, .55 * g); f.outline(G("Switzerland"), GOLD, .85 * g * (1 - .6 * d), 3); head(f, t, z6, pe + .1, "Switzerland", "about 500 years ago", 230, 100); f.pin(*ZUR, t, z6 + .4, "Zurich", "", "r", g * (1 - .7 * d), 64); who(f, t, "villagers_1525", 300, 1330, 430, z6 + .2, pe + .1); f.text(W / 2, 560, "Persecuted", 116, fade(t, pe + .1, oc + .2, .5, .3), CREAM, "play", "m")
    s = ease((c.span - 20) / 40)
    if s > 0: q = f.route(PALA, PHI, ease((t - oc - .4) / 1.6), bend=.14, w=6, al=s); f.pin(*PHI, t, oc + 1.1, "", "", "r", s, 56); px, py = c.xy(*PHI); f.text(max(px, 190), py + 34, "Pennsylvania", 54, s * (px > -40) * ease((t - oc - 1.1) / .3), CREAM, "play", "m"); q and f.sprite("ship", q[0], q[1] + 60, 210, s * fade(t, oc + .65, z7 - .5), t=t); head(f, t, oc + .5, z7, "Across", "the ocean", 230, 120)
    return f
C7 = Track((z7 - .5, (8.6, 48.6, 9.5, 14)), (am - .2, (8.6, 48.6, 8.4, 14)), (am + 1.3, (-81.3, 40.6, 13.8, 14)), (z8 + .5, (-81.3, 40.6, 13.0, 14)))
def s7(t):
    c = C7(t); e = 1 - ease((t - am) / .5); f = Frame(c, dim=.40 * e, sat=1 - .6 * e); e > 0 and borders(f, .5 * e); f.text(W / 2, 620, "No Amish", 124, fade(t, z7 + .1, am + .2, .4, .3), CREAM, "play", "m"); f.text(W / 2, 760, "left in Europe", 116, fade(t, z7 + .3, am + .2, .4, .3), GOLD, "play", "m")
    a = ease((t - am - .9) / .5); states(f, .5 * a); D = dots(); n = 5 + (len(D) - 5) * ease((t - nw) / 1.7) ** 2
    for i, (p, _) in enumerate(D):
        k = a * cl(n - i)
        if k > 0: x, y = c.xy(*p); f.glow(x, y, 17, (255, 206, 130), .75 * k); f.glow(x, y, 6, (255, 244, 214), k)
    for p, l in (((-77.7, 41.95), "Pennsylvania"), ((-82.9, 39.55), "Ohio"), ((-86.25, 39.55), "Indiana")): x, y = c.xy(*p); f.text(x, y, l, 46, a, CREAM, "play", "m")
    head(f, t, k19, nw, "Around 1900:", "a few thousand", 230, 108); head(f, t, nw, z8 + .3, "Today:", "400,000+", 230, 132); return f
def s8(t):
    f = Day(t, "evening"); q = st - .05; who(f, t, "choice", 540, 1335, 760, z8, q + .1); head(f, t, z8, at("join the church"), "Then they", "choose", 200, 124); head(f, t, at("join the church"), at("or leave"), "Join the church", "", 230, 112); head(f, t, at("or leave"), q + .1, "Or leave", "", 230, 124); p = ease((t - p85) / .3); f.text(W / 2, 180, "How many stay?", 100, ease((t - st) / .3), CREAM, "play", "m")
    for i in range(20): k = ease((t - st - i * .025) / .25); g = i < 17; f.sprite("boy_teen" if i % 2 else "girl_teen", 170 + (i % 5) * 185, 710 + (i // 5) * 200, 190, k * (1 if g else 1 - .74 * p), t=t)
    f.text(W / 2, 300, "about 85%", 150, p, GOLD, "play", "m"); return f
C9 = Track((z9 - .5, (*MAP, .50, 0)), (TOTAL + .5, (*MAP, .40, 0)))
def s9(t):
    f = Frame(C9(t), dim=.20, sat=.95); k = ease((t - z9 - .1) / .4); p = ease((t - z9 - .1) / 1.5); m = np.zeros((H, W), np.uint8); f.glow(540, 800, 620, (255, 252, 238), .85 * k)
    for i in range(0, int(90 * p), 3): cv2.ellipse(m, (540, 800), (400, 400), 0, i * 4 - 90, i * 4 - 82, 255, 8, cv2.LINE_AA)
    f.over(m, GOLD, k); f.sprite("buggy", 540, 910, 270, fade(t, z9, wh - .05, .3, .25), t=0); a = ease((t - wh) / .25); f.text(540, 680, "Who's", 140, a, CREAM, "play", "m"); f.text(540, 820, "inside it?", 140, a, GOLD, "play", "m"); e = ease((t - TALK - .3) / .5); f.rule(W / 2 - 120 * e, 1420, 240 * e, e); f.text(W / 2, 1445, os.environ.get("SON", "FULL DOCUMENTARY ON THE CHANNEL"), 46, e, CREAM, "osw", "m", 3); return f
SHOTS = [(0, s1), (z2 - .08, s2), (z3 - .08, s3), (z4 - .08, s4), (z5 - .08, s5), (z6 - .08, s6), (z7 - .08, s7), (z8 - .08, s8), (z9 - .08, s9)]; DIS = .2
def cover():
    f = Day(4, "morning"); f.sprite("eli_think", 320, 1330, 690, 1, t=0); f.sprite("car_ride", 770, 1335, 340, 1, True, 0); f.text(W / 2, 170, "Why Do the", 116, 1, CREAM, "play", "m"); f.text(W / 2, 295, "Amish Live", 116, 1, CREAM, "play", "m"); f.text(W / 2, 430, "Without Cars?", 136, 1, GOLD, "play", "m"); return f.finish(0)
def frame(t):
    if t < .09: return cover()          # three frames: YouTube and Instagram take the cover from the video
    i = max(k for k, (a, _) in enumerate(SHOTS) if a <= t + 1e-6); a = SHOTS[i][0]; f = SHOTS[i][1](t)
    if i and t - a < DIS: g = SHOTS[i - 1][1](t); f.a = cv2.addWeighted(f.a, .5 + (t - a) / DIS / 2, g.a, .5 - (t - a) / DIS / 2, 0)
    if i + 1 < len(SHOTS) and SHOTS[i + 1][0] - t < DIS: u = .5 - (SHOTS[i + 1][0] - t) / DIS / 2; g = SHOTS[i + 1][1](t); f.a = cv2.addWeighted(f.a, 1 - u, g.a, u, 0)
    caption(f, t); return f.finish(t)
if __name__ == "__main__":
    m = sys.argv[2]
    if m == "sure": print(NAME, len(WD), "kelime", round(TOTAL, 1), "s", [round(a, 1) for a, _ in SHOTS]); sys.exit()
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

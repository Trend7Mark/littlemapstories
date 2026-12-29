"""Private Turkish / Persian narration laid on the finished picture, sentence by sentence.  Never published.
SES=<folder with the takes + their word times (.json)>  python dub.py tr | fa   -> voice_<x>.flac, out/ses_<x>.wav
Persian is longer: the picture and its war sounds run YAVAS times slower (ffmpeg -itsscale YAVAS), the voice keeps its own pace."""
import os, sys, re, json, difflib, subprocess, numpy as np, soundfile as sf
X_ = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SES = os.environ.get("SES", HERE + "/kayit"); sr = 48000; MAXT = 1.14; YAVAS = {"tr": 1.0, "fa": 1.14}[X_]
TAKE = {"tr": [("tr1b", 0, 7), ("tr2b", 7, 12), ("tr3a", 12, 21), ("tr4a", 21, 28), ("tr5xa", 28, 30), ("tr6a", 30, 33)],
        "fa": [("fa1a", 0, 7), ("fa2b", 7, 12), ("fa3a", 12, 21), ("fa4a", 21, 26), ("fa4xa", 26, 28), ("fa5a", 28, 30), ("fa6xa", 30, 33)]}[X_]
def paras(x):
    b = open(f"{HERE}/metin{x}.txt", encoding="utf-8").read(); b = b.split("-" * 40)[-1] if "-" * 40 in b else b
    return [l.strip() for l in b.split("\n") if l.strip(" -") and not l.startswith("[")]
sent = lambda p: re.findall(r"\S.*?[.!?؟:](?=\s|$)", p)
EN, L = paras(""), paras("_" + X_); assert len(EN) == len(L) == 33, (len(EN), len(L))
nz = lambda w: re.sub(r"[^\w]", "", w.replace("ي", "ی").replace("ك", "ک").replace("آ", "ا").replace("İ", "i").replace("I", "ı" if X_ == "tr" else "i").lower())
W = json.load(open(f"{HERE}/words.json")); T = [w for p in EN for w in p.split()]; assert len(T) == len(W) and all(nz(a) == nz(b[2]) for a, b in zip(T, W)), (len(T), len(W))
U = []; k = 0                                     # units: (paragraph, text, English start)
for i, (e, l) in enumerate(zip(EN, L)):
    a, b = sent(e), sent(l); assert sum(len(q.split()) for q in a) == len(e.split()) and sum(len(q.split()) for q in b) == len(l.split()), (i, a, b)
    if len(a) != len(b): print("  paragraf butun", i, len(a), len(b)); a, b = [e], [l]
    for q, r in zip(a, b): U.append((i, r, W[k][0] * YAVAS)); k += len(q.split())
def dec(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", "highpass=f=65", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
seg = []
for name, a, b in TAKE:
    u = [x for x in U if a <= x[0] < b]; R = json.load(open(f"{SES}/{name}.json")); t = [(i, w) for i, x in enumerate(u) for w in x[1].split()]; o = [None] * len(t)
    if name == "fa4a": R = R[: -len(json.load(open(f"{SES}/fa4xa.json"))) + 2]          # its end is replaced by fa4xa
    for g, i, z, c, d in difflib.SequenceMatcher(None, [nz(w) for _, w in t], [nz(r[2]) for r in R], autojunk=False).get_opcodes():
        for j in range(i, z if d > c else i): o[j] = (R[min(d - 1, c + (j - i) * (d - c) // (z - i))][0], R[min(d - 1, c + max(0, int(np.ceil((j - i + 1) * (d - c) / (z - i))) - 1))][1])
    x = dec(f"{SES}/{name}.mp3"); h = sr // 100; e = np.sqrt(np.convolve(x ** 2, np.ones(h * 3) / h / 3, "same")[::h]); quiet = e < max(e.max() * .012, .0009); E = [[o[j] for j, (n, _) in enumerate(t) if n == i and o[j]] for i in range(len(u))]
    cut = [0]; ends = len(e)
    if name == "fa4a": ends = min(len(e), int(R[-1][1] * 100) + 60)
    for i in range(len(u) - 1 + (name == "fa4a")):
        p = E[i][-1][1]; q = E[i + 1][0][0] if i + 1 < len(u) else p + .5; p, q = int(min(p, q) * 100), int(max(p, q) * 100); best = (-99, (p + q) // 2, 0); j = max(cut[-1] + 5, p - 40)
        while j < min(len(e), q + 40):
            if quiet[j]:
                z = j
                while z < len(e) and quiet[z]: z += 1
                best = max(best, (z - j - .5 * max(0, p - z, j - q), (j + z) // 2, z - j)); j = z
            j += 1
        if best[2] < 9: print("  kisa ara", name, best[1] / 100, best[2], "|", u[i][1][-25:])
        cut.append(best[1])
    if name != "fa4a": cut.append(len(e))
    G = 10 ** (-1) * .8 / (np.sqrt((x[np.abs(x) > .01] ** 2).mean()) + 1e-9)
    for i in range(len(u)): s = e[cut[i]:cut[i + 1]]; on = np.where(s > max(s.max() * .02, .0012))[0]; seg.append(x[(cut[i] + max(0, on[0] - 4)) * h:(cut[i] + min(len(s), on[-1] + 9)) * h] * G)
D = [len(s) / sr for s in seg]; S0 = [x[2] for x in U]; END = W[-1][1] * YAVAS + 1.0; n = len(D); GAP = [.10 if i + 1 < n and U[i][0] == U[i + 1][0] else .22 for i in range(n)]; st, tp, t = [], [], 0.0
for i in range(n):                                # a sentence never starts before its picture; it speeds up (to MAXT) only when it would push the next ones late
    t = max(t, S0[i] - (0 if i == 0 else .1)); need, acc = 1.0, 0
    for j in range(i, min(n, i + 6)): acc += D[j]; room = (S0[j + 1] if j + 1 < n else END) + .3 - t - sum(GAP[i:j + 1]); r = acc / max(room, .1); need = max(need, min(r, MAXT) if j == i else min(r, 1.10))
    p = min(MAXT, need); st.append(t); tp.append(p); t += D[i] / p + GAP[i]
TOT = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{HERE}/out/iran_belgesel.mp4"], capture_output=True, text=True).stdout) * YAVAS
X = np.zeros(int(TOT * sr), np.float32); f = int(.012 * sr); w = []
for s, t, p, u in zip(seg, st, tp, U):
    if p > 1.004: s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={p:.4f}:pitchq=quality:formant=preserved", "-f", "f32le", "-"], input=s.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32)
    s = s.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); a = int(t * sr); s = s[:len(X) - a]; X[a:a + len(s)] += s; w.append([round(t, 3), round(t + len(s) / sr, 3), u[1]])
sf.write(f"{HERE}/voice_{X_}.flac", X * min(1, .9 / abs(X).max()), sr); json.dump(w, open(f"{HERE}/words_{X_}.json", "w"), ensure_ascii=False, indent=0); late = [a - b for a, b in zip(st, S0)]
print(X_, n, "birim, bitis", w[-1][1], "/", round(TOT, 1), "| en gec", round(max(late), 2), "| >1 s:", [(i, round(q, 1), U[i][1][:22]) for i, q in enumerate(late) if q > 1], "| tempo ort", round(np.mean(tp), 3), "ust", sum(p > 1.12 for p in tp))
s = open(f"{HERE}/ses.py").read(); a = "# ---- voice in front"; assert s.count(a) == 1
if YAVAS != 1: s = s.replace(a, f'fx = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-af", "atempo={1 / YAVAS:.6f}", "-f", "f32le", "-"], input=fx.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).reshape(-1, 2).copy(); N = len(fx)\n' + a)
if "olc" not in sys.argv: sys.argv = ["ses.py", f"{HERE}/voice_{X_}.flac", f"{HERE}/out/ses_{X_}.wav"]; sys.path.insert(0, HERE); exec(compile(s, "ses", "exec"), {"__name__": "ses", "__file__": f"{HERE}/ses.py"})

"""A new narration for the finished documentary picture (same length, same scenes): Turkish, Persian (fa), or the English text by another voice.
python ses_yeni.py tr hizala tr1b tr2a tr3a tr4a   takes + their Whisper words ($TR folder) -> voice_<x>.flac, each line on its first English line; words_<x>.json
python ses_yeni.py <tr|adam>                   voice_<x>.flac + the same scene sounds -> out/ses_<x>.wav"""
import os, sys, re, json, difflib, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sr = 48000; TR = os.environ.get("TR", "."); X_ = sys.argv.pop(1); GAP = .10; MAXT = 1.14; YAVAS = float(os.environ.get("YAVAS", 1))      # YAVAS 1.12: the picture and its sounds run 12 % slower for a longer language
def nz(w):
    if X_ == "fa": return re.sub(r"[^\u0621-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC]", "", w.replace("ي", "ی").replace("ك", "ک").replace("أ", "ا").replace("آ", "ا").replace("ؤ", "و"))
    return re.sub(r"[^a-zçğıöşüâîû0-9]", "", (w.replace("I", "ı").replace("İ", "i") if X_ == "tr" else w).lower())
def en():
    W = [w[2] for w in json.load(open(f"{HERE}/words.json"))]; i = 0
    for c in json.load(open(f"{HERE}/altyazi.json")): n = len(c["en"].split()); yield " ".join(W[i:i + n]); i += n
R_ = [l.split("|")[0] for l in open(f"{HERE}/satirlar.txt", encoding="utf-8")]; CUT = [0] + [next(i for i, r in enumerate(R_) if r.startswith(p)) for p in ("But why would", "Now, back to", "But what if you")] + [len(R_)]
L = open(f"{HERE}/metin_{X_}.txt", encoding="utf-8").read().strip().split("\n") if X_ in ("tr", "fa") else list(en()); PART = list(zip(CUT, CUT[1:]))
def dec(p, t=1.0): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", f"highpass=f=65,atempo={t:.4f}", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
def lines(k, a, b):
    """(start, end) of lines a..b in a take: word matches, then the edges moved into the nearest quiet spot"""
    W = json.load(open(f"{TR}/{k}.json")); T = [(i, w) for i in range(a, b) for w in L[i].split()]; o = [None] * len(T)
    for t, i, z, c, d in difflib.SequenceMatcher(None, [nz(w) for _, w in T], [nz(r[2]) for r in W], autojunk=False).get_opcodes():
        if t != "equal": print("  fark", k, [w for _, w in T[i:z]], [r[2] for r in W[c:d]])
        if d > c:
            for j in range(i, z): f = (j - i) / (z - i); g = (j - i + 1) / (z - i); r = W[c:d]; o[j] = (r[int(f * (d - c))][0], r[max(int(f * (d - c)), int(np.ceil(g * (d - c))) - 1)][1])
    x = dec(f"{TR}/{k}.mp3"); h = sr // 100; e = np.sqrt(np.convolve(x ** 2, np.ones(h * 3) / h / 3, "same")[::h]); E = []
    for i in range(a, b): q = [o[j] for j, (n, _) in enumerate(T) if n == i and o[j]]; E.append([q[0][0], q[-1][1]])
    cut = [0]
    quiet = e < max(e.max() * .012, .0009)
    for i in range(len(E) - 1):                                # the longest pause around the change of line (Whisper's edges can be .3 s off)
        p, q = sorted((E[i][1], E[i + 1][0])); p, q = int(p * 100), int(q * 100); best = (-99, (p + q) // 2, 0); j = max(cut[-1] + 5, p - 40)
        while j < min(len(e), q + 40):
            if quiet[j]:
                z = j
                while z < len(e) and quiet[z]: z += 1
                m = (j + z) // 2; best = max(best, (z - j - .5 * max(0, p - z, j - q), m, z - j)); j = z
            j += 1
        if best[2] < 9: print("  kisa ara", k, round(best[1] / 100, 2), best[2], "|", L[a + i][-30:], "|", L[a + i + 1][:25])
        cut.append(best[1])
    cut.append(len(e))
    R = []
    for i in range(len(E)):                                    # trim the silence at both ends of the line
        s = e[cut[i]:cut[i + 1]]; on = np.where(s > max(s.max() * .02, .0012))[0]; R.append(((cut[i] + max(0, on[0] - 4)) * h, (cut[i] + min(len(s), on[-1] + 9)) * h))
    return x, R
if len(sys.argv) > 1:
    C = json.load(open(f"{HERE}/altyazi.json")); EN = json.load(open(f"{HERE}/words.json")); i = 0; S0 = []
    for c in C: S0.append(EN[i][0] * YAVAS); i += len(c["en"].split())
    seg = []
    for k, (a, b) in zip(sys.argv[2:], PART): x, R = lines(k, a, b); g = 10 ** ((-20 + 0) / 20) / (np.sqrt((x[np.abs(x) > .01] ** 2).mean()) + 1e-9) * .8; seg += [x[p:q] * g for p, q in R]
    D = [len(s) / sr for s in seg]; END = EN[-1][1] * YAVAS + 1.2; n = len(D); assert n == len(S0)
    # a line may start up to .25 s early; its tempo rises (to MAXT) only when it would push the next one late
    st, tp, t = [], [], 0.0
    for i in range(n):
        t = max(t, S0[i] - (.0 if i == 0 else .12)); j, need = i, 1.0
        acc = 0
        for j in range(i, min(n, i + 4)):
            acc += D[j]; room = (S0[j + 1] if j + 1 < n else END) + .15 - t - GAP * (j - i + 1); need = max(need, acc / max(room, .1)) if j == i else max(need, min(acc / max(room, .1), 1.08))
        p = min(MAXT, max(1.0, need)); st.append(t); tp.append(p); t += D[i] / p + GAP
    if os.environ.get("BAK"):
        for i in range(n): r = (S0[i + 1] if i + 1 < n else END) - S0[i]; print(i + 1, round(D[i], 1), round(r, 1), "tempo", round(tp[i], 2), "gec", round(st[i] - S0[i], 1), "<<<" if D[i] + GAP > r * 1.14 else "")
        sys.exit()
    N = int((END + .6) * sr); X = np.zeros(N, np.float32); f = int(.012 * sr); W = []
    for s, t, p, l in zip(seg, st, tp, L):
        if p > 1.004: s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={p:.4f}:pitchq=quality:formant=preserved", "-f", "f32le", "-"], input=s.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32)
        s = s.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); a = int(t * sr); s = s[:N - a]; X[a:a + len(s)] += s; W.append([round(t, 3), round(t + len(s) / sr, 3), l])
    sf.write(f"{HERE}/voice_{X_}.flac", X * min(1, .9 / abs(X).max()), sr); json.dump(W, open(f"{HERE}/words_{X_}.json", "w"), ensure_ascii=False, indent=0)
    late = [w[0] - s for w, s in zip(W, S0)]; print("en gec", round(max(late), 2), "s, .6 s'den gec:", [(i, round(x, 2)) for i, x in enumerate(late) if x > .6]); print("tempo ort", round(np.mean(tp), 3), "hizli:", [(i, round(p, 2)) for i, p in enumerate(tp) if p > 1.1]); print("bitis", W[-1][1])
elif YAVAS != 1:                                               # the scene sounds without the voice, slowed with the picture, then the new voice at its own pace
    s = open(f"{HERE}/ses.py").read(); k = s.index("os.makedirs(S.OUT"); a = "add(np.repeat(v[:, None], 2, 1), 0, g)"; assert a in s; sys.path.insert(0, HERE); G_ = {"__name__": "ses", "__file__": f"{HERE}/ses.py"}; exec(compile(s[:k].replace(a, "v = v * 0"), "ses", "exec"), G_); m, O = G_["mix"], G_["S"].OUT
    m = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-af", f"atempo={1 / YAVAS:.6f}", "-f", "f32le", "-"], input=m.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    p = f"{HERE}/voice_{X_}.flac"; v = sf.read(p, dtype="float32")[0][:len(m)]; m[:len(v)] += (v * 10 ** ((-20 - G_["lufs"](p)) / 20))[:, None]; raw = f"{O}/ses_{X_}_ham.wav"; sf.write(raw, m, sr); g = -14 - G_["lufs"](raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={g}dB,alimiter=limit=0.72:attack=4:release=60:level=0", "-ar", str(sr), f"{O}/ses_{X_}.wav"], check=True); print(f"ses_{X_}.wav", round(len(m) / sr, 2), "s", G_["lufs"](f"{O}/ses_{X_}.wav"), "LUFS")
else:
    s = open(f"{HERE}/ses.py").read().replace("/voice.flac", f"/voice_{X_}.flac").replace("ses_ham.wav", f"ses_{X_}_ham.wav").replace("/ses.wav", f"/ses_{X_}.wav"); sys.path.insert(0, HERE); exec(compile(s, "ses", "exec"))

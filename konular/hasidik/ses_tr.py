"""Turkish narration for the finished documentary picture (same length, same scenes).
python ses_tr.py hizala 1a 2b 3a   takes + their Whisper words ($TR folder) -> voice_tr.flac, each line on its English line; words_tr.json
python ses_tr.py                   voice_tr.flac + the same scene sounds -> out/ses_tr.wav"""
import os, sys, re, json, difflib, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sr = 48000; TR = os.environ.get("TR", "."); GAP = .10; MAXT = 1.14
nz = lambda w: re.sub(r"[^a-zçğıöşüâîû0-9]", "", w.replace("I", "ı").replace("İ", "i").lower())
L = open(f"{HERE}/metin_tr.txt", encoding="utf-8").read().strip().split("\n"); PART = [(0, 23), (23, 51), (51, 81)]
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
    for i in range(len(E) - 1):                                # the quietest 90 ms around the change of line
        p, q = sorted((E[i][1], E[i + 1][0])); p, q = int(p * 100) - 14, int(q * 100) + 14; cut.append(max(cut[-1] + 5, p + int(np.argmin(np.convolve(e[p:q], np.ones(9), "same")[4:-4])) + 4))
    cut.append(len(e))
    R = []
    for i in range(len(E)):                                    # trim the silence at both ends of the line
        s = e[cut[i]:cut[i + 1]]; on = np.where(s > max(s.max() * .02, .0012))[0]; R.append(((cut[i] + max(0, on[0] - 4)) * h, (cut[i] + min(len(s), on[-1] + 9)) * h))
    return x, R
if len(sys.argv) > 1:
    C = json.load(open(f"{HERE}/altyazi.json")); EN = json.load(open(f"{HERE}/words.json")); i = 0; S0 = []
    for c in C: S0.append(EN[i][0]); i += len(c["en"].split())
    seg = []
    for k, (a, b) in zip(sys.argv[2:], PART): x, R = lines(k, a, b); g = 10 ** ((-20 + 0) / 20) / (np.sqrt((x[np.abs(x) > .01] ** 2).mean()) + 1e-9) * .8; seg += [x[p:q] * g for p, q in R]
    D = [len(s) / sr for s in seg]; END = 306.4; n = len(D); assert n == len(S0) == 81
    # a line may start up to .25 s early; its tempo rises (to MAXT) only when it would push the next one late
    st, tp, t = [], [], 0.0
    for i in range(n):
        t = max(t, S0[i] - (.0 if i == 0 else .12)); j, need = i, 1.0
        acc = 0
        for j in range(i, min(n, i + 4)):
            acc += D[j]; room = (S0[j + 1] if j + 1 < n else END) + .15 - t - GAP * (j - i + 1); need = max(need, acc / max(room, .1)) if j == i else max(need, min(acc / max(room, .1), 1.08))
        p = min(MAXT, max(1.0, need)); st.append(t); tp.append(p); t += D[i] / p + GAP
    N = int((END + .6) * sr); X = np.zeros(N, np.float32); f = int(.012 * sr); W = []
    for s, t, p, l in zip(seg, st, tp, L):
        if p > 1.004: s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={p:.4f}:pitchq=quality:formant=preserved", "-f", "f32le", "-"], input=s.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32)
        s = s.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); a = int(t * sr); s = s[:N - a]; X[a:a + len(s)] += s; W.append([round(t, 3), round(t + len(s) / sr, 3), l])
    sf.write(f"{HERE}/voice_tr.flac", X * min(1, .9 / abs(X).max()), sr); json.dump(W, open(f"{HERE}/words_tr.json", "w"), ensure_ascii=False, indent=0)
    late = [w[0] - s for w, s in zip(W, S0)]; print("en gec", round(max(late), 2), "s, .6 s'den gec:", [(i, round(x, 2)) for i, x in enumerate(late) if x > .6]); print("tempo ort", round(np.mean(tp), 3), "hizli:", [(i, round(p, 2)) for i, p in enumerate(tp) if p > 1.1]); print("bitis", W[-1][1])
else:
    s = open(f"{HERE}/ses.py").read().replace("/voice.flac", "/voice_tr.flac").replace("ses_ham.wav", "ses_tr_ham.wav").replace("/ses.wav", "/ses_tr.wav"); sys.path.insert(0, HERE); exec(compile(s, "ses_tr", "exec"))

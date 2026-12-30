"""Private Turkish narration for the finished vertical summary: each sentence on its picture.  Never published.
python ozet_dub.py -> ozet_tr.flac + ozet_tr.json (words for the captions); then  python ses.py kisa ozet_tr.flac out/ses_ozet_tr.wav
other topics: python ozet_dub.py konu=<folder> tk=<take>   (English paragraphs from metin.txt, line by line with ozet_tr.txt)"""
import os, re, json, difflib, subprocess, numpy as np, soundfile as sf
K = next((a[5:] for a in __import__("sys").argv[1:] if a.startswith("konu=")), ""); H = os.path.abspath(K) if K else os.path.dirname(os.path.abspath(__file__)); sr = 48000; MAXT = 1.14; TK = next((a[3:] for a in __import__("sys").argv[1:] if a.startswith("tk=")), "oztr_b")
sent = lambda p: re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”])\s+", p) if K else re.findall(r"\S.*?[.!?,](?=\s*$)|\S.*?[.!?](?=\s)", p)
C = [l.strip() for l in open(f"{H}/metin.txt").read().split("-" * 64)[1].split("\n") if l.strip()] if K else [c["en"] for c in json.load(open(f"{H}/../iran_ozet/altyazi.json"))]; L = [l.strip() for l in open(f"{H}/ozet_tr.txt", encoding="utf-8") if l.strip()]; EW = json.load(open(f"{H}/{'words' if K else 'ozet'}.json")); assert len(C) == len(L)
U = []; k = 0
for e, l in zip(C, L):
    a, b = sent(e), sent(l); assert len(a) == len(b), (a, b)
    for q, r in zip(a, b): U.append((r, EW[k][0])); k += len(q.split())
assert k == len(EW)
nz = lambda w: re.sub(r"[^\w]", "", w.replace("İ", "i").replace("I", "ı").replace("î", "i").lower()); R = json.load(open(f"{H}/kayit/{TK}.json")); T = [(i, w) for i, (s, _) in enumerate(U) for w in s.split()]; o = [None] * len(T)
for g, i, z, c, d in difflib.SequenceMatcher(None, [nz(w) for _, w in T], [nz(r[2]) for r in R], autojunk=False).get_opcodes():
    if g != "equal": print("  fark", [w for _, w in T[i:z]], [r[2] for r in R[c:d]])
    A, B = (R[c][0], R[d - 1][1]) if d > c else (R[c - 1][1], R[min(c, len(R) - 1)][0])
    for j in range(i, z): o[j] = (R[c + j - i][0], R[c + j - i][1]) if z - i == d - c else (A + (B - A) * (j - i) / (z - i), A + (B - A) * (j - i + 1) / (z - i))
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{H}/kayit/{TK}.mp3", "-af", "highpass=f=65", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); h = sr // 100
e = np.sqrt(np.convolve(x ** 2, np.ones(h * 3) / h / 3, "same")[::h]); quiet = e < max(e.max() * .012, .0009); cut = [0]
for i in range(len(U) - 1):
    p, q = [o[j] for j, t in enumerate(T) if t[0] == i][-1][1], [o[j] for j, t in enumerate(T) if t[0] == i + 1][0][0]; p, q = int(min(p, q) * 100), int(max(p, q) * 100); best = (-99, (p + q) // 2, 0); j = max(cut[-1] + 5, p - 40)
    while j < min(len(e), q + 40):
        if quiet[j]:
            z = j
            while z < len(e) and quiet[z]: z += 1
            best = max(best, (z - j - .5 * max(0, p - z, j - q), (j + z) // 2, z - j)); j = z
        j += 1
    if best[2] < 9: print("  kisa ara", best, U[i][0][-25:])
    cut.append(best[1])
cut.append(len(e)); seg = []
for i in range(len(U)): s = e[cut[i]:cut[i + 1]]; on = np.where(s > max(s.max() * .02, .0012))[0]; seg.append(((cut[i] + max(0, on[0] - 4)) * h, (cut[i] + min(len(s), on[-1] + 9)) * h))
D = [(b - a) / sr for a, b in seg]; S0 = [s for _, s in U]; END = EW[-1][1] + .5; n = len(U); X = np.zeros(int((EW[-1][1] + 2.4) * sr), np.float32); t = 0.0; W = []; f = int(.012 * sr); late = []
for i in range(n):
    t = max(t + (.3 if K and i >= n - 2 else 0), S0[i] - (0 if i == 0 else .1)); need, acc = 1.0, 0
    for j in range(i, min(n, i + 5)): acc += D[j]; r = acc / max(.1, (S0[j + 1] if j + 1 < n else END) + .25 - t - .12 * (j - i + 1)); need = max(need, min(r, MAXT) if j == i else min(r, 1.10))
    a, b = seg[i]; s = x[a:b].copy(); p = min(need, MAXT)
    if p > 1.004: s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={p:.4f}:pitchq=quality:formant=preserved", "-f", "f32le", "-"], input=s.tobytes(), capture_output=True).stdout, np.float32).copy()
    s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); q = int(t * sr); s = s[:len(X) - q]; X[q:q + len(s)] += s; late.append(round(t - S0[i], 2))
    W += [[round(t + max(0, o[j][0] - a / sr) / p, 3), round(t + max(.05, o[j][1] - a / sr) / p, 3), w] for j, (u, w) in enumerate(T) if u == i]; t += D[i] / p + .12
sf.write(f"{H}/ozet_tr.flac", X * min(1, .9 / abs(X).max()), sr); json.dump(W, open(f"{H}/ozet_tr.json", "w"), ensure_ascii=False); print("en gec", max(late), late, "son", W[-1][1], "/", EW[-1][1])

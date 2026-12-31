"""SES=<takes> python3 ses_birles.py <take a> <take b>   chosen Adam takes -> voice.flac + words.json"""
import os, sys, json, difflib, importlib.util, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); K = sys.argv[1:3]; sys.argv = ["x", "ozet"]; q = importlib.util.spec_from_file_location("sb", HERE + "/../iran_savasi/ses_birles.py"); B = importlib.util.module_from_spec(q); q.loader.exec_module(B)
S = os.environ["SES"]; sr = 48000; L = os.environ.get("DIL", "tr"); E = "" if L == "tr" else "_" + L; o = open(f"{HERE}/metin_{L}.txt", encoding="utf-8").read(); i = o.index({"tr": "Şimdi haritanın", "en": "Now look at the other", "fa": "حالا به آن"}[L]); X, W, t0 = [], [], 0.0
for k, g, tx in zip(K, (.10, .8), (o[:i], o[i:])):
    x, p = B.ac(k); T = tx.split(); H = json.load(open(f"{S}/{k}.json")); r = [None] * len(T)
    for op, a, b, c, d in difflib.SequenceMatcher(None, [B.nz(w) for w in T], [B.nz(h[2]) for h in H], autojunk=False).get_opcodes():
        if op == "equal":
            for m, n in zip(range(a, b), range(c, d)): r[m] = H[n][:2]
        else:
            u, v = (H[c][0], H[d - 1][1]) if d > c else (H[c - 1][1], H[c][0] if c < len(H) else H[c - 1][1] + .3); print(k, T[a:b], [h[2] for h in H[c:d]])
            for m in range(a, b): r[m] = [u + (v - u) * (m - a) / (b - a), u + (v - u) * (m - a + 1) / (b - a)]
    t0 += g; X += [np.zeros(int(g * sr), np.float32), x]; W += [[round(t0 + s - p / sr, 3), round(t0 + e - p / sr, 3), w] for (s, e), w in zip(r, T)]; t0 += len(x) / sr
X = np.concatenate(X); sf.write(f"{HERE}/voice{E}.flac", X * min(1, .9 / np.abs(X).max()), sr); json.dump(W, open(f"{HERE}/words{E}.json", "w"), ensure_ascii=False); print(round(len(X) / sr, 2), len(W), [(a, b) for a, b in zip(W, W[1:]) if b[0] < a[0] - .05 or a[1] - a[0] > 1.6])

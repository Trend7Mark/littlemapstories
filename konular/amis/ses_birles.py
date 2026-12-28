"""python ses_birles.py   the chosen English takes ($SES folder) -> voice.flac + words.json (script words with their times) + altyazi.json (en, tr)"""
import os, re, json, difflib, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.environ["SES"]; sr = 48000; TAKES = ("en1b", "en2b", "en3b", "en4a"); GAP = (.10, .75, .85, .80)
R = [l.rstrip("\n").split("|") for l in open(f"{HERE}/satirlar.txt", encoding="utf-8")]; nz = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
CUT = [0] + [next(i for i, r in enumerate(R) if r[0].startswith(p)) for p in ("But why would", "Now, back to", "But what if you")] + [len(R)]
X, W, t0 = [], [], 0.0
for k, g, a, b in zip(TAKES, GAP, CUT, CUT[1:]):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}/{k}.mp3", "-af", "highpass=f=65", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    on = np.where(np.abs(x) > .012)[0]; p, q = max(0, on[0] - 1400), min(len(x), on[-1] + 6000); x = x[p:q].copy(); x *= .08 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); f = 480; x[:f] *= np.linspace(0, 1, f); x[-f * 4:] *= np.linspace(1, 0, f * 4)
    T = [w for r in R[a:b] for w in r[0].split()]; H = json.load(open(f"{S}/{k}.json")); o = [None] * len(T)
    for op, i, j, c, d in difflib.SequenceMatcher(None, [nz(w) for w in T], [nz(h[2]) for h in H], autojunk=False).get_opcodes():
        if op == "equal":
            for m, n in zip(range(i, j), range(c, d)): o[m] = H[n][:2]
        else:
            print(k, op, T[i:j], [h[2] for h in H[c:d]])
            if d > c:
                u, v = H[c][0], H[d - 1][1]
                for m in range(i, j): o[m] = [u + (v - u) * (m - i) / (j - i), u + (v - u) * (m - i + 1) / (j - i)]
    assert all(o), [T[i] for i, z in enumerate(o) if not z]
    t0 += g; X += [np.zeros(int(g * sr), np.float32), x]; W += [[round(t0 + s - p / sr, 3), round(t0 + e - p / sr, 3), w] for (s, e), w in zip(o, T)]; t0 += len(x) / sr
X = np.concatenate(X); sf.write(f"{HERE}/voice.flac", X * min(1, .9 / np.abs(X).max()), sr); json.dump(W, open(f"{HERE}/words.json", "w"), ensure_ascii=False)
json.dump([{"en": e, "tr": t} for e, t in R], open(f"{HERE}/altyazi.json", "w"), ensure_ascii=False, indent=0) if not os.path.exists(f"{HERE}/altyazi.json") else None
print("voice", round(len(X) / sr, 2), "s", len(W), "kelime"); bad = [(i, a, b) for i, (a, b) in enumerate(zip(W, W[1:])) if b[0] < a[0] or a[1] - a[0] > 1.6]; print("supheli", bad[:8])

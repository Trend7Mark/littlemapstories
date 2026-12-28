"""SES=kayit python3 ses_birles.py en|ozet   chosen Adam takes -> voice.flac + words.json (ozet: ozet.flac + ozet.json)
The last take (as of <date>) is recorded again just before publishing: replace it and run this again."""
import os, re, sys, json, difflib, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.environ["SES"]; sr = 48000; K = sys.argv[1]
nz = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
body = lambda f: open(f"{HERE}/{f}", encoding="utf-8").read().split("-" * 20)[-1].lstrip("-")
if K == "en":
    P = re.split(r"\n\[(\d) [^\]]*\]\n", body("metin.txt")); T = {int(P[i]): P[i + 1] for i in range(1, len(P), 2)}
    TX = [T[1] + T[2], T[3], T[4] + T[5], T[6] + T[7], T[8], T[9]]; TAKES = "en1b en2a en3a en4b en5a en6a".split(); GAP = (.10, .9, .9, .9, 1.0, 1.1); OUT = ("voice.flac", "words.json")
else:
    o = body("ozet.txt"); i = o.index("And as of"); TX = [o[:i], o[i:]]; TAKES = ("oz1a", "oz2b"); GAP = (.10, .6); OUT = ("ozet.flac", "ozet.json")
def ac(k):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}/{k}.mp3", "-af", "highpass=f=65", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    on = np.where(np.abs(x) > .012)[0]; p, q = max(0, on[0] - 1400), min(len(x), on[-1] + 9000); x = x[p:q].copy(); x *= .08 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); f = 480; x[:f] *= np.linspace(0, 1, f); x[-f * 4:] *= np.linspace(1, 0, f * 4); return x, p
if __name__ == "__main__":
    X, W, t0 = [], [], 0.0
    for k, g, tx in zip(TAKES, GAP, TX):
        x, p = ac(k); T = tx.split(); H = json.load(open(f"{S}/{k}.json")); o = [None] * len(T)
        for op, i, j, c, d in difflib.SequenceMatcher(None, [nz(w) for w in T], [nz(h[2]) for h in H], autojunk=False).get_opcodes():
            if op == "equal":
                for m, n in zip(range(i, j), range(c, d)): o[m] = H[n][:2]
            else:
                u, v = (H[c][0], H[d - 1][1]) if d > c else (H[c - 1][1], H[c][0] if c < len(H) else H[c - 1][1] + .3)
                for m in range(i, j): o[m] = [u + (v - u) * (m - i) / (j - i), u + (v - u) * (m - i + 1) / (j - i)]
                print(k, T[i:j], [h[2] for h in H[c:d]])
        if o[-1][1] - o[-1][0] < .1: o[-1][1] = (p + len(x)) / sr - .15
        t0 += g; X += [np.zeros(int(g * sr), np.float32), x]; W += [[round(t0 + s - p / sr, 3), round(t0 + e - p / sr, 3), w] for (s, e), w in zip(o, T)]; t0 += len(x) / sr
    X = np.concatenate(X); sf.write(f"{HERE}/{OUT[0]}", X * min(1, .9 / np.abs(X).max()), sr); json.dump(W, open(f"{HERE}/{OUT[1]}", "w"), ensure_ascii=False)
    print(K, round(len(X) / sr, 2), "s", len(W), "kelime; supheli", [(i, a, b) for i, (a, b) in enumerate(zip(W, W[1:])) if b[0] < a[0] - .05 or a[1] - a[0] > 1.6][:8])

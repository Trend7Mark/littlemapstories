"""python3 srt.py en | fa -> out/<l>/<name>_<l>.srt from words_<l>.json"""
import json, sys, os
l = sys.argv[1]; W = json.load(open(f"words_{l}.json")); o, c = [], []
for w in W:
    c.append(w); n = sum(len(x[2]) + 1 for x in c)
    if w[2][-1] in ".?!؟:" or (w[2][-1] in ",،" and n > 28) or n > 58: o.append(c); c = []
if c: o.append(c)
f = lambda s: "%02d:%02d:%02d,%03d" % (s // 3600, s // 60 % 60, s % 60, round(s % 1 * 1000) % 1000)
os.makedirs(f"out/{l}", exist_ok=True); open(f"out/{l}/same_night_{l}.srt", "w", encoding="utf-8").write("\n".join(f"{i + 1}\n{f(p[0][0])} --> {f(min(p[-1][1] + .35, o[i + 1][0][0] if i + 1 < len(o) else 1e9))}\n{' '.join(x[2] for x in p)}\n" for i, p in enumerate(o))); print(len(o))

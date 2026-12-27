"""SRT subtitles in several languages, timed from words.json.

    python araclar/altyazi.py konular/<konu> [offset_s]   (offset: seconds of channel intro before the voice)

Needs konular/<konu>/altyazi.json: a list of cues, each {"en": ..., "es": ..., "pt-BR": ..., "fr": ..., "de": ...}.
The "en" texts, joined, must be exactly the voice text in metin.txt (word for word): that is how each cue
finds its time. Writes out/altyazi/<konu>_<lang>.srt. Extra keys (e.g. "tr", asked for on the long documentaries) work too.
"""
import os, sys, json
konu = sys.argv[1]; OFF = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; name = os.path.basename(os.path.normpath(konu))
W = json.load(open(os.path.join(konu, "words.json"))); C = json.load(open(os.path.join(konu, "altyazi.json"), encoding="utf-8"))
langs = [k for k in C[0].keys()]
n = sum(len(c["en"].split()) for c in C); assert n == len(W), f"altyazi.json has {n} English words, words.json has {len(W)}"
i = 0; spans = []
for c in C:
    k = len(c["en"].split()); toks = [w[2] for w in W[i:i + k]]
    assert [t.strip('"').lower() for t in toks] == [t.strip('"').lower() for t in c["en"].split()], (c["en"], toks)
    spans.append([W[i][0], W[i + k - 1][1]]); i += k
for j in range(len(spans)):
    nxt = spans[j + 1][0] if j + 1 < len(spans) else spans[j][1] + 1.5
    spans[j][1] = min(nxt - 0.03, spans[j][1] + 0.6)
def ts(t):
    ms = int(round((t + OFF) * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
out = os.path.join(konu, "out", "altyazi"); os.makedirs(out, exist_ok=True)
for lg in langs:
    with open(os.path.join(out, f"{name}_{lg}.srt"), "w", encoding="utf-8") as f:
        for j, (c, (a, b)) in enumerate(zip(C, spans)): f.write(f"{j + 1}\n{ts(a)} --> {ts(b)}\n{c[lg]}\n\n")
print(len(C), "satir,", ", ".join(langs), "->", out)

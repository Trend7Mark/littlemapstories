"""SES=kayit python3 ses_dil.py   private Turkish and Persian narration -> out/iran_ses_{tr,fa}.mp3 (never published), English and summary for listening"""
import os, sys, subprocess, numpy as np, soundfile as sf
sys.argv = ["x", "en"]; from ses_birles import ac, HERE, sr
def yaz(n, X): 
    X = X * min(1, .9 / np.abs(X).max()); sf.write(f"/tmp/{n}.wav", X, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/{n}.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-b:a", "192k", f"{HERE}/out/iran_ses_{n}.mp3"]); print(n, round(len(X) / sr, 1), "s")
def kes(x, hedef):                       # the longest pause within 5 s of the target
    e = np.abs(x) > .015; best = (0, 0); a = int((hedef - 5) * sr); son = a
    for i in np.where(e[a:int((hedef + 5) * sr)])[0] + a:
        if i - son > best[0]: best = (i - son, son)
        son = i
    print("kesim", round(best[1] / sr, 2), "duraklama", round(best[0] / sr, 2)); y = x[:best[1] + int(.12 * sr)].copy(); y[-2400:] *= np.linspace(1, 0, 2400); return y
G = lambda g: np.zeros(int(g * sr), np.float32)
tr = [ac(k)[0] for k in "tr1b tr2b tr3a tr4a tr5xa tr6a".split()]
x4 = ac("fa4a")[0]; f5 = ac("fa4xa")[0]; fa = [ac(k)[0] for k in "fa1a fa2b fa3a".split()] + [np.concatenate([kes(x4, len(x4) / sr - len(f5) / sr), G(.7), f5])] + [ac(k)[0] for k in "fa5a fa6xa".split()]
for n, L in (("tr", tr), ("fa", fa)): yaz(n, np.concatenate(sum([[G(g), x] for g, x in zip((.1, .9, .9, .9, 1., 1.1), L)], [])))
yaz("en", sf.read(f"{HERE}/voice.flac")[0]); yaz("ozet", sf.read(f"{HERE}/ozet.flac")[0])

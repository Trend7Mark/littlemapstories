"""Sound for the channel intro (3.5 s) and outro (15 s): public/kanal/intro.wav, outro.wav (generated, royalty-free).
python canli_harita/araclar/kanal_ses.py"""
import os, sys, subprocess
import numpy as np, soundfile as sf
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import lms.core as C
OUT = os.path.join(ROOT, "canli_harita", "remotion", "public", "kanal"); os.makedirs(OUT, exist_ok=True)
SR = 44100
def tone(buf, at, midi, d, g, k=5.0):
    f = 440 * 2 ** ((midi - 69) / 12); n = int(d * SR); t = np.arange(n) / SR; st = int(at * SR); e = min(len(buf), st + n)
    buf[st:e] += (g * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * k))[:e - st]
def finish(sfx, music, path, T):
    a, b = path + ".s.wav", path + ".m.wav"; sf.write(a, np.clip(sfx, -1, 1), SR); sf.write(b, np.clip(music, -1, 1), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-i", b, "-filter_complex",
                    "[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=48000[o]", "-map", "[o]", "-ac", "2", "-t", str(T), path], check=True)
    os.remove(a); os.remove(b); print(path)

# intro: whoosh in, the pin lands (thud + pop), letters tick, a bright A-major arpeggio, ding, whoosh out
s = C.Sfx(3.5); s.add("whoosh", 0.0, 1.2, d=0.6); s.add("thud", 0.45, 0.8); s.add("pop", 0.47, 1.0)
for i in range(18): s.add("pop", 0.62 + i * 0.035, 0.25)
s.add("ding", 1.35, 0.9); s.add("whoosh", 2.85, 1.4, d=0.7)
m = np.zeros(int(3.5 * SR), np.float32)
for i, n in enumerate([57, 61, 64, 69, 73, 76]): tone(m, 0.62 + i * 0.11, n, 1.6, 0.07, 3.0)
for n in (45, 57): tone(m, 0.62, n, 2.6, 0.08, 1.2)
finish(s.buf, m, os.path.join(OUT, "intro.wav"), 3.5)

# outro: the channel's music bed, clicks on like and subscribe, a bell
s = C.Sfx(15.0); s.add("pop", 2.0, 1.0); s.add("ding", 2.02, 0.5); s.add("pop", 3.6, 1.0); s.add("ding", 3.62, 0.6)
for k in range(4): s.add("ding", 4.8 + k * 0.16, 0.45)
for tt in (0.15, 0.6, 0.85, 1.1, 1.3, 1.6, 5.4, 5.6, 5.8): s.add("pop", tt, 0.5)
mp = os.path.join(OUT, "_m.wav"); C.make_music(15.0, mp); m, _ = sf.read(mp, dtype="float32"); os.remove(mp)
m = m * 1.6 * np.minimum(1, np.arange(len(m)) / (0.4 * SR))
finish(s.buf, m, os.path.join(OUT, "outro.wav"), 15.0)

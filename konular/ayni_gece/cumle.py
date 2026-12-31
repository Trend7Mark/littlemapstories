"""python3 cumle.py <take.mp3> <second of 'Ama' in the take> [out.flac]   puts the new sentence "Ama Batı, bu hikâyenin seyircisi." into the finished voice; it has the length of the old one, so nothing else moves"""
import sys, subprocess, numpy as np, soundfile as sf
sr = 48000; v, _ = sf.read(sys.argv[4], dtype="float32"); s = float(sys.argv[2])
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-af", "highpass=f=65", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
q = lambda y, t, w=.16: int(t * sr) + int(np.argmin([np.abs(y[int((t + d) * sr):int((t + d) * sr) + 480]).mean() for d in np.linspace(-w, w, 65)]) * w * sr / 32 - w * sr)      # the quietest point near t
a, b = q(v, 129.68, .10), q(v, 132.86, .2); c, d = q(x, s - .16, .10), q(x, s + 2.80, .10); y = x[c:d].copy(); r = lambda z: np.sqrt((z[np.abs(z) > .01] ** 2).mean()); y *= r(v[a:b]) / r(y); y = y[:b - a]; n = 720; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
o = v.copy(); o[a:b] = 0; o[a:a + len(y)] = y; sf.write(sys.argv[3], o, sr); print("Ama", round((a - c) / sr + s, 3), "eski 129.84; bitis", round((a + len(y)) / sr, 2), round(b / sr, 2))

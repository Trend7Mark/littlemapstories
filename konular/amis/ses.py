"""voice + quiet scene sounds (no music) -> out/ses.wav, 48 kHz stereo, -14 LUFS.  Persecution (T_CR - CL) has the voice only."""
import os, subprocess, re, sys, numpy as np, soundfile as sf
import story as S
HERE = S.HERE; sr = 48000; N = int((S.TOTAL + .1) * sr); mix = np.zeros((N, 2), np.float32); at = S.at
def lufs(p): return float(re.findall(r"I:\s+(-[\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
def add(x, t, g=1.0):
    i = int(t * sr); n = min(len(x), N - i); mix[i:i + n] += x[:n] * g
C = {}
# the very quiet takes carry a wind-like floor when raised: cut the lows and clean the noise
FX = {"atolye": "highpass=f=200,lowpass=f=5200,acompressor=threshold=0.05:ratio=4:attack=2:release=120", "telefon": "highpass=f=250,lowpass=f=5200", "araba": "highpass=f=90,lowpass=f=4200", "eski_araba": "highpass=f=90,lowpass=f=3800", "tuy_kapi": "highpass=f=120,lowpass=f=2400", "dans": "highpass=f=150,lowpass=f=2600,acompressor=threshold=0.05:ratio=4:attack=2:release=120", "liman": "highpass=f=250", "koy": "highpass=f=1100,highpass=f=1100,afftdn=nr=24:nf=-52", "sokak": "highpass=f=260,afftdn=nr=14:nf=-50", "yol": "highpass=f=220,afftdn=nr=14:nf=-50", "cocuk": "highpass=f=260,lowpass=f=2400,acompressor=threshold=0.04:ratio=5:attack=2:release=150,afftdn=nr=12:nf=-50", "sofra": "highpass=f=180,afftdn=nr=12:nf=-50"}
def amb(name, t0, t1, level, ss=0.0, i=1.6, o=1.8):
    assert 0 < t1 - t0 < 22, (name, t0, t1)      # a word matched in the wrong place once stretched one sound over the whole film
    p = f"{HERE}/sfx/{name}.mp3"
    if name not in C: C[name] = (np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", FX.get(name, "highpass=f=130") , "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2), lufs(p))
    x, l = C[name]; n = int((t1 - t0) * sr); y = x[int(ss * sr):]
    while len(y) < n: k = sr // 2; f = np.linspace(0, 1, k)[:, None]; y = np.concatenate([y[:-k], y[-k:] * (1 - f) + x[:k] * f, x[k:]])
    y = y[:n].copy(); a, b = int(i * sr), int(o * sr); y[:a] *= np.linspace(0, 1, a)[:, None] ** 1.5; y[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5; add(y, t0, 10 ** ((level - l) / 20))
R = np.random.default_rng(4)
def whoosh(t0, d, g=.05):
    n = int(d * sr); x = R.normal(0, 1, n + 4000); F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F *= np.exp(-(fr / 420) ** 1.2) * (1 - np.exp(-(fr / 60) ** 2)); x = np.fft.irfft(F, len(x))[:n]; x /= abs(x).max(); e = np.sin(np.pi * np.linspace(0, 1, n) ** .8) ** 2; p = np.linspace(.35, .65, n); add(np.stack([x * e * (1 - p), x * e * p], -1).astype(np.float32) * 2, t0, g)
def air(level=-47):
    """one soft room tone under the whole film, so that no scene falls into dead silence"""
    x = R.normal(0, 1, (N, 2)); F = np.fft.rfft(x, axis=0); fr = np.fft.rfftfreq(N, 1 / sr)[:, None]; F *= 1 / np.sqrt(np.maximum(fr, 90)) * (fr > 90) * np.exp(-(fr / 1500) ** 2); x = np.fft.irfft(F, N, axis=0); x *= 10 ** (level / 20) / np.sqrt((x ** 2).mean()); f = int(2 * sr); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; mix[:] += x.astype(np.float32)
def tap(t, g=.045):
    n = int(.16 * sr); u = np.arange(n) / sr; x = np.sin(2 * np.pi * 210 * u) * np.exp(-u * 48) + .35 * np.sin(2 * np.pi * 640 * u) * np.exp(-u * 95); x[:96] *= np.linspace(0, 1, 96); add(np.repeat(x[:, None], 2, 1).astype(np.float32), t, g)
v, _ = sf.read(f"{HERE}/voice.flac", dtype="float32"); lv = lufs(f"{HERE}/voice.flac"); g = 10 ** ((-20 - lv) / 20); add(np.repeat(v[:, None], 2, 1), 0, g)
Q = -20            # voice level; ambience sits 17-24 LU under it
air(); amb("koy", 0, S.T1 + 2.0, Q - 22, i=.6, o=3.0); amb("araba", S.A2 - .1, S.A3 + .3, Q - 16, i=.5, o=1.0); amb("telefon", S.A4 + .1, S.A5 + .1, Q - 19, i=.2, o=.8); amb("atolye", S.A6, S.A7 + .2, Q - 19, i=.3, o=.8); whoosh(S.T2 - .2, 1.8, .03)
amb("koy", S.T3, S.GV, Q - 23, i=1.5, o=1.2); amb("at_arabasi", S.HR - .1, S.IN + .6, Q - 20, i=.6, o=1.2); amb("araba", S.GV, S.EX + 1.6, Q - 16, i=.5, o=1.2); whoosh(S.EX - .1, 2.0, .05); amb("eski_araba", S.T4 + .3, S.LN + 1.0, Q - 17, i=.8, o=1.8)
whoosh(S.T6, 3.2, .03); whoosh(S.OC - .1, 2.6, .032); amb("liman", S.C7 - .4, S.C8 + .6, Q - 19, ss=3.6); whoosh(S.C8 - .2, 2.0, .03); amb("koy", S.DS - .4, S.T13 + .6, Q - 23)
amb("telefon", at("It can interrupt") - .2, S.HU + .4, Q - 16, i=.1, o=.6); amb("koy", S.HU + .4, S.T14 + .4, Q - 23); amb("atolye", S.WS, S.T15 + .3, Q - 19, i=.6); amb("koy", S.T15, S.T16 + .4, Q - 24); amb("at_arabasi", S.B1 - .1, S.TRC + .1, Q - 21, i=.6); amb("eski_araba", S.TRC, S.T16 + .3, Q - 18, i=.6, o=1.2)
amb("cocuk", at("singing volleyball") - .2, S.QU + .2, Q - 25, i=.8, o=1.0); whoosh(S.CA, 1.8, .03); whoosh(S.PC, 2.4, .03); amb("at_arabasi", S.PC + 1.0, S.T19 + .4, Q - 20); amb("koy", S.T19, S.WHO + 2, Q - 24, i=1.5, o=2.5); amb("araba", S.CAN, S.BU + .3, Q - 18, i=.4, o=1.0); HD = at("Now draw your own"); amb("at_arabasi", HD - .2, S.WHO + .1, Q - 21, i=.6, o=.8)
for t in (S.A3 + .1, S.A5 + .1, S.LIFE[0][5], S.LIFE[1][5], S.LIFE[2][5], S.NB, S.NB + .7, S.WK + .8, S.SHP + .8, S.LV + .8, S.NE, S.DI, S.T7 + .3, at("Those who followed Ammann became the Amish", end=True) - .55, at("in Alsace"), S.PL + .3, S.LAST + .3, S.ND, at("the Ordnung"), S.HQ + .3, at("No Amish president"), at("what will it do"), at("rumspringa"), S.P85, S.K19, S.K4, S.BO, S.WHO, S.TE + 3.3, S.TE + 4.3, S.TE + 5.3): tap(t)
a, b = int((S.T_CR - .4) * sr), int((S.CL - .4) * sr); w = np.zeros_like(mix); w[:min(len(v), N)] = np.repeat(v[:N, None], 2, 1) * g; mix[a:b] = w[a:b]      # persecution and flight: the voice only
os.makedirs(S.OUT, exist_ok=True); raw = f"{S.OUT}/ses_ham.wav"; sf.write(raw, mix, sr); l = lufs(raw); G = -14 - l
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={G}dB,alimiter=limit=0.72:attack=4:release=60:level=0", "-ar", str(sr), f"{S.OUT}/ses.wav"], check=True); print("ses.wav", round(N / sr, 2), "s", lufs(f"{S.OUT}/ses.wav"), "LUFS")

"""voice + quiet scene sounds (no music) -> out/ses.wav, 48 kHz stereo, -14 LUFS.  The war section (T10-T11) has the voice only."""
import os, subprocess, re, sys, numpy as np, soundfile as sf
import story as S
HERE = S.HERE; sr = 48000; N = int((S.TOTAL + .1) * sr); mix = np.zeros((N, 2), np.float32); at = S.at
def lufs(p): return float(re.findall(r"I:\s+(-[\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
def add(x, t, g=1.0):
    i = int(t * sr); n = min(len(x), N - i); mix[i:i + n] += x[:n] * g
C = {}
def amb(name, t0, t1, level, ss=0.0, i=.8, o=.9):
    p = f"{HERE}/sfx/{name}.mp3"
    if name not in C: C[name] = (np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2), lufs(p))
    x, l = C[name]; n = int((t1 - t0) * sr); y = x[int(ss * sr):]
    while len(y) < n: k = sr // 2; f = np.linspace(0, 1, k)[:, None]; y = np.concatenate([y[:-k], y[-k:] * (1 - f) + x[:k] * f, x[k:]])
    y = y[:n].copy(); a, b = int(i * sr), int(o * sr); y[:a] *= np.linspace(0, 1, a)[:, None] ** 1.5; y[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5; add(y, t0, 10 ** ((level - l) / 20))
R = np.random.default_rng(4)
def whoosh(t0, d, g=.05):
    n = int(d * sr); x = R.normal(0, 1, n + 4000); F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F *= np.exp(-(fr / 420) ** 1.2) * (1 - np.exp(-(fr / 60) ** 2)); x = np.fft.irfft(F, len(x))[:n]; x /= abs(x).max(); e = np.sin(np.pi * np.linspace(0, 1, n) ** .8) ** 2; p = np.linspace(.35, .65, n); add(np.stack([x * e * (1 - p), x * e * p], -1).astype(np.float32) * 2, t0, g)
def tap(t, g=.045):
    n = int(.16 * sr); u = np.arange(n) / sr; x = np.sin(2 * np.pi * 210 * u) * np.exp(-u * 48) + .35 * np.sin(2 * np.pi * 640 * u) * np.exp(-u * 95); x[:96] *= np.linspace(0, 1, 96); add(np.repeat(x[:, None], 2, 1).astype(np.float32), t, g)
v, _ = sf.read(f"{HERE}/voice.flac", dtype="float32"); lv = lufs(f"{HERE}/voice.flac"); g = 10 ** ((-20 - lv) / 20); add(np.repeat(v[:, None], 2, 1), 0, g)
Q = -20            # voice level; ambience sits 17-22 LU under it
amb("sokak", 0, S.T1, Q - 17, i=.1, o=2.5); whoosh(S.AO, S.T1 - S.AO, .07); amb("koy", S.T5, S.SR + .6, Q - 18); amb("dans", at("With a song"), S.SR - .1, Q - 13, i=.4)
amb("tuy_kapi", S.TL + .6, S.TS + .2, Q - 14, i=.1); whoosh(S.SR, S.TL - S.SR, .05); whoosh(S.TS, 2.6, .06); amb("at_arabasi", S.TR - .3, S.MG + 1.0, Q - 15); amb("sofra", at("Hasidim gathered"), S.T7, Q - 17)
amb("liman", S.T11 - .2, at("And the names of their towns"), Q - 15); amb("dans", at("their songs") - .2, at("And the names of their towns") + .4, Q - 16, i=.3); whoosh(S.NS5 - .2, 2.9, .07); amb("insaat", at("they built their own"), S.WC + .3, Q - 15)
if os.path.exists(f"{HERE}/sfx/daktilo.mp3") and os.path.getsize(f"{HERE}/sfx/daktilo.mp3") > 9000: amb("daktilo", S.TY - .1, at("And that's why"), Q - 13, i=.1, o=.3)
amb("cocuk", S.TD, S.T15, Q - 17, i=1.2); amb("sokak", S.T16, S.DO, Q - 19); whoosh(S.DO + .4, 3.2, .06); amb("yol", S.UM, S.T20, Q - 14); whoosh(S.E1 - .4, 2.6, .06); whoosh(S.E4 + .8, 3.4, .07); amb("sokak", S.E5 - 1.5, S.TOTAL, Q - 16, ss=8, o=1.4)
for t in (S.A2 + .1, S.A3 + .1, S.T5 + 2.2, S.TL + .5, S.T7, at("In Yiddish Bobowa"), at("Lyubavichi in Russia"), at("And Satu Mare"), S.T12 + 1.2, S.KJT, at("New Skvir") - .1, S.NSQT, S.IS, S.UST, at("in London"), at("Antwerp"), at("and Montreal") + .1, S.UM, S.E1 + .1, S.E2 + .1, S.E3 + .1, S.E5, S.E5 + .3, S.E5 + .6): tap(t)
a, b = int((S.T10 - .3) * sr), int((S.T11 - .4) * sr); w = np.zeros_like(mix); i0 = 0; w[:min(len(v), N)] = np.repeat(v[:N, None], 2, 1) * g; mix[a:b] = w[a:b]
os.makedirs(S.OUT, exist_ok=True); raw = f"{S.OUT}/ses_ham.wav"; sf.write(raw, mix, sr); l = lufs(raw); G = -14 - l
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={G}dB,alimiter=limit=0.72:attack=4:release=60:level=0", "-ar", str(sr), f"{S.OUT}/ses.wav"], check=True); print("ses.wav", round(N / sr, 2), "s", lufs(f"{S.OUT}/ses.wav"), "LUFS")

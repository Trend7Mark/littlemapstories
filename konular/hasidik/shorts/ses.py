"""python ses.py <yazim|sapka|ozet>[_tr] [raw.mp3]   raw take -> <name>.flac + <name>.json (word times), then the mix out/<name>_ses.wav (-14 LUFS)"""
import os, sys, re, json, difflib, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); K = sys.argv[1]; TR = K.endswith("_tr"); FX = os.path.join(os.path.dirname(HERE), "sfx"); sr = 48000
nz = lambda w: re.sub(r"[^a-z0-9çğıöşüâ]", "", w.lower())
if len(sys.argv) > 2:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[2], "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=65,adelay=80:all=1", "-ar", "48000", "-ac", "1", f"{HERE}/{K}.flac"], check=True)
    from faster_whisper import WhisperModel
    T = re.search(rf"== {K} .*?==\n(.+?)\n\n", open(f"{HERE}/metin.txt", encoding="utf-8").read(), re.S).group(1).split()
    b = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{HERE}/{K}.flac", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    G, _ = WhisperModel("medium" if TR else "medium.en", device="cpu", compute_type="int8", cpu_threads=2).transcribe(b, word_timestamps=True, language="tr" if TR else "en", initial_prompt="Şabat, ştreymel, spodik, Lubaviç, fötr, Skvira, Yidişçe, 1950'lerde, Baal Şem Tov, rebbe, Bobowa, Bobov, Lyubaviçi, Satu Mare, Satmar, Brooklyn, 1700'lerde." if TR else "Skvyra, Skvir, New Skvir, New Square, shtreimel, spodik, Lubavitch, Hasidic, fedora, Baal Shem Tov, rebbes, Bobowa, Bobov, Lyubavichi, Satu Mare, Satmar.")
    R = [(w.start, w.end, w.word.strip()) for s in G for w in s.words]; o = [None] * len(T)
    for t, a, z, c, d in difflib.SequenceMatcher(None, [nz(w) for w in T], [nz(r[2]) for r in R], autojunk=False).get_opcodes():
        if t == "equal" or z - a == d - c:
            for i, j in zip(range(a, z), range(c, d)): o[i] = [R[j][0], R[j][1]]
        elif d > c: 
            u, v = R[c][0], R[d - 1][1]; n = z - a
            for i in range(a, z): o[i] = [u + (v - u) * (i - a) / n, u + (v - u) * (i - a + 1) / n]
        if t != "equal": print(t, T[a:z], [r[2] for r in R[c:d]])
    assert all(o), [T[i] for i, x in enumerate(o) if not x]
    json.dump([[round(float(p), 3), round(float(q), 3), w] for (p, q), w in zip(o, T)], open(f"{HERE}/{K}.json", "w"), ensure_ascii=False); print(K, "ses", round(len(b) / 16000, 2), "s", len(T), "kelime")
import short as M
at = M.at; N = int(M.TOTAL * sr); X = np.zeros((N, 2), np.float32); rng = np.random.default_rng(5)
def add(x, t, g=1.0):
    i = max(0, int(t * sr)); x = x[:max(0, N - i)]; X[i:i + len(x)] += x * g
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
def amb(n, t0, t1, lv, af="highpass=f=220,lowpass=f=5000,afftdn=nr=14:nf=-50", i=.8, o=1.0):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{FX}/{n}.mp3", "-af", af, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
    m = int((t1 - t0) * sr); x = np.concatenate([x] * (m // len(x) + 1))[:m].copy(); x *= 10 ** (lv / 20) / (np.sqrt((x ** 2).mean()) + 1e-9); a, b = int(i * sr), int(o * sr); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; add(x, t0)
def whoosh(t, d, g=.05):
    n = int(d * sr); x = rng.normal(0, 1, n); F = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / sr); x = np.fft.irfft(F * np.exp(-(f / 420) ** 1.2) * (1 - np.exp(-(f / 60) ** 2)), n); x = x / abs(x).max() * np.sin(np.linspace(0, np.pi, n)) ** 2; add(np.repeat(x[:, None], 2, 1).astype(np.float32), t, g)
def tap(t, g=.07):
    n = int(.16 * sr); u = np.arange(n) / sr; x = np.sin(2 * np.pi * 210 * u) * np.exp(-u * 48) + .35 * np.sin(2 * np.pi * 640 * u) * np.exp(-u * 95); x[:96] *= np.linspace(0, 1, 96); add(np.repeat(x[:, None], 2, 1).astype(np.float32), t, g)
v, _ = sf.read(f"{HERE}/{K}.flac", dtype="float32"); add(np.repeat(v[:, None], 2, 1), 0, 10 ** ((-20 - lufs(f"{HERE}/{K}.flac")) / 20))
x = rng.normal(0, 1, (N, 2)); F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(N, 1 / sr)[:, None]; x = np.fft.irfft(F / np.sqrt(np.maximum(f, 90)) * (f > 90) * np.exp(-(f / 1500) ** 2), N, axis=0); add((x * 10 ** (-52 / 20) / np.sqrt((x ** 2).mean())).astype(np.float32), 0)
if M.KEY == "yazim":
    tap(.02); whoosh(M.a1 - .45, 1.2, .05); amb("koy", M.a1, M.a2 + .6, -46, "highpass=f=1100,highpass=f=1100,afftdn=nr=24:nf=-52"); whoosh(M.a2, M.a3 - M.a2, .06); tap(at("village They") - .2); tap(at("New Skvir") - .05)
    amb("daktilo", M.a5 - .05, M.a6 - .05, -39, "highpass=f=150,lowpass=f=5200", .15, .3); tap(at("New Square", 2), .11); whoosh(M.a8 - .3, 1.8, .05)
elif M.KEY == "sapka":
    tap(.02); tap(M.b0, .1)
    for t in (M.b1, M.b2, M.b3, at("That's Lubavitch"), M.b5): whoosh(t - .35, .9, .04); tap(t, .06)
    amb("sofra", M.b1 + 2.2, M.b2 + .2, -44); amb("sokak", M.b2 - .1, M.b3 + .2, -43); tap(at("But they were once"), .06); tap(at("The hat became"), .06); whoosh(M.b6 - .3, 1.2, .04)
else:                               # ozet: nothing but the voice and room tone from the war to Brooklyn
    tap(.02); amb("sokak", .2, M.c3 + .4, -45); tap(M.c1); tap(M.c2); whoosh(M.c3 + .1, M.c4 - M.c3 - .4, .06); whoosh(M.c5 - .4, 2.2, .045); amb("koy", M.c5 + 1.2, M.c6 + .2, -47, "highpass=f=1100,highpass=f=1100,afftdn=nr=24:nf=-52"); tap(M.pr, .05); tap(M.jo, .05); amb("dans", M.da - .1, M.c6 + .5, -43, i=.25, o=.7)
    whoosh(M.c6 - .1, 1.8, .045); amb("sofra", M.c7 - .1, M.c8 + .2, -44); [tap(t, .06) for t in M.yi]; amb("insaat", M.c11 + .1, M.c12 + .2, -45, i=1.0); [tap(M.c12 + .05 + i * .3, .06) for i in range(3)]; whoosh(M.c13 + .1, 2.0, .05)
e = int(1.2 * sr); X[-e:] *= np.linspace(1, 0, e)[:, None]; raw = f"{M.OUT}/{K}_ham.wav"; sf.write(raw, X, sr); g = -14 - lufs(raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={g}dB,alimiter=limit=0.78:level=0", "-ar", "48000", "-c:a", "pcm_s16le", f"{M.OUT}/{K}_ses.wav"], check=True); os.remove(raw); print(K, "miks", round(M.TOTAL, 2), "s", lufs(f"{M.OUT}/{K}_ses.wav"), "LUFS", [round(a, 1) for a, _ in M.SHOTS])

"""voice + war sounds -> out/ses.wav, 48 kHz stereo, -14 LUFS.   python ses.py [voice.flac] [out.wav]   |   python ses.py kisa   (the vertical summary)
Every jet, missile and blast is read from story.py itself, so it sounds exactly when it is seen.  No music, no room tone, no low hum:
between two events there is only the voice.  The school (sH), the losses (sX) and the refugees (sY) have the voice alone."""
import os, sys, re, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); KISA = "kisa" in sys.argv[1:]; KONU = next((a[5:] for a in sys.argv[1:] if a.startswith("konu=")), ""); A = [a for a in sys.argv[1:] if a != "kisa" and a[:5] != "konu="]
if KONU: sys.path.insert(0, os.path.abspath(KONU)); import short as S      # another vertical film with its own beds(put)
elif KISA: sys.path.insert(0, HERE + "/shorts"); import short as S
else: import story as S
sr = 48000; VO = A[0] if A else KONU + "/voice.flac" if KONU else HERE + ("/ozet.flac" if KISA else "/voice.flac"); O = A[1] if len(A) > 1 else f"{S.OUT}/ses.wav"
N = int((S.TOTAL + .1) * sr); fx = np.zeros((N, 2), np.float32); at = S.at; R = np.random.default_rng(3)
CUT = {"jet": 170, "fuze": 150, "patlama": 48, "patlama2": 60, "bombardiman": 70, "siren": 260, "zirhli": 130, "yangin": 260, "deniz": 200, "dalga": 220, "fisek": 300}
def snd(n):
    f = f"highpass=f={CUT[n]},highpass=f={CUT[n]}" + (",afftdn=nr=16:nf=-48" if n in ("siren", "yangin", "deniz", "dalga") else "") + {"zirhli": ",lowpass=f=5200", "yangin": ",lowpass=f=2600,lowpass=f=2600"}.get(n, "")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{HERE}/sfx/{n}.mp3", "-af", f, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    if n == "yangin": q = 1.6 * np.sqrt(np.median((x ** 2).mean(1)[::7].reshape(-1)[: len(x) // 7])  + 1e-12) * 2; x = np.tanh(x / q) * q      # the sharp crackles sounded like metal clicks
    w = sr // 10; e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, "same")); return x / max(np.percentile(e, 97), 1e-6)       # loud part = 0 dB RMS
C = {n: snd(n) for n in CUT if os.path.exists(f"{HERE}/sfx/{n}.mp3")}
def put(n, t, db, d=9e9, ss=0.0, pan=0.0, i=.02, o=.6, speed=1.0):
    """n at second t, db = level of its loud part, ss..ss+d = piece used, pan -1..1, speed changes the pitch a little"""
    if n not in C or t >= S.TOTAL: return
    x = C[n][int(ss * sr):]; x = x[:int(min(len(x), d * speed * sr))]; q = np.arange(0, len(x) - 1, speed); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1).astype(np.float32)
    if len(x) < sr * .3: return
    a, b = int(min(i, len(x) / sr / 3) * sr), int(min(o, len(x) / sr / 2) * sr); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.4
    if t < 0: x = x[int(-t * sr):]; t = 0
    k = int(t * sr); n2 = min(len(x), N - k); fx[k:k + n2] += x[:n2] * 10 ** (db / 20) * np.array((1 - max(0, pan) * .7, 1 + min(0, pan) * .7), np.float32)
# ---- what is seen: run every shot once with an empty frame and note its strikes and blasts
class Fake:
    def __init__(s, c=None, *a, **k): s.c = c if hasattr(c, "xy") else None; s.a = np.zeros((S.H, S.W, 3), np.uint8)
    def __getattr__(s, n): return lambda *a, **k: None
EV = {}
def strike(f, t, a, b, t0, dur=1.6, col=S.RED, thing="missile", *r, **k):
    if t >= t0: EV.setdefault((thing, round(t0, 2)), f.c.xy(*b)[0]); blast(f, t, *f.c.xy(*b), t0 + dur - .05)
def blast(f, t, x, y, t0, *r, **k):
    if t >= t0: EV.setdefault(("blast", round(t0, 2)), x)
S.Frame = S.Dark = Fake; S.strike, S.blast = strike, blast; END = [a for a, _ in S.SHOTS[1:]] + [S.TOTAL]
for (a, fn), b in list(zip(S.SHOTS, END))[:None if KISA or KONU else -1]:                       # the closing card has no war sounds
    old = set(EV)
    for t in np.arange(a, b, .1): fn(float(t))
    for k in set(EV) - old:
        if not a - .1 <= k[1] < b - .15: del EV[k]                         # only what starts inside its own shot
LAST = {}
for (n, t), x in sorted(EV.items(), key=lambda e: e[0][1]):
    p = float(np.clip((x - S.W / 2) / (S.W / 2), -.8, .8)); gap = {"blast": .42, "jet_top": 2.2, "missile": .8}.get(n, 1)
    if t - LAST.get(n, -9) < gap: continue                                   # a salvo is a few clear sounds, not a wall of noise
    LAST[n] = t
    if n == "blast": put(("patlama", "patlama2")[int(R.integers(2))], t, -26 + R.uniform(-4, 1), 4.0, pan=p, o=1.6, i=.003, speed=R.uniform(.78, 1.12))
    elif n == "jet_top": put("jet", t - 1.1, -30, 4.2, .5, pan=p * .6, i=.3, o=1.0, speed=R.uniform(.95, 1.06))
    elif n == "missile": put("fuze", t - .05, -32, 2.6, pan=p, o=1.4, speed=R.uniform(.86, 1.14))
print(len(EV), "events"); [print(f"{t:6.1f} {n}", end="; ") for (n, t) in sorted(EV, key=lambda e: e[1])]; print()
# ---- far war beds, sirens, sea, fire
if KONU: QUIET = S.beds(put)
elif KISA:
    put("siren", S.a1 + .4, -33, 6.5, 1.5, i=1.2, o=2.5); put("siren", S.a5 + .1, -34, 5.5, 2, pan=-.3, i=.8, o=2); put("bombardiman", S.at("attacked Iran") + 1.6, -32, 3.6, o=1.6)
    for t, d in ((0, S.a1 + .4), (S.a6, S.a9 - S.a6), (S.b2, S.b4 - S.b2), (S.c3, S.TOTAL - S.c3)): put("dalga", t, -36, min(d, 14), i=.6, o=1.4)
    put("deniz", 1.0, -35, 3.4, 4.2, i=.3, o=1.0); put("deniz", S.at("Two locks") - .2, -37, 3.4, 4.2, i=.3, o=1.0, speed=.93); put("yangin", S.c3 + 1.0, -34, 5, 1.5, i=.8, o=1.5); QUIET = [(S.c1 - .1, S.c3 - .1)]
else:
    put("siren", .2, -33, 6.5, 1.5, i=1.5, o=2.5); put("siren", S.at("Israel attacked first") - .2, -34, 8, 1, pan=-.4, i=1.5, o=2.5); put("siren", S.MO + 1.2, -33, 9, 1, i=1.5, o=2.5); put("siren", S.T7 - .1, -34, 8, 1, pan=-.4, i=1, o=2.5); put("siren", S.NXT + .2, -36, 5, 2, i=.8, o=2)
    for t, db in ((S.D1 + 2.6, -31), (S.TC + 2.0, -33), (S.LBN + 2.0, -32)): put("bombardiman", t, db, 3.6, i=.02, o=1.6)
    put("zirhli", S.at("and sent troops") - .3, -32, S.MJ - S.at("and sent troops") + .2, .6, i=.7, o=1.0, pan=-.2)
    for t, d in ((S.D2 + .8, S.T2 - S.D2 - 1), (S.HZ1 + .6, S.OIL - S.HZ1 - .8), (S.SAI, S.GAS - S.SAI - .1), (S.B13, S.T11 - S.B13 - .3), (S.T14, S.WP - S.T14 + 1), (S.MU + .8, S.T16 + 1.5 - S.MU)):
        for k in range(int(d // 11) + 1): put("dalga", t + 11 * k, -37, min(14, d - 11 * k), i=1.5 if k == 0 else 3, o=3 if d - 11 * k > 14 else 2)
    for k in range(2): put("dalga", S.T16 + .5 + 9 * k, -43, 12, i=3, o=3.5)          # very soft waves under the closing card
    put("deniz", S.HZ1 + .9, -36, 3.6, 4.2, i=.3, o=1.0); put("deniz", S.SAI + .4, -36, 3.6, 4.2, i=.3, o=1.0, speed=.93)          # one far ship horn
    for t, d in ((S.SHA + .5, 6), (S.T12 + 1.4, 6), (S.TK + .6, 5)): put("yangin", t, -34, d, 1.5, i=.8, o=1.5, pan=.1)
    QUIET = [(S.T6 - .1, S.T7 - .1), (S.T13 - .1, S.T14 - .1)]
for a, b in QUIET: i, j = int(a * sr), int(b * sr); q = int(.5 * sr); fx[i:j] = 0; fx[i - q:i] *= np.linspace(1, 0, q)[:, None]
# ---- voice in front: effects step back 5 dB while Adam speaks
def lufs(p): return float(re.findall(r"I:\s+(-[\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
v, r = sf.read(VO, dtype="float32"); assert r == sr, r; v = v * 10 ** ((-20 - lufs(VO)) / 20); V = np.zeros(N, np.float32); V[:min(N, len(v))] = v[:N]
h = sr // 100; e = np.sqrt(np.add.reduceat(V ** 2, np.arange(0, N, h)) / h); on = (e > .006).astype(float); g = np.zeros(len(on)); s = 0.0
for k, o in enumerate(on): s += (o - s) * (.12 if o > s else .025); g[k] = s
duck = 10 ** (-5 * np.interp(np.arange(N), np.arange(len(g)) * h, g) / 20); mix = V[:, None] + fx * duck[:, None].astype(np.float32); mix[-sr:] *= np.linspace(1, 0, sr)[:, None].astype(np.float32)
os.makedirs(S.OUT, exist_ok=True); raw = O + ".ham.wav"; sf.write(raw, mix, sr); G = -14 - lufs(raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={G}dB,alimiter=limit=0.72:attack=4:release=60:level=0", "-ar", str(sr), O], check=True); os.remove(raw); sf.write(O.replace(".wav", "_efekt.wav"), fx * duck[:, None] * 10 ** (G / 20), sr)
print(os.path.basename(O), round(N / sr, 2), "s", lufs(O), "LUFS")

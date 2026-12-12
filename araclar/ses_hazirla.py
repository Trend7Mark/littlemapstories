"""Raw ElevenReader recording -> konular/<konu>/voice.flac + words.json

    python araclar/ses_hazirla.py konular/<konu> kayit.webm [--tempo 1.06] [--gap 0.5] [--prompt "Bir Tawil, Halaib, ..."]

1. cleans the recording (high/low pass, denoise, de-ess, gentle compression),
2. shortens every pause to at most --gap seconds (--tail keeps that much of each pause start, so soft word endings like a final /s/ are not clipped; each cut fades out over 40 ms; --sil is the silence threshold in dB, lower it to -48 if endings still clip),
3. speeds it up with atempo (--tempo; 1.0 = off),
4. faster-whisper (medium.en) word timings, aligned to metin.txt with difflib, so words.json has exactly
   the script's tokens. Prints MISSING / EXTRA words: check them (an EXTRA at the very end is usually a
   Whisper hallucination and can be ignored; a MISSING word means the reader skipped it).
"""
import os, sys, re, json, argparse, subprocess, difflib, tempfile
import numpy as np, soundfile as sf

p = argparse.ArgumentParser(); p.add_argument("konu"); p.add_argument("raw")
p.add_argument("--tempo", type=float, default=1.06); p.add_argument("--gap", type=float, default=0.5); p.add_argument("--prompt", default=""); p.add_argument("--tail", type=float, default=0.0); p.add_argument("--sil", type=float, default=-38)
a = p.parse_args()
SEP = "-" * 64
txt = open(os.path.join(a.konu, "metin.txt"), encoding="utf-8").read().split(SEP)[1].strip().split()
tmp = tempfile.mkdtemp()
clean = os.path.join(tmp, "clean.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.raw, "-af",
    "highpass=f=70,lowpass=f=14000,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=4500:t=q:w=1.5:g=1.5,deesser=i=0.35,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.95", "-ar", "48000", "-ac", "1", clean], check=True)
x, sr = sf.read(clean, dtype="float32"); print("kayit", round(len(x) / sr, 1), "s")
out = subprocess.run(["ffmpeg", "-i", clean, "-af", f"silencedetect=n={a.sil}dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", out)]; en = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", out)]
parts = [np.zeros(int(0.15 * sr), np.float32)]; pos = en[0] if st and st[0] < 0.05 else 0.0
for s, e in zip(st, en):
    if s < 0.05: continue
    s2 = min(s + a.tail, e); seg = x[int(pos * sr):int(s2 * sr)].copy(); nf = min(len(seg), int(0.04 * sr)); seg[len(seg) - nf:] *= np.linspace(1, 0, nf, dtype=np.float32); parts.append(seg); g = e - s2; parts.append(np.zeros(int((a.gap if g > a.gap - 0.12 else g) * sr), np.float32)); pos = e
parts.append(x[int(pos * sr):]); v = np.concatenate(parts); nz = np.nonzero(np.abs(v) > 0.01)[0]; v = v[:nz[-1] + int(0.4 * sr)]
cap = os.path.join(tmp, "cap.wav"); sf.write(cap, v, sr)
voice = os.path.join(a.konu, "voice.flac")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cap, "-af", f"atempo={a.tempo}", "-ar", "48000", "-c:a", "flac", voice], check=True)
print("ses", round(sf.info(voice).duration, 1), "s ->", voice)

from faster_whisper import WhisperModel
v16 = os.path.join(tmp, "v16.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ar", "16000", "-ac", "1", v16], check=True)
b, _ = sf.read(v16, dtype="float32")
m = WhisperModel("medium.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(b, word_timestamps=True, language="en", initial_prompt=a.prompt or None)
WW = [(w.start, w.end, w.word.strip(), w.probability) for s in segs for w in s.words]
print("dusuk guven:", [(round(w[0], 1), w[2], round(w[3], 2)) for w in WW if w[3] < 0.5])
for t0 in range(0, int(len(b) / 16000), 10):
    print(f"  {t0:3d}-{t0 + 10:3d} s: {sum(1 for w in WW if t0 <= w[0] < t0 + 10)} kelime")
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
A = [norm(t) for t in txt]; B = [norm(w[2]) for w in WW]
sm = difflib.SequenceMatcher(None, A, B, autojunk=False); times = [None] * len(A)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1): times[i1 + k] = (WW[j1 + k][0], WW[j1 + k][1])
    elif tag == "replace":
        print("FARK", txt[i1:i2], [w[2] for w in WW[j1:j2]])
        for k in range(i2 - i1):
            jj = min(j1 + int(k * (j2 - j1) / (i2 - i1)), j2 - 1); times[i1 + k] = (WW[jj][0], WW[jj][1])
    elif tag == "delete": print("MISSING", txt[i1:i2])
    elif tag == "insert": print("EXTRA", [w[2] for w in WW[j1:j2]])
for i in range(len(times)):
    if times[i] is None:
        p_ = next((times[j] for j in range(i - 1, -1, -1) if times[j]), (0, 0)); q = next((times[j] for j in range(i + 1, len(times)) if times[j]), (p_[1] + 0.3, p_[1] + 0.6)); times[i] = (p_[1], q[0])
json.dump([(round(s, 3), round(e, 3), w) for (s, e), w in zip(times, txt)], open(os.path.join(a.konu, "words.json"), "w"))
print(len(txt), "kelime -> words.json")

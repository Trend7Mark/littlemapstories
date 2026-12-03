"""Ses/video dosyasını faster-whisper ile yazıya döker.

    python .claude/skills/faster-whisper/transcribe.py GIRDI [--model small] [--lang tr]
        [--out CIKTI_ONEKI] [--prompt "özel isimler, terimler"] [--no-words] [--vad]

Çıktılar (önek varsayılan: girdi dosyasının adı):
    <önek>.txt         düz metin
    <önek>.srt         segment altyazısı
    <önek>.words.json  kelime zamanları [{"w","start","end","p"}]  (--no-words ile kapanır)
"""
import argparse, json, os, sys, time

p = argparse.ArgumentParser()
p.add_argument("input")
p.add_argument("--model", default="small", help="tiny/base/small/medium/large-v3/turbo veya *.en")
p.add_argument("--lang", default=None, help="tr, en ... (boşsa otomatik algılanır)")
p.add_argument("--out", default=None)
p.add_argument("--prompt", default="")
p.add_argument("--no-words", action="store_true")
p.add_argument("--vad", action="store_true", help="sessiz bölümleri VAD ile atla")
p.add_argument("--beam", type=int, default=5)
a = p.parse_args()

from faster_whisper import WhisperModel
try:
    import ctranslate2
    gpu = ctranslate2.get_cuda_device_count() > 0
except Exception:
    gpu = False
device, ctype = ("cuda", "float16") if gpu else ("cpu", "int8")
print(f"model={a.model} device={device} compute={ctype}", file=sys.stderr)

t0 = time.time()
m = WhisperModel(a.model, device=device, compute_type=ctype)
segs, info = m.transcribe(a.input, language=a.lang, beam_size=a.beam, word_timestamps=not a.no_words,
                          initial_prompt=a.prompt or None, vad_filter=a.vad)
print(f"dil={info.language} ({info.language_probability:.2f}) süre={info.duration:.1f}s", file=sys.stderr)

def ts(t):
    h, r = divmod(t, 3600); mnt, s = divmod(r, 60)
    return f"{int(h):02d}:{int(mnt):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"

out = a.out or os.path.splitext(a.input)[0]
texts, srt, words = [], [], []
for i, s in enumerate(segs, 1):
    t = s.text.strip(); texts.append(t)
    srt.append(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{t}\n")
    print(f"[{s.start:7.2f} -> {s.end:7.2f}] {t}", file=sys.stderr)
    for w in (s.words or []):
        words.append({"w": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3), "p": round(float(w.probability), 3)})

open(out + ".txt", "w", encoding="utf-8").write("\n".join(texts) + "\n")
open(out + ".srt", "w", encoding="utf-8").write("\n".join(srt))
if not a.no_words:
    json.dump(words, open(out + ".words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
low = [(float(x["start"]), x["w"]) for x in words if x["p"] < 0.5]
if low: print("düşük güvenli kelimeler:", low[:40], file=sys.stderr)
print(f"bitti {time.time() - t0:.1f}s -> {out}.txt / .srt" + ("" if a.no_words else " / .words.json"), file=sys.stderr)

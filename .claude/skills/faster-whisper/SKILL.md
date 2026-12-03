---
name: faster-whisper
description: Transcribe speech in audio or video files with faster-whisper (SYSTRAN, CTranslate2 Whisper) - plain text, SRT subtitles and word-level timestamps, Turkish or English or auto-detected, on CPU (int8) or GPU. Use when the user asks to transcribe a recording, "yazıya dök", "deşifre et", "altyazı çıkar", get word timings for a voiceover, check what a voice file says, or mentions Whisper / faster-whisper.
---

# faster-whisper

Talk to the user in **Turkish**.

## Kurulum (her yeni bulut oturumunda)
```bash
pip install faster-whisper "av<16"
```
- **`av<16` şart:** PyAV 16+ ile faster-whisper 1.2.1 `open() got an unexpected keyword argument 'metadata_errors'` hatası verir.
- Proje kökündeyken `pip install -r requirements.txt` ikisini de kurar.
- Modeller ilk kullanımda Hugging Face'ten iner (`~/.cache/huggingface`). Bulut oturumunda GPU yoktur; CPU + `int8` kullan.

## Hızlı kullanım
```bash
python .claude/skills/faster-whisper/transcribe.py kayit.mp3 --lang tr --model small
```
Çıktı: `kayit.txt`, `kayit.srt`, `kayit.words.json`. Seçenekler: `--out ONEK`, `--prompt "özel isimler"`, `--vad` (uzun sessizlikleri atla), `--no-words`, `--beam N`.
Girdi ffmpeg'in okuduğu her şey olabilir (mp3, wav, flac, webm, mp4...).

## Model seçimi (CPU)
| model | kullanım |
|---|---|
| `tiny`, `base` | hızlı deneme, kaba kontrol |
| `small` | Türkçe için makul varsayılan |
| `medium` / `medium.en` | daha doğru; İngilizce seslendirme zamanlaması için `medium.en` (bkz. `araclar/ses_hazirla.py`) |
| `large-v3`, `turbo` | en doğru, CPU'da yavaş; uzun kayıtlarda kullanıcıya önce sor |

## Python içinden
```python
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = m.transcribe("ses.wav", language="tr", word_timestamps=True, initial_prompt="Bir Tawil, Halaib")
for s in segments:            # generator: döngüde tüketilene kadar işlem yapılmaz
    for w in s.words:
        print(w.start, w.end, w.word, w.probability)
```

## İpuçları
- Özel isimler / terimler yanlış çıkıyorsa `initial_prompt` (betikte `--prompt`) ile listele.
- Olasılığı < 0.5 olan kelimeleri kontrol et; kaydın en sonundaki fazladan kelimeler çoğunlukla Whisper halüsinasyonudur.
- Bilinen bir metne hizalamak gerekiyorsa (seslendirme → `words.json`) `araclar/ses_hazirla.py`'deki difflib hizalamasını kullan; o betik bu projenin video akışı için hazırdır.
- Uzun dosyalarda `--vad` hem hızlandırır hem sessizlikte halüsinasyonu azaltır.

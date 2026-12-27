# Little Map Stories: video engine

Vertical history-on-a-map Shorts and Reels (1080×1920, 30 fps) in the channel's house style, which is described in [`STIL_HARITA_V3.md`](STIL_HARITA_V3.md):
- one continuous flat map;
- big-head characters standing on real places;
- bubbles, stickers, stamps and big numbers;
- funny narration;
- every visual event pinned to a spoken word.

The reference story is `konular/bir_tawil/`. Rendering it from a clean checkout produces exactly the published video, pixel for pixel.

## Setup (once per machine or session)
```bash
bash setup.sh          # pip packages + Natural Earth 10m countries -> data/ (not in git)
```
You also need ffmpeg.

## New video, step by step
1. **Topic folder:**
   ```bash
   cp -r konular/_sablon konular/<konu>
   ```
   - Write `metin.txt`: put the voice text between two lines of 64 dashes, and add the sources below it.
   - Put the sprites in `sprites/`: transparent PNGs cropped to their content, named like `egypt_no`, `icon_camel`.
2. **Draft without voice.** `story.py` falls back to placeholder timing, so the stills and the flow can be built first:
   ```bash
   cd konular/<konu>
   python story.py kare 3 15 40 70     # -> out/kareler.jpg
   ```
3. **Voice.** ElevenLabs, "Adam - Calm, Relaxing and Informative" (`RXCCWbOxP7Hisa63Xsv5`, eleven_v4, two takes; see SKILL.md), then:
   ```bash
   python araclar/ses_hazirla.py konular/<konu> kayit.webm --tempo 1.06 --prompt "proper nouns, years"
   ```
   This writes `voice.flac` and `words.json`, so every `WT("word", n)` re-times itself to the new voice. Check the `MISSING` and `FARK` lines it prints.
4. **Stills, then the full render:**
   ```bash
   python story.py kare               # 20 evenly spaced stills -> out/kareler.jpg (check overlaps)
   python story.py                    # -> out/<konu>.mp4 (voice + music + sfx, -14 LUFS), 4 processes at once
   python story.py 6                  # the same with 6 processes; "python story.py tek" = one process
   ```
   The living look (grade, clouds, vignette, grain, breathing camera, punches, squash/sway, waving flags) is on by
   default (`C.LIVE["on"]`); a story sets its punchline words with `C.LIVE["punches"] = [WT("word"), ...]`.
5. **Covers:** see `konular/bir_tawil/kapak.py` and `lms/kapak.py`.
   ```bash
   python kapak.py                    # cover options + comparison sheet
   python kapak.py ilk-kare           # put the chosen cover on the first 2 frames
   ```
6. **Subtitles:** in `altyazi.json`, write the cues as `{"en", "es", "pt-BR", "fr", "de"}`. Joined together, the `en` texts must equal the voice text exactly.
   ```bash
   python araclar/altyazi.py konular/<konu>   # -> out/altyazi/*.srt
   ```
7. **Upload texts:** `YUKLEME.txt` holds EN plus the ES, PT-BR, FR and DE translations, tags and settings. **No Turkish.** Use `konular/bir_tawil/YUKLEME.txt` as the template.

## Folders
```
lms/core.py      map, camera, sprites, bubbles/stickers/stamps, captions, sound, render
lms/vecmap.py    map ground from Natural Earth polygons (house colours)
lms/kapak.py     cover helpers (spotlight, red ring, arrow, pill, burst)
araclar/         ses_hazirla.py (recording -> voice + word times), altyazi.py (SRT), sprite_kirp.py (crop sprites)
fonts/           Nunito, Caveat (OFL)
konular/_sablon  new-topic skeleton
ornek/           preview: stills sheet, chosen cover, first 20 s
konular/bir_tawil  reference story (script, voice, words, sprites, covers, subtitles, upload texts)
```

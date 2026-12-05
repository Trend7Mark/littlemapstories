---
name: canli-harita
description: Render a Little Map Stories (@littlemapstories) history-on-a-map Short as the "canlı harita" (living map) version in Remotion - the default from Suriname until Dec 2026; new videos now use the Python engine in its living look (repo-root SKILL.md, "Render: canlı Python"), so use this only when the user asks for Remotion. The same story, timing, characters and voice as the house map style (harita-stili), rendered in Remotion with a moving sea, cloud shadows, a vivid colour grade, countries that lift and spread like paint, a breathing camera with zoom punches and motion blur, squash-and-stretch characters, bobbing ships with a foam wake, turning windmills, waving flags and sparkles. Covers, subtitles and upload texts included. Use when the user asks for a new Little Map Stories video, "canlı harita", "canlı versiyon", "Surinam gibi", or a Remotion render of a map story.
---

# Little Map Stories: canlı harita (living map)

> **Not the standard any more (Dec 2026).** New videos are rendered with the Python engine in its living look
> (`SKILL.md` at the repo root, "Render: canlı Python"). Use this Remotion version only when the user asks for it.

The user approved this look with Suriname ("evet güzel olmuş kesinlikle ... genel artık bu haliyle devam edeceğiz").
**Every new video is rendered this way** unless the user asks for the plain Python version (`harita-stili`).
- Talk to the user in **Turkish**. Scripts, on-screen text and upload texts are in **English** (plus ES, PT-BR, FR, DE; never Turkish).
- Reference: `konular/surinam/` (story, voice, covers, subtitles, upload texts) and `canli_harita/remotion/src/surinam/Surinam.tsx`.
- The story itself (topic, script, characters, voice, word timing, facts) follows `SKILL.md` at the repo root (harita-stili).
  This skill replaces only its render, screen, cover and delivery steps.
- Remotion is free for individuals and teams of up to 3 people (remotion.dev/license).

## Hard rules (from the user)
- **Screens first.** Never render a full video before the user has approved in-video screens of the living version
  (stills from `kareler.mjs`, captions visible). When the user asks for a change mid-way, show screens of the change again.
- **Outputs never go to GitHub.** Videos, covers and stills stay in ignored `out/` folders and are sent with SendUserFile.
  Commit and push only code and docs, to `main` and the session branch.
- No real people, generic characters only. No Turkish in upload texts. Captions at y=1420; nothing important below
  y=1480 or right of x=930 between y 950 and 1750. Bubbles never cover faces. The first 15 s are dense.
- **Rejected by the user, don't bring back:** foam lapping on the coasts; a lift that moves or scales a country's colour
  (it slid off the borders); faint, washed-out colours; motion blur made of stepped copies.

## Layout
```
canli_harita/
  SKILL.md                this file
  README.md               commands
  araclar/disa_aktar.py   story.py -> remotion/public/<konu>/ (map plates, shapes, camera keys, words, sprites, faces, audio)
  araclar/yeldegirmeni.py split a windmill sprite into a base and a turning blade layer
  remotion/               the Remotion project
    src/lms/map.ts        the tilted camera of lms/core.py (same keys), breathing + zoom punches, motion-blur cameras, WT()
    src/lms/Ground.tsx    WebGL: map plates, moving sea, colour grade, motion blur (Ground); cloud shadows, vignette, grain (Atmos)
    src/lms/draw.tsx      Frame: fills (spread, lift), faces, sprites (squash, sway, windmill), bubbles, stickers, flags (waving), captions
    src/<konu>/<Konu>.tsx the story: scene() per sentence, overlays() for stickers/big texts/captions
    kareler.mjs           stills
```

## Workflow
1. **Story in Python first** (harita-stili steps 1-5): `konular/<konu>/story.py` sets up the map, the country shapes,
   the camera keys and the word times, and draws the scene. Its audit (`python story.py denetle`, 0 overlaps) and
   quick stills stay useful while writing.
2. **Export.**
   ```bash
   python canli_harita/araclar/disa_aktar.py konular/<konu>
   ```
   - Add the story's plates to `PLATES` (a world plate at 24 px/deg plus detail plates at 110-160 px/deg for close-ups;
     make them big enough that no edge shows in the widest shot).
   - Add every shape the scene fills to `geoms`, and every windmill to `MILLS` (sprite, hub x, hub y, blade radius;
     check the split on a still).
   - The audio is the finished Python mix: `python story.py ses` writes `out/<konu>_ses.wav` (voice + music + sfx,
     -14 LUFS) without rendering the picture; the exporter uses `out/<konu>.mp4` instead when it exists.
   - A story may draw its scene only in the TSX (Kablo does): then `story.py` keeps the map, `GEOMS` (the shapes
     to export), the places, the camera keys and `audio()`, and its `frame()` only fills the countries.
3. **Port the scene** to `src/<konu>/<Konu>.tsx`, copying `Surinam.tsx`.
   - The same word-pinned events: `WT("word", n)`; `f.put`, `f.face`, `f.bubble`, `f.tag`, `f.flag`, `f.sticker`,
     `f.bigtext`, `f.stamp`, `voyage()` for ships.
   - Living parts:
     - `f.fill(shape, col, a, { from, u, lift })`: `from` + `u` spread the colour like paint from a point (use it when
       an owner changes: the new colour washes in from the port or capital that caused it);
     - `lift(t, key)` from the `LIFTS` table: the named country rises on its word (shadow outside it, deeper colour, outline);
     - `LIVE.punches`: the 5-8 punchline words get a short zoom punch;
     - call `f.setMark()` right after the fills (cloud shadows and the vignette go there).
   - Register three compositions in `Root.tsx`: `<Konu>` (plain), `<Konu>Canli` (`alive: true`), `<Konu>Kapak`
     (`alive: true, kapak: true`, no captions/stickers, for cover backgrounds).
4. **Screens.**
   ```bash
   cd canli_harita/remotion
   export REMOTION_CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
   node kareler.mjs <Konu>Canli 2.6 9.3 15.6 23 ...      # out/kare_<t>.png
   ```
   One still per sentence, on a contact sheet. Check: colours sit exactly on the borders, faces clear of captions and
   stickers, ships facing where they sail, windmill blades on the hub. Send the sheet, wait for approval. For motion
   questions (sea, sway) render a short clip with `--frames=a-b` and send it.
5. **Render** (about 19 min for 91 s; run in the background):
   ```bash
   npx remotion render <Konu>Canli out/<konu>_canli.mp4 --gl=swangle --browser-executable=$REMOTION_CHROME
   ```
   Then check flicker with the A-B-A frame script (see Gotchas) and look at the worst seconds.
6. **Cover.** Render clean backgrounds with `<Konu>Kapak`, copy them to `konular/<konu>/out/kapak/canli/bg_<t>.png`,
   write `kapak_canli.py` like Suriname's (text with `lms/kapak.py`: `big` + red `pill`, inside y 240-1680),
   send the options sheet, and put the chosen one on the first frames: `python kapak_canli.py ilk-kare V1`.
   Covers that won: one idea, two short texts, the video's own frame with faces and colour.
7. **Subtitles and upload texts** as in harita-stili (`altyazi.json` -> `python araclar/altyazi.py konular/<konu>`,
   `YUKLEME.txt` in 5 languages). The living version uses the same audio, so the SRT timings are the same.
   Send the video, the cover (1080x1920 and the 3:4 grid), the SRTs and `YUKLEME.txt` with SendUserFile.

## Effect knobs (where to turn them)
| Effect | Where | Value now |
|---|---|---|
| sea waves, crests, glints | `Ground.tsx` FS_GROUND, `sea` | waves ±9 %, crests 0.22, glints 0.35 |
| colour grade | `Ground.tsx` after the sea block | saturation ×1.45, contrast ×1.10, sea bluer, land warmer |
| fills | `draw.tsx` `fill()` when alive | alpha ×1.18 (max .86), saturation ×1.3 |
| cloud shadows | `Ground.tsx` FS_ATMOS | 0.11, about 500 px clouds |
| vignette, grain | FS_ATMOS | 0.20, 0.035 |
| camera breathing, punches | `map.ts` `camera()` | span ±1.2 %, punch −7 % over 0.45 s |
| motion blur | `map.ts` `blurCams()` | 10 samples, streak at most 18 px |
| squash, sway, float | `draw.tsx` `put()` | squash .17, sway ±2.2°, icons ±5 px |
| ships | `voyage()` in the story | bob ±5 px, rock ±3.5°, 10 foam pairs |
| windmill, flags, sparkles | `sprite()`, `flag()`, `sparkles()` | 75°/s, wave 5.5 px |

## Gotchas already solved
- **Render with `--gl=swangle` and concurrency 1** (`remotion.config.ts`). Several tabs mixed overlays of different
  frames into one picture (flicker almost everywhere). `--gl=default` is not a valid value.
- The map ground is WebGL (perspective-correct, mipmapped plates), not CSS 3D: CSS plates shimmered and seamed.
- Plates must cover the widest shot, or the background colour shows at the top/bottom edges.
- A lift must never move or scale the fill; only the shadow outside the shape, the deeper colour and the outline show it.
- Motion blur: a fixed number of samples over a capped streak. A sample count that changes from frame to frame flickers.
- **Stale overlays (Sulun, the user saw them).** A long `remotion render` on software GL shows, in some frames, a
  sticker, tag or sprite of another frame (a tag that should be gone, a ghost copy of a character's hat). Many of these
  come out the SAME in two renders, so comparing two renders (`araclar/onar.py`) misses them; a still of the same frame
  (`renderStill`) is always clean. Before delivering, draw every frame as a still with `onar.mjs` in 4 parallel
  processes (split the frame list in 4) and encode those stills with the render's audio. Never send a video that only
  passed the A-B-A check: look at a few talking-head holds frame by frame at full size.
- **Speed.** The software-GL render uses one core (the GPU process). Render in 4 chunks at once (`--frames=a-b
  --muted`, separate processes) and join them (ffmpeg concat + the audio from `public/<konu>/audio.wav`).
- Flicker check: extract grey frames at 270x480 with ffmpeg and flag pixels where frame i differs from i-1 and i+1 by
  more than 30 while i-1 and i+1 agree within 8; more than 40 such pixels is a flagged frame. On fast flights the
  repeating wave pattern gives false hits (Suriname: 700 flagged, plain Remotion 632, Python 607); look at the frames
  (3-frame strip + mask) before calling it a bug.
- Sprites need their size in `data.json` `sizes` (the exporter does it); a windmill needs `<name>_base` and `_blades`.
- Fonts: Nunito (weight 1000) and Caveat load from `public/fonts` in `Root.tsx`.

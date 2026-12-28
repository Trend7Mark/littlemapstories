---
name: harita-stili
description: Make a vertical (1080x1920) history-on-a-map Short/Reel for the "Little Map Stories" channel (@littlemapstories) in its house style - one continuous flat soft map drawn from real Natural Earth borders (no scene cards), countries coloured by owner, big-head cartoon characters standing on real places, burst/speech bubbles, stickers, red stamps, big numbers and drawn border lines, funny English narration, every visual event pinned to a spoken word - plus covers, multi-language SRT subtitles and upload texts. Python + PIL + ffmpeg engine included. Use when the user asks for a new Little Map Stories video, "harita stiliyle", "Bir Tawil tarzında", or a map/border/history Short in this channel's style.
---

# Little Map Stories: house map style

> **Documentary look (the user's rule since 27 Dec 2026, "artık bu tarz belgesel tarzı gibi videoları oluşturacağız"): every NEW topic, for YouTube and for
> Instagram, is made like `konular/hasidik/`.** Engine `lms/belgesel.py` (plates: `araclar/belgesel/README.md`): real relief, stone-grey land, navy sea, serif
> titles in cream and gold, slow camera, calm serious narration by Adam, scene sounds and no music, no jokes in tragic parts. A topic can give a horizontal
> documentary (`story.py`), vertical Shorts/Reels (`shorts/short.py`, `<name>` English, `<name>_tr` Turkish) and a vertical one-minute summary (`ozet`).
> `_tr` vertical versions are only sent to the user, never published. Burned captions: plain letters with a light shadow, never a dark box behind them (the
> user found it disturbing, 27 Dec). Screens are approved before the render. The canlı look below stays for the videos already made.

> **Documentaries look REAL (the user's rule since 28 Dec 2026, "belgesel tarzı videolarımızda çocuksu tarzı istemiyorum ... karakterlerde ve haritalarda
> gerçeğe yakın olsun"):** no cartoon or big-head characters, no toy-like maps, icons or painted cartoon stages. People and places are true to life
> (realistic proportions, fictional and anonymous, often from behind or in half shadow), maps are real satellite imagery (NASA Blue Marble / GIBS worldwide,
> USGS imagery for the US; both public domain, credit them) with thin lines and serif names. The narration (Adam) stays as it is: the user likes it.
> **Photo look rejected (28 Dec, "berbat, önceki bile daha iyiydi"):** no photorealistic AI stills with camera moves and no dark satellite photo maps. Keep the animated
> illustrated scenes and living map, and make those grown-up: painted illustration, adult proportions, a real place behind every sentence (`konular/amis/story_resim.py`,
> approved by the user on 28 Dec 2026), and the light map painted from the real field pattern.
> The exact image style is approved on sample screens first. The big-head characters stay only in the light, funny map Shorts.

> **Long-video covers (28 Dec 2026):** follow the skill `thumbnail-prompt-studio-ozan-sihay` the user installed: three covers with three different triggers,
> 1-3 words that don't repeat the title, one painted scene in the film's look with empty space for the headline (Figma, 1 credit each), text set by us so
> it can be translated. Example: `konular/amis/kapak_sahne/uc_kapak.py`. No collages of cut-out figures.
> **Render: canlı Python (the standard since Pheasant Island, Dec 2026).** The user chose the Python engine with the
> living look over Remotion ("python ile devam edelim, standart bu olsun"): Remotion on this cloud machine (software
> GL, no GPU) was slow and some frames caught other frames' stickers. `lms/core.py` now draws the living look itself
> (`C.LIVE["on"]`, on by default): the Remotion colour grade, fuller owner colours, cloud shadows anchored to the map,
> vignette, grain, a breathing camera with zoom punches (`C.LIVE["punches"] = [WT(...)]`), squash-and-sway sprites
> and waving flags. The sea does not move (accepted by the user). `python story.py` renders in 4 processes at once
> (about 1 s per frame per core: 67 s of video in about 10 min) and every frame is drawn exactly, so no repair pass.
> Remotion (`canli_harita/`) is kept only for old videos; don't use it for new ones unless the user asks.

The user approved this style with Bir Tawil v3 ("Bu tarzı çok beğendim artık bu tarzda ilerleyelim"). **Every new video uses it.**
- Talk to the user in **Turkish**. Scripts, on-screen text and prompts are in **English**.
- Reference stories:
  - `konular/bir_tawil/`: script, voice, word times, sprites, `story.py`, covers, subtitles, upload texts. Rendering it from a clean checkout reproduces the published video exactly.
  - `konular/istanbul/`: a city close-up with OSM coastline through `setup_map(patches=...)`, because Natural Earth has no Golden Horn.
  - `konular/kore/`: the dense opening, countries with faces, a countdown clock, and a real border line taken from the Natural Earth shared boundary.
- Topic list: `KONULAR.md`, the only one (old lists are in `arsiv/konular_eski/`). Choose new topics from its sections 1-2 together with the user, and move a topic to section 5 after each video. New topic ideas go into this file, never into a new one.
- Read `STIL_HARITA_V3.md` (the style) and `README.md` (the commands) before starting.
- The engine also lives in the user's GitHub repo `Trend7Mark/littlemapstories` (the repo root is this folder). If that repo is in the session, work there. Otherwise copy this skill folder into the working directory.

## Rules
- **Characters are our own.** They may be similar to the user's reference videos, but never the same. No real people.
  - Never name the competitor channels or the reference channels, in the voice, the descriptions or the covers.
- **No scene cards and no cut-away illustrations.** The whole story happens on one map; the camera only pans and zooms.
- **Facts:** check every fact, and keep a source note under the script in `metin.txt`. When sources disagree, give no exact number.
- **Voice (ElevenLabs connector, model `eleven_v4`, two takes, Neon listens and picks the better one):**
  - **Narrator of every new video, English and Turkish: "Adam - Calm, Relaxing and Informative", voice_id `RXCCWbOxP7Hisa63Xsv5`.** Chosen by the user on 27 Dec 2026 ("bundan sonra adam olsun seslendirici"); don't audition others again.
  - Alex Wright (`GzE4TcXfh9rYCU9gVgPp`) was the English voice until then; the videos already finished keep it.
  - Turkish dub of a finished English video: write a spoken Turkish text line by line for `altyazi.json` (`metin_tr.txt`, numbers in words), then fit it to the picture like `konular/hasidik/ses_yeni.py tr`.
  - If the user sends an own recording, use that.
- **No hum under the narration** (user, 28 Dec 2026): no constant room tone, no low-wind whooshes, no engine lows; only short scene sounds with the lows cut, silence between them.
- **Uploads:** texts in EN plus ES, PT-BR, FR and DE, and SRTs in the same 5 languages. **No Turkish translation.**
- **Check before rendering:** always build a stills sheet and look at it before the full render. Report problems with assets or characters to the user; don't hide them.
- **Length:** up to about 1:50. The user uploads Reels from the Instagram app (up to 3 min), so no shortened 90 s versions.

## Workflow
**Overlap audit:** before sending screens, run `python story.py denetle` (4 fps, every drawn element boxed). Fix until it says `0 cakisma`. Story-local drawings must call `C.reg(kind, box, label)` so the audit sees them.

**Safe zones:**
- Captions at y=1420.
- Nothing important below y=1480, or right of x=930 between y 950 and 1750 (platform UI).
- `bubble()` is always drawn above the head top that `put()` returns, so it never covers a face.

**Screens first:** never render a full video before the user has approved the in-video screens (stills of every sentence, captions visible).

The first 15 s must be dense:
- characters from frame 0;
- something new every half sentence;
- countries with cartoon faces: `C.face(fr, x, y, size, expr)` uses the Figma face set in `yuzler/` (happy, shocked, worried, sweat, sad, smug, angry, laugh). Keep faces at about 75-150 px and never under labels or flags.

1. **Topic and script.**
   - Choose the topic together with the user. Pick one surprising map story with a clear mechanism.
   - Structure:
     1. a paradox hook ("Free land... nobody wants it");
     2. setup;
     3. the cause (lines, treaties);
     4. a twist or trap;
     5. a punchline;
     6. a 3-beat summary;
     7. a closing question.
   - Use short sentences and running jokes ("Simple. Neat. Done.", "Hmm.").
   - Characters' lines appear as bubbles, not in the narration. About 260 words gives about 1:50.
   - Give the user a Turkish summary of the story, plus the English voice text.
2. **Characters.** Two ways to get them; both work:
   - Generate them in Figma (`generate_image`, model gpt-image-2.5-sunburst, a pose sheet on a white background), then cut them with a grid split.
   - Give the user the ChatGPT prompt (template below) together with a style reference sheet such as `konular/kore/STIL_REFERANS.jpg`.

   When the zip arrives:
   ```bash
   python araclar/sprite_kirp.py konular/<konu> assets.zip
   ```
   Look at all the sprites on one sheet, and flag any broken one.
3. **Story file.**
   ```bash
   cp -r konular/_sablon konular/<konu>
   ```
   Write `story.py` following the Bir Tawil example:
   - `C.setup_map(...)`, real shapes from `C.V.countries([...])`, and an `owners(t)` that gives the colour per story state;
   - camera keys `C.K(WT("word")..., (lon, lat, span), "ease")`;
   - `put()` characters at capitals or the disputed place: a `(lon, lat)` **tuple** for map anchors, an `[x, y]` **list** for screen anchors;
   - `bubble`, `sticker` (slots 1-3), `bigtext`, `stamp`, `red_x`, `path_line` (drawn as spoken, with a glow on the line being discussed), `flag`, `tag`.
4. **Stills while there is no voice yet.**
   ```bash
   python story.py kare <seconds...>
   ```
   Look at `out/kareler.jpg`. Typical fixes:
   - text over faces;
   - stickers colliding with big numbers;
   - tags clipped at the screen edge;
   - characters outside the frame.
5. **Voice.**
   ```bash
   python araclar/ses_hazirla.py konular/<konu> <recording> --tempo 1.06 --prompt "<proper nouns>"
   ```
   - Read the `MISSING`, `FARK` and `EXTRA` lines.
   - An `EXTRA` at the very end is usually a Whisper hallucination.
   - Watch the words-per-10 s counts for sudden speed-ups (recording faults).
6. **Render.** Run `python story.py kare` (20 stills), check them, then run `python story.py`. Check the duration, and the loudness with `ffmpeg ebur128` (target -14 LUFS). Send the video with a short Turkish note.
7. **Covers.** Since the neutral zone video (Dec 2026) covers follow the Thumbnail Prompt Studio method
   (Ozan Sihay, CC BY 4.0, github.com/ozansihay/thumbnail-prompt-studio), adapted to this channel. Reference:
   `konular/tarafsiz_bolge/kapak_studio.py`.
   - The cover text does NOT have to be the title, and should not repeat it: 1-2 words or one number (the title sets
     the topic, the cover carries the curiosity). The picture does not have to be a frame of the video: compose it
     from the video's own map, colours and characters (big, 450-650 px), never AI images of new characters.
   - Make 3 covers, each testing a different trigger: A curiosity (a question, giant word behind the main character,
     `KP.behind`), B a sourced number (`KP.extrude` + `KP.ribbon`; only a number the video says), C mechanism
     (the object that explains it: scissors, pencil, envelope; two-tone text). The main character calm, side
     characters react.
   - Every cover gets its own background that fits its idea (`KP.bg_dunes`, `bg_paper`, `bg_gradient` + `bg_rays`,
     a wide map, `KP.diamond`-style drawn shapes); never the same map shot on all of them (the user asked why they
     all looked the same).
   - Max three colours plus one neon; text and faces in the upper-middle third; bottom 20 % and the right strip clear.
   - Check them with `python araclar/thumbnail_sheet.py <covers> --shorts --safe --out <dir>` (dark-mode sheet,
     94x168 phone preview, safe zones) and send the options sheet and that overview.
   Older lessons (in-video frame covers) still useful:
   - Plain frames taken from the video, and wide maps with a title, were **rejected**.
   - What won was a **close fixed camera on the subject**:
     - big characters;
     - two short texts;
     - **contrast with red rings and an arrow**: "EVERYONE WANTS THIS" vs "NOBODY WANTS THIS";
     - map colours from the video.
   - Text stays inside y 240-1680 (the 3:4 grid crop) and never covers a face. Redraw labels after the rings.
   - Put the chosen cover on the first frames:
     ```bash
     python kapak.py ilk-kare
     ```
8. **Subtitles and upload texts.**
   - Write `altyazi.json`: cues in EN, ES, PT-BR, FR and DE. Joined, the `en` texts must equal the voice text exactly. Then run `python araclar/altyazi.py konular/<konu>`.
   - Write `YUKLEME.txt` from the Bir Tawil template: title and description in 5 languages, tags, settings, the Reels text, a pinned comment, and the YouTube steps for languages and subtitles.
   - Instagram cannot take an SRT: tell the user to turn on auto captions there.

## ChatGPT character prompt template
```
You are the art department for an animated YouTube Short about <TOPIC>. Generate every image below, then give me ONE zip named assets.zip.
WORKFLOW: batches of 5 in the order listed; after each batch list the finished files and wait for "next". Exact file names (lowercase, underscores, .png).
STYLE (identical for every image): cute big-head cartoon characters (head about as big as the body), small bodies, thick dark brown outlines,
soft cel shading, warm muted colors, friendly expressive faces. Historically accurate clothing for <ERA>. NO text, letters, numbers, logos or
watermarks anywhere. All peoples shown respectfully, never as caricatures. Generic people of the era, NOT portraits of real people.
CHARACTERS: ONE character per image, FULL BODY head to feet, TRANSPARENT background, 1024x1024, centered, not touching the edges, no ground
shadow. Every pose of a character: same size, framing, outfit and colors.
<name>_no (arms crossed, eyes closed, refusing) / <name>_angry (fists up) / <name>_map (holding an open map) / <name>_point / <action pose>
ICONS: one object, TRANSPARENT background, 1024x1024, centered: icon_<landmark>, icon_map_pin, icon_flagpole (flag on a pole in a sand pile), icon_camel ...
```
Recurring cast per story:
- one official per country, with poses `no`, `map` and `angry`;
- a period figure (for example a surveyor) with poses `map`, `draw` and `point`;
- locals (for example a nomad);
- a comic outsider (for example an adventurer with `flag` and `crown` poses);
- landmark icons for the capitals.

## Gotchas already solved (don't reintroduce them)
- **Map:**
  - Use real Natural Earth polygons only, never hand-drawn coasts. The user noticed fake sea and blue wedges twice.
  - `RAWFILL` (on by default) closes the tripoint gaps that chaikin rounding leaves.
  - Interior holes in a country polygon (Egypt) draw stray dashes: pass that country in `setup_map(fill_holes=...)`.
- **Overlays:**
  - Clip big fills to the view (`fill()` already does), or polygons behind the camera smear across the frame.
  - A polygon built as country ∩ box can grab the wrong area. Build disputed areas from an explicit inland line intersected with the land.
- **Timing:**
  - Pin every event to `WT("word", n)`, never to hand-typed seconds.
  - Duplicate words need the right `n`. Count them in `metin.txt`.
  - After a new voice, re-run `ses_hazirla.py`; nothing else changes.
- **Layout:** stickers use slots 1-3 under the top edge. Keep big numbers at y≈340-360, stamps at y 760 or 1420, and captions at y 1800.
- **Rendering:** a full render of 1:50 takes about 15-20 min on CPU. Run it in the background and check the stills first.

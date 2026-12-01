# Little Map Stories: house style (since Bir Tawil v3)

The user approved this style ("Bu tarzı çok beğendim artık bu tarzda ilerleyelim"). **Every new video is made in this style.** The reference implementation is `konular/bir_tawil/story.py`; the finished example is Bir Tawil v3 (1:52, English).

## Channel rules (unchanged)
- English history-on-a-map Shorts and Reels, account `@littlemapstories`. Talk to the user in Turkish.
- Characters are always our own. They may resemble the reference videos but are never copies. No real people, and competitor channels are never named.
- Every fact is checked; when sources disagree, give no exact number.
- Voice: the user records it in ElevenReader (Alex Wright, Expressiveness about 70 %) with the SekmeKayit extension. No ElevenLabs credits are spent.
- Upload texts: English plus ES, PT-BR, FR and DE translations. **No Turkish.**
- Check stills before every render, and always report problems with assets or characters.

## Workflow rule (user, 30.11.2026): screens first, video after approval
- Before any full render, send the user the **in-video screens**: one still per sentence or half sentence, with the caption visible. Use `python story.py kare <seconds...>`.
- Render the video only after the user approves the screens.
- **The first 15 seconds must be dense, like the reference videos:**
  - a new character or event on every half sentence;
  - characters on screen from frame 0;
  - the map itself reacts: countries get cartoon faces via `C.face(fr, x, y, size, expr)`. The faces are the Figma set in `yuzler/` (happy, shocked, worried, sweat, sad, smug, angry, laugh).
  - A bare map with only stickers is not enough.

## Visual style
1. **One continuous map, no scene cards.** The whole story happens on a single map; the camera moves only with pans and zooms (`M.KEYS = (t, lon, lat, span, mode)`).
2. **Flat, soft map.**
   - Tilt 10°, no top mask or haze.
   - Land is cream `(226,212,178)` and the sea is muted teal; graticule and borders are off (`GRAT=0, BORDER=0`).
   - The map is drawn from real Natural Earth 10m polygons. `RAWFILL` closes the tripoint gaps, so no false sea or blue wedges appear.
3. **Countries are coloured by owner.** Each country gets a single flat colour (alpha about 0.55); ownership changes are shown as colour changes (`owners(t)`), and a disputed area gets stripes. Fills are clipped with `view_box(cam)`.
4. **Big-head characters** stand at real places (capitals, the disputed area). They pop in and out with `put()`. Officials stand next to their country's flag and a landmark icon (pyramids, palace).
5. **The jokes are carried by:**
   - burst bubbles ("NO!", "HEY!", "THAT'S YOURS!") and speech bubbles ("LINE ONE COUNTS!");
   - stickers (`FREE LAND`, `0 TAKERS`, `SIMPLE. NEAT. DONE.`);
   - big numbers (`1899`, `×10`, a counter such as `2,060 km²`);
   - red stamps (`NO OWNER`, `NOT RECOGNISED`) and a red X.
6. **Lines draw as they are spoken** (`path_line`, solid or dashed). The line being discussed glows.
7. **Ending:** a summary sticker stack (`2 LINES / 2 TRIANGLES / 0 OWNERS`) plus a closing question bubble ("ANY TAKERS?").
8. **Captions** sit at the bottom (y=1800), one phrase at a time, with the key word in yellow.
9. Every visual event is pinned to a word: `WT("word", n)`. When the voice changes, re-run faster-whisper plus the difflib alignment and everything shifts with it.

## Narration
- Funny, with a conversational tone. A paradox hook in the first sentence ("Free land… nobody wants it").
- Short sentences and punchlines ("Simple. Neat. Done.", "Hmm.").
- Characters' lines appear in bubbles; the narrator does not speak them.
- Length: up to about 1:50. The user uploads Reels from the Instagram app, which accepts up to 3 min. Do not make shortened 90 s versions; Meta Business Suite's 90 s limit is not used.

## Sound
- Voice, music and SFX: boing for character reactions, thud for stickers and stamps, pop for counters, scratch for drawn lines, ding for punchlines, whoosh for camera moves.
- Music is ducked under the voice with sidechaincompress; the mix is loudnorm'd to -14 LUFS.

## Covers
- **In-video cover:** choose a strong frame from inside the video (the hook with NO bubbles, THAT'S YOURS, the crown, the summary stickers).
- **Out-of-video cover:** a frame of the same map scene plus a big title (white with thick ink, or a coloured pill). The title must stay inside the 3:4 grid area (y 240–1680) and must not cover any character.
- Example: `konular/bir_tawil/kapak.py` (C3 was chosen: contrast + red rings + arrow).

- **Cover lesson (Kore, 30.11.2026):** K2 (arrows, rings, labels and 2 characters) was "çok karmaşık".
  - The user chose **S2**: one map, one face on the country, one line, two short texts, no place labels.
  - Keep covers this simple: one idea, at most two texts, one character or one face. See `konular/kore/kapak_sade.py`.

- **Owner colours are strong:** fill alpha about 0.7 (not 0.45-0.55). Use saturated reds and blues, e.g. (190,55,45) and (55,95,175); the user asked for darker colours. `fill()` simplifies the geometry at a fixed tolerance before clipping, so big countries no longer flicker.

- **Safe zones (user, 30.11.2026):** the Instagram and YouTube UI covers the bottom and the right edge.
  - Captions sit at y=1420 (`C.CAP_Y`), with a maximum width of 820 px.
  - Nothing important goes below y=1480 (`C.SAFE_BOTTOM`), or right of x=930 between y 950 and 1750 (the like / comment column).
  - Characters standing at the bottom have their feet at about y 1350.
- **Bubbles never cover faces:** `bubble(x, y)` takes the speaker's head top (what `put()` returns) and draws the whole bubble above it.

- **Overlap audit before showing screens:** run `python story.py denetle`. It renders 4 frames per second, records the box of every sprite, face, bubble, tag, flag, sticker, stamp, big text and caption, and lists every pair that overlaps, with the time. Fix until it reports `0 cakisma`; only then send screens for approval. Sampling one still per sentence missed overlaps in transitions (Ekvator Ginesi v1).

## Engine
- How to use it: see `README.md`.
- Code: `lms/` (engine), `araclar/` (voice and subtitles), `konular/<konu>/` (one folder per video).
- The reference implementation is `konular/bir_tawil/story.py`.
- Big-head sprites live in `konular/<konu>/sprites/`, as transparent PNGs cropped to their alpha bounding box.
  - The characters' style is similar to the reference videos but not the same: a big head, a small body, thick brown outlines, soft shading.
  - Ask the user for them by ChatGPT prompt or zip, then crop them.

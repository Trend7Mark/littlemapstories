# Little Map Stories — Remotion version

The same videos as the Python engine (`lms/`), rebuilt in Remotion/React. The map ground still comes from the
Python engine as flat plates; the camera, country colours, faces, characters, bubbles, stickers and captions are React.

```bash
python araclar/remotion_disa.py konular/surinam     # plates, shapes, camera keys, words, sprites, audio -> public/surinam/
cd remotion && npm i
node kareler.mjs Surinam 3 11.5 36.6                 # stills -> out/kare_*.png
npx remotion render Surinam out/surinam_remotion.mp4 --crf=18 \
  --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion studio                                   # live preview
```

- `src/lms/map.ts`: the tilted camera of `lms/core.py` (same keys), plate placement with CSS `matrix3d`, word times.
- `src/lms/draw.tsx`: faces, sprites, bubbles, tags, stickers, big numbers, stamps, flags, captions.
- `src/surinam/Surinam.tsx`: the story, scene by scene, same word-pinned timing as `konular/surinam/story.py`.
- Audio is the finished mix of the Python version (voice + music + sfx).

Remotion is free for individuals and teams of up to 3 (remotion.dev/license).

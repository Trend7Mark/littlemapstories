# Canlı harita (living map) — Little Map Stories

The default look of the channel since Suriname: the house map style (`lms/`, `SKILL.md`) rendered in Remotion with a
living map. The workflow and the rules are in `SKILL.md` in this folder.

```bash
python canli_harita/araclar/disa_aktar.py konular/surinam   # plates, shapes, keys, words, sprites, audio -> remotion/public/surinam/
cd canli_harita/remotion && npm i
export REMOTION_CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
node kareler.mjs SurinamCanli 2.6 9.3 15.6            # stills -> out/kare_*.png
npx remotion render SurinamCanli out/surinam_canli.mp4 --gl=swangle --browser-executable=$REMOTION_CHROME
node kareler.mjs SurinamKapak 11.5 38 52 80           # clean frames for covers
cd ../../konular/surinam && python kapak_canli.py && python kapak_canli.py ilk-kare V1
npx remotion studio                                    # live preview (in canli_harita/remotion)
```

Compositions: `Surinam` (plain, same as the Python video), `SurinamCanli` (living map), `SurinamKapak` (living map
without captions and stickers). Generated files (`public/<konu>/`, `public/fonts/`, `out/`) are not in git.

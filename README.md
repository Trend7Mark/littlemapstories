# Little Map Stories

Vertical one-minute map documentaries for YouTube Shorts and Instagram Reels. The style and the workflow are in [`SKILL.md`](SKILL.md), the topics in
[`KONULAR.md`](KONULAR.md).

```bash
bash setup.sh                                          # Python packages and border data
export PLAKA=<folder with the map plates>              # how to make them: araclar/belgesel/README.md
python konular/kuba/short.py sure                      # length and scene times
python konular/kuba/short.py kare 3 15 40              # stills
python konular/kuba/short.py video konular/kuba/out/kuba.mp4
python araclar/altyazi.py konular/kuba                 # subtitles in six languages
python araclar/instagram.py yukle konular/kuba <mp4>   # upload a Reel; "yayinla <id>" makes it public
```

| Folder | What it is |
|---|---|
| `konular/kuba`, `konular/iran_savasi`, `konular/iran_ozet` | the current style |
| `konular/hasidik*`, `konular/amis*` | earlier documentaries |
| `konular/vennbahn`, `konular/hindi`, `konular/sahte_casus` | old style, kept only until their Reels are out (2 January 2027), with `lms/core.py`, `lms/kapak.py`, `lms/vecmap.py`, `yuzler/` |
| `konular/alaska`, `konular/bos_okyanus` | scripts that were never produced |
| `lms/`, `araclar/`, `fonts/` | engine, tools, fonts |

The older videos and engines were removed on 29 December 2026. They are still in the git history: `git checkout 8026e11 -- konular/<name>`.

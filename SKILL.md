---
name: belgesel-ozet
description: Make a vertical (1080x1920) one-minute map documentary (Reel and YouTube Short) for the "Little Map Stories" channel (@littlemapstories) - rich relief map, serif titles in cream and gold, cartoon figures standing on the map, calm serious English narration by Adam, scene sounds without music, battle-map style cover, subtitles and upload texts in six languages. Use for every new Little Map Stories video.
---

# Little Map Stories: the house style

The user's rule of 29 Dec 2026: "bundan sonra ... aksini söylemedikçe hep özet reels short videoları yapacağız. kapak tarzımız artık bu, video tarzımız
artık bu, anlatım şeklimiz bu." Every new video is a **vertical documentary summary like the Iran one**. A long horizontal documentary, a dub or any
other format is made only when the user asks for it. The older styles (flat funny map, Remotion, three.js) are not used and were removed from the repo.

**Copy from these:**
- `konular/kuba/`: a topic that is only a vertical summary. The normal case; start here.
- `konular/iran_savasi/`: the reference look. `shorts/short.py` (vertical), `story.py` (map, figures, strikes, ships, labels; also the long film),
  `kapak_savas.py` (`cover("dikey")`, the cover), `ses.py` (sound mix), `ses_birles.py` (joins the takes), `ozet_dub.py` (Turkish voice, on request).
- Engine: `lms/belgesel.py`. Map plates are not in git: `araclar/belgesel/README.md`; every command needs `PLAKA=<folder>`.

## The look
- **Map:** real relief in rich colours (`B.RICH[0] = True`), turquoise to navy sea, land never sea-blue, thin borders, slow camera on the map. No scene cards.
- **Figures:** big-head cartoon figures with adult seriousness, drawn as separate cut-outs that stand on real places. Real public figures may be drawn as
  cartoons, never photorealistic. Drawings come from the user's ChatGPT: write `CHATGPT_ISTEM.txt` like `konular/iran_savasi/`.
- **Text:** title in Playfair, cream; second line in gold; small capitals in Oswald. Turkish letters need the `-TR` fonts.
- **Captions:** burned in, three or four words, the spoken word in gold, a light shadow, never a dark box.
- **Cover** (also the first three frames): the map as the scene, the thing at stake glowing on it, two or three large busts face to face below, and a short
  question of two to four words in gold serif at the top. The question does not repeat the title.
- **Rejected by the user, don't bring back:** coast foam, fills that lift or move, stepped motion blur, scene cards, music, dark photo maps, photorealistic people.

## The narration
- 60 to 75 seconds, short calm sentences. Hook: one striking picture and claim in the first sentence. Then what happened, why, the turn, where it stands now.
- Serious and neutral. No jokes in war, exile or death. Every claim about a side carries its speaker ("They said ..."). Never "weird" or "strange" people.
- Check every fact and keep sources in `KAYNAKLAR.md`. When sources disagree, give no exact number or date. News topics say "as of <date>" and are rechecked
  right before publishing.
- **Voice:** ElevenLabs `eleven_v4`, "Adam - Calm, Relaxing and Informative" (`RXCCWbOxP7Hisa63Xsv5`), two takes; Neon listens and picks.
- **Sound:** scene sounds only (war scenes get war sounds in the background), about -14 LUFS. No hum, no constant room tone, no low wind, no engine lows.
- Every event on screen is pinned to a spoken word (`at("...")`), never to a typed second.

## Workflow
1. Topic from `KONULAR.md`, script in English, shown to the user for approval.
2. Voice (two takes, Neon), drawing request for ChatGPT.
3. Stills with captions for every sentence. **The user approves the screens before any render.**
4. Render in parts, then Neon watches and listens to the whole video, then Astra. Fix, render only the changed parts again.
5. Cover options for the user to choose from.
6. Subtitles (`altyazi.json`, `araclar/altyazi.py`) and `YUKLEME.txt` in EN, ES, PT-BR, FR, DE and TR.
7. One zip per video through the chat (at most 400 MB). **Videos, covers and stills never go to GitHub.**
8. Claude posts the Reel (`araclar/instagram.py`) after approval; the user uploads the YouTube Short, normally for the same day.

A Turkish or Persian version is made only on request and is private unless the user says otherwise. Talk to the user in Turkish.

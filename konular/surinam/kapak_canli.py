"""Suriname covers for the living-map (Remotion) version: the U covers again, on clean frames of the new video.
1) node canli_harita/remotion/kareler.mjs SurinamKapak 11.5 38 52 80   (frames without captions/stickers)
   and copy out/kare_<t>.png to konular/surinam/out/kapak/canli/bg_<t>.png
2) python kapak_canli.py                -> out/kapak/canli/V*_1080x1920.png, V*_grid_3x4.png, kapak_secenekleri.jpg
   python kapak_canli.py ilk-kare V1    -> cover on the first frames of canli_harita/remotion/out/surinam_canli.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak", "canli")
bg = lambda t: Image.open(os.path.join(OUT, f"bg_{t:.2f}.png")).convert("RGBA")
made = []
fr = bg(11.5); KP.big(fr, "EVERYONE: HOLA", W, 300, 112); KP.pill(fr, "SURINAME: HALLO?!", W, 460, C.RED, 84, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V1_neighbours")))
fr = bg(38.0); KP.big(fr, "THEY TRADED", W, 300, 124); KP.pill(fr, "NEW YORK FOR THIS?!", W, 460, C.RED, 80, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V2_traded_ny")))
fr = bg(52.0); KP.big(fr, "NEW YORK...", W, 300, 124); KP.pill(fr, "OR SUGAR?!", W, 460, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V3_ny_or_sugar")))
fr = bg(80.0); KP.big(fr, "BAD TRADE?", W, 300, 140); KP.pill(fr, "NOT SO FAST...", W, 470, C.RED, 90, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V4_bad_trade")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))
args = sys.argv[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    rm = os.path.join(ROOT, "canli_harita", "remotion", "out")
    print(C.cover_first_frame(os.path.join(rm, "surinam_canli.mp4"), pick, os.path.join(rm, "surinam_canli_kapakli.mp4")))

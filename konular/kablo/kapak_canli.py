"""Cable covers for the living-map (Remotion) version, matching the title "New York Burned City Hall to Celebrate a Cable".
1) cd canli_harita/remotion && node kareler.mjs KabloKapak 6 59.2 65.2   (frames without captions/stickers)
   and copy out/kare_<t>.png to konular/kablo/out/kapak/canli/bg_<t>.png
2) python kapak_canli.py                -> out/kapak/canli/V*_1080x1920.png, V*_grid_3x4.png, kapak_secenekleri.jpg
   python kapak_canli.py ilk-kare V1    -> cover on the first frames of canli_harita/remotion/out/kablo_canli_temiz.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak", "canli")
bg = lambda t: Image.open(os.path.join(OUT, f"bg_{t:.2f}.png")).convert("RGBA")
made = []
fr = bg(59.2); KP.big(fr, "NEW YORK BURNED", W, 290, 90); KP.big(fr, "CITY HALL", W, 410, 120); KP.pill(fr, "FOR A CABLE?!", W, 570, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V0_title")))
fr = bg(59.2); KP.big(fr, "CITY HALL ON FIRE", W, 300, 84); KP.pill(fr, "FOR A CABLE?!", W, 460, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V1_city_hall_fire")))
fr = bg(59.2); KP.big(fr, "THEY PARTIED SO HARD", W, 300, 76); KP.pill(fr, "CITY HALL BURNED!", W, 460, C.RED, 88, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V2_partied_burned")))
fr = bg(65.2); KP.big(fr, "THEY PARTIED...", W, 300, 110); KP.pill(fr, "...THE CABLE DIED", W, 460, C.RED, 86, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "V3_cable_died")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))
args = sys.argv[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    rm = os.path.join(ROOT, "canli_harita", "remotion", "out")
    print(C.cover_first_frame(os.path.join(rm, "kablo_canli_temiz.mp4"), pick, os.path.join(rm, "kablo_canli_kapakli.mp4")))

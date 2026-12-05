"""Pheasant Island covers (living map). The text is the title: "The Island That Changes Country Every 6 Months".
1) node canli_harita/remotion/kareler.mjs SulunKapak 5.53 16.71 52.13 64.41   (frames without captions/stickers)
   and copy out/kare_<t>.png to konular/sulun_adasi/out/kapak/canli/bg_<t>.png
2) python kapak_canli.py                -> out/kapak/canli/V*_1080x1920.png, V*_grid_3x4.png, kapak_secenekleri.jpg
   python kapak_canli.py ilk-kare V1    -> cover on the first frames of canli_harita/remotion/out/sulun_canli_temiz.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak", "canli")
bg = lambda t: Image.open(os.path.join(OUT, f"bg_{t:.2f}.png")).convert("RGBA")
made = []
def cover(t, name, y=300):
    fr = bg(t)
    KP.big(fr, "THE ISLAND THAT", W, y, 88); KP.big(fr, "CHANGES COUNTRY", W, y + 108, 88)
    KP.pill(fr, "EVERY 6 MONTHS!", W, y + 250, C.RED, 88, rot=-3)
    made.append(KP.save(fr, os.path.join(OUT, name)))
cover(5.53, "V1_island_flag")
cover(16.71, "V2_spain_france")
cover(52.13, "V3_both_flags")
cover(64.41, "V4_gardeners")
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))
args = sys.argv[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    rm = os.path.join(ROOT, "canli_harita", "remotion", "out")
    print(C.cover_first_frame(os.path.join(rm, "sulun_canli_temiz.mp4"), pick, os.path.join(rm, "sulun_canli_kapakli.mp4")))

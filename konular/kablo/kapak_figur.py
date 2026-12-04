"""Cable covers with big figures on a clean New York map, matching the title "New York Burned City Hall to Celebrate a Cable".
cd canli_harita/remotion && node kareler.mjs KabloKapak --props='{"kamera":[-74.0,40.9,7.0]}' 0.05
   -> copy out/kare_0.05.png to konular/kablo/out/kapak/canli/kb_ny.png
python kapak_figur.py               -> out/kapak/canli/K*_1080x1920.png, K*_grid_3x4.png, kapak_figur_secenekleri.jpg
python kapak_figur.py ilk-kare K1   -> cover on the first frames of canli_harita/remotion/out/kablo_canli_temiz.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw
import lms.core as C, lms.kapak as KP
C.SP = os.path.join(HERE, "sprites")
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak", "canli")
bg = lambda: Image.open(os.path.join(OUT, "kb_ny.png")).convert("RGBA")
def fit(text, size, maxw=960):
    while ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=C.nunito(size)) > maxw: size -= 4
    return size
def two(fr, top, pill, col=C.RED):
    KP.big(fr, top, W, 300, fit(top, 120)); KP.pill(fr, pill, W, 460, col, fit(pill, 96, 880), rot=-3)
def scene(fr, hall_h=720, people=True):
    KP.spr(fr, "icon_fireworks", 200, 860, 300, shadow=False); KP.spr(fr, "icon_fireworks", 880, 800, 320, shadow=False)
    KP.spr(fr, "icon_city_hall_fire", 540, 1330 if hall_h < 800 else 1440, hall_h)
    if people:
        KP.spr(fr, "newsboy", 215, 1660, 560); KP.spr(fr, "fireman_hose", 830, 1660, 560, flip=True)
made = []
# K0: the title word for word
fr = bg()
KP.spr(fr, "icon_fireworks", 200, 980, 280, shadow=False); KP.spr(fr, "icon_fireworks", 880, 940, 300, shadow=False)
KP.spr(fr, "icon_city_hall_fire", 540, 1420, 700)
KP.spr(fr, "newsboy", 215, 1720, 540); KP.spr(fr, "fireman_hose", 830, 1720, 540, flip=True)
KP.big(fr, "NEW YORK BURNED", W, 290, fit("NEW YORK BURNED", 120)); KP.big(fr, "CITY HALL", W, 420, 130)
KP.pill(fr, "TO CELEBRATE A CABLE", W, 590, C.RED, fit("TO CELEBRATE A CABLE", 90, 880), rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "K0_title_exact")))
fr = bg(); scene(fr); two(fr, "THEY BURNED CITY HALL", "FOR A CABLE?!")
made.append(KP.save(fr, os.path.join(OUT, "K1_burned_for_cable")))
fr = bg(); scene(fr); two(fr, "NEW YORK BURNED CITY HALL", "TO CELEBRATE A CABLE?!")
made.append(KP.save(fr, os.path.join(OUT, "K2_title")))
fr = bg(); scene(fr, 840, people=False); KP.spr(fr, "newsboy", 260, 1680, 520); KP.burst(fr, 790, 1600, "CABLE PARTY!", 58, rot=-6)
two(fr, "CITY HALL ON FIRE", "FOR A CABLE?!")
made.append(KP.save(fr, os.path.join(OUT, "K3_hall_big")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_figur_secenekleri.jpg")))
args = sys.argv[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    rm = os.path.join(ROOT, "canli_harita", "remotion", "out")
    print(C.cover_first_frame(os.path.join(rm, "kablo_canli_temiz.mp4"), pick, os.path.join(rm, "kablo_canli_kapakli.mp4")))

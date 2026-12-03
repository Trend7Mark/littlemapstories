"""Suriname covers with people (living map): clean frames of SurinamKapak (characters drawn 1.55x bigger).
node canli_harita/remotion/kareler.mjs SurinamKapak 7 17 39 50 60 75 -> copy out/kare_<t>.png to out/kapak/canli/fig_<t>.png
python kapak_figur.py               -> out/kapak/canli/W*_1080x1920.png, W*_grid_3x4.png, kapak_figur_secenekleri.jpg
python kapak_figur.py ilk-kare W1   -> cover on the first frames of the living video"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw
import lms.core as C, lms.kapak as KP
C.SP = os.path.join(HERE, "sprites")
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak", "canli")
bg = lambda t: Image.open(os.path.join(OUT, f"fig_{t:.2f}.png")).convert("RGBA")
def fit(text, size, maxw=960):
    while ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=C.nunito(size)) > maxw: size -= 4
    return size
def two(fr, top, pill, col=C.RED):
    KP.big(fr, top, W, 300, fit(top, 120)); KP.pill(fr, pill, W, 460, col, fit(pill, 86, 860), rot=-3)
made = []
for name, t, top, pill in [
    ("W1_hallo", 7.0, "SOUTH AMERICA...", "...BUT DUTCH?!"),
    ("W2_rivals", 17.0, "ENGLAND VS DUTCH", "WHO GETS NEW YORK?"),
    ("W3_traded", 39.0, "THEY TRADED", "NEW YORK FOR THIS?!"),
    ("W4_keep", 50.0, "YOU KEEP NEW YORK", "WE KEEP SUGAR!"),
    ("W5_gave_back", 60.0, "THEY TOOK IT BACK...", "...THEN GAVE IT AWAY?!"),
    ("W6_still_dutch", 75.0, "INDEPENDENT...", "STILL SPEAKS DUTCH!"),
]:
    fr = bg(t); two(fr, top, pill); made.append(KP.save(fr, os.path.join(OUT, name)))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_figur_secenekleri.jpg")))

# X1: the two rivals on the Suriname map, matching the title "Why Does Suriname Speak Dutch?"
# background: node kareler.mjs SurinamKapak --props='{"kamera":[-56.0,2.2,11]}' 3 -> out/kapak/canli/sr_bg.png
fr = Image.open(os.path.join(OUT, "sr_bg.png")).convert("RGBA")
KP.spr(fr, "en_officer_point", 235, 1500, 620)
KP.spr(fr, "nl_sailor_point", 800, 1500, 620)
two(fr, "WHY DOES SURINAME", "SPEAK DUTCH?!")
made.append(KP.save(fr, os.path.join(OUT, "X1_rivals_suriname")))
args = sys.argv[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    rm = os.path.join(ROOT, "canli_harita", "remotion", "out")
    print(C.cover_first_frame(os.path.join(rm, "surinam_canli.mp4"), pick, os.path.join(rm, "surinam_canli_kapakli.mp4")))

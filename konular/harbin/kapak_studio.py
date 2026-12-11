"""R3 covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): each cover tests a different trigger, built
with the video's own characters and map, each on its own background. The text does not repeat the title
("The Russian City in China").
  A curiosity   "WHERE IS THIS?"   sunburst, the onion-dome cathedral, the girl taking a photo
  B number      "1898"             night-blue gradient, the steam train, the engineer with his blueprint
  C mechanism   "THE SHORTCUT"     the map: the long way round in gold, the straight red line through Harbin
  D twist       "NOT RUSSIA!"      the map: China coloured, Harbin ringed, the cathedral on it
  E no text                        the cathedral over a cobblestone street with lamps, the girl amazed
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
from PIL import Image, ImageDraw
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))
def mapview(lon, lat, span):
    C.hold(lon, lat, span); return C.base(0.0), C.NOW["cam"]

mapview(124.0, 44.0, 26.0)   # atmos() needs a camera
# A: curiosity, a Russian-looking church: where is this?
fr = KP.bg_gradient((250, 214, 120), (232, 150, 80)); KP.bg_rays(fr, W, 1000, (255, 250, 230), a=60)
KP.big(fr, "WHERE", W, 300, 190, col=C.YEL); KP.big(fr, "IS THIS?", W, 490, 170)
KP.spr(fr, "icon_cathedral", W + 60, 1250, 640, shadow=False)
KP.spr(fr, "kid_photo", 230, 1600, 480)
out(fr, "A_where_is_this")

# B: the number, a train in the dark
fr = KP.bg_gradient((40, 50, 110), (16, 22, 60), glow=(90, 110, 200), glow_xy=(W, 900), glow_r=700)
KP.extrude(fr, "1898", W, 480, 290, face=(255, 226, 120), edge=(200, 120, 40))
KP.spr(fr, "icon_train", W, 1120, 330, shadow=False)
KP.spr(fr, "eng_blueprint", 760, 1600, 520); KP.spr(fr, "trav_walk", 250, 1600, 470)
out(fr, "B_1898")

# C: mechanism, the long way and the shortcut
fr, cam = mapview(123.0, 46.0, 30.0)
C.fill(fr, cam, ST.RUSSIA, ST.RUS, 0.45); C.fill(fr, cam, ST.CHINA, ST.CHN, 0.45)
C.path_line(fr, cam, C.smooth(ST.AMUR, 2), ST.GOLD, w=16, glow=0.8)
ST.rail(fr, cam, ST.CER, ST.RED, 1.0, w=22)
x, y = C.scr(cam, *ST.HRB); C.dot(fr, x, y, 18); KP.pill(fr, "HARBIN", x - 40, y + 90, ST.RED, 54)
KP.big(fr, "THE", W, 300, 150, col=C.YEL); KP.big(fr, "SHORTCUT", W, 460, 140)
KP.spr(fr, "eng_point", 230, 1600, 500)
out(fr, "C_the_shortcut")

# D: the twist, it is in China
fr, cam = mapview(124.0, 44.0, 26.0)
C.fill(fr, cam, ST.CHINA, ST.CHN, 0.7)
x, y = C.scr(cam, *ST.HRB); KP.ring(fr, x, y, 190, 130); KP.spr(fr, "icon_cathedral", x, y + 60, 400, shadow=False)
KP.big(fr, "NOT", W, 300, 190, col=C.YEL); KP.big(fr, "RUSSIA!", W, 500, 200)
KP.spr(fr, "kid_shrug", 260, 1600, 470); KP.spr(fr, "eng_shock", 800, 1600, 520)
out(fr, "D_not_russia")

# E: no text, the street and the domes
fr = KP.bg_gradient((150, 200, 240), (90, 150, 215)); KP.bg_rays(fr, W, 900, (255, 255, 255), a=40)
d = ImageDraw.Draw(fr); d.rectangle((0, 1300, 1080, 1920), fill=(196, 182, 160), outline=C.INK, width=8)
for r, yy in enumerate(range(1320, 1920, 40)):
    for xx in range(-20 + (r % 2) * 30, 1080, 62): d.rounded_rectangle((xx, yy, xx + 52, yy + 30), 9, fill=(150, 138, 122))
KP.spr(fr, "icon_cathedral", W + 40, 1320, 780, shadow=False)
for xx in (110, 970): KP.spr(fr, "icon_lamp", xx, 1340, 360, shadow=False)
KP.spr(fr, "kid_wow", 260, 1640, 520)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

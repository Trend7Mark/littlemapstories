"""N5 covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): each cover tests a different trigger, built
with the video's own characters and map, each on its own background. The text does not repeat the title
("The Canal That Goes the Wrong Way").
  A curiosity   "WHICH WAY?"       the map: a crossed-out west arrow, a green southeast arrow, the captain shocked
  B number      "40 KM EAST"       deep sea gradient, the ship, the girl with the compass
  C mechanism   "STAIRS OF WATER"  sunburst, the locks and the ship climbing a water staircase
  D twist       "NOT WEST!"        Panama on its side, the red S, the captain with his map
  E no text                        the canal close-up, the ship at the Pacific end, the captain at the wheel
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))
def mapview(lon, lat, span):
    C.hold(lon, lat, span); return C.base(0.0), C.NOW["cam"]

# A: curiosity, on the map: not west, southeast
fr, cam = mapview(-79.0, 1.0, 40.0)
px, py = C.scr(cam, -79.7, 9.1); C.dot(fr, px, py, 18)
KP.arrow(fr, px - 30, py, px - 360, py, col=C.YEL); C.red_x(fr, px - 200, py, 1.0, 70)
ST.arrow(fr, (px + 30, py + 10), (px + 290, py + 200), (110, 200, 90), 1.0, w=30, head=70)
KP.pill(fr, "PACIFIC", 230, py + 170, (60, 120, 200), 54)
KP.pill(fr, "ATLANTIC", 820, py - 170, (60, 120, 200), 54)
KP.big(fr, "WHICH", W, 300, 170, col=C.YEL); KP.big(fr, "WAY?", W, 480, 190)
KP.spr(fr, "capt_shock", 780, 1580, 560); KP.spr(fr, "girl_compass", 270, 1590, 470)
out(fr, "A_which_way")

# B: the number, on a deep sea
fr = KP.bg_gradient((20, 70, 140), (10, 40, 90), glow=(60, 150, 210), glow_xy=(W, 900), glow_r=700)
KP.extrude(fr, "40 KM", W, 470, 270, face=(255, 226, 120), edge=(200, 120, 40)); KP.big(fr, "EAST?!", W, 730, 160, col=(140, 230, 120))
KP.spr(fr, "ship_cargo", W, 1130, 300, shadow=False)
KP.spr(fr, "girl_compass", 270, 1590, 480); KP.spr(fr, "capt_confused", 800, 1590, 520)
out(fr, "B_40_km_east")

# C: mechanism, a staircase of water
fr = KP.bg_gradient((120, 200, 240), (60, 150, 210)); KP.bg_rays(fr, W, 1050, (255, 255, 255), a=50)
d = ImageDraw.Draw(fr); base, step, x0 = 1450, 110, 60
for i in range(4):
    xa, xb = x0 + i * 200, x0 + i * 200 + 200 if i < 3 else 1020
    y = base - i * step; d.rectangle((xa, y, xb, 1920), fill=(70, 150, 220), outline=C.INK, width=10)
for i in range(1, 4):
    KP.spr(fr, "icon_locks", x0 + i * 200, base - (i - 1) * step + 10, 120, shadow=False)
KP.spr(fr, "ship_cargo", 790, base - 3 * step + 20, 230, shadow=False)
KP.big(fr, "STAIRS", W, 330, 200, col=C.YEL); KP.big(fr, "OF WATER", W, 520, 160)
KP.spr(fr, "capt_thumbs", 200, 1340, 380)
out(fr, "C_stairs_of_water")

# D: the twist, Panama on its side
fr, cam = mapview(-80.0, 7.0, 7.6)
C.fill(fr, cam, ST.PANAMA, (232, 176, 80), 0.7)
C.path_line(fr, cam, C.smooth(ST.S_SPINE, 3), (226, 72, 56), w=22, dash=True)
x, y = C.scr(cam, -79.7, 9.1); KP.ring(fr, x, y, 110, 90)
KP.big(fr, "NOT", W, 330, 200, col=C.YEL); KP.big(fr, "WEST!", W, 530, 220)
KP.spr(fr, "capt_map", 790, 1600, 520); KP.spr(fr, "girl_smug", 250, 1600, 460)
out(fr, "D_not_west")

# E: no text, the canal and the ship at the Pacific end
fr, cam = mapview(-79.74, 9.05, 1.0)
C.poly_fill(fr, cam, np.array(ST.GATUN.exterior.coords), ST.WATER, 0.95); C.path_line(fr, cam, ST.CANAL, ST.WATER, w=16)
x, y = C.scr(cam, *ST.PAC_IN); KP.spr(fr, "ship_cargo", x, y + 40, 200, shadow=False)
KP.spr(fr, "capt_wheel", 260, 1600, 540)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

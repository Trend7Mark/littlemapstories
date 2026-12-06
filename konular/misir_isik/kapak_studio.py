"""N9 covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): each cover tests a different trigger, built
with the video's own characters, map and real night lights (NASA Black Marble), each on its own background.
The text does not repeat the title ("Why Egypt Is a Line of Light").
  A curiosity   "WHERE IS EVERYONE?"  the night map, the dark desert ringed, the astronaut shocked
  B number      "95 OF 100"           starry night sky ("ninety-five out of a hundred" in the video)
  C mechanism   "ONE RIVER"           dunes at sunset, a blue river with green banks, the farmer
  D twist       "EMPTY BOX?"          day map: Egypt as a square, only the thin green strip lived in
  E no text                           the night map close on the delta, the astronaut taking the photo
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))
def night_map(lon, lat, span):
    C.hold(lon, lat, span); fr = C.base(0.0); cam = C.NOW["cam"]; return ST.lights(fr, cam, 1.0), cam
def stars(fr, n=160, seed=3):
    r = np.random.default_rng(seed); d = ImageDraw.Draw(fr)
    for _ in range(n):
        x, y, s = r.uniform(0, 1080), r.uniform(0, 1920), r.uniform(1.5, 4.5); d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 250, 220, int(r.uniform(120, 255))))

# A: curiosity, on the real night map
fr, cam = night_map(30.6, 27.8, 14.0)
x, y = C.scr(cam, 27.0, 28.4); KP.ring(fr, x, y, 150, 100); C.red_x(fr, x, y, 1.0, 55)
x2, y2 = C.scr(cam, 31.2, 29.9); KP.arrow(fr, x2 + 260, y2 - 200, x2 + 60, y2 - 40, col=C.YEL)
KP.big(fr, "WHERE IS", W, 330, 150, col=C.YEL); KP.big(fr, "EVERYONE?", W, 500, 150)
KP.spr(fr, "astro_shock", 760, 1560, 560); KP.spr(fr, "girl_lantern", 270, 1570, 470)
out(fr, "A_where_is_everyone")

# B: the number, under the stars
fr = KP.bg_gradient((10, 14, 40), (40, 34, 80), glow=(80, 70, 140), glow_xy=(W, 1000), glow_r=700); stars(fr)
KP.extrude(fr, "95", W, 470, 400, face=(255, 226, 120), edge=(200, 120, 40)); KP.big(fr, "OF 100", W, 760, 140)
KP.ribbon(fr, "ON ONE LINE", W + 150, 230, 64, rot=4)
KP.spr(fr, "astro_wave", 300, 1540, 520); KP.spr(fr, "farmer_thumbs", 790, 1560, 520)
out(fr, "B_95_of_100")

# C: mechanism, a river through the desert
fr = KP.bg_dunes()
d = ImageDraw.Draw(fr); pts = [(560 + 160 * math.sin(i / 7), 760 + i * 22) for i in range(50)]
d.line(pts, fill=(96, 170, 80, 255), width=170, joint="curve"); d.line(pts, fill=(70, 150, 220, 255), width=60, joint="curve")
d.line(pts, fill=(150, 200, 240, 255), width=14, joint="curve")
KP.big(fr, "ONE", W, 330, 220, col=C.YEL); KP.big(fr, "RIVER", W, 560, 230, col=(120, 200, 255))
KP.spr(fr, "icon_palm", 820, 1180, 300, shadow=False); KP.spr(fr, "farmer_hoe", 260, 1580, 560)
out(fr, "C_one_river")

# D: the twist on the day map: a square, but only a thin strip lived in
C.hold(30.6, 27.8, 14.0); fr = C.base(0.0); cam = C.NOW["cam"]
C.fill(fr, cam, ST.EGYPT, (232, 176, 80), 0.35); C.fill(fr, cam, ST.STRIP, (40, 200, 70), 1.0)
dd = ImageDraw.Draw(fr)
for P in C.rings(ST.EGYPT, 1.0):
    Q = [C.scr(cam, lo, la) for lo, la in P]; dd.line(Q + [Q[0]], fill=(214, 48, 40, 255), width=10, joint="curve")
KP.big(fr, "EMPTY", W, 330, 220, col=C.YEL); KP.big(fr, "BOX?", W, 560, 230)
KP.spr(fr, "girl_shrug", 190, 1600, 460); KP.spr(fr, "farmer_point", 880, 1600, 470, flip=True)
out(fr, "D_empty_box")

# E: no text, the delta at night and the astronaut's photo
fr, cam = night_map(31.0, 29.5, 7.5); stars(fr, 60, 9)
KP.spr(fr, "astro_camera", 230, 1560, 560, flip=True)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

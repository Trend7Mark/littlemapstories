"""Ç1 covers (kids' style): each cover tests a different trigger with the video's own characters and candy map.
The text does not repeat the title ("Why Polar Bears Never Meet Penguins").
  A curiosity   "SO FAR APART!"   the world map, the bear on Arctic ice at the top, the penguin on Antarctica at the bottom
  B twist       "FOLD IT!"        bright rays, the bear and the penguin high-five, sparkles, the folded map
  C fun fact    "ARCTIC = BEAR"   the star bear sky window, the bear giving a thumbs up
  D surprise    "EQUATOR PENGUIN?!" the Galápagos close-up, the penguin on its rock, the sun
  E no text                         the bear and the penguin high-five over the map
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP, lms.cocuk as KID
W = C.W / 2; YEL = KID.CANDY["yellow"]
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))
def mapview(lon, lat, span):
    C.hold(lon, lat, span); C.NOW["t"] = 0.0; fr = C.base(0.0); cam = C.NOW["cam"]
    ST.waves(fr, cam, 0.0, ST.SEA); return fr, cam
def hi5(fr, y, h=430):
    KP.spr(fr, "bear_hi5", W - 200, y, h); KP.spr(fr, "peng_hi5", W + 200, y, h * 0.87)
    C.NOW["t"] = 0.25; KID.sparkles(fr, W, y - h * 0.8, 0.25, n=14, r=300, seed=3)

# A: curiosity, the two homes are as far apart as can be
fr, cam = mapview(-20.0, 0.0, 250.0)
bx, by = C.scr(cam, *ST.BEAR0); px, py = C.scr(cam, *ST.PENG0)
KP.spr(fr, "bear_ice", bx, by + 40, 330); KP.spr(fr, "peng_wave", px, py + 20, 300)
KP.big(fr, "SO FAR", W, 760, 190, col=YEL); KP.big(fr, "APART!", W, 960, 190)
out(fr, "A_so_far")

# B: the twist, fold the map
fr = KP.bg_gradient((140, 214, 250), (70, 160, 230)); KP.bg_rays(fr, W, 1100, (255, 255, 255), a=45)
KP.spr(fr, "map", W, 1060, 420, shadow=False)
hi5(fr, 1700, 400)
KP.big(fr, "FOLD IT!", W, 290, 200, col=YEL)
out(fr, "B_fold_it")

# C: the fun fact, Arctic means bear
fr = KP.bg_gradient((40, 60, 140), (90, 120, 210))
ST.sky_card(fr, ST.WT("Antarctic") - 0.6, W, 820, ST.WT("The", 9) - 0.15, ST.WT("Antarctic") - 0.3)
KP.big(fr, "ARCTIC", W, 260, 170, col=YEL); KP.big(fr, "= BEAR", W, 430, 170)
KP.spr(fr, "bear_thumbs", 250, 1680, 470)
out(fr, "C_arctic_bear")

# D: the surprise, a penguin at the equator
fr, cam = mapview(*ST.GAL)
ST.eq_line(fr, cam, 30.0, 0.0)
KP.spr(fr, "gal_rock", 760, 1700, 430); KP.spr(fr, "sun", 860, 720, 260, shadow=False)
KP.big(fr, "EQUATOR", W, 280, 170, col=YEL); KP.big(fr, "PENGUIN?!", W, 450, 160)
out(fr, "D_equator")

# E: no text, the high-five over the map
fr, cam = mapview(-20.0, 0.0, 250.0)
hi5(fr, 1450, 520)
out(fr, "E_no_text")

labels = ["A Merak", "B Ters kose", "C Ilginc bilgi", "D Surpriz", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

"""N14 covers (kids' style), Thumbnail Prompt Studio method: each cover tests a different trigger, with the video's own
characters and candy map. The text does not repeat the title ("Why Greenland Looks as Big as Africa").
  A curiosity   "SAME SIZE?"            Greenland and Africa on the Mercator map, the sailor puzzled
  B number      "14x BIGGER"            Africa beside a true-size Greenland on the equator, the explorer shocked
  C joke        "WHO SHRANK GREENLAND?" the dryer with Greenland tumbling inside, the explorer giggling
  D twist       "YOUR MAP LIES!"        the stretched world with same-size circles, the phone, the sailor shocked
  E no text                             the giant Greenland, its tiny copy beside Africa, explorer and bear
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
    C.hold(lon, lat, span); C.NOW["t"] = 0.0; return C.base(0.0), C.NOW["cam"]
def two(fr, cam, glow=0.8):
    ST.shape(fr, cam, ST.AF, ST.AF_COL, glow=glow); ST.shape(fr, cam, ST.GL, ST.GL_COL, glow=glow)

# A: curiosity, they look the same
fr, cam = mapview(-8.0, 30.0, 140.0); two(fr, cam)
KP.big(fr, "SAME", W, 300, 200, col=YEL); KP.big(fr, "SIZE?", W, 500, 210)
KP.spr(fr, "sail_puzzled", 230, 1640, 480); KP.spr(fr, "exp_shock", 850, 1640, 470, flip=True)
out(fr, "A_same_size")

# B: the number, Africa vs the true-size copy
fr, cam = mapview(2.0, 2.0, 95.0); ST.shape(fr, cam, ST.AF, ST.AF_COL, glow=0.8)
ST.shape(fr, cam, None, ST.COPY_COL, glow=1.0, line=ST.COPY_LINE, pts=[ST.scrn(cam, ST.copy_true(1.0))])
KP.extrude(fr, "14x", W, 330, 280, face=(255, 226, 120), edge=(214, 120, 40)); KP.big(fr, "BIGGER", W, 560, 140)
KP.spr(fr, "exp_shock", 230, 1640, 480)
out(fr, "B_14x_bigger")

# C: the joke, Greenland in the dryer
fr = KP.bg_gradient((140, 214, 250), (70, 160, 230)); KP.bg_rays(fr, W, 980, (255, 255, 255), a=45)
C.NOW["t"] = 23.0; C.hold(*ST.DRYER, 100.0); cam = C.NOW["cam"]
x, y = W, 1000; KID.icon(fr, "icon_dryer", x, y, 760, -5.0, wob=0.0, bob=0.0)
ST.DRYER_SAVE = ST.DRYER
ST.dryer_win = lambda cam_: (x + (0.47 - 0.5) * KID.LAST["w"], y - KID.LAST["h"] / 2 + 0.585 * KID.LAST["h"], 0.27 * KID.LAST["w"])
KID.LAST["k"] = 1.0; ST.dryer_window(fr, ST.T_HOP + 1.3, cam)
KP.big(fr, "WHO SHRANK", W, 280, 130, col=YEL); KP.big(fr, "GREENLAND?", W, 430, 130)
KP.spr(fr, "exp_slide", 300, 1640, 330)
out(fr, "C_who_shrank")

# D: the twist, your map lies
fr, cam = mapview(8.0, 22.0, 230.0)
for G in ST.COOKIES: ST.shape(fr, cam, G, KID.CANDY["pink"], line=KID.PLUM)
ST.shape(fr, cam, ST.GL, ST.GL_COL, glow=0.6)
KP.big(fr, "YOUR MAP", W, 280, 150, col=YEL); KP.big(fr, "LIES!", W, 470, 210)
KP.spr(fr, "icon_phone", 820, 1600, 420, shadow=False); KP.spr(fr, "sail_shock", 250, 1640, 470)
out(fr, "D_map_lies")

# E: no text, the big one and its tiny true-size copy
fr, cam = mapview(-8.0, 30.0, 140.0); two(fr, cam, 0.5)
ST.shape(fr, cam, None, ST.COPY_COL, glow=1.0, line=ST.COPY_LINE, pts=[ST.scrn(cam, ST.copy_true(1.0))])
KP.spr(fr, "exp_shock", 230, 1640, 470); KP.spr(fr, "icon_bear", 840, 1600, 380, flip=True, shadow=False)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Saka", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

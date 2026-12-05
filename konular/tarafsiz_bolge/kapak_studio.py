"""Neutral zone covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): three covers, each testing a different
trigger, built with the video's own characters and map (not frames of the video). The cover text does not repeat the title.
Title: "The Diamond That Belonged to Nobody"
  A  curiosity   "WHOSE LAND?"         giant word behind the shrugging herder, two delegates react
  B  number      "59 YEARS" + NO COUNTRY  extruded number (1922-1981, in the video as "almost sixty years")
  C  mechanism   "SECRET CUT"          scissors cut the diamond, the official says shh
python kapak_studio.py  -> out/kapak_studio/{A,B,C}_*_1080x1920.png, _grid_3x4.png, kapak_secenekleri.jpg, teslim/ (mobile check)"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT)
import story as ST
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
DC = ST.DC

def ground(lon, lat, span, halves=False, dark=110):
    C.hold(lon, lat, span); fr = C.base(0.0); cam = C.NOW["cam"]
    C.fill(fr, cam, ST.SA, ST.SAC, 0.66); C.fill(fr, cam, ST.IQ, ST.IQC, 0.66); C.fill(fr, cam, ST.KW, ST.KWC, 0.46)
    if halves:
        C.fill(fr, cam, ST.HALF_N, ST.IQC, 0.66); C.fill(fr, cam, ST.HALF_S, ST.SAC, 0.66)
    else:
        C.poly_fill(fr, cam, ST.DIA, (250, 214, 90), 0.85, hatch=True)
    x, y = C.scr(cam, *DC); KP.spotlight(fr, x, y + 120, 620, dark)
    return fr, cam

made = []
# A: curiosity. The answer (nobody) stays out of the picture.
fr, cam = ground(DC[0], DC[1] + 0.32, 2.2)
KP.behind(fr, "WHOSE", W, 470, 250); KP.behind(fr, "LAND?", W, 720, 250, col=(255, 250, 238))
x, y = C.scr(cam, *DC)
KP.spr(fr, "najd_point", 190, y + 60, 430); KP.spr(fr, "iraq_scratch", 880, y + 40, 430, flip=True)
KP.spr(fr, "herder_shrug", W, y + 300, 640)
made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, "A_whose_land")))

# B: sourced number (1922 -> 1981: 59 years without a country)
fr, cam = ground(DC[0], DC[1] + 0.25, 2.6)
KP.extrude(fr, "59", W - 20, 520, 420); KP.big(fr, "YEARS", W, 800, 130)
KP.ribbon(fr, "NO COUNTRY", W + 150, 330, 70)
x, y = C.scr(cam, *DC)
KP.spr(fr, "icon_tent", 250, y + 40, 150, shadow=False); KP.spr(fr, "icon_camel", 820, y + 60, 200, shadow=False)
KP.spr(fr, "herder_walk", 420, y + 330, 520); KP.spr(fr, "girl_wave", 690, y + 320, 470, flip=True)
made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, "B_59_years")))

# C: mechanism. Split in two, kept quiet.
fr, cam = ground(DC[0], DC[1] + 0.22, 2.4, halves=True)
x, y = C.scr(cam, *DC); Q = [C.scr(cam, *p) for p in ST.DIA]; d = ImageDraw.Draw(fr)
d.line(Q, fill=(255, 250, 236, 255), width=14, joint="curve"); d.line(Q, fill=C.INK + (255,), width=6, joint="curve")
cut = [C.scr(cam, *p) for p in ST.CUT]
for i in range(len(cut) - 1):
    a, b = np.array(cut[i]), np.array(cut[i + 1])
    for j in range(0, 24, 2): d.line((tuple(a + (b - a) * j / 24), tuple(a + (b - a) * (j + 1) / 24)), fill=(255, 45, 85, 255), width=14)
KP.big(fr, "SECRET", W, 430, 210); KP.big(fr, "CUT", W, 660, 260, col=(255, 45, 85))
sx, sy = C.scr(cam, *ST.along(ST.CUT, 0.42)); KP.spr(fr, "icon_scissors", sx + 40, sy + 140, 300, shadow=False)
KP.spr(fr, "clerk_shh", 260, y + 400, 560)
made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, "C_secret_cut")))

print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", "A Merak", "B Rakam", "C Mekanizma",
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

"""Neutral zone covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): each cover tests a different trigger,
built with the video's own characters (not frames of the video), and each has its own background.
The cover text does not repeat the title ("The Diamond That Belonged to Nobody").
  A curiosity   "WHOSE LAND?"      wide map, the zone ringed in red, the herder shrugs in front
  B number      "59 YEARS"         desert at sunset, nomads (1922-1981; "almost sixty years" in the video)
  C mechanism   "SECRET CUT"       night, spotlight, scissors cut the diamond, shh
  D niche       "NO MAN'S LAND"    1922 treaty paper, the British official and his red diamond
  E no text                        yellow poster, a giant pencil draws a diamond round a herder
  F before/after "0 / 2 OWNERS"    top: old paper 1922, bottom: the map split in 1981
  G twist       "NT DELETED"       pale blue office light, the code crossed out
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/ (phone check)"""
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

def mapbg(lon, lat, span, halves=False, dark=110):
    C.hold(lon, lat, span); fr = C.base(0.0); cam = C.NOW["cam"]
    C.fill(fr, cam, ST.SA, ST.SAC, 0.66); C.fill(fr, cam, ST.IQ, ST.IQC, 0.66); C.fill(fr, cam, ST.KW, ST.KWC, 0.46)
    if halves: C.fill(fr, cam, ST.HALF_N, ST.IQC, 0.66); C.fill(fr, cam, ST.HALF_S, ST.SAC, 0.66)
    else: C.poly_fill(fr, cam, ST.DIA, (250, 214, 90), 0.9, hatch=True)
    if dark: x, y = C.scr(cam, *DC); KP.spotlight(fr, x, y, 560, dark)
    return fr, cam
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))

# A: curiosity. Wide map: Saudi Arabia, Iraq, Kuwait, the Gulf; the zone ringed in red.
fr, cam = mapbg(45.6, 28.0, 10.5, dark=0)
x, y = C.scr(cam, *DC); KP.ring(fr, x, y, 150, 95); KP.arrow(fr, x + 300, y - 260, x + 150, y - 90)
KP.big(fr, "WHOSE", W, 360, 230, col=C.YEL); KP.big(fr, "LAND?", W, 590, 230)
KP.spr(fr, "herder_shrug", 270, 1490, 560)
out(fr, "A_whose_land")

# B: sourced number, in the nomads' desert at sunset
fr = KP.bg_dunes()
KP.extrude(fr, "59", W - 20, 470, 420); KP.big(fr, "YEARS", W, 750, 130); KP.ribbon(fr, "NO COUNTRY", W + 150, 280, 70)
KP.spr(fr, "icon_tent", 820, 1080, 190, shadow=False); KP.spr(fr, "icon_camel", 180, 1120, 230, shadow=False)
KP.spr(fr, "herder_walk", 400, 1470, 560); KP.spr(fr, "girl_wave", 700, 1460, 500, flip=True)
out(fr, "B_59_years")

# C: mechanism, at night: one spotlight on the diamond being cut
fr = KP.bg_gradient((18, 22, 48), (40, 34, 70), glow=(92, 84, 130), glow_xy=(W, 1050), glow_r=700)
KP.diamond(fr, W + 60, 1050, 820, 420, split=(ST.IQC, ST.SAC), line=C.INK, lw=10)
KP.big(fr, "SECRET", W, 400, 210); KP.big(fr, "CUT", W, 630, 260, col=(255, 45, 85))
KP.spr(fr, "icon_scissors", 760, 1170, 300, shadow=False); KP.spr(fr, "clerk_shh", 250, 1500, 560)
out(fr, "C_secret_cut")

# D: the niche's pattern, on the 1922 treaty paper
fr = KP.bg_paper()
KP.pill(fr, "1922", W, 300, C.RED, 80, rot=-3); KP.big(fr, "NO MAN'S", W, 480, 190, col=C.YEL); KP.big(fr, "LAND", W, 690, 230, col=C.YEL)
KP.diamond(fr, 700, 1060, 560, 300)
KP.spr(fr, "brit_pencil", 300, 1480, 640)
out(fr, "D_no_mans_land")

# E: no text, a yellow poster
fr = KP.bg_gradient((255, 214, 72), (250, 176, 40)); KP.bg_rays(fr, W, 1000, (255, 246, 200), a=90)
P = KP.diamond(fr, W, 1080, 980, 560)
KP.spr(fr, "icon_sheep", W - 230, 1170, 170, shadow=False); KP.spr(fr, "herder_shrug", W + 60, 1290, 520)
C.sprite_at(fr, C.spr("icon_pencil").rotate(180), P[1][0] + 100, P[1][1] + 6, 520, shadow=False)
out(fr, "E_no_text")

# F: before / after: the old paper on top, the split map below
top = KP.bg_paper(); KP.diamond(top, W, 640, 760, 380); KP.spr(top, "herder_shrug", W, 720, 330)
bot, cam2 = mapbg(DC[0], DC[1] + 0.55, 2.4, halves=True, dark=40)
Q = [C.scr(cam2, *p) for p in ST.DIA]; ImageDraw.Draw(bot).line(Q, fill=C.INK + (255,), width=6, joint="curve")
KP.spr(bot, "delegates_shake", 540, C.scr(cam2, *DC)[1] + 230, 360)
fr = top.copy(); fr.paste(bot.crop((0, 960, 1080, 1920)), (0, 960)); ImageDraw.Draw(fr).rectangle((0, 950, 1080, 970), fill=(255, 250, 236, 255))
KP.pill(fr, "1922: 0 OWNERS", W, 300, (150, 110, 40), 76, rot=-2); KP.pill(fr, "1981: 2 OWNERS", W, 1070, C.RED, 76, rot=2)
out(fr, "F_before_after")

# G: the twist, in pale blue office light (no emblem)
fr = KP.bg_gradient((196, 226, 246), (120, 172, 220), glow=(240, 250, 255), glow_xy=(W, 560), glow_r=640); KP.bg_rays(fr, W, 560, (255, 255, 255), a=55)
KP.extrude(fr, "NT", W, 560, 380); C.red_x(fr, W, 560, 1.0, 190); KP.ribbon(fr, "DELETED", W, 850, 90, rot=-3)
KP.spr(fr, "clerk_envelope", 320, 1480, 540); KP.spr(fr, "iraq_scratch", 790, 1470, 490, flip=True)
out(fr, "G_code_deleted")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Nisin kalibi", "E Yazisiz", "F Once-Sonra", "G Silinen kod"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)
